# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `http_logs`
- **Converted at**: `2026-12-26T11:30:03Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `grpc-index-append`
- `grpc-cbor-index-append`
- `create-http-log-baseline-pipeline`
- `create-http-log-grok-pipeline`
- `create-http-log-geoip-pipeline`
- `create-timestamp-pipeline`
- `create-http-log-baseline-search-pipeline`
- `create-http-log-status-filter-search-pipeline`
- `create-http-log-rename-field-search-pipeline`
- `create-http-log-rename-100-field-search-pipeline`
- `create-http-log-dummy-scripting-search-pipeline`
- `create-http-log-100-dummy-scripting-search-pipeline`
- `create-http-log-all-processors-search-pipeline`

### Why they were left out

- it indexes over OpenSearch's gRPC transport (protobuf); Solr has no gRPC front end for requests and solr-orbit has no runner for this operation type: `grpc-index-append`, `grpc-cbor-index-append`
- operation type 'put-pipeline' has no Solr counterpart: `create-http-log-baseline-pipeline`, `create-http-log-grok-pipeline`, `create-http-log-geoip-pipeline` and 1 more
- operation type 'create-search-pipeline' has no Solr counterpart: `create-http-log-baseline-search-pipeline`, `create-http-log-status-filter-search-pipeline`, `create-http-log-rename-field-search-pipeline` and 4 more

## Conversion Issues

- collection 'reindexed-logs' is not declared: only the reindex fills it, and the procedure of the reindex creates it itself, so no other procedure makes an empty one
- configsets/logs-181998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/logs-191998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/logs-201998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/logs-211998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/logs-221998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/logs-231998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/logs-241998: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- ingest pipeline 'http-log-geoip-pipeline': its geoip processor is the class org.solrorbit.geoip.GeoIpUpdateProcessorFactory of the workload (source in _tools/geoip), and sits in the config sets named <collection>_geoip that the procedure takes when the pipeline is chosen: the node needs a module that holds its jar and MaxMind's reader (SOLR_MODULES), and the database file, named by -Dgeoip.database (default /opt/geoip/GeoLite2-City.mmdb)
- reindex: written as a streaming expression that copies the export of logs-181998, logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998, one after the other, into 'reindexed-logs', which the procedure creates from the config set of 'logs-181998'; REINDEXCOLLECTION takes one source and creates and locks its own
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 7 column 9 (char 459)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'logs-*' matches 7 collections and a Solr update request acts on the first one only, so it was pointed at 'logs-181998'; not covered: logs-191998, logs-201998, logs-211998, logs-221998, logs-231998, logs-241998
- workload.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- default.json: the optimize operation written as in the shared parts
- default.json: the optimize operation written as in the shared parts
- default.json: the destination of the reindex is deleted and created before it, from the config set of its first source
- config set logs-181998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- config set logs-191998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- config set logs-201998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- config set logs-211998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- config set logs-221998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- config set logs-231998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- config set logs-241998_sorted: the merge policy sorts the index by @timestamp desc, as default.json asks
- index.json: the index sort it declares was not applied: only a sort named in a procedure's index settings is carried over, and every procedure here runs on an unsorted collection
- removed task of 'grpc-index-append' in grpc_index_append.json
- removed procedure 'grpc-append-no-conflicts-index-only': it indexes over OpenSearch's gRPC transport (the proto-bulk operation); Solr has no gRPC indexing endpoint
- removed task of 'create-http-log-baseline-pipeline' in default.json
- removed procedure 'search-pipeline': its tasks pass a search pipeline and the operations that create the pipelines have no Solr counterpart; Solr ignores the unknown parameter, so it would measure the plain search under a pipeline's name
- removed common_operations/grpc_index_append.json: only a procedure that was left out collected it
- removed common_operations/grpc_workload_setup.json: only a procedure that was left out collected it
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- workload.json: the branch on 'generated_corpus' is left out: the corpus it names is generated by a script the workload does not ship
- a top_hits without a sort in a bucket, over a match_all (every document scores 1), is a terms facet on the unique key, limit = size, ordered by the index, method stream: n documents of the bucket, the lowest ids in Solr and the first in segment order in OpenSearch, so the documents differ and the bucket keys and counts are what is compared
- a top_hits without a sort that is not inside a bucket is written as the request's first documents by score (limit = size): documents with the same score come in each engine's own order, so compare the scores, not the documents
- cardinality is written as hll(<field>): the facet function hll() has a fixed size (log2m 13) and takes no parameters (the stats component has its own accuracy parameter); the count is exact only for a single-valued string field in one collection, an estimate for a number or a date even on one shard, and an estimate within about 1 % across shards or collections, so it differs from OpenSearch's estimate by the two methods' error once a field has many distinct values
- extended_stats is written as eight functions (<name>_count, _min, _max, _avg, _sum, _sumsq, _variance, _stddev): the variance and the standard deviation are Solr's sample ones, which OpenSearch calls variance_sampling and std_deviation_sampling, and its default population ones and the sigma bounds are not produced
- matrix_stats is written as raw sums (<name>_sum_<f>, _sum2_, _sum3_, _sum4_, _sumprod_<f>_<g>, _count): the reader computes the mean, variance, skewness, kurtosis, covariance and correlation from them; every document is assumed to hold every field
- percentile_ranks is written as the exact counts <name>_le_<value> and <name>_count: the rank is 100 * le / count, computed by the reader; OpenSearch's rank is a t-digest estimate, so the two differ by that estimate's error
- percentiles is written as percentile(<field>, <percents>), an array in the order of the percents: both engines use a t-digest, and the values agree within each one's estimation error, not to the digit
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the collections take the workload parameter collection_prefix (default empty), config sets included
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload
- a term that names no field is searched in 'request', the one analysed text field; OpenSearch also matches the words against the whole value of each keyword field

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
