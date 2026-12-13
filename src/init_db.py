from common import driver, ROOT
with driver() as d:
    d.verify_connectivity()
    with d.session(database='neo4j') as s:
        for q in (ROOT/'queries'/'00_schema.cypher').read_text().split(';'):
            if q.strip(): s.run(q).consume()
        print('Constraint dan index siap.')
