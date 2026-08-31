from fastapi import FastAPI, HTTPException, Query

from .db import get_client

app = FastAPI(
    title="Common Crawl Backlink Engine",
    version="0.1.0",
)


@app.get("/health")
def health():
    client = get_client()
    value = client.command("SELECT 1")
    return {"status": "ok", "clickhouse": value == 1}


@app.get("/domains/{domain}/referring-domains")
def referring_domains(
    domain: str,
    limit: int = Query(default=100, ge=1, le=10_000),
    min_pagerank: float | None = Query(default=None),
):
    """
    Return Common Crawl domain-level referring domains.

    min_pagerank is optional. It becomes useful after domain-ranks
    has been imported.
    """
    client = get_client()

    normalized = domain.strip().lower().rstrip(".")

    domain_result = client.query(
        """
        SELECT domain_id
        FROM domains
        WHERE domain = %(domain)s
        LIMIT 1
        """,
        parameters={"domain": normalized},
    )

    if not domain_result.result_rows:
        raise HTTPException(status_code=404, detail="Domain not found in graph")

    target_id = domain_result.result_rows[0][0]

    if min_pagerank is None:
        result = client.query(
            """
            SELECT d.domain
            FROM domain_inlinks AS i
            INNER JOIN domains AS d
                ON d.domain_id = i.source_domain_id
            WHERE i.target_domain_id = %(target_id)s
            LIMIT %(limit)s
            """,
            parameters={"target_id": target_id, "limit": limit},
        )

        return {
            "domain": normalized,
            "target_domain_id": target_id,
            "referring_domains": [row[0] for row in result.result_rows],
        }

    result = client.query(
        """
        SELECT
            d.domain,
            r.pagerank,
            r.harmonic_centrality
        FROM domain_inlinks AS i
        INNER JOIN domains AS d
            ON d.domain_id = i.source_domain_id
        INNER JOIN domain_ranks AS r
            ON r.domain_id = i.source_domain_id
        WHERE
            i.target_domain_id = %(target_id)s
            AND r.pagerank >= %(min_pagerank)s
        ORDER BY r.pagerank DESC
        LIMIT %(limit)s
        """,
        parameters={
            "target_id": target_id,
            "min_pagerank": min_pagerank,
            "limit": limit,
        },
    )

    return {
        "domain": normalized,
        "target_domain_id": target_id,
        "min_pagerank": min_pagerank,
        "referring_domains": [
            {
                "domain": row[0],
                "pagerank": row[1],
                "harmonic_centrality": row[2],
            }
            for row in result.result_rows
        ],
    }
