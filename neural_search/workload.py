# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements. See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License. You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import bz2
import json
import os
import random
import re
import urllib.request

script_dir = os.path.dirname(os.path.realpath(__file__))
DATASET = "quora"


def _query_texts():
    """The texts of the queries of the corpus, downloaded once next to this file (workload_queries.json says from where)."""
    path = os.path.join(script_dir, "queries.json")
    if not os.path.exists(path):
        with open(os.path.join(script_dir, "workload_queries.json"), "r") as f:
            source = next(item for item in json.load(f) if item["name"] == DATASET)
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
        # with variable-queries above 0 each request asks one of the queries of the corpus; with 0 it asks the one the operation holds
        self._texts = _query_texts() if params.get("variable-queries", 0) > 0 else []

    # We need to stick to the param source API
    # noinspection PyUnusedLocal
    def partition(self, partition_index, total_partitions):
        return self

    def params(self):
        body = dict(self._params["body"])
        if self._texts and "knnq" in body.get("params", {}):
            # the nested form holds the vector query in a parameter of its own: {!knn_text_to_vector ...}text
            local_params = body["params"]["knnq"].partition("}")[0]
            body["params"] = dict(body["params"], knnq=local_params + "}" + random.choice(self._texts))
        elif self._texts:
            # the query is _query_:"{!knn_text_to_vector ...}text": keep the local parameters, replace the text
            local_params = body["query"].partition("}")[0]
            text = random.choice(self._texts).replace("\\", "\\\\").replace('"', '\\"')
            body["query"] = local_params + "}" + text + '"'
        result = {"collection": self._params["collection"], "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


_SPECIAL = set('+-&|!(){}[]^"~*?:\\/')


def _escape(term):
    """A term of the query as the Lucene syntax reads it literally."""
    return "".join("\\" + ch if ch in _SPECIAL else ch for ch in term)


class HybridQueryParamSource(QueryParamSource):
    """The hybrid request holds two queries, a match on the text and a knn_text_to_vector on the same text; each request asks one text."""

    def params(self):
        body = json.loads(json.dumps(self._params["body"]))
        if self._texts:
            text = random.choice(self._texts)
            queries = body["queries"]
            queries["q0"]["lucene"]["query"] = "text:(%s)" % " ".join(_escape(term) for term in text.split())
            queries["q1"] = queries["q1"].partition("}")[0] + "}" + text
        result = {"collection": self._params["collection"], "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


class HybridBoolQueryParamSource(QueryParamSource):
    """A plain bool of two clauses, a match on the text and a knn_text_to_vector on the same text; each request asks one text."""

    def params(self):
        body = json.loads(json.dumps(self._params["body"]))
        if self._texts:
            text = random.choice(self._texts)
            # the request is one query string: `(text:(words) _query_:"{!knn_text_to_vector ...}text")`; the local parameters are kept
            local_params = re.search(r'_query_:"(\{![^}]*\})', body["query"]).group(1)
            words = " ".join(_escape(term) for term in text.split())
            body["query"] = '(text:(%s) _query_:"%s%s")' % (words, local_params, text.replace("\\", "\\\\").replace('"', '\\"'))
        result = {"collection": self._params["collection"], "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


def _auto_fuzziness(term):
    """fuzziness AUTO: no edits up to two characters, one up to five, two beyond."""
    return 0 if len(term) <= 2 else 1 if len(term) <= 5 else 2


class HybridComplexQueryParamSource(QueryParamSource):
    """
    Five queries to merge, as the OpenSearch workload asks them: the text as a phrase (slop 2, boost 3), its words of more than two
    letters as a fuzzy match (AUTO, boost 2), the nearest vectors, and the first two pairs of words as phrases (slop 1, boost 1.5).
    """

    def params(self):
        if "sample" in self._params:
            return HybridComplexAggsQueryParamSource.params(self)  # the same name serves the operation with aggregations, which samples
        body = json.loads(json.dumps(self._params["body"]))
        if self._texts:
            text = random.choice(self._texts)
            tokens = re.sub(r"[^a-zA-Z0-9\s]", "", text.lower()).split()
            important = [word for word in dict.fromkeys(tokens) if len(word) > 2]
            queries = body["queries"]
            queries["q0"]["lucene"]["query"] = 'text:"%s"~2^3.0' % text.replace("\\", "\\\\").replace('"', '\\"')
            queries["q1"]["lucene"]["query"] = "text:(%s)^2.0" % " ".join(
                "%s~%d" % (_escape(term), _auto_fuzziness(term)) if _auto_fuzziness(term) else _escape(term) for term in important)
            queries["q2"] = queries["q2"].partition("}")[0] + "}" + text
            names = ["q0", "q1", "q2"]
            for number, i in enumerate(range(min(2, max(len(tokens) - 1, 0))), start=3):
                queries["q%d" % number] = {"lucene": {"query": 'text:"%s %s"~1^1.5' % (tokens[i], tokens[i + 1])}}
                names.append("q%d" % number)
            body["params"]["combiner.query"] = names
        result = {"collection": self._params["collection"], "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


class HybridComplexAggsQueryParamSource(QueryParamSource):
    """
    The three lists of the hybrid request (the text as a phrase with slop 2, its words as a fuzzy match, the nearest vectors) pick
    the sample, and the same three, without their boosts, are the domain of the two `filters` counts, which are not sampled.
    A request that asks a query of the corpus keeps the words of more than two letters in the fuzzy list, as upstream does.
    """

    def params(self):
        body = json.loads(json.dumps(self._params["body"]))
        sample = json.loads(json.dumps(self._params["sample"]))
        if self._texts:
            text = random.choice(self._texts)
            tokens = re.sub(r"[^a-zA-Z0-9\s]", "", text.lower()).split()
            important = [word for word in dict.fromkeys(tokens) if len(word) > 2]
            fuzzy = " ".join("%s~%d" % (_escape(term), _auto_fuzziness(term)) if _auto_fuzziness(term) else _escape(term) for term in important)
            phrase = text.replace("\\", "\\\\").replace('"', '\\"')
            queries = sample["request"]["queries"]
            queries["q0"]["lucene"]["query"] = 'text:"%s"~2^3.0' % phrase
            queries["q1"]["lucene"]["query"] = "text:(%s)^2.0" % fuzzy
            queries["q2"] = queries["q2"].partition("}")[0] + "}" + text
            body["params"]["d0"] = '{!lucene}text:"%s"~2' % phrase
            body["params"]["d1"] = "{!lucene}text:(%s)" % fuzzy
            body["params"]["d2"] = body["params"]["d2"].partition("}")[0] + "}" + text
        result = {"collection": self._params["collection"], "sample": sample, "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


def register(registry):
    registry.register_param_source("neural-search-source", QueryParamSource)
    registry.register_param_source("neural-hybrid-search-source", HybridQueryParamSource)
    registry.register_param_source("neural-hybrid-search-complex-source", HybridComplexQueryParamSource)
    registry.register_param_source("neural-hybrid-search-bool-source", HybridBoolQueryParamSource)
