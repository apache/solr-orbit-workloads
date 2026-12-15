# SPDX-License-Identifier: Apache-2.0
#
# The OpenSearch Contributors require contributions made to
# this file be licensed under the Apache-2.0 license or a
# compatible open source license.
"""Vector search for Solr: load a vector data set and search it, with recall against the data set's true neighbors.

OpenSearch Benchmark implements ``bulk-vector-data-set`` and ``vector-search`` in its core. Solr Orbit has neither, so the
two operation types are served from here: a parameter source that reads the data set (HDF5 or Big-ANN, through
``solrorbit.utils.dataset``) and a runner each. The operations of the workload keep the names and parameters they have upstream.
"""

import asyncio
import copy
import json
import logging
import time
import uuid
from urllib.parse import urlencode

import numpy as np
import pysolr
from solrorbit import exceptions
from solrorbit.utils.dataset import Context, get_data_set
from solrorbit.utils.parse import parse_int_parameter, parse_string_parameter
from solrorbit.worker_coordinator.runner import (
    Runner,
    _get_collection,
    _run_in_executor,
)
from solrorbit.workload.params import ParamSource

from . import query_profile as qp
from .shape_scheduler import ShapeScheduler

LOGGER = logging.getLogger(__name__)


def _collection(params):
    # the operations name the collection "index" upstream
    name = params.get("collection") or params.get("index")
    if not name:
        raise exceptions.DataError("Operation parameter 'collection' (upstream 'index') is missing.")
    return name


# OpenSearch's default of the k-NN setting ``knn.algo_param.ef_search``: a search that is not given one looks at this many vectors
DEFAULT_EF_SEARCH = 100


def _ef_search(params):
    """OpenSearch's ``ef_search`` (the vectors a search looks at, never fewer than ``k``); its default of 100 when it is not given."""
    if not params.get("ef_search"):
        return DEFAULT_EF_SEARCH
    ef_search = parse_int_parameter("ef_search", params)
    if ef_search < 1:
        raise exceptions.ConfigurationError(f"'ef_search' must be at least 1, got {ef_search}.")
    return ef_search


def _ef_search_scale(k, ef_search):
    """The local parameter that makes a ``{!knn topK=k}`` look at ``ef_search`` vectors: Solr's breadth is the factor times ``topK``."""
    return f" efSearchScaleFactor={max(1.0, ef_search / k)}" if ef_search else ""


class _VectorDataSetParamSource(ParamSource):
    """Reads vectors from a data set and splits them across the clients of a task, as OpenSearch Benchmark's does."""

    def __init__(self, workload, params, context, **kwargs):
        super().__init__(workload, params, **kwargs)
        self.field_name = parse_string_parameter("field", params)
        self.context = context
        self.data_set_format = parse_string_parameter("data_set_format", params)
        self.data_set_path = parse_string_parameter("data_set_path", params, "")
        self.data_set_corpus = parse_string_parameter("data_set_corpus", params, "")
        if bool(self.data_set_path) == bool(self.data_set_corpus):
            raise exceptions.ConfigurationError(
                "Give either 'data_set_path' or 'data_set_corpus' to a vector operation, and not both "
                f"(path {self.data_set_path!r}, corpus {self.data_set_corpus!r}).")
        # the loader downloads and unpacks only the corpora a parameter source names here
        self.corpora = self._extract_corpora(self.data_set_corpus, self.data_set_format)
        self.total_num_vectors = parse_int_parameter("num_vectors", params, -1)
        self.num_vectors = 0
        self.total = 1
        self.current = 0
        self.offset = 0
        self.task_progress = (0, "%")
        self.data_set = None

    @property
    def infinite(self):
        return False

    def percent_completed(self):
        return self.task_progress[0]

    def _extract_corpora(self, corpus_name, source_format):
        if not corpus_name:
            return []
        for corpus in self.workload.corpora:
            if corpus.name == corpus_name:
                filtered = corpus.filter(source_format=source_format)
                if filtered and filtered.number_of_documents(source_format=source_format) > 0:
                    return [filtered]
        raise exceptions.ConfigurationError(
            f"The corpus [{corpus_name}] is not one of the corpora {[c.name for c in self.workload.corpora]}.")

    def _corpus_file(self, corpus_name, source_format):
        for corpus in self.workload.corpora:
            if corpus.name != corpus_name:
                continue
            files = [d.document_file for d in corpus.filter(source_format=source_format).documents]
            if len(files) != 1:
                raise exceptions.ConfigurationError(
                    f"Corpus [{corpus_name}] must hold one {source_format} file for a vector operation, found {files}.")
            return files[0]
        raise exceptions.ConfigurationError(
            f"The corpus [{corpus_name}] is not one of the corpora {[c.name for c in self.workload.corpora]}.")

    def partition(self, partition_index, total_partitions):
        if self.data_set_corpus and not self.data_set_path:
            self.data_set_path = self._corpus_file(self.data_set_corpus, self.data_set_format)
        if self.data_set is None:
            self.data_set = get_data_set(self.data_set_format, self.data_set_path, self.context)
        if self.total_num_vectors < 0 or self.total_num_vectors > self.data_set.size():
            self.total_num_vectors = self.data_set.size()
        self.total = self.total_num_vectors

        part = copy.copy(self)
        per_partition = int(self.total_num_vectors / total_partitions)
        part.offset = partition_index * per_partition
        part.num_vectors = per_partition
        if self.total_num_vectors % total_partitions != 0 and partition_index == total_partitions - 1:
            part.num_vectors += self.total_num_vectors - per_partition * total_partitions
        # every client reads through its own handle
        part.data_set = get_data_set(self.data_set_format, self.data_set_path, self.context)
        part.data_set.seek(part.offset)
        part.current = part.offset
        return part


class BulkVectorsParamSource(_VectorDataSetParamSource):
    """``bulk-vector-data-set``: batches of ``bulk_size`` documents ``{id, <field>: vector}``, the id being the vector's row."""

    def __init__(self, workload, params, **kwargs):
        super().__init__(workload, params, Context.INDEX, **kwargs)
        self.bulk_size = parse_int_parameter("bulk_size", params)
        self.collection = _collection(params)
        self.nested = "." in self.field_name
        if self.nested and len(self.field_name.split(".")) != 2:
            raise exceptions.ConfigurationError(
                f"Field [{self.field_name}] is nested more than one level deep; only one level (outer.inner) is ported to Solr.")
        # the names of the attributes of the data set's ``attributes`` key, in the order of its columns
        self.filter_attributes = list(params.get("filter_attributes") or [])
        if self.nested and self.filter_attributes:
            raise exceptions.ConfigurationError("Attributes on a nested vector field are not ported to Solr.")
        self.attributes_data_set = None
        self.parents = None

    def partition(self, partition_index, total_partitions):
        part = super().partition(partition_index, total_partitions)
        if self.filter_attributes:
            part.attributes_data_set = get_data_set(self.data_set_format, self.data_set_path, Context.ATTRIBUTES)
            part.attributes_data_set.seek(part.offset)
        if self.nested:
            if self.parents is None:
                # the parent of every vector, in the order of the vectors: one document per parent holds all of its vectors
                self.parents = get_data_set(self.data_set_format, self.data_set_path, Context.PARENTS).read(self.total)
            part.parents = self.parents
            # a client starts and ends where a parent does, so no parent is split between two clients
            end = part.offset + part.num_vectors
            part.offset = self._parent_start(part.offset)
            end = self.total if end >= self.total else self._parent_start(end)
            part.num_vectors = max(0, end - part.offset)
            part.data_set.seek(part.offset)
            part.current = part.offset
        return part

    def _parent_start(self, index):
        """The first position at or after ``index`` where a new parent starts."""
        while 0 < index < len(self.parents) and self.parents[index] == self.parents[index - 1]:
            index += 1
        return min(index, len(self.parents))

    def params(self):
        remaining = self.num_vectors + self.offset - self.current
        if remaining <= 0:
            raise StopIteration
        count = min(self.bulk_size, remaining)
        if self.nested:
            # the batch ends where a parent does, so that a parent is sent whole
            while count < remaining and self.parents[self.current + count] == self.parents[self.current + count - 1]:
                count += 1
        vectors = self.data_set.read(count)
        if self.nested:
            outer, inner = self.field_name.split(".")
            documents = []
            for i, vector in enumerate(vectors):
                parent = int(self.parents[self.current + i])
                if not documents or documents[-1]["id"] != str(parent):
                    documents.append({"id": str(parent), outer: []})
                children = documents[-1][outer]
                children.append({"id": f"{parent}-{len(children)}", inner: vector.tolist()})
            self.current += count
            self.task_progress = (self.current / self.total, "%")
            return {"collection": self.collection, "documents": documents, "nested": True, "bulk-size": count}
        documents = [{"id": str(self.current + i), self.field_name: vector.tolist()} for i, vector in enumerate(vectors)]
        if self.filter_attributes:
            for document, row in zip(documents, self.attributes_data_set.read(count)):
                for name, value in zip(self.filter_attributes, row):
                    value = value.decode() if isinstance(value, bytes) else str(value)
                    # "None" is a document without the attribute
                    if value != "None":
                        document[name] = int(value) if value.lstrip("-").isdigit() else value
        self.current += len(documents)
        self.task_progress = (self.current / self.total, "%")
        return {"collection": self.collection, "documents": documents, "bulk-size": len(documents)}


class BulkVectorDataSet(Runner):
    """Sends the documents of ``BulkVectorsParamSource`` to Solr."""

    async def __call__(self, client, params):
        documents = params["documents"]
        errors = 0
        start = time.perf_counter()
        try:
            if params.get("nested"):
                # child documents go as JSON: pysolr writes a nested list of objects as one field value
                response = await _run_in_executor(
                    client.raw_request, "POST", f"/solr/{params['collection']}/update?commitWithin=1000", json.dumps(documents),
                    {"Content-Type": "application/json"})
                if response.status_code >= 400:
                    raise pysolr.SolrError(f"HTTP {response.status_code}: {response.text[:300]}")
            else:
                await _run_in_executor(client.add, params["collection"], documents, commit=False, commitWithin=1000)
        except pysolr.SolrError as exc:
            LOGGER.error("Bulk index error on a batch of %d vectors: %s", params.get("bulk-size", len(documents)), exc)
            errors = params.get("bulk-size", len(documents))
        weight = params.get("bulk-size", len(documents))
        return {
            "weight": weight - errors,
            "unit": "docs",
            "bulk-size": weight,
            "success": errors == 0,
            "error-count": errors,
            "took": time.perf_counter() - start,
        }

    def __repr__(self, *args, **kwargs):
        return "bulk-vector-data-set"


class VectorSearchParamSource(_VectorDataSetParamSource):
    """``vector-search``: a query vector from the data set, with the ids of its true neighbors for the recall."""

    def __init__(self, workload, params, **kwargs):
        super().__init__(workload, params, Context.QUERY, **kwargs)
        self.collection = _collection(params)
        self.k = parse_int_parameter("k", params) if "k" in params else None
        self.max_distance = params.get("max_distance")
        self.min_score = params.get("min_score")
        self.radial = self.max_distance is not None or self.min_score is not None
        self.radial_search_type = params.get("radial_search_type") or None
        if self.radial_search_type:
            if self.radial_search_type not in ("max_distance", "min_score"):
                raise exceptions.ConfigurationError("'radial_search_type' must be 'max_distance' or 'min_score'.")
            if self.k is None:
                raise exceptions.ConfigurationError("'k' must be given with 'radial_search_type'.")
            if self.radial:
                raise exceptions.ConfigurationError(
                    "'radial_search_type' (a threshold per query) cannot be combined with 'max_distance' or 'min_score'.")
        elif self.radial and self.k is not None:
            raise exceptions.ConfigurationError(
                "A vector-search takes 'k' or a radial threshold ('max_distance' or 'min_score'), not both.")
        if self.radial and self.max_distance is not None and self.min_score is not None:
            raise exceptions.ConfigurationError("Give 'max_distance' or 'min_score' to a radial vector-search, not both.")
        if self.k is None and not self.radial:
            raise exceptions.ConfigurationError("A vector-search needs 'k', or 'max_distance' or 'min_score'.")
        body = params.get("body")
        self.size = int(body["size"]) if isinstance(body, dict) and "size" in body else 10
        self.min_traverse = params.get("min_traverse")
        # the share of the vectors a filter keeps: the data set holds the true neighbors (and the thresholds) of each share under a key
        # with the share as its suffix ("neighbors_10pct")
        self.filter_percentage = params.get("filter_percentage") or None
        self.filter_type = params.get("filter_type") or None
        self.filter_query = None
        if self.filter_type or params.get("filter_body"):
            if self.filter_type not in FILTER_TYPES or not params.get("filter_body"):
                raise exceptions.ConfigurationError(
                    f"A filtered vector-search needs 'filter_body' and a 'filter_type' of {', '.join(FILTER_TYPES)}, "
                    f"got {self.filter_type!r}.")
            self.filter_query = lucene_filter(params["filter_body"])
        if self.filter_type == "script" and (self.radial or self.radial_search_type):
            raise exceptions.ConfigurationError("A 'script' filter is an exact search by k; it takes no radial threshold.")
        if params.get("oversample_factor"):
            raise exceptions.ConfigurationError("'oversample_factor' (rescoring) is not ported to Solr.")
        self.nested = "." in self.field_name
        if self.nested and len(self.field_name.split(".")) != 2:
            raise exceptions.ConfigurationError(
                f"Field [{self.field_name}] is nested more than one level deep; only one level (outer.inner) is ported to Solr.")
        if self.nested and self.filter_type == "script":
            raise exceptions.ConfigurationError("A 'script' filter is not supported with a nested vector field.")
        self.repetitions = parse_int_parameter("repetitions", params, 1)
        self.current_rep = 1
        self.neighbors_format = parse_string_parameter("neighbors_data_set_format", params, self.data_set_format)
        self.neighbors_path = params.get("neighbors_data_set_path") or ""
        self.neighbors_corpus = params.get("neighbors_data_set_corpus") or ""
        if self.neighbors_path and self.neighbors_corpus:
            raise exceptions.ConfigurationError("Give either 'neighbors_data_set_path' or 'neighbors_data_set_corpus'.")
        if self.neighbors_corpus and self.neighbors_corpus != self.data_set_corpus:
            self.corpora = self.corpora + self._extract_corpora(self.neighbors_corpus, self.neighbors_format)
        self.ef_search_scale_factor = params.get("ef_search_scale_factor")
        # OpenSearch's ef_search (the vectors a search looks at, at least k): Solr's search looks at the scale factor times topK
        self.ef_search = _ef_search(params)
        self.calculate_recall = params.get("calculate-recall", True)
        self.neighbors_data_set = None
        self.threshold_data_set = None

    def partition(self, partition_index, total_partitions):
        part = super().partition(partition_index, total_partitions)
        if self.neighbors_corpus and not self.neighbors_path:
            self.neighbors_path = self._corpus_file(self.neighbors_corpus, self.neighbors_format)
        if not self.neighbors_path:
            self.neighbors_path = self.data_set_path
        part.neighbors_path = self.neighbors_path
        suffix = f"_{self.filter_percentage}" if self.filter_percentage else ""
        part.neighbors_data_set = get_data_set(self.neighbors_format, self.neighbors_path, Context.NEIGHBORS)
        if self.radial:
            # the true neighbors of a threshold search are in their own key, as many per query as pass the threshold
            part.neighbors_data_set.context = "radial_neighbors" + suffix
        else:
            part.neighbors_data_set.context = "neighbors" + suffix
        part.neighbors_data_set.seek(part.offset)
        part.threshold_data_set = None
        if self.radial_search_type:
            # one threshold per query: the distance (or score) of the k-th true neighbor, in the key of the Lucene engine
            part.threshold_data_set = get_data_set(self.neighbors_format, self.neighbors_path, Context.NEIGHBORS)
            part.threshold_data_set.context = f"lucene_{self.radial_search_type}" + suffix
            part.threshold_data_set.seek(part.offset)
        return part

    def params(self):
        exhausted = self.current >= self.num_vectors + self.offset
        if exhausted and self.current_rep < self.repetitions:
            self.data_set.seek(self.offset)
            self.neighbors_data_set.seek(self.offset)
            if self.threshold_data_set:
                self.threshold_data_set.seek(self.offset)
            self.current = self.offset
            self.current_rep += 1
        elif exhausted:
            raise StopIteration
        vector = self.data_set.read(1)[0]
        neighbors = self.neighbors_data_set.read(1)[0]
        self.current += 1
        self.task_progress = (self.current / self.total, "%")
        inner_field = self.field_name.split(".")[-1]
        if self.radial or self.radial_search_type:
            result = {
                "collection": self.collection,
                "field": inner_field,
                "vector": json.dumps(vector.tolist()),
                "size": max(self.size, self.k) if self.k else self.size,
                "calculate-recall": self.calculate_recall,
            }
            if self.radial_search_type:
                # the k true neighbors, and the threshold that the k-th of them sets
                result["neighbors"] = [str(int(n)) for n in neighbors[: self.k]]
                result[self.radial_search_type] = float(self.threshold_data_set.read(1)[0][self.k - 1])
            else:
                result["neighbors"] = [str(int(n)) for n in neighbors if n >= 0]
                if self.max_distance is not None:
                    result["max_distance"] = float(self.max_distance)
                else:
                    result["min_score"] = float(self.min_score)
            if self.min_traverse is not None:
                result["min_traverse"] = float(self.min_traverse)
            if self.filter_query:
                # a radial search keeps what passes the threshold, so a filter shortens the answer whichever way it is applied
                result["filter"] = self.filter_query
            if self.nested:
                result["nested"] = True
            return result
        # a search by parent ignores efSearchScaleFactor in Solr, so its breadth is the topK of the children
        child_k = max(self.k, self.ef_search) if self.nested and self.ef_search else self.k
        knn = f"{{!knn f={inner_field} topK={child_k}"
        if not self.nested:
            if self.ef_search_scale_factor:
                knn += f" efSearchScaleFactor={self.ef_search_scale_factor}"
            else:
                knn += _ef_search_scale(self.k, self.ef_search)
        result = {
            "collection": self.collection,
            "k": self.k,
            "neighbors": [str(int(n)) for n in neighbors[: self.k]],
            "calculate-recall": self.calculate_recall,
        }
        request_params = {}
        if self.filter_type == "script":
            # the exact search of the documents that pass the filter, which OpenSearch asks of a script score
            result["query"] = "{!func}vectorSimilarity(" + inner_field + "," + json.dumps(vector.tolist()) + ")"
            result["filter"] = self.filter_query
            return result
        if self.filter_query and self.filter_type == "efficient":
            # the filter inside the search of the graph: k documents that pass it (of a nested field: the children that pass it)
            knn += " preFilter=$knn_filter"
            request_params["knn_filter"] = self.filter_query
        elif self.filter_query:
            # the k nearest first, the filter after: fewer than k documents when some of them do not pass it
            # (of a nested field: the filter is on the parents)
            knn += ' preFilter=""'
            result["filter"] = self.filter_query
        if self.nested:
            # the k nearest vectors, one per parent, and the parent documents they belong to
            request_params["children.q"] = knn + " childrenOf=$allParents}" + json.dumps(vector.tolist())
            request_params["allParents"] = "{!field f=_nest_path_ v='/'}"
            result["query"] = "{!parent which=$allParents score=max v=$children.q}"
        else:
            result["query"] = knn + "}" + json.dumps(vector.tolist())
        if request_params:
            result["request-params"] = request_params
        return result


# Random vectors in clusters (the ``random-vector-*`` procedures): no data set, the vectors are drawn as they are sent.
#
# Uniform random vectors are about equally far from each other in many dimensions, so a graph index has no neighbourhoods
# to navigate and its recall and latency say little about real embeddings. These are Gaussian clusters around fixed centers.
# The centers are drawn once from a fixed seed, so every client of a run, and every run, shares them.
_BLOB_CENTERS = {}


def _blob_centers(dims, num_centers, seed=42):
    key = (dims, num_centers, seed)
    if key not in _BLOB_CENTERS:
        _BLOB_CENTERS[key] = np.random.RandomState(seed).rand(num_centers, dims).astype("float32") * 100
    return _BLOB_CENTERS[key]


def _blobs(rng, count, centers, cluster_std):
    """``count`` vectors around ``centers``, shaped as ``sklearn.datasets.make_blobs(n_samples=count, centers=centers)`` does.

    ``count`` is split evenly over the centers, and the remainder goes to the *first* centers, so a batch smaller than the
    number of centers only ever draws from the first ``count`` of them, and a single vector always comes from center 0.
    """
    num_centers, dims = centers.shape
    per_center = [count // num_centers] * num_centers
    for i in range(count % num_centers):
        per_center[i] += 1
    vectors = np.empty((count, dims), dtype=np.float64)
    pos = 0
    for i, n in enumerate(per_center):
        if n:
            vectors[pos:pos + n] = rng.normal(loc=centers[i], scale=cluster_std, size=(n, dims))
            pos += n
    return vectors[rng.permutation(count)]


class _RandomVectorParamSource(ParamSource):
    def __init__(self, workload, params, **kwargs):
        super().__init__(workload, params, **kwargs)
        self.collection = params.get("collection_name") or params.get("index_name") or "target_index"
        self.field = params.get("field", "target_field")
        self.dims = parse_int_parameter("dims", params, 768)
        self.num_centers = parse_int_parameter("num_centers", params, 2000)
        self.cluster_std = float(params.get("cluster_std", 0.5))
        self.seed = params.get("seed")
        self.partition_index = 0
        self.centers = _blob_centers(self.dims, self.num_centers)
        self.rng = np.random.default_rng(self._seed_sequence())

    def _seed_sequence(self):
        # without a seed every client draws its own stream, as the upstream parameter sources do
        return None if self.seed is None else [int(self.seed), self.partition_index]

    def partition(self, partition_index, total_partitions):
        part = copy.copy(self)
        part.partition_index = partition_index
        part.rng = np.random.default_rng(part._seed_sequence())
        part.drawn = 0
        return part

    @property
    def infinite(self):
        return False


class RandomBulkParamSource(_RandomVectorParamSource):
    """``random-vector-bulk-param-source``: ``bulk-size`` documents ``{id, partition_id, <field>: vector}`` per call.

    The task's ``iterations`` end it. ``partition_id`` is a whole number from 0 to ``partitions`` inclusive, as upstream.
    """

    def __init__(self, workload, params, **kwargs):
        super().__init__(workload, params, **kwargs)
        self.bulk_size = parse_int_parameter("bulk-size", params, 100)
        self.partitions = parse_int_parameter("partitions", params, 1000)
        self.drawn = 0

    def params(self):
        vectors = _blobs(self.rng, self.bulk_size, self.centers, self.cluster_std)
        partition_ids = self.rng.integers(0, self.partitions + 1, size=self.bulk_size)
        lines = []
        for i in range(self.bulk_size):
            lines.append(json.dumps({
                "id": f"{self.partition_index}-{self.drawn + i}",
                "partition_id": int(partition_ids[i]),
                self.field: vectors[i].tolist(),
            }))
        self.drawn += self.bulk_size
        return {"collection": self.collection, "body": lines, "bulk-size": self.bulk_size, "unit": "docs"}


# keys of an OpenSearch request body that only choose which fields a hit returns; the {!knn} query returns its own
RETURNED_FIELD_KEYS = {"docvalue_fields", "stored_fields", "_source"}


class RandomSearchParamSource(_RandomVectorParamSource):
    """``random-vector-search-param-source``: a ``{!knn}`` query for a vector drawn from the same clusters."""

    def __init__(self, workload, params, **kwargs):
        body = params.get("body")
        if body and not (isinstance(body, dict) and set(body) <= RETURNED_FIELD_KEYS):
            raise exceptions.ConfigurationError(
                "A random-vector-search whose 'query_body' holds more than the fields a hit returns is not ported to Solr: it holds "
                f"OpenSearch request fields, and the query is {{!knn}}. Got {body!r}.")
        super().__init__(workload, params, **kwargs)
        self.k = parse_int_parameter("k", params, 100)
        self.ef_search = _ef_search(params)

    def params(self):
        vector = _blobs(self.rng, 1, self.centers, self.cluster_std)[0]
        query = f"{{!knn f={self.field} topK={self.k}{_ef_search_scale(self.k, self.ef_search)}}}" + json.dumps(vector.tolist())
        return {"collection": self.collection,
                "body": {"query": query, "limit": self.k, "fields": ["id"], "params": {"omitHeader": "true"}}}


DEFAULT_POOL_SIZE = 10000

# One pool per (file, key, size, seed) per worker process, shared by that process's clients.
_POOLS = {}
# One prod profile per (files, seed, exponent, space) per worker process, and its fixed-count query sets.
_PROFILES = {}
_PROD_POOLS = {}


def _pick_pool_indices(size, pool_size, seed):
    """Sorted, distinct row numbers of the pool; all rows when pool_size is < 0 or >= size."""
    if pool_size < 0 or pool_size >= size:
        return np.arange(size)
    return np.sort(np.random.default_rng(seed).choice(size, size=pool_size, replace=False))


def _read_rows(data_set, indices):
    """The rows at ``indices`` (sorted, distinct) of a data set."""
    data = getattr(data_set, "data", None)
    if data is not None and hasattr(data, "id"):       # h5py: one read of the sorted rows
        return np.asarray(data[:] if len(indices) == data_set.size() else data[indices])
    rows = []
    for i in indices:
        data_set.seek(int(i))
        rows.append(data_set.read(1)[0])
    return np.asarray(rows)


def _open_data_set(data_set_format, path, context):
    """The data set, or None when the file has no such key (a data set without test queries or neighbors)."""
    try:
        data_set = get_data_set(data_set_format, path, context)
        return data_set if data_set.size() > 0 else None
    except Exception:                                  # noqa: BLE001 - a missing key surfaces as different errors
        return None


def _load_prod(query_file, train_file, seed, exponent, space_type):
    """The prod profile for these files: topics from ``query_file``'s test key (filled from ``train_file``'s train key),
    d10 from its neighbors, else estimated on a sample of the indexed vectors. Each file is (format, path)."""
    key = (query_file, train_file, seed, exponent, space_type)
    if key in _PROFILES:
        return _PROFILES[key]
    rng = np.random.default_rng([seed, 5])
    test = _open_data_set(*query_file, Context.QUERY)
    train = _open_data_set(*train_file, Context.INDEX)
    topics, rows, source = [], np.array([], dtype=np.int64), []
    if test is not None:
        rows = np.sort(rng.choice(test.size(), size=min(qp.TOPICS, test.size()), replace=False))
        topics.append(_read_rows(test, rows))
        source.append("test")
    if len(rows) < qp.TOPICS and train is not None:
        fill = np.sort(rng.choice(train.size(), size=min(qp.TOPICS - len(rows), train.size()), replace=False))
        topics.append(_read_rows(train, fill))
        source.append("train")
    if not topics:
        raise exceptions.ConfigurationError(
            f"query_profile prod: no test queries in [{query_file[1]}] and no indexed vectors in [{train_file[1]}]")
    topics = np.concatenate(topics).astype(np.float32)

    d10, d10_source = None, None
    neighbors = _open_data_set(*query_file, Context.NEIGHBORS) if test is not None else None
    if neighbors is not None and train is not None and neighbors.size() == test.size():
        sel = rows[:qp.D10_QUERIES]
        tenth_ids = _read_rows(neighbors, sel)[:, 9].astype(np.int64)
        ok = (tenth_ids >= 0) & (tenth_ids < train.size())
        if ok.any():
            order = np.argsort(tenth_ids[ok])
            uniq, inv = np.unique(tenth_ids[ok][order], return_inverse=True)
            vec = _read_rows(train, uniq)[inv]
            tenth = np.empty_like(vec)
            tenth[order] = vec
            d10, d10_source = qp.d10_from_neighbors(topics[:len(sel)][ok], tenth), "neighbors"
    if d10 is None:
        if train is None:
            raise exceptions.ConfigurationError(
                f"query_profile prod: no neighbors in [{query_file[1]}] and no indexed vectors to estimate d10")
        sample = np.sort(rng.choice(train.size(), size=min(qp.D10_SAMPLE, train.size()), replace=False))
        d10, d10_source = qp.d10_estimate(topics[:qp.D10_QUERIES], _read_rows(train, sample)), "sample"
    prof = qp.Prod(topics, d10, seed, exponent, space_type)
    LOGGER.info("corpus-search query profile: %s", dict(prof.settings(), topic_source="+".join(source),
                                                       d10_source=d10_source, space_type=space_type))
    _PROFILES[key] = prof
    return prof


def _load_prod_pool(prof, count):
    """``count`` prod queries for a step without a time_period: the same for every client and run."""
    key = (id(prof), count)
    if key not in _PROD_POOLS:
        _PROD_POOLS[key] = prof.queries(np.random.default_rng([prof.seed, 0]), count)
    return _PROD_POOLS[key]


def _load_pool(data_set_format, path, context, pool_size, seed):
    key = (data_set_format, path, context, pool_size, seed)
    if key not in _POOLS:
        data_set = get_data_set(data_set_format, path, context)
        indices = _pick_pool_indices(data_set.size(), pool_size, seed)
        pool = _read_rows(data_set, indices)
        LOGGER.info("corpus-search pool: %d of %d vectors from [%s] (%s), seed %d, first rows %s",
                    len(pool), data_set.size(), path, context.name, seed, indices[:5].tolist())
        _POOLS[key] = pool
    return _POOLS[key]


class CorpusSampleVectorSearchParamSource(_VectorDataSetParamSource):
    """``vector-search`` whose queries are sampled from a data set, without recall (the ``corpus-search`` procedure).

    With no query data set (``data_set_path`` and ``data_set_corpus`` both blank) the queries come from the vectors that were
    indexed (the ``train`` key of ``corpus_data_set_*``); otherwise from the query data set's ``test`` key.

    * ``prod`` (default): up to 1,000 topics, popular ones far more often, each query nudged slightly (``query_profile.py``).
      Without a ``time_period`` the step sends ``num_vectors`` such queries split across the clients; with one, each client
      makes its own until the time is up.
    * ``uniform``: ``num_vectors`` vectors picked once, without replacement, with ``query_seed``; shuffled and split across the
      clients (shares differ by at most one) and sent ``repetitions`` times, or picked at random with replacement for the
      length of a ``time_period``.
    """

    def __init__(self, workload, params, **kwargs):
        params = dict(params)
        if isinstance(params.get("body"), dict) and "query" in params["body"]:
            raise exceptions.ConfigurationError(
                "A corpus-search whose 'query_body' holds a 'query' is not ported to Solr: the query is {!knn}.")
        self.has_query_set = bool(params.get("data_set_path") or params.get("data_set_corpus"))
        self.corpus = (params.get("corpus_data_set_format") or "hdf5", params.get("corpus_data_set_path") or "",
                       params.get("corpus_data_set_corpus") or "")
        context = Context.QUERY
        if not self.has_query_set:
            context = Context.INDEX
            params["data_set_format"], params["data_set_path"], params["data_set_corpus"] = self.corpus
            if not params["data_set_path"] and not params["data_set_corpus"]:
                raise exceptions.ConfigurationError(
                    "corpus-search needs a data set to sample queries from: set target_index_bulk_index_data_set_path or "
                    "_corpus (or query_data_set_path or _corpus).")
        if params.get("num_vectors") is None:
            params["num_vectors"] = DEFAULT_POOL_SIZE
        super().__init__(workload, params, context, **kwargs)
        self.collection = _collection(params)
        self.k = parse_int_parameter("k", params)
        self.ef_search = _ef_search(params)
        self.repetitions = parse_int_parameter("repetitions", params, 1)
        self.seed = parse_int_parameter("query_seed", params, 1)
        if self.seed < 0:
            raise exceptions.ConfigurationError(f"query_seed must be a whole number >= 0, got {self.seed}")
        self.timed = bool(params.get("timed", False))
        self.time_period = float(params.get("time_period") or 0)
        self.profile = str(params.get("query_profile") or qp.DEFAULT_PROFILE).lower()
        if self.profile not in qp.PROFILES:
            raise exceptions.ConfigurationError(
                f"query_profile must be one of {', '.join(qp.PROFILES)}, got {params.get('query_profile')!r}")
        try:
            self.exponent = qp.exponent(params.get("query_concentration"))
        except ValueError as exc:
            raise exceptions.ConfigurationError(str(exc))
        self.space_type = str(params.get("query_space_type") or "l2")
        if self.profile == "prod" and self.total_num_vectors < 0:
            raise exceptions.ConfigurationError(
                "num_vectors -1 (the whole data set) is for query_profile uniform; set a number of queries for prod")
        if self.profile == "prod" and self.has_query_set and self.corpus[2] and not self.corpus[1]:
            # the indexed vectors fill the topics and estimate d10: make the named corpus available too
            self.corpora = self.corpora + [c for c in self._extract_corpora(self.corpus[2], self.corpus[0])
                                           if c not in self.corpora]
        self._pool = self._prod = self._buf = self._t0 = self._rng = self._order = None
        self._pos = 0
        self.partition_index = 0
        self.current_rep = 1

    @property
    def infinite(self):
        return self.timed

    def partition(self, partition_index, total_partitions):
        if self.data_set_corpus and not self.data_set_path:
            self.data_set_path = self._corpus_file(self.data_set_corpus, self.data_set_format)
        prof = None
        if self.profile == "prod":
            train = (self.corpus[0], self.corpus[1])
            if not self.has_query_set:
                train = (self.data_set_format, self.data_set_path)    # the bulk data set: test and train keys
            elif not train[1] and self.corpus[2]:
                train = (self.corpus[0], self._corpus_file(self.corpus[2], self.corpus[0]))
            prof = _load_prod((self.data_set_format, self.data_set_path), train, self.seed, self.exponent, self.space_type)
            pool = None if self.timed else _load_prod_pool(prof, self.total_num_vectors)
        else:
            pool = _load_pool(self.data_set_format, self.data_set_path, self.context, self.total_num_vectors, self.seed)

        part = copy.copy(self)
        part._prod = prof
        part._buf = None
        part._t0 = None
        part.partition_index = partition_index
        part._pool = pool
        part._rng = np.random.default_rng([self.seed, partition_index + 1])
        part.current = 0
        part.current_rep = 1
        if not self.timed:
            order = np.random.default_rng([self.seed, 0]).permutation(len(pool))   # prod: already random
            # near-equal shares: the first len(pool) % total_partitions clients get one vector more
            base, extra = divmod(len(pool), total_partitions)
            start = partition_index * base + min(partition_index, extra)
            end = start + base + (1 if partition_index < extra else 0)
            part._order = order[start:end].copy()
            part._pos = 0
            part.total = len(part._order) * self.repetitions
        return part

    def _next_prod(self):
        """A timed step's next prod query: made in batches by this client, the batch's drift period from the time since the
        client's first query."""
        if not self._buf:
            now = time.monotonic()
            self._t0 = self._t0 or now
            epoch = qp.drift_epoch(now - self._t0, self.time_period)
            self._buf = list(self._prod.queries(self._rng, 64, epoch))
        return self._buf.pop(0)

    def _next_index(self):
        if self.timed:
            return int(self._rng.integers(len(self._pool)))
        if self._pos >= len(self._order):
            if self.current_rep >= self.repetitions or len(self._order) == 0:
                raise StopIteration
            self.current_rep += 1
            self._rng.shuffle(self._order)
            self._pos = 0
        i = int(self._order[self._pos])
        self._pos += 1
        return i

    def params(self):
        vector = self._next_prod() if (self.timed and self._prod is not None) else self._pool[self._next_index()]
        self.current += 1
        if not self.timed and self.total:
            self.task_progress = (self.current / self.total, "%")
        return {
            "collection": self.collection,
            "k": self.k,
            "query": f"{{!knn f={self.field_name} topK={self.k}{_ef_search_scale(self.k, self.ef_search)}}}"
                     + json.dumps(np.asarray(vector).tolist()),
            "calculate-recall": False,
        }


FILTER_TYPES = ("efficient", "post_filter", "boolean", "script")


def _lucene_value(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def lucene_filter(clause):
    """A Lucene query string for the filter of OpenSearch's query language: ``bool`` (``must``, ``filter``, ``should``, ``must_not``),
    ``term``, ``terms``, ``range`` and ``match_all``. Anything else is refused. A ``should`` next to a ``must`` or a ``filter`` is
    optional, as in OpenSearch, and so is left out."""
    if not isinstance(clause, dict) or len(clause) != 1:
        raise exceptions.ConfigurationError(f"A filter clause is an object with one query in it, got {clause!r}.")
    kind, body = next(iter(clause.items()))

    def listed(value):
        return value if isinstance(value, list) else [value]

    if kind == "match_all":
        return "*:*"
    if kind == "term":
        (field, value), = body.items()
        return f"{field}:{_lucene_value(value['value'] if isinstance(value, dict) else value)}"
    if kind == "terms":
        (field, values), = body.items()
        return f"{field}:(" + " OR ".join(_lucene_value(v) for v in values) + ")"
    if kind == "range":
        (field, bounds), = body.items()
        low = "[" if "gte" in bounds or "gt" not in bounds else "{"
        high = "]" if "lte" in bounds or "lt" not in bounds else "}"
        lower = bounds.get("gte", bounds.get("gt", "*"))
        upper = bounds.get("lte", bounds.get("lt", "*"))
        return f"{field}:{low}{lower} TO {upper}{high}"
    if kind == "bool":
        unknown = set(body) - {"must", "filter", "should", "must_not"}
        if unknown or not body:
            raise exceptions.ConfigurationError(f"A bool filter is not ported to Solr with {sorted(unknown) or 'no clause'}.")
        required = [lucene_filter(c) for key in ("must", "filter") for c in listed(body.get(key, []))]
        optional = [lucene_filter(c) for c in listed(body.get("should", []))]
        excluded = [lucene_filter(c) for c in listed(body.get("must_not", []))]
        parts = []
        if required:
            parts += [f"+({c})" for c in required]
        elif optional:
            parts.append("(" + " OR ".join(f"({c})" for c in optional) + ")")
            parts[-1] = "+" + parts[-1]
        parts += [f"-({c})" for c in excluded]
        if not required and not optional:
            parts.insert(0, "*:*")
        return " ".join(parts)
    raise exceptions.ConfigurationError(f"A filter with a {kind!r} query is not ported to Solr.")


def radial_recall(predictions, neighbors, top_1=False):
    """Share of the true neighbors (the documents within the threshold) among the predictions; 1 when there are none."""
    if not neighbors:
        return 1.0
    if top_1:
        return 1.0 if predictions and predictions[0] in set(neighbors) else 0.0
    return len(set(predictions) & set(neighbors)) / len(neighbors)


def topk_recall(predictions, neighbors, top_k):
    """OpenSearch Benchmark's recall: the share of the first ``top_k`` true neighbors found among the results.

    ``neighbors`` are strings. A "-1" closes the neighbors of a filtered data set (what follows is padding); OpenSearch
    Benchmark cuts two places before the first one, and so does this, so that the two engines' numbers can be compared."""
    count = min(top_k, len(neighbors))
    truth = neighbors[:count]
    if count and int(truth[-1]) == -1:
        first = next((i for i, n in enumerate(truth) if n == "-1"), count)
        truth = truth[: first - 2]
        if not truth:
            return 1.0
    found = sum(1.0 for i in range(min(count, len(predictions))) if predictions[i] in truth)
    return found / len(truth)


# A radial search is given a distance or a score. Solr's {!vectorSimilarity} takes a score of the field's similarity
# function, which is a different number from the distance for every space type, so a distance is translated first
# (the translation of a Lucene index of the k-NN plugin of OpenSearch: l2 "1/(1+d)", cosinesimil "(2-d)/2",
# innerproduct "d+1" for d > 0 and "1/(1-d)" otherwise, with d the inner product itself).
_SIMILARITY_TO_SPACE = {"euclidean": "l2", "cosine": "cosinesimil", "maximum_inner_product": "innerproduct"}


def distance_to_score(distance, space_type):
    if space_type == "l2":
        return 1.0 / (1.0 + distance)
    if space_type == "cosinesimil":
        return (2.0 - distance) / 2.0
    if space_type == "innerproduct":
        return 1.0 / (1.0 - distance) if distance <= 0 else distance + 1.0
    raise exceptions.DataError(f"No distance to score translation for the space type {space_type!r}.")


class VectorSearch(Runner):
    """Searches with ``{!knn}`` (or ``{!vectorSimilarity}`` for a radial search) and reports ``recall@k`` and ``recall@1``.

    A radial search reports its recall under the same two names: the share of the true neighbors (all the documents
    within the threshold) found, and whether the first result is one of them.
    """

    def __init__(self):
        super().__init__()
        self._space_types = {}

    async def _space_type(self, client, collection, field):
        key = (collection, field)
        if key not in self._space_types:
            response = await _run_in_executor(client.raw_request, "GET", f"/solr/{collection}/schema/fields/{field}")
            response.raise_for_status()
            type_name = response.json()["field"]["type"]
            response = await _run_in_executor(client.raw_request, "GET", f"/solr/{collection}/schema/fieldtypes/{type_name}")
            response.raise_for_status()
            similarity = response.json()["fieldType"].get("similarityFunction", "euclidean")
            if similarity not in _SIMILARITY_TO_SPACE:
                raise exceptions.DataError(
                    f"A radial search over the similarity function {similarity!r} of field {field!r} is not ported to Solr.")
            self._space_types[key] = _SIMILARITY_TO_SPACE[similarity]
        return self._space_types[key]

    async def _radial_body(self, client, collection, params):
        if "max_distance" in params:
            score = distance_to_score(params["max_distance"], await self._space_type(client, collection, params["field"]))
        else:
            score = params["min_score"]
        local = f"f={params['field']} minReturn={score!r}"
        if "min_traverse" in params:
            local += f" minTraverse={params['min_traverse']!r}"
        body = {"limit": params["size"], "fields": ["id"], "params": {"omitHeader": "true"}}
        if params.get("nested"):
            # the radial search over the children, and the parents they belong to
            body["query"] = "{!parent which=$allParents score=max v=$children.q}"
            body["params"]["children.q"] = "{!vectorSimilarity " + local + " childrenOf=$allParents}" + params["vector"]
            body["params"]["allParents"] = "{!field f=_nest_path_ v='/'}"
        else:
            body["query"] = "{!vectorSimilarity " + local + "}" + params["vector"]
        if "filter" in params:
            body["filter"] = [params["filter"]]
        return body

    async def __call__(self, client, params):
        collection = _get_collection(params)
        start = time.perf_counter()
        if "vector" in params:
            body = await self._radial_body(client, collection, params)
        else:
            body = {"query": params["query"], "limit": params["k"], "fields": ["id"],
                    "params": {"omitHeader": "true", **params.get("request-params", {})}}
            if "filter" in params:
                body["filter"] = [params["filter"]]
        response = await _run_in_executor(
            client.raw_request, "POST", f"/solr/{collection}/query", body, {"Content-Type": "application/json"})
        response.raise_for_status()
        docs = response.json().get("response", {}).get("docs", [])
        result = {"weight": 1, "unit": "ops", "success": True, "hits": len(docs), "took": time.perf_counter() - start}
        if params.get("calculate-recall", True):
            predictions = [str(doc["id"]) for doc in docs]
            neighbors = params["neighbors"]
            if "vector" in params:
                result["recall@k"] = radial_recall(predictions, neighbors)
                result["recall@1"] = radial_recall(predictions, neighbors, top_1=True)
            else:
                result["recall@k"] = topk_recall(predictions, neighbors, params["k"])
                result["recall@1"] = topk_recall(predictions, neighbors, 1)
        return result

    def __repr__(self, *args, **kwargs):
        return "vector-search"


class _CollectionBackupRunner(Runner):
    """Asks the Collections API for a backup or a restore and waits until it is complete, which is the time it reports.

    The synchronous form returns before a restored collection can be searched (measured: its replica is ``active`` and it holds no
    documents until the request status says ``completed``), so the request is asynchronous and its status is polled."""

    action = None

    async def __call__(self, client, params):
        collection = _get_collection(params)
        location = params.get("location")
        if not location or not params.get("backup-name"):
            raise exceptions.ConfigurationError(
                f"'{self.action}' needs 'backup-name' and a 'location': set snapshot_repository_settings.location (a path the node "
                "allows) in the workload parameters.")
        request_id = uuid.uuid4().hex
        start = time.perf_counter()
        query = urlencode({"action": self.action, "collection": collection, "name": params["backup-name"], "location": location,
                           "async": request_id, "wt": "json"})
        response = await _run_in_executor(client.raw_request, "GET", f"/solr/admin/collections?{query}")
        state, message = ("failed", response.text[:300]) if response.status_code >= 400 else ("running", "")
        deadline = start + float(params.get("timeout", 3600))
        while state == "running" and time.perf_counter() < deadline:
            await asyncio.sleep(1)
            status = await _run_in_executor(
                client.raw_request, "GET", "/solr/admin/collections?" + urlencode({"action": "REQUESTSTATUS", "requestid": request_id, "wt": "json"}))
            body = status.json().get("status", {}) if status.status_code < 400 else {}
            state, message = body.get("state", "running"), body.get("msg", "")
        took = time.perf_counter() - start
        if state != "completed":
            LOGGER.error("%s of collection %s ended as %s: %s", self.action, collection, state, message)
        await _run_in_executor(
            client.raw_request, "GET", "/solr/admin/collections?" + urlencode({"action": "DELETESTATUS", "requestid": request_id, "wt": "json"}))
        return {"weight": 1, "unit": "ops", "success": state == "completed", "error-count": 0 if state == "completed" else 1, "took": took}


class BackupCollection(_CollectionBackupRunner):
    action = "BACKUP"

    def __repr__(self, *args, **kwargs):
        return "backup-collection"


class RestoreCollection(_CollectionBackupRunner):
    action = "RESTORE"

    def __repr__(self, *args, **kwargs):
        return "restore-collection"


def register(registry):
    registry.register_runner("backup-collection", BackupCollection(), async_runner=True)
    registry.register_runner("restore-collection", RestoreCollection(), async_runner=True)
    registry.register_param_source("bulk-vector-data-set", BulkVectorsParamSource)
    registry.register_runner("bulk-vector-data-set", BulkVectorDataSet(), async_runner=True)
    registry.register_param_source("vector-search", VectorSearchParamSource)
    registry.register_runner("vector-search", VectorSearch(), async_runner=True)
    registry.register_param_source("corpus-sample-vector-search-param-source", CorpusSampleVectorSearchParamSource)
    registry.register_param_source("random-vector-bulk-param-source", RandomBulkParamSource)
    registry.register_param_source("random-vector-search-param-source", RandomSearchParamSource)
    registry.register_scheduler("shape", ShapeScheduler)
