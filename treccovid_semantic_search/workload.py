# SPDX-License-Identifier: Apache-2.0
#
# The OpenSearch Contributors require contributions made to
# this file be licensed under the Apache-2.0 license or a
# compatible open source license.
# Modifications Copyright OpenSearch Contributors. See
# GitHub history for details.
# Licensed to Elasticsearch B.V. under one or more contributor
# license agreements. See the NOTICE file distributed with
# this work for additional information regarding copyright
# ownership. Elasticsearch B.V. licenses this file to you under
# the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
#

import bz2
import json
import os
import random
import urllib.request

script_dir = os.path.dirname(os.path.realpath(__file__))
COLLECTION = "treccovid"


def _query_texts():
    """The texts of the 50 queries of the corpus, downloaded once next to this file (workload_queries.json says from where)."""
    path = os.path.join(script_dir, "queries.json")
    if not os.path.exists(path):
        with open(os.path.join(script_dir, "workload_queries.json"), "r") as f:
            source = json.load(f)
        with urllib.request.urlopen(source["base-url"] + "/" + source["source-file"]) as response:
            data = bz2.decompress(response.read())
        with open(path, "wb") as f:
            f.write(data)
    with open(path, "r") as f:
        return [json.loads(line)["text"] for line in f.read().splitlines() if line]


class QueryParamSource:
    # We need to stick to the param source API
    # noinspection PyUnusedLocal
    def __init__(self, workload, params, **kwargs):
        self._params = params
        self.infinite = True
        # with num-variable-queries above 0 each request asks one of the 50 queries of the corpus; with 0 it asks the one the operation holds
        self._texts = _query_texts() if params.get("num-variable-queries", 0) > 0 else []

    # We need to stick to the param source API
    # noinspection PyUnusedLocal
    def partition(self, partition_index, total_partitions):
        return self

    def params(self):
        body = dict(self._params["body"])
        if self._texts:
            # the query is _query_:"{!knn_text_to_vector ...}text": keep the local parameters, replace the text
            local_params = body["query"].partition("}")[0]
            text = random.choice(self._texts).replace("\\", "\\\\").replace('"', '\\"')
            body["query"] = local_params + "}" + text + '"'
        result = {"collection": COLLECTION, "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


def register(registry):
    registry.register_param_source("semantic-search-source", QueryParamSource)
