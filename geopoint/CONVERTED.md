# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `geopoint`
- **Converted at**: `2026-12-25T09:59:17Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Conversion Issues

- create-collection: num_shards defaults to 1, as in solr-orbit-workloads; the OpenSearch Benchmark workload defaults number_of_shards to 5
- configsets/osmgeopoints: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 7 column 9 (char 459)); copied verbatim
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- config set osmgeopoints_fast: a soft commit every 30000 ms and a hard commit when the log passes 4g, as default.json asks
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- a polygon query needs JTS: the field type of the point or shape field carries spatialContextFactory="JTS" and the node must have jts-core on the server class path (for the Docker image, mount jts-core-1.19.0.jar at /opt/solr/server/lib/ext/); a jar in solrconfig.xml, sharedLib, a modules directory or the config set is not seen by Spatial4j
- geo_bounding_box reads the field <field>_ll, a LatLonPointSpatialField that the converter adds beside the point field: its box matches the same documents as OpenSearch's, while the point field's own type (location_rpt) matches 1.2 % more near the edge
- geo_distance (aggregation) is written as one query facet per range on <field>_ll, with geodist() in kilometres; the facet is named <name>_<from>-<to>
- geo_distance reads the field <field>_ll, a LatLonPointSpatialField that the converter adds beside the point field: it is the same Lucene distance query as OpenSearch's, while the point field's own type (location_rpt) matches more near the edge
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'osmgeopoints')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
