"""Offline, credential-free checks for the 1.1 transports."""
from pathlib import Path
import json
import io
import subprocess as sp
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import dispatch as d
import doctor
import demo


def worker(mode):
    def send(**kw):
        print(json.dumps(kw),flush=True)
    if mode.startswith("claude"):
        text=sys.stdin.buffer.read().decode("utf8")
        if "中文 &" not in text:
            return 1
        error=mode=="claude-error"
        send(type="result",subtype="error" if error else "success",is_error=error,
             result="insufficient_quota" if error else "163")
        return int(error)
    for line in sys.stdin.buffer:
        msg=json.loads(line)
        method=msg["method"]
        if method=="initialize":
            reply={"protocolVersion":1}
        elif method=="session/new":
            reply={"sessionId":"id","configOptions":[{"id":"model","currentValue":"other",
                    "options":[{"value":"chosen"}]}]}
        elif method=="session/set_config_option":
            model="other" if mode=="wrong" else msg["params"]["value"]
            reply={"configOptions":[{"id":"model","currentValue":model}]}
        elif method=="session/prompt":
            if mode=="drift":
                send(method="session/update",params={"sessionId":"id",
                     "update":{"sessionUpdate":"config_option_update",
                               "configOptions":[{"id":"model","currentValue":"other"}]}})
            send(method="session/update",params={"sessionId":"bad" if mode=="mixed" else "id",
                 "update":{"sessionUpdate":"agent_message_chunk","content":{"text":"答复"}}})
            reply={"stopReason":"end_turn"}
        else:
            return 1
        send(id=msg["id"],result=reply)
    return 0


def cmd(kind):
    return [sys.executable,"-B",str(Path(__file__).resolve()),kind],None


class Adapters(unittest.TestCase):
    def test_custom_cli_with_simulated_process(self):
        # Real CLI parser, settings, stdin, subprocess and JSONL. Substitute only the launcher.
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "CONFIG", Path(tmp)/"settings.local.json"):
            exe = Path(tmp)/"fake.exe"
            cfg = {"acp_agents": {"reviewer": {"exe": str(exe), "mode": "stdio", "model": "chosen"}}}
            d.CONFIG.write_text(json.dumps(cfg), encoding="utf8")
            with patch.object(sys, "argv", ["dispatch.py", "--check", "reviewer"]), \
                    patch.object(sys, "stdout", io.StringIO()) as output:
                self.assertEqual(d.main(), 1)
                self.assertEqual(json.loads(output.getvalue())["code"], "missing_acp_launcher")
            exe.touch()
            real_process = d.process
            for mode, flags, expected in [("ok", ["--check", "reviewer"], "preflight_ok"),
                                          ("ok", [], "received"), ("wrong", [], "failed")]:
                def simulate(agent, command, env, cwd, timeout):
                    self.assertEqual(command, [exe])
                    return real_process(agent, *cmd(mode), cwd, timeout)
                stdin = io.TextIOWrapper(io.BytesIO(b'{"reviewer":"17+26"}'))
                with stdin, patch.object(d, "process", simulate), patch.object(sys, "stdin", stdin), \
                        patch.object(sys, "argv", ["dispatch.py", *flags]), patch.object(sys, "stdout", io.StringIO()) as output:
                    self.assertEqual(d.main(), int(expected=="failed"))
                    rows = [json.loads(line) for line in output.getvalue().splitlines()]
                    self.assertEqual(rows[-1]["event"], expected)
                    self.assertEqual(sum(row["event"]=="sent" for row in rows), int(expected=="received"))
                    if expected=="failed":
                        self.assertEqual(rows[-1]["code"], "route_mismatch")

    def test_upgrade_and_first_install(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(d,"CONFIG",Path(tmp)/"settings.local.json"):
            doctor.initialize('{"dsh_route":["legacy","demo"]}')
            self.assertEqual(d.route(),["legacy","demo"])
            with self.assertRaises(FileExistsError):
                doctor.initialize("{}")
            self.assertEqual(d.route(),["legacy","demo"])

    def test_bad_settings(self):
        with self.assertRaises(ValueError):
            d.validate_settings({"claude_exe":sys.executable})
        for raw in ['{"claude_model":"--arg"}','{"claude_exe":"relative.cmd"}',
                    '{"acp_agents":{"dsh":{}}}','{"api_key":"no"}','{"dsh_route":null}',
                    '{"claude_model":"a","claude_model":"b"}']:
            with self.assertRaises(ValueError):
                doctor.initialize(raw)

    def test_allowlisted_modes(self):
        spec=dict(exe=sys.executable,mode="--acp",model="chosen")
        cfg={"acp_agents":{"checker":spec}}
        with patch.object(d,"settings",return_value=d.validate_settings(cfg)):
            self.assertEqual(d.prepare_agent("checker",False)[0],[Path(sys.executable),"--acp"])
            with self.assertRaisesRegex(d.Stop,"unknown_agent"):
                d.prepare_agent("codex",False)
        for key,value in [("exe","relative.exe"),("mode","--extra"),("model","")]:
            with self.assertRaises(ValueError):
                d.validate_settings({"acp_agents":{"checker":dict(spec,**{key:value})}})

    def test_claude_quota(self):
        with patch.object(d,"emit") as log, patch.object(d,"check_claude",return_value=cmd("claude-error")):
            self.assertFalse(d.run("claude","中文 &",10,threading.Barrier(1)))
            self.assertTrue(any(c.kwargs.get("code")=="quota" for c in log.call_args_list))

    def test_acp_model_and_session_guards(self):
        for mode,code in [("wrong","route_mismatch"),("mixed","session_mismatch"),("drift","route_mismatch")]:
            with patch.object(d,"prepare_agent",return_value=(*cmd(mode),"chosen")),patch.object(d,"emit") as log:
                self.assertFalse(d.run("reviewer","text",10,threading.Barrier(1)))
                log.assert_any_call("reviewer","failed",code=code)
                if mode=="wrong":
                    self.assertFalse(any(c.args[1]=="sent" for c in log.call_args_list))

    def test_parallel_three_transports(self):
        gate=threading.Barrier(3)
        def prepare(name,listing):
            if name==d.DSH:
                return [sys.executable,"-B",str(Path(demo.__file__).resolve()),"dsh"],None,["offline","sample"]
            return *cmd(name),"chosen"
        with patch.object(d,"prepare_agent",side_effect=prepare),patch.object(d,"emit") as log,ThreadPoolExecutor(3) as pool:
            jobs={"claude":"中文 &","reviewer":"核对","dsh":"4,11,19,8"}
            results=[pool.submit(d.run,name,task,10,gate) for name,task in jobs.items()]
            self.assertTrue(all(r.result() for r in results))
            for name,value in [("claude","163"),("reviewer","答复"),("dsh","30")]:
                log.assert_any_call(name,"received",answer=value)


if __name__=="__main__":
    modes={"claude","claude-error","wrong","mixed","drift","ok","reviewer"}
    sys.exit(worker(sys.argv[1]) if len(sys.argv)==2 and sys.argv[1] in modes else unittest.main())
