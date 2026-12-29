"""Project journal and lifecycle CLI. Standard library only, no daemon."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile
import threading
import time

import dispatch as d
from session_store import BindingError, check_path

BASE = Path.home().resolve()/".dagua-agent-team"/"projects"
LOCAL_FORMAT = "dagua-project-1"
RUN = re.compile("[0-9a-f]{16}")
KEY = re.compile("[0-9a-f]{32}")


class Problem(Exception):
    pass


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def output(**fields):
    print(json.dumps(fields, ensure_ascii=False), flush=True)


def ensure(path, create=False):
    if create:
        path.mkdir(mode=0o700, exist_ok=True)
    check_path(path)
    if os.name=="posix" and (path.stat().st_uid!=os.getuid() or path.stat().st_mode & 0o077):
        raise Problem("project_directory_not_private")


def storage_io(operation):
    # Windows can report access denied during replacement even for a valid ACL.
    # Retry only an individual file operation, never a dispatch or a whole stop.
    for delay in (.01, .02, .04, .08, .16, None):
        try:
            return operation()
        except OSError as exc:
            winerror = getattr(exc, "winerror", None)
            transient = winerror in (5, 32, 33) or (winerror is None and exc.errno == errno.EACCES)
            if not d.WINDOWS or not transient or delay is None:
                raise
            time.sleep(delay)


def read(path):
    def snapshot():
        check_path(path, False)
        return path.read_text(encoding="utf8")
    obj = json.loads(storage_io(snapshot), object_pairs_hook=d.unique_jobs)
    if not isinstance(obj, dict):
        raise Problem("invalid_record")
    return obj


def marker_exists(path):
    try:
        attrs=check_path(path,False)
    except FileNotFoundError:
        return False
    if attrs.st_size:
        raise Problem("invalid_stop_marker")
    return True


def write(path, obj):
    ensure(path.parent)
    f = tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False)
    tmp = Path(f.name)

    def publish():
        ensure(path.parent)
        check_path(tmp, False)
        try:
            check_path(path, False)
        except FileNotFoundError:
            pass  # first publication
        os.replace(tmp, path)

    try:
        with f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        storage_io(publish)
    except BaseException:
        # Never remove the last published record on a failed update.
        try:
            check_path(tmp, False)
            tmp.unlink()
        except FileNotFoundError:
            pass  # interrupted just after replacement
        raise


def project_name(name):
    if (not re.fullmatch(r"[\w-]{1,48}",name)
            or re.fullmatch("con|prn|aux|nul|com[0-9¹²³]|lpt[0-9¹²³]",name,re.I)):
        raise Problem("invalid_project_name")
    return name


class Project:
    def __init__(self, name, create=False, simulated=False):
        self.name = project_name(name)
        self.simulated = simulated
        self.root = BASE/self.name
        self.lock = BASE/(".busy-"+self.name)
        for path in (BASE.parent,BASE):
            ensure(path,create)
        self.manifest = self.root/"project.json"
        if create:
            with self.exclusive():
                self.root.mkdir(mode=0o700)
                for folder in ("runs","work"):
                    (self.root/folder).mkdir(mode=0o700)
                write(self.manifest,dict(format=LOCAL_FORMAT, name=name, created=now(),
                                         archived=False, runs=[]))
        self.refresh()

    def refresh(self):
        for p in (self.root,self.root/"runs",self.root/"work"):
            ensure(p)
        data=read(self.manifest)
        if (data.get("format")!=LOCAL_FORMAT or data.get("name")!=self.name
                or not isinstance(data.get("archived"),bool)
                or not isinstance(data.get("runs"),list)
                or not all(isinstance(k,str) and RUN.fullmatch(k) for k in data["runs"])):
            raise Problem("invalid_project")
        self.meta=data

    @contextmanager
    def exclusive(self):
        try:
            self.lock.mkdir(mode=0o700)
        except FileExistsError as exc:
            raise Problem("project_busy") from exc
        try:
            yield
        except BaseException:
            # Preserve the original error and any unresolved stop signal.
            if not any(self.lock.iterdir()):
                storage_io(self.lock.rmdir)
            raise
        else:
            storage_io(self.lock.rmdir)

    def load(self, run_id):
        if run_id not in self.meta["runs"]:
            raise Problem("unknown_run")
        row=read(self.root/"runs"/(run_id+".json"))
        if row.get("run_id")!=run_id or row.get("project")!=self.name:
            raise Problem("invalid_record")
        return row

    def continuation(self, parent, host, workers):
        row=self.load(parent)
        if row["host"]!=host or row["simulated"]!=self.simulated:
            raise Problem("project_context_mismatch")
        keys={}
        for worker in workers:
            entry=row["workers"].get(worker,{})
            key=entry.get("session_key","")
            if not KEY.fullmatch(key) or entry.get("state")!="received":
                raise Problem("no_resumable_session")
            keys[worker]=key
        for other in self.meta["runs"][self.meta["runs"].index(parent)+1:]:
            for entry in self.load(other)["workers"].values():
                if entry.get("session_key") in keys.values() and (entry.get("sent") or entry.get("submission_started")):
                    raise Problem("newer_turn_exists")
        return keys

    def review(self,args,jobs,config):
        if self.meta["archived"] or self.lock.exists():
            raise Problem("project_archived" if self.meta["archived"] else "project_busy")
        if args.continue_from is not None:
            self.continuation(args.continue_from,args.host,jobs)
        # Bind the preview to the specific project revision, permissions and text.
        # No tasks, config, or approval tokens are written by a preview.
        flags={k:v for k,v in vars(args).items()
               if k not in ("approve_plan","permissions_checked","show_payload")}
        scope=[str(self.root),self.meta,flags,config,d.RULE,jobs]
        digest=hashlib.sha256(json.dumps(scope,sort_keys=True).encode()).hexdigest()
        if args.approve_plan is not None:
            if not args.permissions_checked or args.show_payload:
                raise Problem("permissions_not_confirmed")
            if not args.approve_plan.isascii() or not secrets.compare_digest(digest,args.approve_plan):
                raise Problem("plan_changed")
            self.reviewed_settings=config
            self.reviewed_revision=self.meta
            return True
        workers={}
        for name,task in jobs.items():
            spec=config.get("acp_agents",{}).get(name,{})
            model=spec.get("model")
            if name==d.DSH:
                model=config.get("dsh_route")
            if name==d.CLAUDE:
                model=config.get("claude_model")
            worker={"target":model or "client_default_or_unknown",
                    "task_chars":len(task or ""),"model_verified":False}
            if args.show_payload:
                worker["launcher"]=spec.get("exe") or config.get({
                    d.DSH:"dsh_launcher",d.CLAUDE:"claude_exe",d.AGY:"agy_exe"}.get(name)) or "auto_discovery"
            if args.show_payload and task is not None:
                worker["outgoing_text"]=d.RULE+task
            workers[name]=worker
        action="probe" if args.probe else "check" if args.check else "routes" if args.list_routes else "text"
        output(event="awaiting_approval",project=self.name,host=args.host,action=action,
               workers=workers,plan=digest,launched=False,fee="unknown",
               permissions="verify client isolation and tools before approval",
               client_history="unknown",workspace="private project workspace, not a sandbox",
               retention="plaintext" if args.save_text else "metadata",
               session="no_session_requested" if args.probe else "continue" if args.continue_from else "retain" if args.keep_session else "one-shot",
               previous=args.continue_from,expose_id=args.show_session_id,
               next_step="Review scope privately. Only after approval repeat with --permissions-checked --approve-plan DIGEST")
        return False

    @contextmanager
    def record(self,args,jobs,keys):
        with self.exclusive():
            self.refresh()
            if getattr(self,"reviewed_revision",self.meta)!=self.meta:
                raise Problem("plan_changed")
            if self.meta["archived"]:
                raise Problem("project_archived")
            if args.continue_from is not None:
                keys.update(self.continuation(args.continue_from,args.host,jobs))
            log=Journal(self,args,jobs)
            self.meta["runs"].append(log.id)
            write(self.manifest,self.meta)
            try:
                log.ready.touch(mode=0o600,exist_ok=False)
                output(event="run_started",run_id=log.id,record=str(log.path),simulated=self.simulated)
                yield log
            finally:
                log.finish()
                output(event="run_finished",run_id=log.id,state=log.data["state"],record=str(log.path))

    def status(self, run_id=None, show_id=False, show_text=False, brief=False):
        if brief and (show_id or show_text):
            raise Problem("brief_excludes_private_fields")
        if (show_id or show_text) and not run_id:
            raise Problem("select_one_run")
        header=dict(archived=self.meta["archived"],busy_or_interrupted=self.lock.exists(),
                    runs=len(self.meta["runs"]))
        if not brief:
            header.update(project=self.name,location=str(self.root))
        output(**header)
        for key in ([run_id] if run_id else self.meta["runs"]):
            data=self.load(key)
            if data["state"]=="running" and storage_io(lambda: marker_exists(self.lock/key)):
                data["stop_requested"]=True
            if brief:
                for worker,item in data["workers"].items():
                    events=item["events"]
                    output(run_id=key,simulated=data["simulated"],worker=worker,
                           state=item["state"],run_state=data["state"],
                           delivery=item.get("delivery","unknown"),
                           stop_requested=data.get("stop_requested",False),
                           last_code=events[-1].get("code") if events else None,
                           review=item.get("review","unknown"),cost=data["cost"])
                continue
            for item in data["workers"].values():
                item.pop("session_key",None)
                item.pop("workspace_key",None)
                if not show_id:
                    item.pop("session_id",None)
                    if item.get("cwd","").replace("\\","/").startswith("work/sessions/"):
                        item["cwd"]="work/sessions/<private>/workspace"
                if not show_text:
                    item.pop("task",None)
                    item.pop("answer",None)
            output(**data)

    def stop(self,run_id):
        if self.load(run_id)["state"]!="running" or not self.lock.is_dir():
            raise Problem("not_running")
        stop=self.lock/run_id
        ready=self.lock/(run_id+".ready")
        # Exactly one requester can claim this run's token. finish() competes
        # for the same token, so a late stop cannot recreate a stale marker.
        def signal():
            ensure(self.lock)
            if not marker_exists(ready):
                raise FileNotFoundError
            if marker_exists(stop):
                return True
            os.rename(ready,stop)
            return False

        try:
            duplicate=storage_io(signal)
        except FileNotFoundError:
            if not storage_io(lambda: marker_exists(stop)):
                if self.load(run_id)["state"]=="running":
                    raise Problem("stop_unavailable")
                raise Problem("not_running")
            duplicate=True

        receipt=dict(event="stop_requested",run_id=run_id,already_requested=duplicate,
                     remote_stop="unconfirmed")
        try:
            state=self.load(run_id)["state"]
        except (OSError,Problem,BindingError,ValueError,KeyError,TypeError,RuntimeError) as exc:
            output(**receipt,verification="unconfirmed",code="stop_readback_failed",
                   reason=type(exc).__name__)
            return 1
        output(**receipt,run_state=state)
        return 0

    def inventory(self):
        # Enumerate only records we created. Unknown files and linked paths veto cleanup.
        files={self.manifest}
        dirs={self.root,self.root/"runs",self.root/"work"}
        blocks=[]
        for key in self.meta["runs"]:
            row=self.load(key)
            files.add(self.root/"runs"/(key+".json"))
            if row["state"]=="running":
                blocks.append("incomplete_run")
            for agent,info in row["workers"].items():
                if not re.fullmatch("[a-z][a-z0-9_-]{0,30}",agent):
                    raise Problem("invalid_record")
                if "cwd" not in info:
                    continue
                sk=info.get("workspace_key")
                if sk and KEY.fullmatch(sk):
                    sessions=self.root/"work"/"sessions"
                    base=sessions/sk
                    for path in (sessions,base):
                        ensure(path)
                    dirs.update((sessions,base,base/"workspace"))
                    file=base/"binding.json"
                    if not file.exists() and not info.get("session_key"):
                        continue
                    binding=read(file)
                    if (binding.get("worker")!=agent or ("session_id" in info and binding.get("session_id")!=info["session_id"])
                            or binding.get("status")!="ready"):
                        blocks.append("unresolved_binding")
                    files.add(file)
                else:
                    dirs.add(self.root/"work"/(key+"-"+agent))
        digest=hashlib.sha256()
        sizes={}
        for path in sorted(dirs,key=lambda p:len(p.parts)):
            ensure(path)
            for sub in path.iterdir():
                if sub not in dirs and sub not in files:
                    blocks.append("unmanaged_content")
        for path in sorted(files):
            check_path(path,False)
            raw=path.read_bytes()
            rel=path.relative_to(self.root).as_posix()
            display=re.sub(r"^work/sessions/([0-9a-f]{8})[0-9a-f]{24}/",r"work/sessions/\1…/",rel)
            sizes[display]=len(raw)
            digest.update(json.dumps([rel,hashlib.sha256(raw).hexdigest()]).encode())
        return files,dirs,dict(files=sizes,bytes=sum(sizes.values()),blocked=sorted(set(blocks)),
                               token=digest.hexdigest()[:24] if not blocks and self.meta["archived"] else None)

    def lifecycle(self, action, apply=None):
        with self.exclusive():
            self.refresh()
            if action in ("archive","reopen"):
                self.meta["archived"]=action=="archive"
                write(self.manifest,self.meta)
                output(project=self.name,archived=self.meta["archived"])
                return
            files,dirs,plan=self.inventory()
            if apply is None:
                output(project=self.name,archived=self.meta["archived"],local_only=True,
                       scope="project metadata and empty directories only",
                       empty_directory_candidates=len(dirs),
                       external="Client sessions, memory, databases and charges are outside this plan",
                       **plan)
                return
            if not plan["token"] or not secrets.compare_digest(plan["token"],apply):
                raise Problem("cleanup_not_approved_or_changed")
            # Never recursively delete. Reject replaced directories and files before use.
            for path in sorted(files-{self.manifest}):
                ensure(path.parent)
                check_path(path,False)
                path.unlink()
            for path in sorted(dirs-{self.root},key=lambda p:-len(p.parts)):
                ensure(path)
                path.rmdir()
            check_path(self.manifest,False)
            self.manifest.unlink()
            self.root.rmdir()
            output(event="local_metadata_removed",project=self.name,bytes=plan["bytes"])


class Journal:
    def __init__(self,project,args,jobs):
        if len(args.title)>80 or (args.title and not args.title.isprintable()):
            raise Problem("invalid_title")
        self.root=project.root
        self.simulated=project.simulated
        self.reviewed_settings=getattr(project,"reviewed_settings",None)
        self.id=secrets.token_hex(8)
        self.path=self.root/"runs"/(self.id+".json")
        self.stop=project.lock/self.id
        self.ready=project.lock/(self.id+".ready")
        self.guard=threading.Lock()
        self.save_text=args.save_text
        workers={}
        for agent,task in jobs.items():
            info=dict(state="starting",sent=False,events=[],client_history="unknown")
            if agent==d.CLAUDE:
                info["client_history"]="persistence_disabled"
            if self.save_text and task is not None:
                info["task"]=task
            workers[agent]=info
        self.data=dict(project=project.name,run_id=self.id,host=args.host,title=args.title,
                       action="probe" if args.probe else "check" if args.check else "routes" if args.list_routes
                       else "continue" if args.continue_from else "retain" if args.keep_session else "text",
                       started=now(),state="running",simulated=self.simulated,workers=workers,
                       cost="unknown" if not self.simulated else "offline",text_saved=self.save_text,
                       previous=args.continue_from)
        write(self.path,self.data)


    def workspace(self,agent):
        cwd=self.root/"work"/(self.id+"-"+agent)
        cwd.mkdir(mode=0o700)
        return cwd

    def route(self,agent,selected):
        fields={"adapter":agent if agent in d.BUILTINS else "acp",
                "model_check":"not_confirmed"}
        if selected is not None:
            fields["route_ref"]=hashlib.sha256(json.dumps(selected).encode()).hexdigest()[:16]
        self.identify(agent,**fields)

    def identify(self,agent,**fields):
        with self.guard:
            item=self.data["workers"][agent]
            item.update(fields)
            if "session_id" in fields:
                item["client_history"]="id_only"
            write(self.path,self.data)

    def event(self,agent,event,data):
        with self.guard:
            item=self.data["workers"][agent]
            entry=dict(event=event,time=now())
            if "code" in data:
                entry["code"]=data["code"]
            item["events"].append(entry)
            if event=="submitting":
                item.update(submission_started=True,delivery="unknown")
            if event=="sent":
                item["delivery"]="local_flush"
                item["sent"]=True
            if data.get("route_verified") is True:
                item["model_check"]="verified"
            if event=="session_bound":
                item.update(session_key=data["session_key"],client_history="bound")
            if event=="received":
                item.update(delivery="reply_received",review="requires_lead_review")
            if event=="received" and self.save_text:
                item["answer"]=data["answer"]
            if event in ("submitting","sent","received","failed","alert","preflight_ok","handshake_ok","routes"):
                item["state"]=event
            write(self.path,self.data)

    def stop_requested(self):
        return storage_io(lambda: marker_exists(self.stop))

    def finish(self):
        states=[x["state"] for x in self.data["workers"].values()]
        ok=sum(s in ("received","preflight_ok","handshake_ok","routes") for s in states)
        self.data.update(ended=now(),state="complete" if ok==len(states) else "partial" if ok else "failed")
        if storage_io(lambda: marker_exists(self.ready)):
            storage_io(lambda: self.ready.unlink(missing_ok=True))
        self.data["stop_requested"]=self.stop_requested()
        write(self.path,self.data)
        if self.data["stop_requested"]:
            storage_io(self.stop.unlink)


def demo(project, previous):
    # Fixed local peer and fixed input. No installed client or real credentials required.
    import io
    from unittest.mock import patch
    jobs={"mock-frames":"6 seconds at 25 fps plus 13 frames?",
          "mock-sum":"Sum the numbers above 8 in 4,11,19,8."}
    flags=["--host","offline","--allow","mock-frames","--allow","mock-sum","--save-text"]
    if previous:
        flags+=["--continue-from",previous,"--title","模拟复核"]
        jobs=dict.fromkeys(jobs,"Add one to the previous answer.")
    else:
        flags+=["--keep-session","--title","模拟分工"]
    def prepare(agent,listing):
        if agent not in jobs:
            raise d.Stop("unknown_agent")
        return [sys.executable,"-B",str(d.HERE/"demo.py"),agent], os.environ.copy(),"sample"
    with patch.object(d,"prepare_agent",prepare), \
         patch.object(d,"settings",return_value={"acp_agents":dict.fromkeys(jobs)}), \
         patch.object(sys,"stdin",io.TextIOWrapper(io.BytesIO(json.dumps(jobs).encode()))):
        rc=d.main(flags,project)
    if rc:
        return rc
    result=project.load(project.meta["runs"][-1])
    expected={"mock-frames":6*25+13,"mock-sum":11+19}
    ok=all(result["workers"][k].get("answer")==str(v+int(bool(previous))) for k,v in expected.items())
    output(event="demo_verified",simulated=True,passed=ok,run_id=result["run_id"])
    return int(not ok)


def main(argv=None):
    if os.environ.get("DAGUA_TEAM_WORKER"):
        raise Problem("nested_dispatch_denied")
    argv=sys.argv[1:] if argv is None else argv
    if not argv or argv==["guide"]:
        print("大瓜团队 / Dagua Agent Team · 说目标，当前助手分工、收回结果并复核。")
        print("复制到当前对话 / Copy: 打开大瓜团队，先只介绍，不派工、不启动外部客户端。")
        print("Codex CLI/IDE $dagua-agent-team  |  Hermes /dagua-agent-team  |  OpenCode @dagua-agent-team")
        print("宿主委派能力待当前会话确认。原生历史由宿主管理，主会话可能计费。")
        print("1 原生 Native · 由当前会话核对委派工具，无需外部客户端。")
        print("2 外部 External · 指定获准的文字助手，先核对权限和费用。")
        print("3 混合 Mixed · 宿主管原生助手，本工具只记录外部文字任务。")
        print("只做一次离线演示 / offline: python -B scripts/demo.py")
        print("体验两轮、归档与预览 / offline project: python -B scripts/team.py tour")
        print("记录目录 / local records:",BASE)
        print("未启动任何助手。No clients launched. See PROJECTS.md.")
        return 0
    if argv[0]=="run" and len(argv)>1 and not argv[1].startswith("-"):
        return d.main(argv[2:],Project(argv[1]))
    p=argparse.ArgumentParser(allow_abbrev=False)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("list")
    sub.add_parser("tour",help="Run two simulated rounds, archive and preview. Does not delete.")
    for action in ("init","demo","status","exit","archive","reopen","stop","clean","run"):
        opt=sub.add_parser(action,allow_abbrev=False)
        opt.add_argument("name")
        if action=="demo":
            opt.add_argument("--continue-from")
        if action=="status":
            opt.add_argument("--run")
            opt.add_argument("--show-text",action="store_true")
            opt.add_argument("--brief",action="store_true",help="Per-worker progress without text, paths or session IDs")
            opt.add_argument("--show-session-id",action="store_true")
        if action=="stop":
            opt.add_argument("run_id")
        if action=="clean":
            opt.add_argument("--apply",metavar="PREVIEW_TOKEN")
    args=p.parse_args(argv)
    action=args.action
    if action=="tour":
        proj=Project("demo-"+secrets.token_hex(4),create=True,simulated=True)
        output(event="offline_project",name=proj.name,location=str(proj.root))
        if demo(proj,None) or demo(proj,proj.meta["runs"][-1]):
            return 1
        proj.lifecycle("archive")
        proj.lifecycle("exit")
        output(event="tour_complete",project=proj.name,simulated=True,deleted=False,
               review="python -B scripts/team.py status "+proj.name,
               reopen="python -B scripts/team.py reopen "+proj.name)
        return 0
    if action=="list":
        result=[]
        if BASE.exists():
            ensure(BASE.parent)
            ensure(BASE)
            for entry in sorted(BASE.iterdir()):
                if entry.name.startswith("."):
                    continue
                try:
                    proj=Project(entry.name)
                    result.append(dict(name=proj.name,archived=proj.meta["archived"],
                                       runs=len(proj.meta["runs"]),busy=proj.lock.exists()))
                except (Problem,BindingError,OSError,ValueError):
                    result.append(dict(name=entry.name,error="unreadable"))
        output(projects=result,location=str(BASE))
        return 0
    proj=Project(args.name,create=action=="init",simulated=action=="demo")
    if action=="init":
        proj.status()
    elif action=="demo":
        return demo(proj,args.continue_from)
    elif action=="status":
        proj.status(args.run,args.show_session_id,args.show_text,args.brief)
    elif action=="stop":
        return proj.stop(args.run_id)
    else:
        proj.lifecycle(action,getattr(args,"apply",None))
    return 0


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (Problem,BindingError) as exc:
        output(event="failed",code=str(exc))
        sys.exit(1)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError) as exc:
        output(event="failed",code="project_storage_error",reason=type(exc).__name__)
        sys.exit(1)
