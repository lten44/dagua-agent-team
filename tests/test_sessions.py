"""Two independent dispatch processes and a synthetic ACP peer. No real accounts."""
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SID = "private-test-session"


def peer():
    root = Path(__file__).resolve().parent
    scenario = os.environ["TEST_SCENARIO"]
    fake = root / "fake-client.json"
    def send(**msg):
        print(json.dumps(msg), flush=True)

    def answer(text):
        send(method="session/update", params={"sessionId": SID, "update": {
            "sessionUpdate": "agent_message_chunk", "content": {"text": text}}})

    for raw in sys.stdin.buffer:
        msg = json.loads(raw)
        method, args = msg["method"], msg["params"]
        with (root/"wire").open("a", encoding="utf8") as f:
            print(method, file=f)
        result = {}
        if method == "initialize":
            caps = {"close": {}}
            if scenario not in ("load", "unsupported"):
                caps["resume"] = {}
            result = {"protocolVersion": 1, "agentCapabilities": {
                "loadSession": scenario != "unsupported", "sessionCapabilities": caps}}
        elif method in ("session/new", "session/resume", "session/load"):
            assert Path(args["cwd"]) == Path.cwd()
            if method == "session/new":
                result["sessionId"] = SID
            else:
                history = json.loads(fake.read_text(encoding="utf8"))
                assert args["sessionId"] == SID and history["cwd"] == args["cwd"]
                if method == "session/load":
                    answer("OLD ANSWER")
                if scenario == "wrong-id":
                    result["sessionId"] = "not-ours"
                if scenario == "wrong-dir":
                    result["cwd"] = "elsewhere"
                if scenario == "update-drift":
                    send(method="session/update",params={"sessionId":SID,"update":{
                         "sessionUpdate":"config_option_update",
                         "configOptions":[{"id":"model","currentValue":"different"}]}})
                if scenario in ("expired", "quota"):
                    send(id=msg["id"],error={"message":"insufficient_quota" if scenario=="quota" else "expired"})
                    continue
                if scenario == "permission":
                    send(id=99,method="session/request_permission",params={})
                    return
            if scenario != "missing":
                result["configOptions"] = [{"id":"model","currentValue":
                    "other" if scenario=="drift" else "chosen","options":[{"value":"chosen"}]}]
        elif method == "session/prompt":
            assert args["sessionId"] == SID
            if scenario == "stream":
                import time
                for i in range(1500):
                    answer(str(i))
                    time.sleep(.01)
                return
            task = args["prompt"][0]["text"]
            if task.endswith("seed-39"):
                fake.write_text(json.dumps({"cwd":str(Path.cwd()), "number":39}),encoding="utf8")
                answer("stored-39")
            else:
                assert task.endswith("add 4")
                answer(str(history["number"] + 4))
            result["stopReason"] = "cancelled" if scenario=="interrupted" else "end_turn"
        else:
            assert method == "session/close"
        send(id=msg["id"], result=result)


# On Windows use the real CLI main, replacing only the dummy .exe process with Python.
WINDOWS_BOOT = """
import sys
import dispatch as d
original=d.process
def fake(agent,cmd,env,cwd,timeout):
    assert cmd==[d.HERE.parent/'fixture.exe']
    return original(agent,[sys.executable,'-B',str(d.HERE.parent/'peer.py'),'--peer'],env,cwd,timeout)
d.process=fake
sys.stdout.reconfigure(encoding="utf-8")  # Match dispatch.py's __main__ on non-UTF-8 Windows.
sys.exit(d.main())
"""


class Sessions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.scripts = self.root/"scripts"
        self.scripts.mkdir()
        for name in ("dispatch.py","session_store.py"):
            (self.scripts/name).write_bytes((ROOT/"scripts"/name).read_bytes())
        peer_path = self.root/"peer.py"
        peer_path.write_bytes(b"#!/usr/bin/env python3\n"+Path(__file__).read_bytes().replace(b"\r\n",b"\n"))
        peer_path.chmod(0o700)
        self.exe = peer_path
        self.command = [sys.executable,"-B",str(self.scripts/"dispatch.py")]
        if os.name=="nt":
            self.exe = self.root/"fixture.exe"
            self.exe.touch()
            self.command = [sys.executable,"-B","-c",WINDOWS_BOOT]
        self.sessions = self.root/"work/sessions"
        self.configure()

    def configure(self,model="chosen"):
        spec = dict(exe=str(self.exe),mode="stdio",model=model)
        (self.root/"settings.local.json").write_text(json.dumps(
            {"acp_agents":{"worker":spec,"other":spec}}),encoding="utf8")

    def call(self,*flags,task="seed-39",scenario="normal",worker="worker",host="lead",rc=0):
        wire = self.root/"wire"
        wire.write_text("",encoding="utf8")
        r = sp.run([*self.command,"--host",host,"--allow",worker,*flags],
                   cwd=self.scripts,env=dict(os.environ,TEST_SCENARIO=scenario),
                   input=json.dumps({worker:task}).encode(),capture_output=True,timeout=15)
        self.assertEqual(r.returncode,rc,(r.stdout,r.stderr))
        self.methods = wire.read_text(encoding="utf8").splitlines()
        if rc==2:
            return r.stderr.decode()
        self.assertTrue(r.stdout.strip(), r.stderr)
        return [json.loads(line) for line in r.stdout.splitlines()]

    def start(self):
        rows = self.call("--keep-session")
        self.assertNotIn(SID,str(rows))
        self.assertEqual(rows[-1]["answer"],"stored-39")
        self.key = rows[0]["session_key"]
        self.folder = self.sessions/self.key
        self.resume = ["--resume","worker="+self.key]

    def test_probe_vs_check_and_default(self):
        rows = self.call("--probe","worker")
        self.assertEqual(self.methods,["initialize"])
        self.assertEqual(rows[-1]["event"],"handshake_ok")
        self.assertFalse(rows[-1]["route_verified"])
        self.assertEqual(self.call("--check","worker")[-1]["event"],"preflight_ok")
        self.assertEqual(self.methods,["initialize","session/new","session/close"])
        rows = self.call()
        self.assertNotIn(SID,str(rows))
        self.assertFalse(self.sessions.exists())
        self.assertEqual(list((self.root/"work").iterdir()),[])

    def test_restart_resume_and_load(self):
        self.start()
        metadata = json.loads((self.folder/"binding.json").read_text(encoding="utf8"))
        self.assertEqual(set(metadata),{"v","worker","session_id","binding","status"})
        self.assertEqual(metadata["session_id"],SID)
        self.assertEqual(metadata["status"],"ready")
        self.assertEqual(list((self.folder/"workspace").iterdir()),[])
        for scenario in ("normal","load"):
            rows = self.call(*self.resume,"--show-session-id",task="add 4",scenario=scenario)
            self.assertEqual(rows[0]["session_id"],SID)
            self.assertEqual(rows[-1]["answer"],"43")
            self.assertEqual(self.methods,["initialize","session/load" if scenario=="load"
                             else "session/resume","session/prompt","session/close"])

    def test_failed_resume_never_creates_or_prompts(self):
        self.start()
        for scenario,code in [("unsupported","resume_unsupported"),("expired","resume_failed"),
                              ("quota","quota"),("wrong-id","session_mismatch"),
                              ("wrong-dir","session_mismatch"),("drift","route_mismatch"),
                              ("update-drift","route_mismatch"),("missing","missing_model_option"),
                              ("permission","permission_requested")]:
            with self.subTest(scenario=scenario):
                rows=self.call(*self.resume,scenario=scenario,rc=1)
                self.assertEqual(rows[-1]["code"],code)
                if scenario=="quota":
                    self.assertEqual(rows[-1]["event"],"alert")
                    self.assertIn("额度不足",rows[-1]["message"])
                self.assertNotIn("session/new",self.methods)
                self.assertNotIn("session/prompt",self.methods)
                self.assertNotIn("session/set_config_option",self.methods)

    def test_binding_scope_and_lock(self):
        self.start()
        for worker,host,model in [("other","lead","chosen"),("worker","lead2","chosen"),
                                  ("worker","lead","different")]:
            self.configure(model)
            rows=self.call("--resume",worker+"="+self.key,worker=worker,host=host,rc=1)
            self.assertEqual(rows[-1]["code"],"session_binding_mismatch")
            self.assertEqual(self.methods,[])
        self.configure()
        (self.folder/"active").mkdir()
        self.assertEqual(self.call(*self.resume,rc=1)[-1]["code"],"session_busy")
        self.assertEqual(self.methods,[])

    def test_interrupted_turn_blocked(self):
        self.start()
        self.call(*self.resume,scenario="interrupted",rc=1)
        self.assertEqual(self.call(*self.resume,rc=1)[-1]["code"],"session_not_ready")
        self.assertEqual(self.methods,[])

    def test_path_and_key_guards(self):
        self.assertIn("session_key_invalid",self.call("--resume","worker=../out",rc=2))
        self.assertIn("resume_workers_mismatch",self.call("--resume","other="+"0"*32,rc=2))
        self.assertIn("session_tracking_required",self.call("--show-session-id",rc=2))
        self.start()
        (self.folder/"workspace").rename(self.folder/"original")
        (self.folder/"workspace").mkdir()
        self.assertEqual(self.call(*self.resume,rc=1)[-1]["code"],"session_binding_mismatch")
        self.assertEqual(self.methods,[])

    def test_tracking_is_opt_in_and_requires_support(self):
        rows=self.call("--keep-session",scenario="unsupported",rc=1)
        self.assertEqual(rows[-1]["code"],"resume_unsupported")
        self.assertEqual(self.methods,["initialize"])
        self.start()
        record=self.folder/"binding.json"
        data=json.loads(record.read_text(encoding="utf8"))
        data["session_id"]="wrong"
        record.write_text(json.dumps(data),encoding="utf8")
        self.assertEqual(self.call(*self.resume,rc=1)[-1]["code"],"session_binding_mismatch")
        self.assertEqual(self.methods,[])


if __name__=="__main__":
    if sys.argv[1:]==["--peer"] or Path(__file__).name=="peer.py":
        peer()
    else:
        unittest.main()
