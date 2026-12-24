"""Run the original query against temporary synthetic orders with psql."""
import csv
import io
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
result = subprocess.run(
    ["psql", "-X", "-q", "--csv", "-f", "demo.sql"],
    cwd=here, capture_output=True, check=True,
)
with (here / "expected.csv").open(encoding="utf-8") as file:
    expected = list(csv.reader(file))
actual = list(csv.reader(io.StringIO(result.stdout.decode("ascii"))))
if actual != expected:
    raise SystemExit(f"Unexpected result: {actual!r}")
print(f"OK: {len(actual) - 1} rows, {len(actual[0])} columns")
