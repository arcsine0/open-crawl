# Common Crawl Backlink Engine — POC

Minimal local proof of concept for querying referring domains from
Common Crawl's domain-level WebGraph using ClickHouse + FastAPI.

## Architecture

```text
Common Crawl domain vertices
            |
            v
         domains
            |
Common Crawl domain edges
            |
            v
     domain_inlinks
            |
            v
        ClickHouse
            |
            v
         FastAPI
```

The graph is stored target-first in ClickHouse because the main query is:

> Which domains link to this target domain?

## Requirements

- Docker Desktop / Docker Engine with Compose
- Enough free NVMe/SSD space for the Common Crawl data and ClickHouse
- Recommended for the full current graph: 16 GB RAM minimum; 32 GB is more comfortable

## 1. Configure

```bash
cp .env.example .env
```

Change the ClickHouse password in `.env` if desired.

## 2. Download Common Crawl files

Put the latest **domain-level WebGraph text files** inside:

```text
data/commoncrawl/
```

For the initial POC only download:

1. domain vertices `.txt.gz`
2. domain edges `.txt.gz`

Later add:

3. domain ranks `.txt.gz`

Do not download host-level graphs, WARC/WAT/WET data, or BVGraph
files for this phase.

## 3. Start services

```bash
docker compose up -d --build
```

Check:

```bash
curl http://localhost:8000/health
```

Expected:

```json
{"status":"ok","clickhouse":true}
```

ClickHouse HTTP is available at:

```text
localhost:8123
```

FastAPI:

```text
http://localhost:8000
```

Swagger:

```text
http://localhost:8000/docs
```

## 4. Import vertices

Replace the file name with the actual downloaded file:

```bash
docker compose exec api \
  python scripts/import_vertices.py \
  /data/commoncrawl/YOUR-DOMAIN-VERTICES-FILE.txt.gz
```

The importer streams gzip input and bulk inserts batches into ClickHouse.
It does not unpack the complete dataset to disk.

## 5. Import edges

```bash
docker compose exec api \
  python scripts/import_edges.py \
  /data/commoncrawl/YOUR-DOMAIN-EDGES-FILE.txt.gz
```

This converts Common Crawl's:

```text
source_id -> target_id
```

into ClickHouse's backlink-oriented ordering:

```text
(target_id, source_id)
```

## 6. Query referring domains

```bash
curl "http://localhost:8000/domains/example.com/referring-domains?limit=100"
```

Or open:

```text
http://localhost:8000/docs
```

## Important POC limitation

At this stage the system answers:

```text
Which domains link to example.com?
```

It does NOT yet answer:

```text
Which exact page links to example.com?
What was the anchor text?
Is the link nofollow?
Which target URL was linked?
```

Those require the next Common Crawl layer (URL/crawl index plus page
metadata/content), which should be implemented only after the domain
graph lookup is proven.

## Authority filtering

The schema already includes `domain_ranks`, and the API supports an
optional `min_pagerank` parameter once rank data is imported:

```text
/domains/example.com/referring-domains?min_pagerank=0.000001
```

The rank importer is intentionally left for the next step because we
should first inspect the exact column format of the selected Common
Crawl release before parsing it.
