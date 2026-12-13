import os, json, time, hmac, hashlib, uuid, math
from pathlib import Path
from dotenv import load_dotenv
from neo4j import GraphDatabase
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
DATA = ROOT / 'data'
LOG = ROOT / 'logs'
WIKIS = set(os.getenv('WIKIS', 'idwiki').split(','))
WIKIS = {w.strip() for w in WIKIS if w.strip()}
URL = 'https://stream.wikimedia.org/v2/stream/recentchange'

def driver():
    return GraphDatabase.driver(os.getenv('NEO4J_URI', 'bolt://localhost:7687'), auth=(os.getenv('NEO4J_USER','neo4j'), os.environ['NEO4J_PASSWORD']))

def normalize(raw, received):
    if not isinstance(raw, dict): raise ValueError('payload bukan objek')
    if raw.get('wiki') not in WIKIS or raw.get('type') != 'edit': return None
    wiki, title, user, ts, bot = (raw.get(k) for k in ('wiki','title','user','timestamp','bot'))
    if not isinstance(title,str) or not title.strip() or not isinstance(user,str) or not user.strip(): raise ValueError('title/user kosong atau tidak valid')
    if type(ts) is not int or ts <= 0 or type(bot) is not bool: raise ValueError('timestamp/bot tidak valid')
    # Recentchange ID adalah unik dalam satu wiki; kunci gabungan stabil ketika replay.
    rc = raw.get('id')
    if type(rc) is not int or rc <= 0: raise ValueError('recentchange id tidak valid')
    anon = hmac.new(os.environ['PSEUDONYM_KEY'].encode(), (wiki+'\0'+user).encode(), hashlib.sha256).hexdigest()
    return dict(event_id=f'{wiki}:{rc}', wiki_id=wiki, title=title, page_key=wiki+':'+title, anon_id=anon, event_ts=ts, received_ts=received, bot=bot)

def validate(e):
    if not isinstance(e,dict): raise ValueError('payload bukan objek')
    for k in ('event_id','wiki_id','title','page_key','anon_id'):
        if not isinstance(e.get(k),str) or not e[k].strip(): raise ValueError('field tidak valid: '+k)
    if e['wiki_id'] not in {'idwiki','enwiki'} or e['page_key'] != e['wiki_id']+':'+e['title'] or not e['event_id'].startswith(e['wiki_id']+':'): raise ValueError('identitas tidak sesuai')
    if not (len(e['anon_id']) == 64 and all(c in '0123456789abcdef' for c in e['anon_id'])): raise ValueError('ID samaran tidak valid')
    if type(e.get('event_ts')) is not int or e['event_ts'] <= 0 or type(e.get('bot')) is not bool: raise ValueError('waktu/bot tidak valid')
    if type(e.get('received_ts')) not in (int,float) or not math.isfinite(e['received_ts']) or e['received_ts'] <= 0: raise ValueError('received_ts tidak valid')
    return {k:e[k] for k in ('event_id','wiki_id','title','page_key','anon_id','event_ts','received_ts','bot')}

WRITE = '''MERGE (e:Edit {event_id:$event_id})
ON CREATE SET e.event_ts=$event_ts, e.received_ts=$received_ts, e.bot=$bot, e.ingest_token=$token,
              e.page_key=$page_key, e.anon_id=$anon_id
WITH e WHERE e.page_key=$page_key AND e.anon_id=$anon_id AND e.event_ts=$event_ts AND e.bot=$bot
SET e.seen_live = coalesce(e.seen_live,false) OR $mode='LIVE',
    e.seen_replay = coalesce(e.seen_replay,false) OR $mode='REPLAY'
MERGE (w:Wiki {wiki_id:$wiki_id})
MERGE (p:Page {page_key:$page_key}) ON CREATE SET p.title=$title, p.wiki_id=$wiki_id
MERGE (c:Contributor {anon_id:$anon_id})
MERGE (p)-[:IN_WIKI]->(w)
MERGE (e)-[:ON_PAGE]->(p)
MERGE (c)-[:MADE]->(e)
RETURN e.ingest_token=$token AS inserted'''

def store(session,e,mode):
    e=validate(e)
    token=uuid.uuid4().hex
    def work(tx):
        result=tx.run(WRITE, **e, token=token, mode=mode).single()
        if result is None: raise ValueError('event ID sama dengan isi berbeda')
        return result['inserted']
    return session.execute_write(work)

def append(path,obj):
    with path.open('a',encoding='utf-8') as f: f.write(json.dumps(obj,ensure_ascii=False)+'\n')

def save_status(obj):
    path=LOG/'status.json'; tmp=LOG/'status.tmp'
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
    os.replace(tmp,path)

def read_query(session, name, **params):
    q=(ROOT/'queries'/name).read_text(encoding='utf-8')
    return [dict(r) for r in session.run(q, **params)]
