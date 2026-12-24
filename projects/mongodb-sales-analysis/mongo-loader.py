"""Load validated teaching fixtures and run the sales ranking."""
import argparse
import json
import os
import re
from pathlib import Path

from bson import BSON
from pymongo import MongoClient

HERE = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validate(products, operations):
    for group in (products, operations):
        if not isinstance(group, list) or not group:
            raise ValueError("Expected a non-empty array")
        ids = set()
        for row in group:
            if not isinstance(row, dict) or type(row.get("_id")) is not int or row["_id"] in ids:
                raise ValueError("Each document needs a unique integer _id")
            ids.add(row["_id"])
            if len(BSON.encode(row, check_keys=True)) >= 16 * 1024 * 1024:
                raise ValueError("Document too large")
    catalog = {row["_id"] for row in products}
    for item in products:
        if not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError("Missing product name")
    for op in operations:
        if type(op.get("product_id")) is not int or op["product_id"] not in catalog:
            raise ValueError("Unknown product")
        if type(op.get("qty")) is not int or op["qty"] <= 0:
            raise ValueError("Invalid quantity")
        if not isinstance(op.get("op_type"), str) or not op["op_type"].strip():
            raise ValueError("Missing operation type")


def run(db, products, operations, *, reset=False):
    if not re.fullmatch(r"lab_sales(?:_[a-z0-9]+)*", db.name):
        raise ValueError("Use a dedicated lab_sales database")
    validate(products, operations)
    pipeline = read_json(HERE / "pipeline_rating.json")
    allowed = {"$match", "$group", "$lookup", "$unwind", "$project", "$sort"}
    if not isinstance(pipeline, list) or not pipeline or not all(
        isinstance(s, dict) and len(s) == 1 and set(s) <= allowed for s in pipeline
    ):
        raise ValueError("Invalid pipeline")
    if reset:
        db.operations.delete_many({})
        db.products.delete_many({})
    for collection, rows in [(db.products, products), (db.operations, operations)]:
        for row in rows:
            collection.replace_one({"_id": row["_id"]}, row, upsert=True)
    return list(db.operations.aggregate(pipeline))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--input", type=Path, default=HERE / "examples")
    cli.add_argument("--reset", action="store_true", help="Clear both lab collections after validation")
    args = cli.parse_args()
    products = read_json(args.input / "products.json")
    operations = read_json(args.input / "operations.json")
    with MongoClient(os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017"),
                     serverSelectionTimeoutMS=5000) as client:
        database = client[os.getenv("MONGODB_DATABASE", "lab_sales")]
        print(json.dumps(run(database, products, operations, reset=args.reset),
                         ensure_ascii=False, indent=2))
