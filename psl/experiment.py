"""Reproducible broker/Spark integration; run against a fresh broker or fresh replay topic."""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from psl.pipeline import atomic_json,evaluation
def run(*args):
    subprocess.run([sys.executable,*args],check=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",default="runtime");parser.add_argument("--epoch",required=True)
    parser.add_argument("--live",action="store_true")
    a=parser.parse_args();root=Path(a.root);root.mkdir(exist_ok=True,parents=True)
    out=root/"dashboard"/"data";out.mkdir(parents=True,exist_ok=True)
    def stream(mode,output):
        run("-m","psl.pipeline",mode,"--once","--db",str(root/f"{mode}.sqlite"),"--checkpoint",str(root/f"{mode}-checkpoint"),
            "--stream-id",a.epoch,"--output",str(output))
    start=time.monotonic()
    run("-m","psl.replay","--invalid")
    stream("replay",out/"replay.json")
    first=json.loads((out/"replay.json").read_text())
    assert (first["processed"],first["unique"],first["duplicates"],first["late"],first["invalid"])==(6,4,1,3,1),first
    atomic_json(out/"replay.json",first)
    run("-m","psl.replay","--repeat-only")
    stream("replay",out/"recovery.json")
    recovery=json.loads((out/"recovery.json").read_text())
    assert (recovery["processed"],recovery["unique"],recovery["duplicates"],recovery["late"],recovery["invalid"])==(7,4,2,3,1),recovery
    assert len(recovery["classifications"])>0
    elapsed=time.monotonic()-start
    atomic_json(out/"evaluation.json",evaluation())
    result={"environment":"Kafka + Spark Structured Streaming availableNow; single partition","epoch":a.epoch,"replay_initial":{k:first[k] for k in ("processed","unique","duplicates","late","invalid","latency_current_stream")},"replay_recovery":{k:recovery[k] for k in ("processed","unique","duplicates","late","invalid")},"elapsed_replay_and_restart_seconds":elapsed,"recovery":"same checkpoint; additional logical duplicate; no extra unique record"}
    if a.live:
        def poll(name):
            run("-m","psl.poll","--once","--db",str(root/"sent.sqlite"),"--output",str(out/name))
        poll("poll-first.json")
        poll("poll-second.json")
        # Always drain acknowledged messages even if a source failed.
        stream("live",out/"live.json")
        one=json.loads((out/"poll-first.json").read_text());two=json.loads((out/"poll-second.json").read_text())
        live=json.loads((out/"live.json").read_text())
        result["poll_first"]=one;result["poll_second"]=two
        result["live"]={k:live[k] for k in ("processed","unique","duplicates","late","invalid","last_processed_at")}
        assert sum(1 for x in live["arrivals"]) == min(200, one["broker_acked"]+two["broker_acked"]), "broker/sink count mismatch"
    atomic_json(out/"experiment.json",result)
    print("PSL_RESULTS "+json.dumps(result,separators=(",",":")),flush=True)
if __name__=="__main__":main()
