"""Build cohort tables in memory from the public simulated orders ZIP."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
URL = ("https://www.kaggle.com/api/v1/datasets/download/"
       "likithagedipudi/starbucks-customer-ordering-patterns?datasetVersionNumber=1")
DIGEST = "a63088f7e1663927fdd52df7a70ef9e2093bda7e06de17f0dd33f95ef4ef0247"


def load(path):
    if path:
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        raw = archive.read("starbucks_customer_ordering_patterns.csv")
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Source differs from version 1")
    for row in csv.DictReader(io.StringIO(raw.decode("utf8"))):
        yield row["order_id"], row["customer_id"], row["order_date"]


def database(rows):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE orders (
            receipt TEXT NOT NULL PRIMARY KEY CHECK(length(trim(receipt)) > 0),
            customer TEXT NOT NULL CHECK(length(trim(customer)) > 0),
            ordered_on TEXT NOT NULL CHECK(date(ordered_on) IS ordered_on)
        ) STRICT;
        CREATE INDEX visit ON orders(customer, ordered_on);
    """)
    with db:
        db.executemany("INSERT INTO orders VALUES(?,?,?)", rows)
    db.executescript((ROOT / "retention.sql").read_text(encoding="utf8"))
    return db


def calculate(db):
    audit = dict(db.execute("""
        SELECT COUNT(*) AS orders, COUNT(DISTINCT customer) AS customers,
               MIN(ordered_on) AS first_day, MAX(ordered_on) AS last_day,
               (SELECT COUNT(*) FROM customer_days) AS distinct_days
        FROM orders""").fetchone())
    result = {"audit": audit}
    for table in ["monthly", "quarterly"]:
        records = db.execute(f"SELECT * FROM {table} ORDER BY 1, 2")
        result[table] = [dict(row) for row in records]
    result["replay"] = [dict(r) for r in db.execute("SELECT * FROM replay ORDER BY as_of")]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path)
    args = parser.parse_args()
    connection = database(load(args.zip))
    result = calculate(connection)
    connection.close()
    print(result["audit"])
    if (result["audit"]["orders"], result["audit"]["customers"]) != (100000, 14988):
        raise ValueError("Unexpected input population")
    from chart import figure
    (ROOT / "comparison.svg").write_text(figure(result["replay"]), encoding="utf8", newline="\n")
    for period in result["quarterly"]:
        if period["days"] == 30:
            print(period)
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n",
                                       encoding="utf8", newline="\n")
