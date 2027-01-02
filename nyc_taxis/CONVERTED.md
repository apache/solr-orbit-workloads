# Workload Conversion Record

- configsets/nyc_taxis: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `nyc_taxis`
- **Converted at**: `2026-12-25T17:37:34Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `autohisto_agg (auto_date_histogram)`
- `auto_date_histogram (auto_date_histogram)`
- `auto_date_histogram_with_tz (auto_date_histogram)`
- `auto_date_histogram_with_metrics (auto_date_histogram)`
- `create-snapshot-repository`
- `delete-snapshot`
- `create-snapshot`
- `wait-for-snapshot-creation`
- `restore-snapshot`

### Why they were left out

- auto_date_histogram picks its bucket interval from the matched data while the aggregation runs; Solr has no such aggregation and a range facet takes the interval in the request, so a port would time a fixed-gap range facet, not the operation: `autohisto_agg (auto_date_histogram)`, `auto_date_histogram (auto_date_histogram)`, `auto_date_histogram_with_tz (auto_date_histogram)` and 1 more
- snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart: `create-snapshot-repository`, `delete-snapshot`, `create-snapshot` and 2 more

## Conversion Issues

- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 8 column 9 (char 437)); converted as text, not as JSON
- POST /nyc_taxis/_refresh: written as a commit, which flushes to disk, where the original only reopens the reader, 1 client every 30 s
- GET /_stats: written as the cluster state, without the index statistics of the original call, 1 client every 10 s
- POST /nyc_taxis/_refresh: written as a commit, which flushes to disk, where the original only reopens the reader, 1 client every 30 s
- GET /_stats: written as the cluster state, without the index statistics of the original call, 1 client every 10 s
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- test_procedures/longevity.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ':' delimiter: line 56 column 13 (char 1545)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- test_procedures/searchable-snapshot.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 40 column 13 (char 1162)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- GET /_stats: written as the cluster state, without the index statistics of the original call, 1 client every 10 s
- POST /nyc_taxis/_refresh: written as a commit, which flushes to disk, where the original only reopens the reader, 1 client every 30 s
- create-collection: OpenSearch index settings dropped, Solr does not read them
- GET /_stats: written as the cluster state, without the index statistics of the original call, 1 client every 10 s
- POST /nyc_taxis/_refresh: written as a commit, which flushes to disk, where the original only reopens the reader, 1 client every 30 s
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- longevity.json: the check-cluster-health task written as in the shared parts
- longevity.json: the optimize operation written as in the shared parts
- longevity.json: the commit-after-force-merge task written as in the shared parts
- longevity.json: the wait-until-merges-finish task written as in the shared parts
- longevity.json: the check-cluster-health task written as in the shared parts
- searchable-snapshot.json: the check-cluster-health task written as in the shared parts
- searchable-snapshot.json: the optimize operation written as in the shared parts
- searchable-snapshot.json: the commit-after-force-merge task written as in the shared parts
- config set nyc_taxis_sorted: the merge policy sorts the index by pickup_datetime desc, as default.json asks
- default.json: the index setting(s) index.codec next to the refresh interval or translog size are not carried over
- config set nyc_taxis_fast: a soft commit every 30000 ms and a hard commit when the log passes 4g, as default.json asks
- default.json: the index setting(s) index.codec next to the refresh interval or translog size are not carried over
- default.json: the refresh interval or translog size next to an index sort was not applied; the sort is carried over and these two are not
- removed procedure 'searchable-snapshot': it benchmarks searchable snapshots, which mount a snapshot as a remote index; Solr has no counterpart
- removed task of 'autohisto_facet' in longevity.json
- removed task of 'autohisto_facet' in longevity.json
- removed task of 'autohisto_facet' in default.json
- test_procedures/longevity.json: search.default_search_timeout of procedure 'search-longevity-test' is set as timeAllowed of the collection (/select and /query) after it is created, when default_search_timeout gives a timeout
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'nyc_taxis')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## workload.py: to port

`workload.py` is copied as it is. Each source it registers is marked with a `# TODO(solr-orbit)` comment in the file and listed here with its line:

- line 69, `register_standard_value_source('range', 'total_amount')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 71, `register_standard_value_source('distance_amount_facet', 'trip_distance')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 73, `register_standard_value_source('autohisto_facet', 'dropoff_datetime')`: its operation is left out of this workload; remove this line
- line 75, `register_standard_value_source('date_range_facet', 'dropoff_datetime')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 77, `register_standard_value_source('date_range_calendar_interval', 'dropoff_datetime')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 79, `register_standard_value_source('date_range_calendar_interval_with_tz', 'dropoff_datetime')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 81, `register_standard_value_source('date_range_fixed_interval', 'dropoff_datetime')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 83, `register_standard_value_source('date_range_fixed_interval_with_tz', 'dropoff_datetime')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 85, `register_standard_value_source('date_range_fixed_interval_with_metrics', 'dropoff_datetime')`: draws the values that --randomization-enabled puts into the operation's query; a date must be an ISO 8601 instant in UTC, as Solr reads it
- line 87, `register_standard_value_source('auto_date_range', 'dropoff_datetime')`: its operation is left out of this workload; remove this line
- line 89, `register_standard_value_source('auto_date_range_with_tz', 'dropoff_datetime')`: its operation is left out of this workload; remove this line
- line 91, `register_standard_value_source('auto_date_range_with_metrics', 'dropoff_datetime')`: its operation is left out of this workload; remove this line
- line 94, `register_runner('delete-snapshot', delete_snapshot)`: its operation is left out of this workload; remove this line

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
