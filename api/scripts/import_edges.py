import argparse
import gzip
from pathlib import Path

from app.db import get_client


BATCH_SIZE = 250_000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    args = parser.parse_args()

    client = get_client()
    batch = []
    imported = 0

    with gzip.open(args.path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")

            if len(parts) < 2:
                continue

            # Common Crawl edge list: source vertex -> target vertex.
            source_id = int(parts[0])
            target_id = int(parts[1])

            # Store target first for backlink/reverse lookups.
            batch.append((target_id, source_id))

            if len(batch) >= args.batch_size:
                client.insert(
                    "domain_inlinks",
                    batch,
                    column_names=["target_domain_id", "source_domain_id"],
                )
                imported += len(batch)
                print(f"edges imported: {imported:,}")
                batch.clear()

    if batch:
        client.insert(
            "domain_inlinks",
            batch,
            column_names=["target_domain_id", "source_domain_id"],
        )
        imported += len(batch)

    print(f"done: {imported:,} edges")


if __name__ == "__main__":
    main()
