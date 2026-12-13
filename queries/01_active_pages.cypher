MATCH (e:Edit)-[:ON_PAGE]->(p:Page)-[:IN_WIKI]->(w:Wiki)
WHERE e.event_ts > $as_of - 900 AND e.event_ts <= $as_of
  AND (($mode = 'LIVE' AND e.seen_live = true) OR ($mode = 'REPLAY' AND e.seen_replay = true))
RETURN w.wiki_id AS wiki, p.title AS halaman, count(DISTINCT e) AS jumlah_edit
ORDER BY jumlah_edit DESC, wiki, halaman LIMIT 10
