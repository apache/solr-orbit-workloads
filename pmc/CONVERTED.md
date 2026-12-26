# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `pmc`
- **Converted at**: `2026-12-25T17:37:34Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `articles_monthly_facet_cached`

### Why they were left out

- `cache: true` asks OpenSearch to keep the result of the aggregation; Solr does not cache facet results, so the request would be the same as the uncached one and do the same work: `articles_monthly_facet_cached`

## Conversion Issues

- create-collection: num_shards defaults to 1, as in solr-orbit-workloads; the OpenSearch Benchmark workload defaults number_of_shards to 5
- configsets/pmc: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 19 column 9 (char 754)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- test_procedures/indexing-querying.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ':' delimiter: line 56 column 9 (char 1315)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- workload.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- indexing-querying.json: the check-cluster-health task written as in the shared parts
- indexing-querying.json: the optimize operation written as in the shared parts
- indexing-querying.json: the commit-after-force-merge task written as in the shared parts
- indexing-querying.json: the wait-until-merges-finish task written as in the shared parts
- config set pmc_sorted: the merge policy sorts the index by timestamp desc, as default.json asks
- config set pmc_fast: a soft commit every 30000 ms and a hard commit when the log passes 4g, as default.json asks
- removed task of 'articles_monthly_facet_cached' in indexing-querying.json
- removed task of 'articles_monthly_facet_cached' in default.json
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- test_procedures/default.json: search.default_search_timeout of procedure 'append-no-conflicts' is set as timeAllowed of the collection (/select and /query) after it is created, when default_search_timeout gives a timeout
- test_procedures/indexing-querying.json: search.default_search_timeout of procedure 'indexing-querying' is set as timeAllowed of the collection (/select and /query) after it is created, when default_search_timeout gives a timeout
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'pmc')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
