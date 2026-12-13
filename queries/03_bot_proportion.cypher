MATCH (e:Edit)-[:ON_PAGE]->(:Page)-[:IN_WIKI]->(w:Wiki)
WHERE (($mode = 'LIVE' AND e.seen_live = true) OR ($mode = 'REPLAY' AND e.seen_replay = true))
WITH w, count(e) AS total_edit, sum(CASE WHEN e.bot THEN 1 ELSE 0 END) AS edit_bot
RETURN w.wiki_id AS wiki, total_edit, edit_bot, round(100.0 * edit_bot / total_edit, 2) AS persen_bot
ORDER BY wiki
