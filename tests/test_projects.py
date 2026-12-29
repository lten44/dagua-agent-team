"""Project lifecycle from an isolated synthetic home, never a live account."""
import errno
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import dispatch as d
import doctor
import blind_review as video
import team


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

    def test_storage_contention_and_permanent_errors(self):
        file=self.home/"record.json"
        team.write(file,{"n":1})
        replace=os.replace
        denied=PermissionError(errno.EACCES,"busy")
        sharing=OSError("sharing")
        sharing.winerror=32
        with patch.object(d,"WINDOWS",True), patch.object(team.time,"sleep") as sleep:
            with patch.object(Path,"read_text",side_effect=[denied,sharing,'{"n":1}']):
                self.assertEqual(team.read(file),{"n":1})
            self.assertEqual(sleep.call_count,2)
            def busy_once(src,dst):
                if attempt.call_count==1:
                    raise sharing
                self.assertEqual(team.read(file),{"n":1})
                return replace(src,dst)
            with patch.object(os,"replace",side_effect=busy_once) as attempt:
                team.write(file,{"n":2})
                self.assertEqual(attempt.call_count,2)
            for error,attempts in [(denied,6),(OSError(errno.ENOSPC,"full"),1)]:
                with patch.object(os,"replace",side_effect=error) as attempt:
                    with self.assertRaises(type(error)):
                        team.write(file,{"n":3})
                    self.assertEqual(attempt.call_count,attempts)
                self.assertEqual(team.read(file),{"n":2})
                self.assertEqual(list(self.home.iterdir()),[file])
            with patch.object(Path,"read_text",side_effect=denied) as attempt:
                with self.assertRaises(PermissionError):
                    team.read(file)
                self.assertEqual(attempt.call_count,6)
            with patch.object(Path,"read_text",return_value="{") as attempt:
                with self.assertRaises(json.JSONDecodeError):
                    team.read(file)
                self.assertEqual(attempt.call_count,1)
        with patch.object(d,"WINDOWS",False), patch.object(Path,"read_text",side_effect=denied) as attempt:
            with self.assertRaises(PermissionError):
                team.read(file)
            self.assertEqual(attempt.call_count,1)

    def test_recheck_links_on_retry(self):
        file=self.home/"record.json"
        team.write(file,{"keep":True})
        alias=self.home/"alias"
        with patch.object(d,"WINDOWS",True), patch.object(os,"replace",
                side_effect=PermissionError(errno.EACCES,"busy")) as replace, \
                patch.object(team.time,"sleep",side_effect=lambda _:os.link(file,alias)):
            with self.assertRaises(team.BindingError):
                team.write(file,{"keep":False})
            self.assertEqual(replace.call_count,1)
        self.assertTrue(json.loads(alias.read_text())["keep"])

    @unittest.skipUnless(os.name=="nt","Windows file sharing")
    def test_windows_open_reader_during_replace(self):
        file=self.home/"record.json"
        team.write(file,{"n":1})
        # Keep an actual Windows handle open until the first sharing conflict.
        with file.open("rb") as reader:
            def release(_):
                if not reader.closed:
                    self.assertEqual(json.load(reader),{"n":1})
                    reader.close()
            with patch.object(team.time,"sleep",side_effect=release) as pause:
                team.write(file,{"n":2})
                self.assertTrue(pause.called)
        self.assertEqual(team.read(file),{"n":2})

    def recording(self):
        base=patch.object(team,"BASE",self.base)
        base.start()
        self.addCleanup(base.stop)
        project=team.Project("橘子",create=True)
        args=SimpleNamespace(title="",host="lead",save_text=False,probe=None,check=None,
                             list_routes=False,continue_from=None,keep_session=False)
        return project,project.record(args,{"worker":"test"},{})

    def test_duplicate_stop_and_interruption(self):
        project,record=self.recording()
        with patch.object(team,"output"), self.assertRaises(KeyboardInterrupt):
            with record as journal:
                first,=self.call("stop","橘子",journal.id)
                second,=self.call("stop","橘子",journal.id)
                self.assertFalse(first["already_requested"])
                self.assertTrue(second["already_requested"])
                self.assertTrue(journal.stop_requested())
                self.assertTrue(self.call("status","橘子","--run",journal.id)[1]["stop_requested"])
                self.call("clean","橘子",rc=1)
                raise KeyboardInterrupt
        row=project.load(journal.id)
        self.assertTrue(row["stop_requested"])
        self.assertEqual(row["state"],"failed")
        self.assertFalse(project.lock.exists())

    def test_stop_loses_race_to_finish(self):
        project,record=self.recording()
        write=team.write
        def late_stop(path,data):
            if data.get("ended"):
                self.assertEqual(self.call("stop","橘子",data["run_id"],rc=1)[0]["code"],
                                 "stop_unavailable")
            write(path,data)
        with patch.object(team,"output"), patch.object(team,"write",side_effect=late_stop), record as journal:
            journal.event("worker","received",{"answer":"ok"})
        self.assertFalse(project.load(journal.id)["stop_requested"])
        self.assertFalse(project.lock.exists())

    def test_failed_final_save_retains_stop_and_blocks_cleanup(self):
        project,record=self.recording()
        with patch.object(team,"output"), self.assertRaises(PermissionError):
            with record as journal:
                self.call("stop","橘子",journal.id)
                deny=patch.object(team,"write",side_effect=PermissionError("denied"))
                deny.start()
                self.addCleanup(deny.stop)
        self.assertTrue(journal.stop.is_file())
        self.assertEqual(project.load(journal.id)["state"],"running")
        self.assertEqual(self.call("clean","橘子",rc=1)[0]["code"],"project_busy")

    def test_stop_rejects_foreign_marker(self):
        project,record=self.recording()
        with patch.object(team,"output"), self.assertRaisesRegex(team.Problem,"invalid_stop_marker"):
            with record as journal:
                journal.stop.write_text("foreign")
                self.assertEqual(self.call("stop","橘子",journal.id,rc=1)[0]["code"],
                                 "invalid_stop_marker")
        self.assertEqual(journal.stop.read_text(),"foreign")
        self.assertTrue(project.lock.is_dir())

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
if os.environ.get("TEST_SCENARIO")=="stream":
    # Record progress on each real mock ACP chunk while the CLI reads the same file.
    acp=d.acp
    def streaming(send,receive,*args,**kwargs):
        def progress():
            message=receive()
            if message.get("method")=="session/update":
                chunk=message["params"]["update"]["content"]["text"]
                d.LOCAL.journal.identify("worker",progress=int(chunk))
            return message
        return acp(send,progress,*args,**kwargs)
    d.acp=streaming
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

    def approved(self,boot,flags,payload):
        preview,=self.call(*flags,command=boot,stdin=payload)
        self.assertEqual(preview["event"],"awaiting_approval")
        return [*flags,"--permissions-checked","--approve-plan",preview["plan"]]

    def test_guide_and_preview_do_not_dispatch(self):
        intro=sp.check_output([*self.cmd,"guide"],cwd=self.home,env=self.env)
        for prefix in ("$","/","@"):
            self.assertIn((prefix+"dagua-agent-team").encode(),intro)
        self.assertFalse(self.base.exists())
        self.init()
        boot=self.synthetic_cli()
        flags=["run","橘子","--host","lead","--allow","worker"]
        jobs={"worker":"private material"}
        preview,=self.call(*flags,command=boot,stdin=jobs)
        self.assertFalse(preview["launched"])
        self.assertNotIn("private material",str(preview))
        detail,=self.call(*flags,"--show-payload",command=boot,stdin=jobs)
        self.assertEqual(detail["workers"]["worker"]["outgoing_text"],d.RULE+jobs["worker"])
        self.assertEqual(detail["plan"],preview["plan"])
        for extra,payload,code in [([],jobs,"permissions_not_confirmed"),
                (["--permissions-checked"],{"worker":"changed"},"plan_changed"),
                (["--permissions-checked","--save-text"],jobs,"plan_changed"),
                (["--permissions-checked","--probe","worker"],None,"plan_changed")]:
            response,=self.call(*flags,*extra,"--approve-plan",preview["plan"],
                                command=boot,stdin=payload,rc=1)
            self.assertEqual(response["code"],code)
        self.assertFalse((self.home/"wire").exists())
        self.assertEqual(self.call("status","橘子")[0]["runs"],0)
        self.assertFalse(list((self.root/"work").iterdir()))

    def test_reviewed_plan_cannot_be_replayed(self):
        self.init()
        boot=self.synthetic_cli()
        flags=["run","橘子","--host","lead","--allow","worker"]
        jobs={"worker":"seed-39"}
        args=self.approved(boot,flags,jobs)
        events=self.call(*args,command=boot,stdin=jobs)
        self.assertEqual([e["event"] for e in events],
                         ["run_started","submitting","sent","received","run_finished"])
        self.assertEqual(events[2]["evidence"],"local_flush")
        worker=self.call("status","橘子")[1]["workers"]["worker"]
        self.assertEqual(worker["review"],"requires_lead_review")
        self.assertEqual(worker["delivery"],"reply_received")
        self.assertEqual(self.call(*args,command=boot,stdin=jobs,rc=1)[0]["code"],"plan_changed")
        self.assertEqual((self.home/"wire").read_text().count("session/prompt"),1)

    def test_brief_omits_private_fields(self):
        self.init()
        run=self.call("demo","橘子")[0]["run_id"]
        rows=self.call("status","橘子","--brief","--run",run)
        self.assertEqual(len(rows),3)
        self.assertNotIn("location",rows[0])
        for row in rows[1:]:
            self.assertEqual(row["delivery"],"reply_received")
            self.assertTrue(row["simulated"])
            for field in ("task","answer","cwd","session_id","session_key","title","project"):
                self.assertNotIn(field,row)
        self.assertEqual(self.call("status","橘子","--brief","--show-text","--run",run,rc=1)[0]["code"],
                         "brief_excludes_private_fields")

    def test_project_rejects_route_change_before_launch(self):
        self.init()
        flags=["run","橘子","--host","lead","--allow","worker"]
        jobs={"worker":"private"}
        boot=self.synthetic_cli()
        args=self.approved(boot,flags,jobs)
        changed=boot.copy()
        changed[3]=changed[3].replace('"worker":{}','"worker":{"model":"changed"}')
        self.assertEqual(self.call(*args,command=changed,stdin=jobs,rc=1)[0]["code"],"plan_changed")
        self.assertFalse((self.home/"wire").exists())
        self.assertEqual(self.call("status","橘子")[0]["runs"],0)

    def test_write_failure_does_not_claim_sent(self):
        replies=iter([{"id":1,"result":{"protocolVersion":1}},
                      {"id":2,"result":{"sessionId":"s","configOptions":[
                          {"id":"model","currentValue":"chosen"}]}}])
        def send(msg):
            if msg["method"]=="session/prompt":
                raise BrokenPipeError
        with patch.object(d,"emit") as emit,self.assertRaises(BrokenPipeError):
            d.acp(send,lambda:next(replies),None,"test",self.home,"chosen","worker")
        self.assertEqual([c.args[1] for c in emit.call_args_list],["submitting"])

    def test_text_privacy_continuation_and_partial_failure(self):
        self.init()
        boot=self.synthetic_cli()
        flags=["run","橘子","--host","lead","--allow","worker"]
        args=self.approved(boot,[*flags,"--allow","other","--keep-session","--title","核算"],
                           {"worker":"seed-39","other":"private"})
        result=self.call(*args,
                         command=boot,stdin={"worker":"seed-39","other":"private"},rc=1)
        self.assertEqual(result[-1]["state"],"partial")
        run=result[0]["run_id"]
        raw=Path(result[0]["record"]).read_text(encoding="utf8")
        self.assertNotIn("seed-39",raw)
        self.assertNotIn("stored-39",raw)
        self.assertIn("quota",raw)
        self.assertIn("private-test-session",raw)
        self.assertNotIn("private-test-session",str(result))
        args=self.approved(boot,[*flags,"--continue-from",run,"--save-text"],{"worker":"add 4"})
        second=self.call(*args,command=boot,stdin={"worker":"add 4"})
        saved=json.loads(Path(second[0]["record"]).read_text(encoding="utf8"))
        self.assertEqual(saved["workers"]["worker"]["answer"],"43")
        self.assertEqual(saved["workers"]["worker"]["task"],"add 4")
        self.assertEqual(saved["state"],"complete")

    def test_stop_by_run(self):
        self.init()
        boot=self.synthetic_cli()
        self.env["TEST_SCENARIO"]="stream"
        for fault in (False,True,False):
            with self.subTest(readback_failure=fault):
                self.stop_stream(boot,fault)

    def stop_stream(self,boot,fault):
        flags=["run","橘子","--host","lead","--allow","worker"]
        cmd=[*boot,*self.approved(boot,flags,{"worker":"sample"})]
        with sp.Popen(cmd,cwd=self.home,env=self.env,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE) as proc:
            try:
                proc.stdin.write(b'{"worker":"sample"}')
                proc.stdin.close()
                proc.stdin=None
                started=json.loads(proc.stdout.readline())
                self.assertEqual(started["event"],"run_started")
                run=started["run_id"]
                deadline=time.monotonic()+10
                previous=-1
                while time.monotonic()<deadline:
                    header,row=self.call("status","橘子","--run",run)
                    self.assertTrue(header["busy_or_interrupted"])
                    self.assertEqual(row["state"],"running")
                    worker=row["workers"]["worker"]
                    current=worker.get("progress",-1)
                    if current>previous>=0:
                        break
                    previous=current
                    time.sleep(.03)
                else:
                    self.fail("worker never produced two distinct progress snapshots")
                self.assertTrue(worker["sent"] and worker["cwd"])
                command=None
                if fault:
                    command=[sys.executable,"-B","-c","""
import sys
sys.path.insert(0,sys.argv.pop(1))
import team
original=team.Project.load
def load(self,key):
    if getattr(self,"loaded",False):
        raise PermissionError("injected after marker")
    self.loaded=True
    return original(self,key)
team.Project.load=load
sys.exit(team.main())
""",str(ROOT/"scripts")]
                receipt,=self.call("stop","橘子",run,command=command,rc=int(fault))
                self.assertEqual(receipt["event"],"stop_requested")
                self.assertFalse(receipt["already_requested"])
                self.assertEqual(receipt["remote_stop"],"unconfirmed")
                if fault:
                    self.assertEqual(receipt["code"],"stop_readback_failed")
                    self.assertEqual(receipt["verification"],"unconfirmed")
                    self.assertEqual(receipt["reason"],"PermissionError")
                out,err=proc.communicate(timeout=12)
                self.assertEqual(proc.returncode,1,(out,err))
                self.assertIn(b"stopped_locally",out)
                header,final=self.call("status","橘子","--run",run)
                self.assertFalse(header["busy_or_interrupted"])
                self.assertTrue(final["stop_requested"])
                self.assertEqual(final["state"],"failed")
                events=final["workers"]["worker"]["events"]
                self.assertEqual(events[-1]["code"],"stopped_locally")
                self.assertEqual(self.call("stop","橘子",run,rc=1)[0]["code"],"not_running")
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
