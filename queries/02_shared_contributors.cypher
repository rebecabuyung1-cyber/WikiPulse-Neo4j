MATCH (p1:Page)<-[:ON_PAGE]-(e1:Edit)<-[:MADE]-(c:Contributor)-[:MADE]->(e2:Edit)-[:ON_PAGE]->(p2:Page)
WHERE p1.page_key < p2.page_key
  AND (($mode = 'LIVE' AND e1.seen_live = true AND e2.seen_live = true)
    OR ($mode = 'REPLAY' AND e1.seen_replay = true AND e2.seen_replay = true))
RETURN p1.wiki_id AS wiki_1, p1.title AS halaman_1, p2.wiki_id AS wiki_2,
       p2.title AS halaman_2, count(DISTINCT c) AS kontributor_bersama
ORDER BY kontributor_bersama DESC, halaman_1, halaman_2 LIMIT 20
