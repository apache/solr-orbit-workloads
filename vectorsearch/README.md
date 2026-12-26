## Vector Search workload

The workload measures k-nearest-neighbour search: it loads a data set of vectors into a collection, merges its segments, and runs the data set's query vectors. Each search reports `recall@k` and `recall@1`, the share of the true nearest neighbours that the search returns.

It is the Solr form of OpenSearch's `vectorsearch` workload for the Lucene engine. OpenSearch Benchmark carries the two operations that do this (`bulk-vector-data-set` and `vector-search`) in its core; here `workload.py` serves them, reading the data set through `solrorbit.utils.dataset`.

### Data set

No data set is used by default. Name one by path (`target_index_bulk_index_data_set_path`, `query_data_set_path`) or by corpus (`target_index_bulk_index_data_set_corpus`, `query_data_set_corpus`). An HDF5 file holds `train` (the vectors to index), `test` (the query vectors) and `neighbors` (for each query, the ids of its nearest vectors in `train`, as row numbers). The shipped config sets are for 128 dimensions, which fits:

- `sift-128-euclidean.hdf5`, 1,000,000 vectors of 128 dimensions: http://ann-benchmarks.com/sift-128-euclidean.hdf5

`workload.json` also declares Cohere corpora of 1,000 to 10,550,170 documents; a data set of another dimension needs a converted workload (below).

To index only the first part of a file, set `target_index_num_vectors`. The `neighbors` of such a file name vectors the collection does not hold, so its recall is low by construction, and `neighbors` has to be computed again for the part.

### Example document

The id of a document is the row of its vector:

```
{"id": "<row>", "target_field": [<128 numbers>]}
```

### Schema

| Field | Type in the config set | Used by |
|---|---|---|
| `id` | string | recall (compared with `neighbors`) |
| `target_field` in `target_index` and `lucene_fp32_index` | `solr.DenseVectorField`, 128 dimensions, `euclidean`, HNSW, `hnswBeamWidth` 100 | all vector searches |
| `target_field` in `lucene_sq_index` | `solr.BinaryQuantizedDenseVectorField`, otherwise the same | `prod-queries-lucene-sq` |

The shipped config sets declare no filter attributes and no nested field. Those need a converted workload. `target_index`
has the `partition_id` field that the random-vector procedures write.

### Operations

| Operations | What Solr does |
|---|---|
| `custom-vector-bulk`, `custom-vector-bulk-lucene-fp32`, `custom-vector-bulk-lucene-sq` | indexes the vectors of the data set |
| `force-merge`, `force-merge-lucene-fp32`, `force-merge-lucene-sq` | merges the collection to `target_index_max_num_segments` segments |
| `prod-queries`, `prod-queries-multisegment`, `prod-queries-lucene-fp32`, `prod-queries-lucene-sq` | `{!knn}` search for the `query_k` nearest documents |
| `radial-queries-lucene-max-distance`, `radial-queries-lucene-min-score`, `prod-queries-<pct>` (filter percentage sweep) | threshold or filtered searches (see below) |
| `random-vector-indexing`, `random-vector-search` | indexes and searches generated vectors |
| `put-index-settings`, `create-snapshot`, `restore-snapshot` | Config API request, collection backup and restore |

### The vector field

The field type is written when the workload is converted, from the index body and the parameters of the conversion (the shipped config sets come from `params/lucene-sift-128-l2.json`). To use another dimension, similarity or encoder, convert the OpenSearch workload again with the parameters you want (`solr-orbit convert-workload --workload-params`). `hnsw_m` and `hnsw_ef_construction` are read only by the conversion. `target_index_dimension` and `target_index_space_type` do not change the field of a run; only the random-vector and sampled-query searches read them.

| OpenSearch (lucene engine) | Solr |
|---|---|
| `space_type: l2` / `cosinesimil` | `similarityFunction` `euclidean` / `cosine` |
| `space_type: innerproduct` | `maximum_inner_product`. Not `dot_product`: Solr's reference guide limits that to vectors of unit length. `maximum_inner_product` is accepted by `DenseVectorField` and is not in the guide's list of values. |
| `encoder: sq`, `bits: 7` or `4` (`compression_level` 4x, 8x) | `solr.ScalarQuantizedDenseVectorField` with `bits` 7 or 4 |
| `encoder: sq`, `bits: 2` (`compression_level` 16x) | `solr.ScalarQuantizedDenseVectorField` with `bits` 2 (the reference guide lists 4 and 7) |
| `encoder: sq`, `bits: 1` (`compression_level` 32x, `mode: on_disk`) | `solr.BinaryQuantizedDenseVectorField` |
| `encoder: flat` | `knnAlgorithm="flat"`; a search of such a field needs `vectorSimilarity()` and is not made by this workload |
| `m`, `ef_construction` | `hnswMaxConnections`, `hnswBeamWidth` |

### Notes on the Solr side

* OpenSearch re-scores a compressed index with the full vectors by default; Solr 10.1 does not. The recall of a quantized index can be lower in Solr for this reason as well as for its quantizer.
* `knn.algo_param.ef_search` is an index setting in OpenSearch. Solr takes it per query as `efSearchScaleFactor`: the factor is `hnsw_ef_search / k`, at least 1. With `k` below `hnsw_ef_search` a search looks at `hnsw_ef_search` vectors; otherwise it looks at `k`. For a nested field the `topK` of the children is the larger of `k` and `hnsw_ef_search`.
* The collection has one shard by default; `num_shards` changes it (`lucene_fp32_index` and `lucene_sq_index` are not affected).
* Solr 10.1 or later is needed: the quantized field types and `efSearchScaleFactor` are in it.

### Search features

* Radial search: a `vector-search` given `max_distance` or `min_score` instead of `k` returns every document within the threshold, up to `query_body.size` (default 10). It is a `{!vectorSimilarity}` query, and the true neighbors are the `radial_neighbors` key of the neighbors data set. `min_score` is a Solr score of the field's similarity function. `max_distance` is translated to one by the field's space type, read from the schema: `euclidean` `1/(1+d)` with `d` the squared distance, `cosine` `(2-d)/2`, `maximum_inner_product` `d+1` for `d > 0` and `1/(1-d)` otherwise, with `d` the inner product itself. The recall is the share of the true neighbors found, reported as `recall@k`; `recall@1` says whether the first result is one of them. The traversal threshold (`minTraverse`) is Solr's default, so the graph walk can miss some documents inside the threshold; the operation parameter `min_traverse` sets it. A threshold per query (`radial_search_type` `max_distance` or `min_score`, with `k`) reads each query's threshold from the data set's `lucene_<type>` key (with the `filter_percentage` suffix when there is one), at column `k - 1`; the true neighbors are the first `k` of `neighbors`.
* Filtered search: `filter_type` and `filter_body` (a query in OpenSearch's language: `bool` with `must`, `filter`, `should` and `must_not`, `term`, `terms`, `range` and `match_all`; anything else is refused) restrict the search. Indexing needs `target_dataset_filter_attributes` (the attribute names in the order of the data set's `attributes` key) and a converted workload whose index body declares those fields (`indices/filters/lucene-index-attributes.json` in the OpenSearch workload); a value `None` leaves the attribute out of the document. `efficient` puts the filter into the graph search (`preFilter`), so the query finds `k` documents that pass it; `post_filter` and `boolean` filter after taking the `k` nearest, so they can return fewer than `k`. A `should` next to a `must` or `filter` is dropped. `script` is an exact search (`{!func}vectorSimilarity`) among the documents that pass the filter; it takes no radial threshold and no nested field. The true neighbors are the data set's `neighbors` key, which must already be the filtered ones.
* Filter percentage sweep: one search task per entry of `filter_percentages` (for example `["01pct", "10pct", "90pct"]`), each with the filter `filter<pct>: true`, its own `neighbors_<pct>` and, with `radial_search_type`, its own thresholds. Without `filter_percentages` the sweep procedures hold no search task.
* Nested vectors: a `target_field_name` of the form `outer.inner` with the data set's `parents` key indexes one document per parent with a child per vector, sent as JSON. It needs a workload converted with a nested index body. A search finds the `k` parents with the nearest vector (`{!parent which=$allParents score=max}` over `{!knn}` on the children). Solr ignores `efSearchScaleFactor` in this query, so the breadth of the search is the `topK` of the children. `efficient` filters the children inside the graph search; `boolean` and `post_filter` filter the parents after the search.

### Test procedures

* `no-train-test` (default): deletes and creates the collection, indexes the vectors, commits, merges, commits, and searches (`prod-queries`).
* `no-train-test-index-only`: up to the commit that follows indexing.
* `no-train-test-index-with-merge`: up to the merge.
* `search-only`: the searches, against a collection that is already loaded.
* `force-merge-index`: the merge.
* `no-train-test-multisegment-queries`: searches before and after the merge.
* `filter-percentage-sweep`, `filter-percentage-sweep-search-only`: see above. The search-only form exists only when `filter_percentages` is set.
* `corpus-search`: searches a loaded collection with query vectors sampled from a data set, with no ground truth and so no recall. With no query data set the queries come from the indexed vectors (the `train` key of `target_index_bulk_index_data_set_*`), otherwise from the query data set's `test` key. `query_profile` `prod` (default) makes traffic-shaped queries (up to 1,000 topics, popular ones far more often, each nudged slightly: `query_profile.py`); `uniform` picks `query_count` vectors once, shuffles them across the clients and sends them `repetitions` times. `query_seed` makes the same parameters send the same queries.
* `shaped-search`: the same queries, with a load that follows `load_shape` in one task: `steps`, `ramp`, `burst` or `sine`, in queries per second (`unit` `qps`, `max` is the peak rate over all clients, required) or in active clients (`unit` `clients`, `max` defaults to `search_clients`). The level is a fraction from 0 to 1 of `max`. Late request slots are skipped, not caught up. A client that cannot keep the rate (it skips more than `limitFraction`, default 0.1, of its slots over `limitWindowS`, default 60 seconds) ends the task early and logs `SHAPE_CLIENT_LIMITED`. Each client logs `SHAPE_PROGRESS` every 60 seconds and `SHAPE_END`. `time_period` (default 86400) bounds the task. Example: `"search_clients": 32, "load_shape": {"type": "steps", "unit": "qps", "max": 1000, "levels": [{"level": 0.2, "s": 600}, {"level": 1, "s": 600}, {"level": 0.5, "s": 600}]}`.
* `random-vector-index-only`, `random-vector-index-with-merge-only`, `random-vector-search-only`, `random-vector-index-search`, `random-vector-index-merge-search`: no data set; the vectors are drawn as they are sent, in Gaussian clusters with centers shared by every client and run. Set `target_index_dimension` to the dimension of the field (the default is 768, the shipped field has 128). Indexing sends `index_iterations` batches of `target_index_bulk_size` documents from each of `indexing_clients` clients, each document with a `partition_id` from 0 to `partitions`. Searching sends `search_iterations` queries of `query_k` neighbors from each of `search_clients`; `query_body` may hold only the fields a hit returns. There is no recall.
* `combined-engine-test`: a full precision index (`lucene_fp32_index`: create, load, merge, `prod-queries-lucene-fp32`, then the two radial tasks) and a quantized one (`lucene_sq_index`, 1 bit unless `lucene_sq_compression_level` says otherwise at conversion: the same steps and `prod-queries-lucene-sq`). The radial tasks take their threshold from the run parameters `lucene_radial_max_distance` and `radial_min_score` (or a threshold per query with `radial_per_query`); without one they stop with "needs 'k', or 'max_distance' or 'min_score'", so leave them out with `--exclude-tasks`.
* `snapshot-create`, `snapshot-restore`: a Collections API backup and restore of the target collection. Set `snapshot_repository_settings` to `{"location": "<a path the node allows>"}` (for the Solr image, `/var/solr/data`) and `snapshot_name`; the location has no default. The requests are asynchronous and polled until complete. The repository is the node's default one, a directory.
* `index-settings`: a Config API `set-property` request to the target collection. Set `index_settings` to Solr's own keys, for example `{"updateHandler.autoSoftCommit.maxTime": 31000}`. The change is written to the config set the collection shares, and no step undoes it.

### Parameters

`params/lucene-sift-128-l2.json` shows them. A run needs:

* `hnsw_ef_search`: the workload does not load without it.
* `query_k`: neighbours per query.
* the data set (`target_index_bulk_index_data_set_path` or `_corpus`, `query_data_set_path` or `_corpus`).

Common others: `query_count` (query vectors to use), `target_index_num_vectors`, `target_index_bulk_size`, `target_index_bulk_indexing_clients`, `target_index_max_num_segments`, `target_index_force_merge_timeout`, `num_shards`, `replication_factor`, `search_clients`.

### Not part of this workload

* the faiss and nmslib engines, which are native libraries of OpenSearch's k-NN plugin;
* model training (`train-test`), which Solr's graph index does not need;
* gRPC and Amazon OpenSearch Serverless procedures;
* the cluster-settings and prefetch-setting procedures and the plugin warmup, which have no Solr form.
