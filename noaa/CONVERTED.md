# Workload Conversion Record

- configsets/noaa-weather-data-2016: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `noaa`
- **Converted at**: `2026-12-25T17:37:34Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `range-auto-date-histo (auto_date_histogram)`
- `range-auto-date-histo-with-metrics (auto_date_histogram)`
- `range-auto-date-histo-with-time-zone (auto_date_histogram)`

### Why they were left out

- auto_date_histogram picks its bucket interval from the matched data while the aggregation runs; Solr has no such aggregation and a range facet takes the interval in the request, so a port would time a fixed-gap range facet, not the operation: `range-auto-date-histo (auto_date_histogram)`, `range-auto-date-histo-with-metrics (auto_date_histogram)`, `range-auto-date-histo-with-time-zone (auto_date_histogram)`

## Conversion Issues

- operation 'last_max_temp_per_station_top_metrics_10_sort_by' orders the buckets of a terms aggregation by the last document of each: written as a streaming expression over /export, which returns those documents and reads every match
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 9 column 9 (char 553)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- operation 'last_max_temp_per_station_top_metrics_10_sort_by' orders the buckets of a terms aggregation by the last document of each: written as a streaming expression over /export, which returns those documents and reads every match
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- default.json: the force-merge task named by its type written as in the shared parts
- default.json: the commit-after-force-merge task written as in the shared parts
- default.json: the force-merge task named by its type written as in the shared parts
- default.json: the commit-after-force-merge task written as in the shared parts
- removed task of 'range-auto-date-histo' in default.json
- removed task of 'range-auto-date-histo-with-metrics' in default.json
- removed task of 'range-auto-date-histo-with-time-zone' in default.json
- a top_hits or top_metrics that is not inside a bucket is written as the request's first documents by the sort field (limit = size, sort, fields; the metrics are the returned fields): of the documents that share the sort value one is returned, the one with the lowest internal id in each engine, so which one depends on how each was loaded and the two need not agree; compare the sort value, not the document
- geo_bounding_box reads the field <field>_ll, a LatLonPointSpatialField that the converter adds beside the point field: its box matches the same documents as OpenSearch's, while the point field's own type (location_rpt) matches 1.2 % more near the edge
- geohash_grid is written as a heatmap facet (a 2-D matrix of counts, not a list of cells) with gridLevel equal to the precision: a point on the edge of a cell lands in the lower cell where OpenSearch puts it in the upper one, and Solr walks a prefix tree where OpenSearch aggregates doc values, so the work is of a different kind
- geotile_grid is written as one query facet per tile of the zoom, 4^zoom of them, on the LatLonPointSpatialField companion
- terms collect_mode is not carried: it changes how much work OpenSearch does per bucket and never the buckets, and Solr has no switch for it, so the operation is the same request as the one without it
- terms execution_hint global_ordinals is written as method dv and map as method dvhash: both hints leave the buckets unchanged, and Solr's dvhash is keyed by global ordinal, not by value as OpenSearch's map is, so the two names select the same kind of work only in part
- top_hits of size 1 is a terms facet on the unique key, limit 1, ordered by the sort field's max (min when ascending), method dvhash: when several documents of a bucket share the sort value Solr returns the lowest id and OpenSearch the first in segment order, and Solr reads no _source, so the stored-field variants are the same request
- top_metrics is not an aggregation of OpenSearch 3.10.0 (HTTP 400, opensearch-project/OpenSearch#15025); it is written as a terms facet on the sort field, size buckets long, ordered by the index, with the metric fields as max: a row per distinct sort value, not per document, and when several documents share it the maxima may come from different documents
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'weather-data-2016')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
