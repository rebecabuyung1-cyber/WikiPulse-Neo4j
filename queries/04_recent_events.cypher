MATCH (c:Contributor)-[:MADE]->(e:Edit)-[:ON_PAGE]->(p:Page)
WHERE (($mode = 'LIVE' AND e.seen_live = true) OR ($mode = 'REPLAY' AND e.seen_replay = true))
RETURN e.event_id AS id_event, p.wiki_id AS wiki, p.title AS halaman,
       c.anon_id AS kontributor_samaran, e.bot AS bot,
       toString(datetime({epochSeconds:e.event_ts})) AS waktu_event_utc,
       toString(datetime({epochMillis:toInteger(e.received_ts * 1000)})) AS diterima_utc
ORDER BY e.received_ts DESC LIMIT 20
