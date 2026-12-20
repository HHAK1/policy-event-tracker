"""Poll three official English PM listings; discover publications, never assert legal status."""
import argparse
import json
import logging
import signal
import sqlite3
import threading
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from collect import PM_ROOT, PM_SECTIONS, discover
from psl.pipeline import atomic_json, broker, now, send, TOPICS
LOG=logging.getLogger("psl.poll")
UA="PSL-PolicyEventTracker/1.0 (academic prototype)"
def fetch(url):
    with urlopen(Request(url,headers={"User-Agent":UA}),timeout=15) as response:
        if not response.url.startswith("https://www.primeminister.am/"):
            raise ValueError("unexpected source redirect")
        return response.read(4_000_000).decode("utf-8",errors="replace")
def poll(db, producer, fetch_html=fetch, pause=time.sleep, robot_check=True):
    Path(db).parent.mkdir(parents=True,exist_ok=True)
    report={"polled_at":now(),"sources":[],"discovered":0,"already_sent":0,"broker_acked":0,"errors":0}
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE IF NOT EXISTS sent(id TEXT PRIMARY KEY, acknowledged_at TEXT NOT NULL)")
    try:
        robot=RobotFileParser()
        if robot_check:
            robot.parse(fetch_html("https://www.primeminister.am/robots.txt").splitlines())
    except (OSError,ValueError) as exc:
        # 404 robots.txt permits crawling; other failures conservatively skip.
        if getattr(exc,"code",None)==404:
            robot_check=False
        else:
            report["errors"]=1;report["sources"].append({"url":"https://www.primeminister.am/robots.txt","status":"unavailable","error":str(exc)[:200]})
            return report
    with sqlite3.connect(db) as con:
        con.execute("CREATE TABLE IF NOT EXISTS sent(id TEXT PRIMARY KEY, acknowledged_at TEXT NOT NULL)")
        found={}
        for section in PM_SECTIONS:
            page=PM_ROOT+section+"/"
            pause(1)
            try:
                if robot_check and not robot.can_fetch(UA,page):
                    raise ValueError("robots.txt disallows listing")
                records=discover(fetch_html(page),page)
                report["sources"].append({"url":page,"status":"ok" if records else "empty_or_unparsed","links":len(records)})
                for r in records:
                    if r["publisher"]=="Armenian PM office" and r["text_origin"]=="anchor" and r["headline"].strip():
                        found[r["candidate_id"]]=r
            except (OSError,ValueError) as exc:
                report["sources"].append({"url":page,"status":"unavailable","error":str(exc)[:200]})
                report["errors"]+=1
        report["discovered"]=len(found)
        for cid,r in sorted(found.items(),key=lambda x:(x[1]["publication_date"],x[0])):
            eid="pub-"+cid
            if con.execute("SELECT 1 FROM sent WHERE id=?",(eid,)).fetchone():
                report["already_sent"]+=1;continue
            record={"kind":"live","event_id":eid,"event_date":r["publication_date"],"date_basis":"URL date; not independently verified","title":r["headline"][:2000],"source":r["source"]}
            try:
                send(producer,"live",record)
                con.execute("INSERT INTO sent VALUES(?,?)",(eid,now()))
                con.commit()
                report["broker_acked"]+=1
            except Exception as exc:
                LOG.warning("Broker acknowledgement failed for %s: %s",eid,exc)
                report["errors"]+=1
    return report
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bootstrap",default="localhost:9092");p.add_argument("--db",required=True)
    p.add_argument("--output",required=True);p.add_argument("--interval",type=int,default=600);p.add_argument("--once",action="store_true")
    a=p.parse_args()
    if a.interval<60: p.error("interval must be at least 60 seconds")
    logging.basicConfig(level=logging.INFO)
    stop=threading.Event()
    for sig in (signal.SIGINT,signal.SIGTERM):
        signal.signal(sig,lambda *_:stop.set())
    producer=broker(a.bootstrap,"live")
    try:
        while not stop.is_set():
            result=poll(a.db,producer)
            atomic_json(a.output,result);print(json.dumps(result),flush=True)
            if a.once:break
            stop.wait(a.interval)
    finally:
        producer.close()
if __name__=="__main__":main()
