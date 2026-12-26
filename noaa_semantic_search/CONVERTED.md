# Workload Conversion Record

- configsets/noaa_semantic_search-weather-data-2016: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `noaa_semantic_search`
- **Converted at**: `2026-12-25T17:37:34Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `create-normalization-processor-no-weights-search-pipeline`
- `bool-3-subqueries-sort-by-score-search-after (not translated: search_after is carried for plong, pdate and pfloat sort fields with non-negative values only)`
- `hybrid-query-3-subqueries-sort-by-score-search-after (not translated: search_after is carried for plong, pdate and pfloat sort fields with non-negative values only)`
- `put-settings`
- `params/one_replica_no_concurrent_segment_search.json (not shipped: it sets concurrent_segment_search_enabled, which Solr has no counterpart for)`
- `params/one_replica_with_concurrent_segment_search.json (not shipped: it sets concurrent_segment_search_enabled, which Solr has no counterpart for)`
- `params/target_througput_no_concurrent_segment_search.json (not shipped: it sets concurrent_segment_search_enabled, which Solr has no counterpart for)`
- `params/target_througput_with_concurrent_segment_search copy.json (not shipped: it sets concurrent_segment_search_enabled, which Solr has no counterpart for)`

### Why they were left out

- operation type 'create-search-pipeline' has no Solr counterpart: `create-normalization-processor-no-weights-search-pipeline`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `put-settings`

## Conversion Issues

- test_procedures/semantic-search-common/check-status-add-resources-no-index.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 14 column 3 (char 318)); converted as text, not as JSON
- test_procedures/semantic-search-common/profiler-workflow.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 2 column 1 (char 11)); converted as text, not as JSON
- test_procedures/semantic-search-common/search-with-sort.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 2 column 1 (char 11)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- semantic-search-common/check-status-add-resources-no-index.json: the check-cluster-health task written as in the shared parts
- semantic-search-common/check-status-add-resources-no-index.json: the optimize operation written as in the shared parts
- semantic-search-common/check-status-add-resources-no-index.json: the commit-after-force-merge task written as in the shared parts
- semantic-search-common/check-status-add-resources-no-index.json: the wait-until-merges-finish task written as in the shared parts
- semantic-search-common/create-index-ingest-docs.json: the check-cluster-health-before-index-creation task written as in the shared parts
- removed task of 'hybrid-query-3-subqueries-sort-by-score-search-after' in hybrid-search-complex-queries.json
- removed task of 'create-normalization-processor-no-weights-search-pipeline' in check-status-add-resources-no-index.json
- removed task of 'bool-3-subqueries-sort-by-score-search-after' in search-with-sort.json
- removed task of 'hybrid-query-3-subqueries-sort-by-score-search-after' in search-with-sort.json
- a search_after next to a hybrid query is written as a filter on the sort fields, since Solr refuses a cursorMark with the combiner: it selects the documents after the given values, cannot continue from a page it returned, and leaves out documents that lack a sort field
- an aggregation next to a hybrid query is computed by Solr over every document that any of the queries matches; OpenSearch 3.10.0 computes it over a subset that depends on the size of the request (measured: 7,876 of 46,633 documents at size 100), so the buckets and values of the two engines are not equal
- geohash_grid is written as a heatmap facet (a 2-D matrix of counts, not a list of cells) with gridLevel equal to the precision: a point on the edge of a cell lands in the lower cell where OpenSearch puts it in the upper one, and Solr walks a prefix tree where OpenSearch aggregates doc values, so the work is of a different kind
- the search pipeline's normalization-processor (min_max, arithmetic_mean) is written as Solr's rrf combiner (rank_constant 60): Solr's combiner takes rrf only, so the fused order of a hybrid query is not the one the min_max pipeline gives
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'weather-data-2016')

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
