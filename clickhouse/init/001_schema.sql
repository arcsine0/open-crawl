CREATE DATABASE IF NOT EXISTS seo;

CREATE TABLE IF NOT EXISTS seo.domains
(
    domain_id UInt64,
    reversed_domain String,
    domain String,
    host_count UInt32 DEFAULT 0
)
ENGINE = MergeTree
ORDER BY domain_id;

-- Reverse lookup index:
-- target first because our primary query is "who links TO domain X?"
CREATE TABLE IF NOT EXISTS seo.domain_inlinks
(
    target_domain_id UInt64,
    source_domain_id UInt64
)
ENGINE = MergeTree
ORDER BY (target_domain_id, source_domain_id);

-- Optional authority/ranking data from Common Crawl.
-- Kept separate initially so the base graph can be tested without it.
CREATE TABLE IF NOT EXISTS seo.domain_ranks
(
    domain_id UInt64,
    pagerank Float64,
    harmonic_centrality Float64
)
ENGINE = MergeTree
ORDER BY domain_id;
