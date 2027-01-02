# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `vectorsearch`
- **Converted at**: `2026-12-25T17:37:35Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `delete-index-faiss-fp32`
- `create-index-faiss-fp32`
- `custom-vector-bulk-faiss-fp32`
- `refresh-index-faiss-fp32`
- `force-merge-faiss-fp32`
- `warmup-indices-faiss-fp32`
- `prod-queries-faiss-fp32`
- `radial-queries-faiss-max-distance`
- `radial-queries-faiss-min-score`
- `delete-index-faiss-sq`
- `create-index-faiss-sq`
- `custom-vector-bulk-faiss-sq`
- `refresh-index-faiss-sq`
- `force-merge-faiss-sq`
- `warmup-indices-faiss-sq`
- `prod-queries-faiss-sq`
- `warmup-indices-lucene-fp32`
- `warmup-indices-lucene-sq`
- `warmup-indices`
- `delete-model`
- `update-cluster-settings-for-knn-prefetch`
- `grpc-vector-bulk`
- `grpc-cbor-vector-bulk`
- `put-cluster-settings`
- `register-snapshot-repository`
- `wait-for-snapshot`
- `wait-for-restore-recovery`
- `params/faiss-sift-128-l2.json (not shipped: its index is for an engine Solr does not have)`
- `params/nmslib-sift-128-l2.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/script-filter.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/filters/post/faiss-bool.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/post/faiss-post-filter.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/efficient/faiss-hnsw-relaxed.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/efficient/faiss-hnsw-restrictive.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/efficient/faiss-ivf-relaxed.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/efficient/faiss-ivf-restrictive.json (not shipped: its index is for an engine Solr does not have)`
- `params/filters/efficient/lucene-hnsw-relaxed.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/filters/efficient/lucene-hnsw-restrictive.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/corpus/10million/faiss-cohere-768-disk-based-vector.json (not shipped: its index is for an engine Solr does not have)`
- `params/corpus/10million/faiss-cohere-768-dp.json (not shipped: its index is for an engine Solr does not have)`
- `params/corpus/10million/lucene-cohere-768-dp.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/corpus/10million/nmslib-cohere-768-dp.json (not shipped: its index is for an engine Solr does not have)`
- `params/corpus/1million/faiss-cohere-768-dp.json (not shipped: its index is for an engine Solr does not have)`
- `params/corpus/1million/lucene-cohere-768-dp.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/corpus/1million/nmslib-cohere-768-dp.json (not shipped: its index is for an engine Solr does not have)`
- `params/rescore/faiss-cohere-768.json (not shipped: its index is for an engine Solr does not have)`
- `params/rescore/lucene-cohere-768.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/aoss/10million/faiss-cohere-768-dp.json (not shipped: it is for Amazon OpenSearch Serverless)`
- `params/aoss/10million/nmslib-cohere-768-dp.json (not shipped: it is for Amazon OpenSearch Serverless)`
- `params/aoss/1million/faiss-cohere-768-dp.json (not shipped: it is for Amazon OpenSearch Serverless)`
- `params/aoss/1million/nmslib-cohere-768-dp.json (not shipped: it is for Amazon OpenSearch Serverless)`
- `params/train/train-faiss-sift-128-hnsw-pq.json (not shipped: its index is for an engine Solr does not have)`
- `params/train/train-faiss-sift-128-l2-pq.json (not shipped: its index is for an engine Solr does not have)`
- `params/train/train-faiss-sift-128-l2-sq.json (not shipped: its index is for an engine Solr does not have)`
- `params/train/train-faiss-sift-128-l2.json (not shipped: its index is for an engine Solr does not have)`
- `params/random_vector/random-vector-faiss.json (not shipped: its index is for an engine Solr does not have)`
- `params/random_vector/random-vector-lucene.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/radial_search/faiss-hnsw-cohere-768-10m-inner-product.json (not shipped: its index is for an engine Solr does not have)`
- `params/radial_search/faiss-hnsw-cohere-768-10m-radial-perquery.json (not shipped: its index is for an engine Solr does not have)`
- `params/radial_search/lucene-hnsw-cohere-768-10m-inner-product.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/radial_search/lucene-hnsw-cohere-768-10m-radial-perquery.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/radial_search/filters/faiss-hnsw-cohere-768-1m-efficient.json (not shipped: its index is for an engine Solr does not have)`
- `params/radial_search/filters/faiss-hnsw-cohere-768-1m-post-filter.json (not shipped: its index is for an engine Solr does not have)`
- `params/radial_search/filters/lucene-hnsw-cohere-768-1m-efficient.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/radial_search/filters/lucene-hnsw-cohere-768-1m-post-filter.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/combined/combined-engine-cohere-100k-fp16.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/combined/combined-engine-cohere-100k-perquery.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/combined/combined-engine-cohere-100k.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/nested/nested-faiss.json (not shipped: its index is for an engine Solr does not have)`
- `params/nested/nested-lucene.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/nested/nested-nmslib.json (not shipped: its index is for an engine Solr does not have)`
- `params/nested/filters/nested-faiss-cohere-10m-efficient.json (not shipped: its index is for an engine Solr does not have)`
- `params/nested/filters/nested-faiss-cohere-10m-parent-filter.json (not shipped: its index is for an engine Solr does not have)`
- `params/nested/filters/nested-lucene-cohere-10m-efficient.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`
- `params/nested/filters/nested-lucene-cohere-10m-parent-filter.json (not shipped: its vector field differs from the one the config sets were written for; convert with this file to run it)`

### Why they were left out

- it builds or searches a faiss index, and faiss is a native library of the k-NN plugin that Solr does not have: `delete-index-faiss-fp32`, `create-index-faiss-fp32`, `custom-vector-bulk-faiss-fp32` and 13 more
- operation type 'warmup-knn-indices' has no Solr counterpart: `warmup-indices-lucene-fp32`, `warmup-indices-lucene-sq`, `warmup-indices`
- operation type 'delete-knn-model' has no Solr counterpart: `delete-model`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `update-cluster-settings-for-knn-prefetch`, `put-cluster-settings`
- it indexes over OpenSearch's gRPC transport (protobuf); Solr has no gRPC indexing endpoint: `grpc-vector-bulk`, `grpc-cbor-vector-bulk`
- Solr writes a backup to the location the backup operation names, through the node's default repository: nothing is registered: `register-snapshot-repository`
- the backup operation returns when the backup is complete: `wait-for-snapshot`
- the restore operation returns when the collection can be searched: `wait-for-restore-recovery`

## Conversion Issues

- collection 'train_index' is not declared: only the training of a k-NN model fills it, and the training is left out
- collection 'faiss_fp32_index' is not declared: only the faiss phases of the combined-engine procedure use it, and Solr does not have the faiss engine
- collection 'faiss_sq_index' is not declared: only the faiss phases of the combined-engine procedure use it, and Solr does not have the faiss engine
- configsets/target_index: the schema also names partition_id, which the documents carry and the index body, as converted, does not map
- test_procedures/common/filter-percentage-sweep-schedule.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 6 column 1 (char 95)); converted as text, not as JSON
- test_procedures/common/train-model-schedule.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- procedure 'cluster-settings' is left out: every task of it was left out
- procedure 'cluster-settings' is left out: every task of it was left out
- raw_search_body.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- corpus_sample_search.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- workload.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- runners.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- _tests/test_shape_scheduler.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- _tests/test_query_profile.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- removed task of 'delete-index-faiss-fp32' in combined-engine-test.json
- removed task of 'create-index-faiss-fp32' in combined-engine-test.json
- removed task of 'custom-vector-bulk-faiss-fp32' in combined-engine-test.json
- removed task of 'refresh-index-faiss-fp32' in combined-engine-test.json
- removed task of 'force-merge-faiss-fp32' in combined-engine-test.json
- removed task of 'refresh-index-faiss-fp32' in combined-engine-test.json
- removed task of 'warmup-indices-faiss-fp32' in combined-engine-test.json
- removed task of 'prod-queries-faiss-fp32' in combined-engine-test.json
- removed task of 'radial-queries-faiss-max-distance' in combined-engine-test.json
- removed task of 'radial-queries-faiss-min-score' in combined-engine-test.json
- removed task of 'delete-index-faiss-fp32' in combined-engine-test.json
- removed task of 'delete-index-faiss-sq' in combined-engine-test.json
- removed task of 'create-index-faiss-sq' in combined-engine-test.json
- removed task of 'custom-vector-bulk-faiss-sq' in combined-engine-test.json
- removed task of 'refresh-index-faiss-sq' in combined-engine-test.json
- removed task of 'force-merge-faiss-sq' in combined-engine-test.json
- removed task of 'refresh-index-faiss-sq' in combined-engine-test.json
- removed task of 'warmup-indices-faiss-sq' in combined-engine-test.json
- removed task of 'prod-queries-faiss-sq' in combined-engine-test.json
- removed task of 'delete-index-faiss-sq' in combined-engine-test.json
- removed task of 'warmup-indices-lucene-fp32' in combined-engine-test.json
- removed task of 'warmup-indices-lucene-sq' in combined-engine-test.json
- removed procedure 'grpc-no-train-test': it searches over OpenSearch's gRPC transport (the proto-search operation); Solr has no gRPC search endpoint
- removed procedure 'no-train-test-aoss': it runs against Amazon OpenSearch Serverless, whose collection and endpoint operations have no Solr counterpart
- removed procedure 'timed-search-aoss': it runs against Amazon OpenSearch Serverless, whose collection and endpoint operations have no Solr counterpart
- removed procedure 'train-test': it trains a k-NN model (train-knn-model) for a faiss IVF or PQ index; a Solr vector index is a graph that needs no training
- removed procedure 'grpc-no-train-test-index-only': it indexes over OpenSearch's gRPC transport (the proto-bulk operation); Solr has no gRPC indexing endpoint
- removed procedure 'grpc-cbor-no-train-test-index-only': it indexes over OpenSearch's gRPC transport (the proto-bulk operation); Solr has no gRPC indexing endpoint
- removed task of 'warmup-indices' in search-only-schedule.json
- removed task of 'warmup-indices' in filter-percentage-sweep-schedule.json
- removed inline task of type 'delete-knn-model' in train-model-schedule.json
- removed task of 'warmup-indices' in search-only-premerge-schedule.json
- removed task of 'update-cluster-settings-for-knn-prefetch' in update-prefetch-schedule.json
- removed task of 'warmup-indices' in search-only-schedule.json
- removed procedure 'no-train-test-multisegment-queries-with-prefetch': every task of common/update-prefetch-schedule.json was left out
- removed procedure 'no-train-test-with-prefetch': every task of common/update-prefetch-schedule.json was left out
- removed procedure 'search-only-with-prefetch': every task of common/update-prefetch-schedule.json was left out
- removed procedure 'random-vector-search-only-with-prefetch': every task of common/update-prefetch-schedule.json was left out
- removed procedure 'random-vector-index-search-with-prefetch': every task of common/update-prefetch-schedule.json was left out
- removed test_procedures/aoss/index-only-schedule.json: only a procedure that was left out collected it
- removed test_procedures/aoss/search-only-schedule.json: only a procedure that was left out collected it
- removed test_procedures/aoss/timed-search-schedule.json: only a procedure that was left out collected it
- removed test_procedures/common/train-index-only-schedule.json: only a procedure that was left out collected it
- removed test_procedures/common/train-model-schedule.json: only a procedure that was left out collected it
- removed test_procedures/grpc/search-only-schedule.json: only a procedure that was left out collected it
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- params/lucene-sift-128-l2.json: target_index_primary_shards, hnsw_ef_construction left out, nothing of the converted workload reads them

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
