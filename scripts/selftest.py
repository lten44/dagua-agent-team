"""Offline rehearsal. No provider login, model request or configuration write."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json
import shutil
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
import threading
import dispatch as d
import blind_review as av


def require(ok, label):
    if not ok:
        raise RuntimeError(label)


def demo_dsh(mismatch=False):
    route=["demo","demo-model"]
    def state(selected):
        return {"sessionId":"mock","configOptions":[dict(id="model",currentValue=json.dumps(selected),
                options=[{"value":json.dumps(route)}])]}
    calls=[]
    events=iter([{"id":1,"result":{}},{"id":2,"result":state([])},
                 {"id":3,"result":state([] if mismatch else route)},
                 {"method":"session/update","params":{"update":{"sessionUpdate":"agent_message_chunk",
                         "content":{"text":"30"}}}},
                 {"id":4,"result":{"stopReason":"end_turn"}},{"id":5,"result":{}}])
    try:
        out=d.acp(calls.append,events.__next__,None,"demo",Path.cwd(),route)
    except d.Stop as err:
        require(mismatch and str(err)=="route_mismatch","wrong error")
        require(all(c["method"]!="session/prompt" for c in calls),"wrong route received prompt")
        return
    require(not mismatch and out=="30" and calls[-1]["method"]=="session/close","ACP result or close")


def demo_agy():
    class Process:
        class stdin:
            @staticmethod
            def close():
                pass
        def wait(self,timeout):
            return 0
    sent=[]
    result=d.agy(sent.append,lambda:dict(event="result",result=dict(status="SUCCESS",response="163")),
                 Process(),"demo",Path.cwd())
    require(len(sent)==1 and result=="163","stream result")


def main():
    root=Path(__file__).resolve().parents[1]
    for f in ("SKILL.md","README.md","agents/openai.yaml","settings.example.json"):
        require((root/f).is_file(),f)
    require(json.loads((root/"settings.example.json").read_text(encoding="utf8"))["dsh_route"]==[],"unsafe example")
    with patch.object(d,"emit"):
        gate=threading.Barrier(2,timeout=10)
        def job(fn):
            gate.wait()
            fn()
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(job,[demo_agy,demo_dsh]))
        demo_dsh(True)
        require(d.classify("insufficient_quota")=="quota","quota")
        require(d.classify("429 Too Many Requests")=="rate_limit","rate limit")
        try:
            av.coverage([dict(file="part00.mp4",seconds=8)],False,[],"omitted: unavailable")
        except d.Stop as e:
            require(str(e)=="review_incomplete","media failure")
        else:
            raise RuntimeError("missing media accepted")
    print("PASS | offline only | two mock replies, route refusal, quota, coverage")
    print("Python",sys.version.split()[0],"Windows:",sys.platform=="win32")
    for name in ("ffmpeg","ffprobe"):
        print(name,"found" if shutil.which(name) else "missing (video only)")


if __name__=="__main__":
    main()

