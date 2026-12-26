# Workload Conversion Record

- configsets/big5: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `big5`
- **Converted at**: `2026-12-26T11:29:55Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `desc_sort_timestamp_no_can_match_shortcut`
- `asc_sort_timestamp_no_can_match_shortcut`
- `sort_keyword_no_can_match_shortcut`
- `range-auto-date-histo (auto_date_histogram)`
- `range-auto-date-histo-with-metrics (auto_date_histogram)`
- `grpc-index-append`
- `grpc-match-all`
- `grpc-term`
- `ppl-range-auto-date-histo-with-metrics`
- `ppl-range-auto-date-histo`

### Why they were left out

- `pre_filter_shard_size` turns OpenSearch's shard pre-filter off; Solr has no such phase and ignores the parameter, so the request would be the same as its `can_match_shortcut` twin: `desc_sort_timestamp_no_can_match_shortcut`, `asc_sort_timestamp_no_can_match_shortcut`, `sort_keyword_no_can_match_shortcut`
- auto_date_histogram picks its bucket interval from the matched data while the aggregation runs; Solr has no such aggregation and a range facet takes the interval in the request, so a port would time a fixed-gap range facet, not the operation: `range-auto-date-histo (auto_date_histogram)`, `range-auto-date-histo-with-metrics (auto_date_histogram)`
- it indexes over OpenSearch's gRPC transport (protobuf); Solr has no gRPC front end for requests and solr-orbit has no runner for this operation type: `grpc-index-append`
- it searches over OpenSearch's gRPC transport (protobuf); Solr has no gRPC front end for requests and solr-orbit has no runner for this operation type: `grpc-match-all`, `grpc-term`
- it is a search in PPL, the piped query language of OpenSearch's SQL plugin (/_plugins/_ppl), which Solr does not have; the nearest Solr form is its SQL handler (/sql, another language, a module to enable) and needs a translation per query; its statement in Solr's SQL was tried and refused: bin with bins=N on a time field is OpenSearch's auto_date_histogram (the SQL plugin pushes it down as one): the interval is chosen from the matched data while it aggregates, and Solr has no such aggregation; not ported, as the DSL operations that use it are not: `ppl-range-auto-date-histo-with-metrics`, `ppl-range-auto-date-histo`

## Conversion Issues

- operation 'ppl-default' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-term' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-timestamp-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-timestamp-no-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-with-after-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-composite-date-histogram-daily' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-composite-terms-keyword' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-composite-terms' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-date-histogram-hourly-agg' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-date-histogram-minute-agg' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-desc-sort-timestamp-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-desc-sort-timestamp-no-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-desc-sort-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-desc-sort-with-after-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-keyword-in-range' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-keyword-terms-low-cardinality' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-keyword-terms' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-multi-terms-keyword' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-query-string-on-message-filtered-sorted-num' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-query-string-on-message-filtered' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-query-string-on-message' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-cardinality-agg-high' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-cardinality-agg-high-2' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-cardinality-agg-low' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-range-agg-1' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-range-agg-2' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-range-field-conjunction-big-range-big-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-field-conjunction-small-range-big-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-field-conjunction-small-range-small-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-field-disjunction-big-range-small-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-numeric' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-with-asc-sort' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-with-desc-sort' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-scroll' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-keyword-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-keyword-no-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-asc-with-match' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-asc' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-desc-with-match' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-desc' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-terms-significant-1' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-terms-significant-2' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 6 column 5 (char 74)); copied verbatim
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- operation 'ppl-default' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-term' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-timestamp-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-timestamp-no-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-asc-sort-with-after-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-composite-terms-keyword' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-composite-terms' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-desc-sort-timestamp-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-desc-sort-timestamp-no-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-desc-sort-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-desc-sort-with-after-timestamp' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-keyword-in-range' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-keyword-terms-low-cardinality' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-keyword-terms' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-multi-terms-keyword' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-query-string-on-message-filtered-sorted-num' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-query-string-on-message-filtered' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-query-string-on-message' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-cardinality-agg-high' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-cardinality-agg-low' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-range-field-conjunction-big-range-big-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-field-conjunction-small-range-big-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-field-conjunction-small-range-small-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-field-disjunction-big-range-small-term-query' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-numeric' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-with-asc-sort' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-range-with-desc-sort' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-scroll' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-keyword-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-keyword-no-can-match-shortcut' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-asc-with-match' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-asc' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-desc-with-match' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-sort-numeric-desc' is a PPL selection of every field written for Solr's select handler
- operation 'ppl-terms-significant-1' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-terms-significant-2' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'ppl-composite-date-histogram-daily' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-date-histogram-hourly-agg' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-date-histogram-minute-agg' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-range-agg-1' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-range-agg-2' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'ppl-cardinality-agg-high-2' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- procedure 'ppl' runs statements of Solr's SQL handler: it is not the default and needs the module sql
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- index.json: the index sort it declares was not applied: only a sort named in a procedure's index settings is carried over, and every procedure here runs on an unsorted collection
- removed task of 'grpc-index-append' in grpc_index_append.json
- removed procedure 'ppl-calcite-disabled': it runs the PPL operations without the histograms, for OpenSearch 3.2.0 with its Calcite engine switched off; the SQL handler of Solr is built on Calcite and has no setting to switch it off, so the procedure that runs every operation is the only one
- removed task of 'grpc-match-all' in grpc-schedule.json
- removed task of 'grpc-term' in grpc-schedule.json
- removed task of 'ppl-range-auto-date-histo-with-metrics' in ppl-schedule-histogram-only.json
- removed task of 'ppl-range-auto-date-histo' in ppl-schedule-histogram-only.json
- removed task of 'desc_sort_timestamp_no_can_match_shortcut' in big5-schedule.json
- removed task of 'asc_sort_timestamp_no_can_match_shortcut' in big5-schedule.json
- removed task of 'sort_keyword_no_can_match_shortcut' in big5-schedule.json
- removed task of 'range-auto-date-histo' in big5-schedule.json
- removed task of 'range-auto-date-histo-with-metrics' in big5-schedule.json
- removed procedure 'grpc-big5': every task of grpc/grpc-schedule.json was left out
- removed common_operations/grpc_index_append.json: only a procedure that was left out collected it
- removed common_operations/grpc_workload_setup.json: only a procedure that was left out collected it
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- a composite aggregation with a date_histogram source is written as the date_histogram facet and its size is not carried: the composite returns the first size non-empty buckets by key, the facet every bucket of the range, so a range with more than size buckets returns more here
- a top_hits without a sort in a bucket, over a match_all (every document scores 1), is a terms facet on the unique key, limit = size, ordered by the index, method stream: n documents of the bucket, the lowest ids in Solr and the first in segment order in OpenSearch, so the documents differ and the bucket keys and counts are what is compared
- cardinality is written as hll(<field>): the facet function hll() has a fixed size (log2m 13) and takes no parameters (the stats component has its own accuracy parameter), so execution_hint is dropped; the count is exact only for a single-valued string field in one collection, an estimate for a number or a date even on one shard, and an estimate within about 1 % across shards or collections, so it differs from OpenSearch's estimate by the two methods' error once a field has many distinct values
- cardinality is written as hll(<field>): the facet function hll() has a fixed size (log2m 13) and takes no parameters (the stats component has its own accuracy parameter); the count is exact only for a single-valued string field in one collection, an estimate for a number or a date even on one shard, and an estimate within about 1 % across shards or collections, so it differs from OpenSearch's estimate by the two methods' error once a field has many distinct values
- extended_stats is written as eight functions (<name>_count, _min, _max, _avg, _sum, _sumsq, _variance, _stddev): the variance and the standard deviation are Solr's sample ones, which OpenSearch calls variance_sampling and std_deviation_sampling, and its default population ones and the sigma bounds are not produced
- matrix_stats is written as raw sums (<name>_sum_<f>, _sum2_, _sum3_, _sum4_, _sumprod_<f>_<g>, _count): the reader computes the mean, variance, skewness, kurtosis, covariance and correlation from them; every document is assumed to hold every field
- min_score is written as a filter on the query's score: the score is Solr's (BM25), not OpenSearch's, so a threshold above the lowest score of a match keeps different documents
- percentile_ranks is written as the exact counts <name>_le_<value> and <name>_count: the rank is 100 * le / count, computed by the reader; OpenSearch's rank is a t-digest estimate, so the two differ by that estimate's error
- percentiles is written as percentile(<field>, <percents>), an array in the order of the percents: both engines use a t-digest, and the values agree within each one's estimation error, not to the digit
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'big5')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
