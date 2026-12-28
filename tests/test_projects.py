"""Project lifecycle from an isolated synthetic home, never a live account."""
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import dispatch as d
import doctor
import blind_review as video


class Projects(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name).resolve()
        self.env=dict(os.environ,HOME=str(self.home),USERPROFILE=str(self.home),PYTHONUTF8="1")
        self.base=self.home/".dagua-agent-team/projects"
        self.root=self.base/"橘子"
        self.cmd=[sys.executable,"-B",str(ROOT/"scripts/team.py")]

    def call(self,*args,rc=0,stdin=None,command=None):
        proc=sp.run([*(command or self.cmd),*args],cwd=self.home,env=self.env,timeout=25,
                    input=json.dumps(stdin).encode(),capture_output=True)
        self.assertEqual(proc.returncode,rc,(proc.stdout,proc.stderr))
        return [json.loads(line) for line in proc.stdout.splitlines()]

    def init(self):
        self.call("init","橘子")
        self.assertTrue((self.root/"project.json").exists())

    def test_two_rounds_reopen_and_cleanup(self):
        self.init()
        a=self.call("demo","橘子")
        run=a[0]["run_id"]
        self.assertTrue(a[-1]["passed"])
        self.assertTrue(Path(a[0]["record"]).is_file())
        self.assertEqual(self.call("list")[0]["projects"][0]["runs"],1)
        meta=self.call("status","橘子","--run",run)[1]
        self.assertTrue(meta["simulated"])
        for entry in meta["workers"].values():
            for private in ("answer","task","session_key","session_id","workspace_key"):
                self.assertNotIn(private,entry)
        self.assertIsNone(self.call("exit","橘子")[0]["token"])
        self.call("archive","橘子")
        self.assertEqual(self.call("demo","橘子",rc=1)[0]["code"],"project_archived")
        self.call("reopen","橘子")
        b=self.call("demo","橘子","--continue-from",run)
        self.assertTrue(b[-1]["passed"])
        first,second=[json.loads(Path(line[0]["record"]).read_text(encoding="utf8")) for line in (a,b)]
        self.assertEqual(second["previous"],run)
        for name in first["workers"]:
            self.assertEqual(first["workers"][name]["cwd"],second["workers"][name]["cwd"])
            self.assertEqual(first["workers"][name]["session_id"],second["workers"][name]["session_id"])
        full=self.call("status","橘子","--run",b[0]["run_id"],"--show-text","--show-session-id")[1]
        self.assertEqual(full["workers"]["mock-frames"]["answer"],"164")
        self.assertEqual(full["workers"]["mock-sum"]["answer"],"31")
        self.assertIn("session_id",full["workers"]["mock-sum"])
        self.assertEqual(self.call("demo","橘子","--continue-from",run,rc=1)[0]["code"],"newer_turn_exists")
        self.call("archive","橘子")
        token=self.call("clean","橘子")[0]["token"]
        self.assertTrue(token)
        self.call("clean","橘子","--apply","wrong",rc=1)
        self.assertTrue(self.root.is_dir())
        self.call("clean","橘子","--apply",token)
        self.assertFalse(self.root.exists())

    def test_tour_no_config_no_delete(self):
        rows=self.call("tour")
        self.assertEqual(rows[-1]["event"],"tour_complete")
        self.assertFalse(rows[-1]["deleted"])
        name=rows[-1]["project"]
        self.assertTrue(self.call("status",name)[0]["archived"])
        self.assertEqual(len([row for row in rows if row.get("passed")]),2)
        self.assertFalse((self.home/"settings.local.json").exists())

    def test_linked_files_and_workspaces_are_protected(self):
        self.init()
        row=self.call("demo","橘子")[0]
        self.call("archive","橘子")
        token=self.call("clean","橘子")[0]["token"]
        protected=self.home/"protected"
        os.link(row["record"],protected)
        self.assertEqual(self.call("clean","橘子","--apply",token,rc=1)[0]["code"],"session_path_invalid")
        self.assertTrue(protected.is_file())
        self.assertTrue(Path(row["record"]).is_file())
        if os.name=="posix":
            protected.unlink()
            workspace=next(self.root.glob("work/sessions/*/workspace"))
            workspace.rmdir()
            workspace.symlink_to(self.home,target_is_directory=True)
            self.assertEqual(self.call("clean","橘子","--apply",token,rc=1)[0]["code"],"session_path_invalid")
            self.assertTrue(Path(row["record"]).is_file())

    def test_foreign_content_and_changed_plan(self):
        self.init()
        row=self.call("demo","橘子")[0]
        self.call("archive","橘子")
        preview=self.call("clean","橘子")[0]
        folder=next(self.root.glob("work/sessions/*/workspace"))
        protected=folder/"draft.txt"
        protected.write_text("keep")
        self.assertIn("unmanaged_content",self.call("clean","橘子")[0]["blocked"])
        self.call("clean","橘子","--apply",preview["token"],rc=1)
        self.assertEqual(protected.read_text(),"keep")
        self.assertTrue(Path(row["record"]).is_file())
        protected.rename(self.home/"draft.txt")
        with Path(row["record"]).open("a") as f:
            f.write(" ")
        self.call("clean","橘子","--apply",preview["token"],rc=1)
        self.assertTrue(Path(row["record"]).is_file())

    def test_invalid_and_busy_project(self):
        for name in ("..","a/b","AUX","c:","..\\escape"):
            self.call("init",name,rc=1)
        self.init()
        self.call("init","other")
        self.assertEqual(self.call("demo","other","--continue-from","../out",rc=1)[0]["code"],"unknown_run")
        (self.base/".busy-橘子").mkdir()
        self.assertTrue(self.call("status","橘子")[0]["busy_or_interrupted"])
        for mode in ("archive","demo","clean"):
            self.assertEqual(self.call(mode,"橘子",rc=1)[0]["code"],"project_busy")

    def synthetic_cli(self):
        # Same parser and subprocess paths as a real project. Replace only preparation.
        program = """
import sys,os
sys.path.insert(0,sys.argv.pop(1))
import team,dispatch as d
from pathlib import Path
d.settings=lambda: {"acp_agents":{"worker":{},"other":{}}}
def prepare(agent,listing):
    if agent=="other": raise d.Stop("quota")
    return [sys.executable,"-B",str(Path.cwd()/"mock.py")],os.environ.copy(),"chosen"
d.prepare_agent=prepare
sys.stdout.reconfigure(encoding="utf8")
try:
    sys.exit(team.main())
except team.Problem as e:
    team.output(code=str(e))
    sys.exit(1)
"""
        fixture=(ROOT/"tests/test_sessions.py").read_text(encoding="utf8")
        (self.home/"mock.py").write_text(fixture.replace('Path(__file__).name=="peer.py"',
                                                         'Path(__file__).name=="mock.py"'),encoding="utf8")
        self.env["TEST_SCENARIO"]="normal"
        return [sys.executable,"-B","-c",program,str(ROOT/"scripts")]

    def test_text_privacy_continuation_and_partial_failure(self):
        self.init()
        boot=self.synthetic_cli()
        flags=["run","橘子","--host","lead","--allow","worker"]
        result=self.call(*flags,"--allow","other","--keep-session","--title","核算",
                         command=boot,stdin={"worker":"seed-39","other":"private"},rc=1)
        self.assertEqual(result[-1]["state"],"partial")
        run=result[0]["run_id"]
        raw=Path(result[0]["record"]).read_text(encoding="utf8")
        self.assertNotIn("seed-39",raw)
        self.assertNotIn("stored-39",raw)
        self.assertIn("quota",raw)
        self.assertIn("private-test-session",raw)
        self.assertNotIn("private-test-session",str(result))
        second=self.call(*flags,"--continue-from",run,"--save-text",command=boot,stdin={"worker":"add 4"})
        saved=json.loads(Path(second[0]["record"]).read_text(encoding="utf8"))
        self.assertEqual(saved["workers"]["worker"]["answer"],"43")
        self.assertEqual(saved["workers"]["worker"]["task"],"add 4")
        self.assertEqual(saved["state"],"complete")

    def test_stop_by_run(self):
        self.init()
        boot=self.synthetic_cli()
        (self.home/"mock.py").write_text("import time\ntime.sleep(30)\n")
        cmd=[*boot,"run","橘子","--host","lead","--allow","worker"]
        with sp.Popen(cmd,cwd=self.home,env=self.env,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE) as proc:
            try:
                proc.stdin.write(b'{"worker":"sample"}')
                proc.stdin.close()
                proc.stdin=None
                for _ in range(100):
                    rows=list((self.root/"runs").glob("*.json"))
                    if rows and json.loads(rows[0].read_text(encoding="utf8"))["workers"]["worker"].get("cwd"):
                        break
                    time.sleep(.05)
                self.assertTrue(rows)
                self.call("stop","橘子",rows[0].stem)
                out,err=proc.communicate(timeout=12)
                self.assertEqual(proc.returncode,1,(out,err))
                self.assertIn(b"stopped_locally",out)
                self.assertTrue(self.call("status","橘子")[1]["stop_requested"])
            finally:
                if proc.poll() is None:
                    proc.kill()

    def test_bad_route_and_local_preparation(self):
        with patch.object(d,"CONFIG",self.home/"settings.local.json"):
            for bad in ["abc",["a"],[1,2],["a",""],None]:
                raw=json.dumps({"dsh_route":bad})
                with self.assertRaises(ValueError):
                    doctor.initialize(raw)
                d.CONFIG.write_text(raw,encoding="utf8")
                with self.assertRaisesRegex(d.Stop,"invalid_settings"):
                    d.settings()
            for ok in [[],["a","b"]]:
                d.CONFIG.write_text(json.dumps({"dsh_route":ok}),encoding="utf8")
                self.assertEqual(d.settings()["dsh_route"],ok)
        self.assertEqual(video.execute([sys.executable,"-B","-c","print(7)"]).strip(),b"7")


if __name__=="__main__":
    unittest.main()
