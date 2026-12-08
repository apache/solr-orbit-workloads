import csv
import os
import random

COLLECTION = "sonested"

# Every request leaves out the children of a question: they are documents of the collection and Solr would count them.
PARENTS_ONLY = "-_nest_path_:*"

# The block join takes the parents as one filter and the children as a query passed by reference. The parent filter of every
# request is the same, and the child query is the answers (`_nest_path_`) that match the clause.
PARENTS = "*:* -_nest_path_:*"


def _tag(tag):
    return 'tag:"%s"' % tag


class QueryParamSource:
    # We need to stick to the param source API
    # noinspection PyUnusedLocal
    def __init__(self, workload, params, **kwargs):
        self._params = params
        self.infinite = True
        # here we read the queries data file into arrays which we'll then later use randomly.
        self.tags = []
        self.dates = []
        # be predictably random. The seed has been chosen by a fair dice roll. ;)
        random.seed(4)
        cwd = os.path.dirname(__file__)
        with open(os.path.join(cwd, "queries.csv"), "r") as ins:
            csvreader = csv.reader(ins)
            for row in csvreader:
                self.tags.append(row[0])
                self.dates.append(row[1])

    # We need to stick to the param source API
    # noinspection PyUnusedLocal
    def partition(self, partition_index, total_partitions):
        return self

    def _result(self, body):
        result = {"collection": COLLECTION, "body": body}
        if "cache" in self._params:
            result["cache"] = self._params["cache"]
        return result


class SortedTermQueryParamSource(QueryParamSource):
    def params(self):
        # the questions with the tag, by the date of their latest answer, newest first
        return self._result({
            "query": _tag(random.choice(self.tags)),
            "filter": [PARENTS_ONLY],
            "sort": "childfield(date,$bjq) desc",
            "params": {
                "pw": PARENTS,
                "bjq": "{!parent which=$pw score=max v='_nest_path_:\"/answers\"'}",
            },
        })


class TermQueryParamSource(QueryParamSource):
    def params(self):
        return self._result({"query": _tag(random.choice(self.tags)), "filter": [PARENTS_ONLY]})


class NestedQueryParamSource(QueryParamSource):
    def _body(self, tag, date):
        return {
            "query": "+(%s) +({!parent which=$pw v=$nq0})" % _tag(tag),
            "filter": [PARENTS_ONLY],
            "params": {
                "nq0": '_nest_path_:"/answers" AND (date:[* TO %s])' % date,
                "pw": PARENTS,
            },
        }

    def params(self):
        # the tag and the date are drawn in this order, as the same two draws are in the original
        tag = random.choice(self.tags)
        date = random.choice(self.dates)
        return self._result(self._body(tag, date))


class NestedQueryParamSourceWithInnerHits(NestedQueryParamSource):
    def params(self):
        tag = random.choice(self.tags)
        date = random.choice(self.dates)
        body = self._body(tag, date)
        body["limit"] = self._params["size"]
        # the answers that matched come back under `answers`, beside the question's own fields
        body["fields"] = "*,[child childFilter=$nq0 limit=%d]" % self._params["inner_hits_size"]
        return self._result(body)


def register(registry):
    registry.register_param_source("nested-query-source", NestedQueryParamSource)
    registry.register_param_source("nested-query-source-with-inner-hits", NestedQueryParamSourceWithInnerHits)
    registry.register_param_source("term-query-source", TermQueryParamSource)
    registry.register_param_source("sorted-term-query-source", SortedTermQueryParamSource)
