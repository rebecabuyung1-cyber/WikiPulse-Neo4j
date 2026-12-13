import argparse, json, time
from pathlib import Path
from common import driver, store, save_status, append, LOG
p=argparse.ArgumentParser(); p.add_argument('file',type=Path); p.add_argument('--delay',type=float,default=.2); a=p.parse_args()
s=dict(mode='REPLAY',status='REPLAYING',received=0,unique_stored=0,duplicates=0,rejected=0,last_event_ts=None,last_received_ts=None,updated_ts=time.time()); save_status(s)
try:
    with driver() as d, d.session(database='neo4j') as db, a.file.open(encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            s['received']+=1
            try:
                e=json.loads(line); inserted=store(db,e,'REPLAY'); s['unique_stored' if inserted else 'duplicates']+=1; s['last_event_ts']=e['event_ts']; s['last_received_ts']=time.time()
            except ValueError: s['rejected']+=1
            s['updated_ts']=time.time(); save_status(s); time.sleep(max(0,a.delay))
finally:
    s.update(status='REPLAY_STOPPED',updated_ts=time.time()); save_status(s); append(LOG/'replay.jsonl',s); print('REPLAY:',s)
