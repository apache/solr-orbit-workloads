# Workload Conversion Record

- configsets/osmlinestrings: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/osmmultilinestrings: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/osmpolygons: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `geoshape`
- **Converted at**: `2026-12-25T09:59:19Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Conversion Issues

- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 9 column 9 (char 497)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- cluster-health (cluster-health): target 'osm*' matches 3 collections and a Solr update request acts on the first one only, so it was pointed at 'osmlinestrings'; not covered: osmmultilinestrings, osmpolygons
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- default.json: the optimize operation written as in the shared parts
- default.json: the optimize operation written as in the shared parts
- default.json: the optimize operation written as in the shared parts
- a polygon query needs JTS: the field type of the point or shape field carries spatialContextFactory="JTS" and the node must have jts-core on the server class path (for the Docker image, mount jts-core-1.19.0.jar at /opt/solr/server/lib/ext/); a jar in solrconfig.xml, sharedLib, a modules directory or the config set is not seen by Spatial4j
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the collections take the workload parameter collection_prefix (default empty), config sets included
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
