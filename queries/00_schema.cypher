CREATE CONSTRAINT wiki_id_unique IF NOT EXISTS FOR (w:Wiki) REQUIRE w.wiki_id IS UNIQUE;
CREATE CONSTRAINT page_key_unique IF NOT EXISTS FOR (p:Page) REQUIRE p.page_key IS UNIQUE;
CREATE CONSTRAINT event_id_unique IF NOT EXISTS FOR (e:Edit) REQUIRE e.event_id IS UNIQUE;
CREATE CONSTRAINT contributor_id_unique IF NOT EXISTS FOR (c:Contributor) REQUIRE c.anon_id IS UNIQUE;
CREATE INDEX edit_time_idx IF NOT EXISTS FOR (e:Edit) ON (e.event_ts);
