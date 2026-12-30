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
"""Write the corpus of this workload from the first rows of the TextBench OpenTelemetry logs.

usage: prepare.py [--rows N] [CORPUS_DIR]

N is 10000000 by default, CORPUS_DIR is ~/.solr-orbit/benchmarks/data/searchbench. The source file has
one billion rows. Another N needs the workload parameter document_count=N.

Needs pyarrow and requests. Reads only the row groups it needs over HTTP, not the whole file.
Writes CORPUS_DIR/documents.json and documents-1k.json (test mode).
"""
import argparse
import io
import json
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
import requests

SOURCE = "https://public-pme.s3.eu-west-3.amazonaws.com/text_bench/part_000.parquet"
ROWS = 10_000_000
COLUMNS = ["Timestamp", "TraceId", "ServiceName", "SeverityText", "SeverityNumber", "Body", "ScopeName"]


class HttpFile(io.RawIOBase):
    """A read-only file over HTTP range requests."""

    def __init__(self, url):
        self.url, self.pos, self.session = url, 0, requests.Session()
        head = self.session.head(url, timeout=60)
        head.raise_for_status()
        self.size = int(head.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = offset + (0, self.pos, self.size)[whence]
        return self.pos

    def read(self, size=-1):
        end = self.size if size < 0 else min(self.pos + size, self.size)
        if end <= self.pos:
            return b""
        for attempt in range(5):
            try:
                reply = self.session.get(self.url, headers={"Range": f"bytes={self.pos}-{end - 1}"}, timeout=300)
                reply.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
        self.pos = end
        return reply.content


def documents(rows):
    source = pq.ParquetFile(HttpFile(SOURCE))
    number = 0
    for batch in source.iter_batches(batch_size=10_000, columns=COLUMNS):
        nanos = batch.column("Timestamp").cast(pa.int64()).to_pylist()
        # Timestamp is left out here: pyarrow cannot turn nanoseconds into a datetime without pandas
        for n, row in zip(nanos, batch.select(COLUMNS[1:]).to_pylist()):
            if number == rows:
                return
            # the id keeps identical log lines apart: Solr Orbit derives the key from the whole document
            doc = {"id": str(number), "Timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(n // 10**9))
                   + ".%03dZ" % (n // 10**6 % 1000)}
            doc.update((k, v) for k, v in row.items()
                       if v is not None and not (k == "TraceId" and v == ""))
            number += 1
            yield doc


def main():
    parser = argparse.ArgumentParser(description="Write the corpus of the searchbench workload.")
    parser.add_argument("--rows", type=int, default=ROWS)
    parser.add_argument("target", nargs="?", default=os.path.expanduser("~/.solr-orbit/benchmarks/data/searchbench"))
    args = parser.parse_args()
    target = args.target
    os.makedirs(target, exist_ok=True)
    full, head = os.path.join(target, "documents.json"), os.path.join(target, "documents-1k.json")
    count = 0
    # written under other names and renamed at the end, so that an interrupted download leaves no short corpus
    with open(full + ".tmp", "w", encoding="utf-8") as out, open(head + ".tmp", "w", encoding="utf-8") as first:
        for doc in documents(args.rows):
            line = json.dumps(doc, ensure_ascii=False) + "\n"
            out.write(line)
            if count < 1000:
                first.write(line)
            count += 1
    os.replace(full + ".tmp", full)
    os.replace(head + ".tmp", head)
    for path, n in ((full, count), (head, min(count, 1000))):
        print(f"{path}: {n} documents, {os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
