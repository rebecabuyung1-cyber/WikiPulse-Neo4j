import argparse, statistics, time, json, uuid, os
import requests
from common import driver, normalize, store, append, save_status, DATA, LOG, URL, WIKIS

def sse(response):
    parts=[]
    for line in response.iter_lines(chunk_size=128, decode_unicode=False):
        if not line:
            if parts: yield '\n'.join(parts)
            parts=[]
        elif line.startswith(b'data:'): parts.append(line[5:].lstrip(b' ').decode('utf-8'))
        else: yield None  # heartbeat / field SSE, untuk memeriksa deadline

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--minutes',type=float,default=30); ap.add_argument('--disconnect-after',type=float,default=0,help='Detik sebelum simulasi putus stream, sekali'); ap.add_argument('--probe',action='store_true',help='Uji sumber saja tanpa database'); args=ap.parse_args()
    if args.minutes<=0: ap.error('minutes harus positif')
    sid=time.strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6]
    sample=DATA/f'live_{sid}.jsonl'; logfile=LOG/f'session_{sid}.jsonl'
    start=time.time(); begin=time.monotonic(); deadline=begin+args.minutes*60
    stats=dict(session_id=sid,mode='LIVE',status='CONNECTING',started_ts=start,received=0,unique_stored=0,duplicates=0,rejected=0,filtered=0,db_errors=0,reconnects=0,last_event_ts=None,last_received_ts=None,wikis=sorted(WIKIS),probe=args.probe)
    delays=[]; gap=None; simulated=False; completed=False
    def update(state):
        stats.update(status=state,updated_ts=time.time()); save_status(stats)
    def log(kind,**kw):
        entry=dict(kind=kind,at=time.time(),**kw); append(logfile,entry); print(kind,kw,flush=True)
    def run(session):
        nonlocal gap,simulated,completed
        update('CONNECTING'); log('START',wikis=sorted(WIKIS),probe=args.probe)
        while time.monotonic()<deadline:
            try:
                with requests.get(URL,headers={'Accept':'text/event-stream','User-Agent':os.environ['USER_AGENT']},stream=True,timeout=(10,20)) as response:
                    response.raise_for_status(); update('CONNECTED'); log('CONNECTED')
                    if gap is not None:
                        log('RECOVERED',gap_seconds=round(time.monotonic()-gap,3)); gap=None
                    for payload in sse(response):
                        if time.monotonic()>=deadline: break
                        if args.disconnect_after and not simulated and time.monotonic()-begin>=args.disconnect_after:
                            simulated=True; raise requests.ConnectionError('simulasi putus koneksi stream')
                        if time.time()-stats.get('updated_ts',0)>10: update('CONNECTED')
                        if payload is None: continue
                        received=time.time()
                        try:
                            raw=json.loads(payload)
                            if not isinstance(raw,dict): raise ValueError('payload bukan objek')
                            if raw.get('wiki') not in WIKIS or raw.get('type')!='edit': stats['filtered']+=1; continue
                            stats['received']+=1
                            e=normalize(raw,received)
                        except (ValueError,TypeError) as ex:
                            stats['rejected']+=1; log('REJECTED',reason=type(ex).__name__); continue
                        append(sample,e)  # hanya data tersamar, bukan payload mentah
                        stats['last_event_ts']=e['event_ts']; stats['last_received_ts']=received
                        delays.append(received-e['event_ts'])
                        if args.probe:
                            log('SAMPLE_ACTUAL',event_id=e['event_id'],wiki=e['wiki_id']); update('PROBE_DONE'); return
                        try:
                            inserted=store(session,e,'LIVE')
                            stats['unique_stored' if inserted else 'duplicates']+=1
                            log('STORED' if inserted else 'DUPLICATE',event_id=e['event_id'],latency_seconds=round(delays[-1],3))
                        except ValueError as ex:
                            stats['rejected']+=1; log('REJECTED',reason=str(ex))
                        except Exception as ex:
                            stats['db_errors']+=1; log('DB_ERROR',error=type(ex).__name__)
                        update('CONNECTED')
                    if time.monotonic()<deadline: raise requests.ConnectionError('stream berakhir')
            except (requests.RequestException,UnicodeError) as ex:
                if gap is None: gap=time.monotonic()
                stats['reconnects']+=1; update('RECONNECTING'); log('DISCONNECTED',reason=type(ex).__name__,simulated=simulated and 'simulasi' in str(ex)); time.sleep(min(5,max(0,deadline-time.monotonic())))
        completed=True
    try:
        if args.probe: run(None)
        else:
            with driver() as d:
                d.verify_connectivity()
                with d.session(database='neo4j') as session: run(session)
    except KeyboardInterrupt: log('INTERRUPTED')
    finally:
        ordered=sorted(delays); n=len(ordered)
        import math
        stats.update(ended_ts=time.time(),duration_seconds=round(time.monotonic()-begin,3),latency_n=n,latency_median_seconds=statistics.median(ordered) if n else None,latency_p95_seconds=ordered[math.ceil(.95*n)-1] if n else None,completed=completed,open_gap_seconds=round(time.monotonic()-gap,3) if gap is not None else None)
        update('STOPPED'); (LOG/f'summary_{sid}.json').write_text(json.dumps(stats,indent=2),encoding='utf-8'); log('SUMMARY',**stats)
        if args.probe and not n: print('Tidak ada sampel sesuai filter; coba lebih lama atau tambah enwiki.')
if __name__=='__main__': main()
