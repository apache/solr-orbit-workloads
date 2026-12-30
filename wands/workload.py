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
"""Search operations of the WANDS workload: each call takes one of the real queries in queries.json."""
import json
import os
import random

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "queries.json"), encoding="utf-8") as f:
    QUERIES = json.load(f)

FIELDS = "name^4 class_text^3 category_text^2 description"
POPULARITY = "sum(1,product(div(def(average_rating,0),5),log(sum(def(rating_count,0),1))))"
FACETS = {
    "classes": {"type": "terms", "field": "product_class", "limit": 10, "refine": True,
                "domain": {"excludeTags": "CLASS"}},
    # "edge" counts a rating of exactly 5 in the last bucket
    "rating": {"type": "range", "field": "average_rating", "start": 0, "end": 5, "gap": 1,
               "include": ["lower", "edge"]},
    "reviews": "avg(review_count)",
}


def _class_filter(query):
    return ["{!term f=product_class tag=CLASS}" + query["class"]] if "class" in query else []


def name_search(query):
    """edismax on the product name only."""
    return {"query": {"edismax": {"qf": "name", "query": query["q"]}}}


def shop_search(query):
    """edismax over several fields with minimum match, a phrase boost, a popularity boost and facets."""
    edismax = {"qf": FIELDS, "pf": "name^10", "mm": "2<75%", "tie": 0.1, "boost": POPULARITY, "query": query["q"]}
    highlight = {"hl": "true", "hl.fl": "name,description"}
    return {"query": {"edismax": edismax}, "filter": _class_filter(query), "facet": FACETS, "params": highlight}


def nested_search(query):
    """A boolean query over three edismax clauses, with OR, negative and tagged filters."""
    params = {
        "qq": query["q"],
        "text": "{!edismax qf='" + FIELDS + "' mm='2<75%' v=$qq}",
        "phrase": "{!edismax qf='name description' pf='name^8 description^2' mm=100% v=$qq}",
        "inclass": "{!edismax qf='class_text^2 category_text^2' mm=1 v=$qq}",
        "rated": "{!frange l=3}def(average_rating,0)",
        "unrated": "{!frange u=0}def(average_rating,0)",
    }
    filters = ["{!bool should=$rated should=$unrated}", "-{!term f=category v='School Furniture and Supplies'}"] + _class_filter(query)
    return {"params": params, "query": "{!bool must=$text should=$phrase should=$inclass}", "filter": filters,
            "facet": FACETS}


def function_search(query):
    """Ranking mostly by functions: text score, reviews, rating and a class match."""
    rank = ("product(query($text),sum(1,log(sum(def(review_count,0),1))),if(gt(def(average_rating,0),4),1.3,1),"
            "if(exists(query($inclass)),2,1),sum(1,recip(sum(def(rating_count,0),1),1,-100,200)))")
    params = {"qq": query["q"], "text": "{!edismax qf='" + FIELDS + "' mm='2<75%' v=$qq}",
              "inclass": "{!edismax qf='class_text' v=$qq}"}
    return {"params": params, "query": "{!func}" + rank, "filter": ["{!frange l=0 incl=false cache=false}query($text)"],
            "sort": "score desc, review_count desc", "facet": {"rating": FACETS["rating"]}}


def _misspell(text):
    """The query as a shopper might mistype it, in its longest words first."""
    words = text.split()
    order = sorted(range(len(words)), key=lambda n: -len(words[n]))
    for i in order:
        word = words[i]
        # swap the second and third letters
        if len(word) > 3 and word[1] != word[2]:
            words[i] = word[0] + word[2] + word[1] + word[3:]
            return " ".join(words)
    # no word where a swap changes anything: double the second letter of the longest one
    words[order[0]] = words[order[0]][:2] + words[order[0]][1:]
    return " ".join(words)


def spellcheck_search(query):
    """A mistyped query with spelling suggestions and collations, as a shop offers "did you mean"."""
    typed = _misspell(query["q"])
    params = {"spellcheck": "true", "spellcheck.q": typed, "spellcheck.count": 5, "spellcheck.collate": "true",
              "spellcheck.maxCollations": 3, "spellcheck.maxCollationTries": 5}
    # the text goes in the q parameter, not in a JSON query: collations are tested by rewriting q
    params.update({"q": typed, "defType": "edismax", "qf": FIELDS, "mm": "100%"})
    return {"params": params}


def suggest(query):
    """Type-ahead: product names for the first letters of a query."""
    params = {"suggest": "true", "suggest.dictionary": "products", "suggest.q": query["q"][:4], "suggest.count": 8}
    return {"query": "*:*", "limit": 0, "params": params}


def _param_source(name, build):
    # seeded with the operation's name, so that every run sends the same queries in the same order
    choice = random.Random(name).choice

    def source(workload, params, **kwargs):
        body = build(choice(QUERIES))
        body.setdefault("limit", params.get("rows", 10))
        return {"collection": "wands", "body": body}

    return source


def register(registry):
    for name, build in (("name-search", name_search), ("shop-search", shop_search),
                        ("nested-search", nested_search), ("function-search", function_search),
                        ("spellcheck-search", spellcheck_search), ("suggest", suggest)):
        registry.register_param_source("wands-" + name, _param_source(name, build))
