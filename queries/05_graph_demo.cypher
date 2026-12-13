MATCH path = (p1:Page)<-[:ON_PAGE]-(e1:Edit)<-[:MADE]-(c:Contributor)-[:MADE]->(e2:Edit)-[:ON_PAGE]->(p2:Page)
WHERE p1.page_key < p2.page_key
  AND (($mode = 'LIVE' AND e1.seen_live = true AND e2.seen_live = true)
    OR ($mode = 'REPLAY' AND e1.seen_replay = true AND e2.seen_replay = true))
RETURN path LIMIT 10
