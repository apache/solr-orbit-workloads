#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
#
# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements. See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License. You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Download the WANDS data set and write the corpus and the query file of this workload.

usage: prepare.py [CORPUS_DIR]     (default: ~/.solr-orbit/benchmarks/data/wands)

Writes CORPUS_DIR/documents.json and documents-1k.json (test mode), and ../queries.json next to the workload.
The corpus carries an action line with the product id before each document: without it Solr Orbit would
replace the id with a hash that differs from run to run.
"""
import collections
import csv
import io
import json
import os
import sys
import urllib.request

COMMIT = "3b74dcf4ba29ab8ff3e6a50b5b09fc627cb882b5"
BASE = f"https://raw.githubusercontent.com/wayfair/WANDS/{COMMIT}/dataset/"


def rows(name):
    csv.field_size_limit(10**9)
    with urllib.request.urlopen(BASE + name, timeout=300) as response:
        yield from csv.DictReader(io.TextIOWrapper(response, encoding="utf-8", newline=""), delimiter="\t")


def document(product):
    path = [part.strip() for part in (product["category hierarchy"] or "").split("/") if part.strip()]
    doc = {"id": product["product_id"], "name": product["product_name"], "description": product["product_description"],
           "product_class": product["product_class"], "category": path,
           "feature": [x.strip() for x in (product["product_features"] or "").split("|") if x.strip()][:100]}
    for field in ("rating_count", "review_count"):
        if product[field]:
            doc[field] = int(float(product[field]))
    if product["average_rating"]:
        doc["average_rating"] = float(product["average_rating"])
    return doc


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.solr-orbit/benchmarks/data/wands")
    os.makedirs(target, exist_ok=True)
    documents = [document(p) for p in rows("product.csv")]
    for name, part in (("documents.json", documents), ("documents-1k.json", documents[:1000])):
        path = os.path.join(target, name)
        # written under another name and renamed at the end, so that an interrupted run leaves no short corpus
        with open(path + ".tmp", "w", encoding="utf-8") as out:
            for d in part:
                out.write(json.dumps({"index": {"_id": d["id"]}}) + "\n")
                out.write(json.dumps(d, ensure_ascii=False) + "\n")
        os.replace(path + ".tmp", path)
        print(f"{path}: {len(part)} documents, {os.path.getsize(path)} bytes")

    # the class that most of the exactly matching products of a query belong to, from the WANDS judgements
    class_of = {d["id"]: d["product_class"] for d in documents}
    exact = collections.defaultdict(collections.Counter)
    for row in rows("label.csv"):
        if row["label"] == "Exact" and class_of.get(row["product_id"]):
            exact[row["query_id"]][class_of[row["product_id"]]] += 1
    queries = []
    for number, row in enumerate(rows("query.csv")):
        query = {"q": row["query"].replace('"', " ").strip()}
        # every second query is a search inside a product class, as after a click on a category
        if number % 2 == 0 and exact[row["query_id"]]:
            query["class"] = exact[row["query_id"]].most_common(1)[0][0]
        queries.append(query)
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "queries.json")
    with open(path, "w", encoding="utf-8") as out:
        json.dump(queries, out, indent=2, ensure_ascii=False)
        out.write("\n")
    print(f"{path}: {len(queries)} queries")


if __name__ == "__main__":
    main()
