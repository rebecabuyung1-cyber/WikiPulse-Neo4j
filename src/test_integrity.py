import argparse, json, time
from pathlib import Path
from common import driver, store, append, LOG
p=argparse.ArgumentParser(); p.add_argument('sample',type=Path); a=p.parse_args()
e=json.loads(next(line for line in a.sample.read_text(encoding='utf-8').splitlines() if line.strip()))
with driver() as d, d.session(database='neo4j') as s:
    def count(): return s.run('MATCH (e:Edit {event_id:$id}) RETURN count(e) AS n',id=e['event_id']).single()['n']
    before=count()
    if before!=1: raise SystemExit('Pilih sampel sesi live yang sudah tersimpan di Neo4j.')
    r1=store(s,e,'LIVE'); r2=store(s,e,'LIVE'); after=count()
    duplicate=dict(test='DUPLICATE',before=before,after=after,first_inserted=r1,second_inserted=r2,passed=before==after==1 and not r1 and not r2)
    invalid=dict(e); invalid['bot']='invalid'; invalid['event_id']=e['wiki_id']+':invalid-test'
    rejected=False
    try: store(s,invalid,'LIVE')
    except ValueError: rejected=True
    n=s.run('MATCH (e:Edit {event_id:$id}) RETURN count(e) AS n',id=invalid['event_id']).single()['n']
    bad=dict(test='INVALID',rejected=rejected,stored=n,passed=rejected and n==0)
    for r in (duplicate,bad): append(LOG/'integrity_tests.jsonl',dict(r,at=time.time())); print(r)
    if not duplicate['passed'] or not bad['passed']: raise SystemExit(1)
