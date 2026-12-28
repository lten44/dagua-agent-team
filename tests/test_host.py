"""Windows host contract. Exercise the public CLI without any provider."""
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Host(unittest.TestCase):
    def test_simulated_hosts(self):
        for host in ("hermes", "studio-lead"):
            with self.subTest(host=host):
                r = sp.run([sys.executable, "-B", str(ROOT/"scripts/demo.py"), "--host", host],
                           capture_output=True, timeout=30)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn(b"PASS | verified 163 and 30", r.stdout)

    def test_reject_before_launch(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp)/"scripts"/"dispatch.py"
            script.parent.mkdir()
            script.write_bytes((ROOT/"scripts/dispatch.py").read_bytes())
            # Even if a guard regresses, never discover a real local launcher.
            (Path(tmp)/"settings.local.json").write_text(json.dumps({
                "dsh_launcher": str(Path(tmp)/"missing.exe"),
                "claude_exe": str(Path(tmp)/"claude.exe")}), encoding="utf8")
            for host, flags, error in [
                ("hermes", ["--allow", "hermes"], "self_dispatch_denied"),
                ("lead", ["--host-alias", "dsh", "--allow", "dsh"], "self_dispatch_denied"),
                ("lead", ["--allow", "claude"], "worker_not_authorized"),
                ("lead", ["--allow", "claude", "--check", "dsh"], "worker_not_authorized"),
                ("lead", ["--allow", "claude", "--list-routes"], "worker_not_authorized"),
                ("lead", [], "explicit --allow"),
                ("lead", ["--allow", "dsh"], "nested_dispatch_denied"),
            ]:
                env=os.environ.copy()
                if error=="nested_dispatch_denied":
                    env["DAGUA_TEAM_WORKER"]="1"
                with self.subTest(error=error, flags=flags):
                    r=sp.run([sys.executable, "-B", str(script), "--host", host, *flags],
                             input=json.dumps({"dsh":"test"}).encode(), env=env,
                             capture_output=True, timeout=10)
                    self.assertEqual(r.returncode, 2)
                    self.assertIn(error.encode(), r.stderr)
                    self.assertEqual(r.stdout, b"")
                    self.assertFalse((Path(tmp)/"work").exists())


if __name__=="__main__":
    unittest.main()
