"""Stream receipt records from a tab-separated file into ClickHouse."""
import argparse
import csv
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from time import perf_counter

BATCH_SIZE = 50_000
MAX_ROWS_TO_LOAD = 1_000_000
COLUMNS = ["customer_id", "date_time", "name", "amount", "quantity",
           "synthetic_user_id", "is_marketplace", "receipt_id"]


@dataclass
class Counts:
    loaded: int = 0
    skipped: int = 0
    invalid: int = 0


def transform(row):
    if len(row) != 8:
        raise ValueError("Expected 8 fields")
    customer, uid, date, name, amount, quantity, flag, receipt = row
    if not all(v.strip() for v in (customer, uid, name, receipt)):
        raise ValueError("Empty identifier or product")
    date = datetime.fromisoformat(date)
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    amount, quantity = (float(v.replace(",", ".")) for v in (amount, quantity))
    flag = flag.strip().lower()
    if not (isfinite(amount) and isfinite(quantity)) or flag not in ("true", "false"):
        raise ValueError("Invalid value")
    return [customer, date, name, amount, quantity, uid, int(flag == "true"), receipt]


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t")
        header = next(reader, [])
        if len(header) != 8:
            raise ValueError("Expected a TSV header with 8 fields")
        yield from reader


def load(rows, client=None, batch_size=BATCH_SIZE, limit=MAX_ROWS_TO_LOAD):
    if batch_size < 1 or limit < 1:
        raise ValueError("Positive batch size and limit required")
    counts = Counts()
    batch = []

    def flush():
        if client is not None:
            client.insert("staging_receipts", batch, column_names=COLUMNS)
        counts.loaded += len(batch)
        batch.clear()

    for row in rows:
        if not any(field.strip() for field in row):
            counts.skipped += 1
            continue
        try:
            batch.append(transform(row))
        except (ValueError, OverflowError):
            counts.invalid += 1
            continue
        if len(batch) == batch_size or counts.loaded + len(batch) == limit:
            flush()
            if counts.loaded == limit:
                break
    if batch:
        flush()
    return counts


def connect():
    import clickhouse_connect
    secure = os.getenv("CH_SECURE", "true").lower() != "false"
    return clickhouse_connect.get_client(
        host=os.environ["CH_HOST"], port=int(os.environ["CH_PORT"]),
        username=os.environ["CH_USER"], password=os.getenv("CH_PASSWORD", ""),
        database=os.environ["CH_DATABASE"], secure=secure, verify=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="Validate without a database")
    args = parser.parse_args()
    client = None if args.dry_run else connect()
    try:
        start = perf_counter()
        counts = load(records(args.file), client)
        seconds = perf_counter() - start
        label = "valid" if args.dry_run else "loaded"
        print(f"{label}={counts.loaded} skipped={counts.skipped} invalid={counts.invalid}")
        print(f"{seconds:.3f} s, {counts.loaded / max(seconds, 1e-9):.0f} rows/s")
    finally:
        if client is not None:
            client.close()
