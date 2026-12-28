"""Synthetic Windows DSH installations. Never run the fixture programs."""
from contextlib import contextmanager
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dispatch as d


SHIM = r'''@echo off
setlocal DisableDelayedExpansion
set "ELECTRON_RUN_AS_NODE=1"
"%~dp0..\..\..\..\DeepSeek Harness.exe" --expose-internals "%~dp0..\..\..\app.asar\dsh\node_modules\@deepseek-ai\dsh-desktop-host\lib\cli.js" %*
exit /b %errorlevel%
'''


@unittest.skipUnless(os.name == "nt", "Windows launcher")
class DesktopDSH(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "Test & Space"
        self.cmd = self.root / "resources/runtime/cli/bin/dsh.cmd"
        self.cmd.parent.mkdir(parents=True)
        self.cmd.write_text(SHIM, encoding="utf-8-sig")
        self.exe = self.root / "DeepSeek Harness.exe"
        self.archive = self.root / "resources/app.asar"
        self.cli = self.archive / "dsh/node_modules/@deepseek-ai/dsh-desktop-host/lib/cli.js"
        self.exe.touch()
        self.archive.touch()
        self.config = self.root / "settings.local.json"
        self.configure(self.cmd)
        for key, value in (("CONFIG", self.config), ("HERE", self.root / "scripts")):
            mock = patch.object(d, key, value)
            mock.start()
            self.addCleanup(mock.stop)

    def configure(self, path):
        self.config.write_text(json.dumps({"dsh_launcher":str(path),
                                           "dsh_route":["offline","sample"]}), encoding="utf8")

    def test_fixed_argv_and_scoped_environment(self):
        with patch.dict(os.environ, NODE_OPTIONS="untrusted", NODE_PATH="untrusted",
                        ELECTRON_NO_ASAR="1", ELECTRON_RUN_AS_NODE="0"):
            cmd, env = d.check_dsh()
            self.assertEqual(cmd, [self.exe, "--expose-internals", self.cli, "--profile", "acp"])
            self.assertFalse(d.options(env)["shell"])
            self.assertEqual(env["ELECTRON_RUN_AS_NODE"], "1")
            self.assertEqual(os.environ["ELECTRON_RUN_AS_NODE"], "0")
            for key in ("NODE_OPTIONS", "NODE_PATH", "ELECTRON_NO_ASAR"):
                self.assertNotIn(key, env)

    def test_invalid_shim_no_fallback(self):
        fallback = self.cmd.parent / "node_modules/@deepseek-ai/dsh/lib/bin.js"
        fallback.parent.mkdir(parents=True)
        fallback.touch()
        (self.cmd.parent / "node.exe").touch()
        for bad in [SHIM+"echo extra", SHIM.replace("%*", "%* & echo injected"),
                    SHIM.replace("--expose-internals", "--require evil"),
                    SHIM.replace("cli.js", r"..\other.js"),
                    SHIM.replace("Harness.exe", "Other.exe"),
                    SHIM.replace("=1", "=0"), SHIM.replace("%~dp0", "%TEMP%"),
                    SHIM + 'set "DSH_NODE=other"']:
            with self.subTest(bad=bad):
                self.cmd.write_text(bad, encoding="utf8")
                with self.assertRaisesRegex(d.Stop, "^dsh_launcher$"):
                    d.check_dsh()

    def test_wrong_layout_missing_files(self):
        wrong = self.root / "dsh.cmd"
        wrong.write_text(SHIM, encoding="utf8")
        self.configure(wrong)
        with self.assertRaisesRegex(d.Stop, "dsh_launcher"):
            d.check_dsh()
        self.configure(self.cmd)
        for path in (self.exe, self.archive):
            path.unlink()
            with self.assertRaisesRegex(d.Stop, "dsh_launcher"):
                d.check_dsh()
            path.touch()

    def test_legacy_node_and_npm(self):
        node = self.root / "node.exe"
        js = self.root / "node_modules/@deepseek-ai/dsh/lib/bin.js"
        js.parent.mkdir(parents=True)
        node.touch()
        js.touch()
        cmd = self.root / "dsh.cmd"
        self.configure(cmd)
        cmd.write_text(f'set "DSH_NODE={node}"\nset "DSH_BIN={js}"', encoding="utf8")
        self.assertEqual(d.check_dsh()[0], [str(node), str(js), "--profile", "acp"])
        cmd.write_text("@echo off", encoding="utf8")
        self.assertEqual(d.check_dsh()[0], [node, js, "--profile", "acp"])

    def test_cli_preflight_dispatch_and_rejected_model(self):
        for mode in ("check", "send", "wrong"):
            wire = []
            desired = json.dumps(["offline", "sample"])
            current = desired if mode != "wrong" else json.dumps(["offline", "other"])
            state = {"configOptions":[{"id":"model", "currentValue":current,
                                       "options":[{"value":desired}]}]}

            @contextmanager
            def simulate(agent, cmd, env, cwd, timeout):
                self.assertEqual(cmd, [self.exe, "--expose-internals", self.cli, "--profile", "acp"])
                self.assertEqual(env["ELECTRON_RUN_AS_NODE"], "1")
                replies = iter([
                    {"id":1, "result":{"protocolVersion":1}},
                    {"id":2, "result":dict(state, sessionId="mock")},
                    *([{"method":"session/update","params":{"sessionId":"mock","update":{
                        "sessionUpdate":"agent_message_chunk","content":{"text":"43"}}}}]
                      if mode=="send" else []),
                    {"id":3,"result":state if mode=="wrong" else {"stopReason":"end_turn"}},
                    {"id":4,"result":{}},
                ])
                yield wire.append, replies.__next__, None

            flags = ["--check","dsh"] if mode=="check" else ["--host","lead","--allow","dsh"]
            with self.subTest(mode=mode), patch.object(d,"process",simulate), \
                    patch.object(sys,"argv",["dispatch.py",*flags]), \
                    patch.object(sys,"stdin",io.TextIOWrapper(io.BytesIO(b'{"dsh":"17+26"}'))), \
                    patch.object(sys,"stdout",io.StringIO()) as output:
                self.assertEqual(d.main(), int(mode=="wrong"))
                last = json.loads(output.getvalue().splitlines()[-1])
                methods = [item["method"] for item in wire]
                self.assertEqual(methods.count("session/prompt"), int(mode=="send"))
                if mode=="wrong":
                    self.assertIn("session/set_config_option", methods)
                    self.assertEqual(last["code"], "route_mismatch")
                elif mode=="send":
                    self.assertEqual(last["answer"], "43")
                else:
                    self.assertEqual(last["event"], "preflight_ok")


if __name__ == "__main__":
    unittest.main()
