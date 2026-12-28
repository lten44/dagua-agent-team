"""Exercise the real dispatcher with two simulated local sub-processes."""
import argparse
import io
import json
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch

import dispatch as d


def worker(agent):
    def reply(**obj):
        print(json.dumps(obj), flush=True)

    for line in sys.stdin.buffer:
        msg = json.loads(line)
        if agent == d.AGY:
            if "25 fps" not in msg["message"]["content"]:
                return 1
            time.sleep(.45)
            reply(event="result", result={"status":"SUCCESS","response":"163"})
            return 0
        method = msg["method"]
        result = {}
        if method == "session/new":
            result = {"sessionId":"demo","configOptions":[
                {"id":"model","currentValue":'["offline","sample"]'}]}
        elif method == "session/prompt":
            if "4,11,19,8" not in msg["params"]["prompt"][0]["text"]:
                return 1
            time.sleep(.25)
            reply(method="session/update", params={"update":{
                "sessionUpdate":"agent_message_chunk","content":{"text":"30"}}})
            result = {"stopReason":"end_turn"}
        reply(id=msg["id"],result=result)
        if method == "session/close":
            return 0
    return 1


def main():
    if sys.platform != "win32":
        print("Windows required")
        return 2
    parser=argparse.ArgumentParser()
    parser.add_argument("--host",default="codex")
    host=parser.parse_args().host
    print("OFFLINE DEMO | simulated host and workers, no accounts or quota",host)
    jobs = {d.AGY:"Frames in 6 seconds + 13 frames at 25 fps?",
            d.DSH:"Sum the items strictly above 8 in 4,11,19,8."}
    results, times = {}, {}

    def launch(agent):
        return [sys.executable, "-B", str(Path(__file__).resolve()), agent], os.environ.copy()

    for agent, task in jobs.items():
        print(f"{agent:13} {task}")
    with patch.object(d,"check_agy",lambda: launch(d.AGY)), \
         patch.object(d,"check_dsh",lambda: launch(d.DSH)), \
         patch.object(d,"route",lambda: ["offline","sample"]), \
         patch.object(d,"settings",return_value={}), \
         patch.object(sys,"argv",["dispatch.py","--host",host,"--allow",d.AGY,"--allow",d.DSH,"--timeout","15"]), \
         patch.object(sys,"stdin",io.TextIOWrapper(io.BytesIO(json.dumps(jobs).encode()))), \
         patch.object(sys,"stdout",io.StringIO()) as output:
        status=d.main()
    for line in output.getvalue().splitlines():
        row=json.loads(line)
        row.pop("route", None)
        row.pop("route_verified", None)
        print(json.dumps(dict(row, simulated=True, host=host)))
        agent,event=row["agent"],row["event"]
        times[agent,event]=row["seconds"]
        if event=="received":
            results[agent]=row["answer"]
    expected = {d.AGY:str(6*25+13),d.DSH:str(sum(i for i in (4,11,19,8) if i>8))}
    if status or results != expected:
        print("FAIL | missing or unexpected reply")
        return 1
    overlap = min(times[a,"received"] for a in jobs) - max(times[a,"sent"] for a in jobs)
    print(f"Local request overlap: {max(0,overlap):.3f}s")
    if overlap<=0:
        print("FAIL | concurrency not observed")
        return 1
    print("PASS | verified 163 and 30")
    return 0


if __name__ == "__main__":
    sys.exit(worker(sys.argv[1]) if len(sys.argv)==2 and sys.argv[1] in (d.AGY,d.DSH) else main())
