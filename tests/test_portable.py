"""Offline ACP wire tests. No installed clients, credentials or process launch."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dispatch as d


def result(i, **data):
    return {"id": i, "result": data}


def options(current):
    return {"configOptions": [{"id": "model", "type": "select", "currentValue": current,
                               "options": [{"value": "chosen"}]}]}


HELLO = result(1, protocolVersion=1, agentCapabilities={"sessionCapabilities": {"close": {}}})
READY = result(2, sessionId="s", **options("chosen"))
OTHER = result(2, sessionId="s", **options("other"))
SWITCH = result(3, **options("chosen"))
MESSAGE = {"method": "session/update", "params": {
    "sessionId": "s", "update": {"sessionUpdate": "agent_message_chunk", "content": {"text": "43"}}}}


class Portable(unittest.TestCase):
    def test_posix_guards_without_launch(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "WINDOWS", False):
            exe=Path(tmp).resolve()/"trusted acp"
            exe.touch()
            cfg=d.validate_settings({"acp_agents":{"worker":dict(exe=str(exe),mode="acp",model="chosen")}})
            with patch.object(d,"settings",return_value=cfg), patch.object(d.os,"access") as access:
                access.return_value=False
                with self.assertRaisesRegex(d.Stop,"acp_not_executable"):
                    d.prepare_agent("worker",False)
                access.return_value=True
                self.assertEqual(d.prepare_agent("worker",False)[0],[exe,"acp"])
                self.assertTrue(d.options({})["start_new_session"])
                self.assertFalse(d.options({})["shell"])
                for builtin in d.BUILTINS:
                    with self.assertRaisesRegex(d.Stop,"windows_only_adapter"):
                        d.prepare_agent(builtin,False)

    def test_config_only_no_launch(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp).resolve() / "stub.exe"
            spec = dict(exe=str(exe), mode="stdio", model="chosen")
            cfg = {"acp_agents": {"worker": spec}}
            with patch.object(d, "settings", return_value=d.validate_settings(cfg)):
                with self.assertRaisesRegex(d.Stop, "missing_acp_launcher"):
                    d.prepare_agent("worker", False)
                exe.touch()
                exe.chmod(0o700)
                for mode, args in [("stdio", []), ("acp", ["acp"]), ("--acp", ["--acp"])]:
                    spec["mode"] = mode
                    d.validate_settings(cfg)
                    self.assertEqual(d.prepare_agent("worker", False)[0], [exe, *args])
            for path in ["relative.exe", "%LOCALAPPDATA%/stub.exe"] + ([str(exe.with_suffix(".cmd"))] if d.WINDOWS else []):
                spec["exe"] = path
                with self.assertRaises(ValueError):
                    d.validate_settings(cfg)

    def exchange(self, replies, task="17+26"):
        self.wire = []
        with patch.object(d, "emit"):
            return d.acp(self.wire.append, iter(replies).__next__, None, task,
                         Path.cwd(), "chosen", "worker")

    def prompts(self):
        return [m for m in self.wire if m.get("method") == "session/prompt"]

    def test_preflight_zero_prompts(self):
        self.exchange([HELLO, READY, result(3)], None)
        self.assertEqual(self.prompts(), [])
        self.assertEqual(self.wire[-1]["method"], "session/close")

    def test_match_and_switch_one_prompt_each(self):
        for start in [[HELLO, READY], [HELLO, OTHER, SWITCH]]:
            i = len(start) + 1
            replies = start + [MESSAGE, result(i, stopReason="end_turn"), result(i+1)]
            self.assertEqual(self.exchange(replies), "43")
            self.assertEqual(len(self.prompts()), 1)
            self.assertTrue(self.prompts()[0]["params"]["prompt"][0]["text"].endswith("17+26"))

    def test_failed_verification_zero_prompts(self):
        for code, replies in [
            ("unsupported_acp", [result(1, protocolVersion=2)]),
            ("acp_protocol", [HELLO, {"id": 2, "result": None}]),
            ("acp_protocol", [HELLO, result(2, sessionId="s", configOptions=[None])]),
            ("missing_model_option", [HELLO, result(2, sessionId="s")]),
            ("route_unavailable", [HELLO, result(2, sessionId="s", configOptions=[
                {"id": "model", "currentValue": "other"}])]),
            ("model_switch_failed", [HELLO, OTHER, {"id": 3, "error": {"message": "refused"}}]),
            ("quota", [HELLO, OTHER, {"id": 3, "error": {"message": "insufficient_quota"}}]),
            ("missing_model_option", [HELLO, OTHER, result(3)]),
            ("route_mismatch", [HELLO, OTHER, result(3, configOptions=[{"id": "model"}])]),
            ("route_mismatch", [HELLO, OTHER, result(3, **options("other"))]),
            ("route_mismatch", [HELLO, OTHER, {"method": "session/update", "params": {
                "sessionId": "s", "update": {"sessionUpdate": "config_option_update",
                                              **options("other")}}}, SWITCH]),
        ]:
            with self.subTest(code=code, replies=replies):
                with self.assertRaisesRegex(d.Stop, "^" + code + "$"):
                    self.exchange(replies)
                self.assertEqual(self.prompts(), [])

    def test_permission_after_prompt_cancelled(self):
        with self.assertRaisesRegex(d.Stop, "permission_requested"):
            self.exchange([HELLO, READY, {"id": 90, "method": "session/request_permission"}])
        self.assertEqual(len(self.prompts()), 1)
        self.assertEqual(self.wire[-1]["result"]["outcome"]["outcome"], "cancelled")


if __name__ == "__main__":
    unittest.main()
