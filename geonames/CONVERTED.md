# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `geonames`
- **Converted at**: `2026-12-25T17:37:32Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `country_facet_cached`
- `polling-ingest`

### Why they were left out

- `cache: true` asks OpenSearch to keep the result of the aggregation; Solr does not cache facet results, so the request would be the same as the uncached one and do the same work: `country_facet_cached`
- operation type 'produce-stream-message' has no Solr counterpart: `polling-ingest`

## Conversion Issues

- create-collection: num_shards defaults to 1, as in solr-orbit-workloads; the OpenSearch Benchmark workload defaults number_of_shards to 5
- configsets/geonames: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 7 column 9 (char 459)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- config set geonames_sorted: the merge policy sorts the index by country_code_raw asc,admin1_code_raw asc, as default.json asks
- config set geonames_fast: a soft commit every 30000 ms and a hard commit when the log passes 4g, as default.json asks
- removed task of 'country_facet_cached' in default.json
- removed procedure 'polling-ingest-index-only': it measures OpenSearch pulling documents from a Kafka topic into an index (ingestion_source); Solr has no such ingestion, its Kafka consumer is the CrossDC manager, a separate process that replays mirrored Solr requests
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'geonames')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## workload.py: to port

`workload.py` is copied as it is. Each source it registers is marked with a `# TODO(solr-orbit)` comment in the file and listed here with its line:

- line 130, `register_param_source('pure-terms-query-source', PureTermsQueryParamSource)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)
- line 132, `register_param_source('filtered-terms-query-source', FilteredTermsQueryParamSource)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)
- line 134, `register_param_source('prohibited-terms-query-source', ProhibitedTermsQueryParamSource)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
