# Workload Conversion Record

- configsets/sonested: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `nested`
- **Converted at**: `2026-12-25T09:59:21Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Conversion Issues

- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 7 column 9 (char 267)); copied verbatim
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'sonested')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## workload.py: to port

`workload.py` is copied as it is. Each source it registers is marked with a `# TODO(solr-orbit)` comment in the file and listed here with its line:

- line 170, `register_param_source('nested-query-source', NestedQueryParamSource)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)
- line 172, `register_param_source('nested-query-source-with-inner-hits', NestedQueryParamSourceWithInnerHits)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)
- line 174, `register_param_source('term-query-source', TermQueryParamSource)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)
- line 176, `register_param_source('sorted-term-query-source', SortedTermQueryParamSource)`: builds a request body when it is called; if the body is in OpenSearch's query DSL, write the Solr JSON request it should build (a collection and a body)

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
