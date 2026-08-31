import argparse
import gzip
from pathlib import Path

from app.db import get_client


BATCH_SIZE = 100_000


def normal_domain(reversed_domain: str) -> str:
    """
    Common Crawl WebGraph vertices use SURT-ish/reversed host/domain
    notation in current graph releases. For plain registrable domains,
    reversing labels gives the familiar domain.
    """
    labels = reversed_domain.strip().split(".")
    return ".".join(reversed(labels))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    args = parser.parse_args()

    client = get_client()
    batch = []
    imported = 0

    with gzip.open(args.path, "rt", encoding="utf-8", errors="replace") as fh:
        for domain_id, line in enumerate(fh):
            parts = line.rstrip("\n").split("\t")

            if not parts or not parts[0]:
                continue

            reversed_domain = parts[0]
            host_count = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0

            batch.append(
                (
                    domain_id,
                    reversed_domain,
                    normal_domain(reversed_domain),
                    host_count,
                )
            )

            if len(batch) >= args.batch_size:
                client.insert(
                    "domains",
                    batch,
                    column_names=[
                        "domain_id",
                        "reversed_domain",
                        "domain",
                        "host_count",
                    ],
                )
                imported += len(batch)
                print(f"vertices imported: {imported:,}")
                batch.clear()

    if batch:
        client.insert(
            "domains",
            batch,
            column_names=[
                "domain_id",
                "reversed_domain",
                "domain",
                "host_count",
            ],
        )
        imported += len(batch)

    print(f"done: {imported:,} vertices")


if __name__ == "__main__":
    main()
