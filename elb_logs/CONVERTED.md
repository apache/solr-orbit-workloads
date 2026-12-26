# Workload Conversion Record

- configsets/elb_logs: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `elb_logs`
- **Converted at**: `2026-12-25T17:37:32Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `flush-index`
- `put-settings`

### Why they were left out

- it flushes one index to disk after indexing; Solr's commit after indexing already writes the index and makes it searchable in one step: `flush-index`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `put-settings`

## Conversion Issues

- operation 't1-01-status-504' is a PPL selection of every field written for Solr's select handler
- operation 't1-03-5xx-count-5min-by-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-04-status-mix-over-time' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-05-hourly-requests-errors' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-06-5xx-rate' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-07-top-urls-5xx' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-08-5xx-newest-1000' is a PPL selection of every field written for Solr's select handler
- operation 't1-09-elb-vs-target-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-11-requests-per-client' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-13-top-verb-client' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-14-client-elb-url-counts' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-15-safari-urls' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-17-scanner-hunting' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-18-latency-errors-by-consumer' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-19-latency-per-backend' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-20-latency-percentiles-over-time' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-21-p95-latency-per-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-23-avg-processing-times' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-24-slowest-requests' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-27-timechart-by-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-28-distinct-clients' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-29-bytes-per-client' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-32-traffic-per-lb' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-33-one-day-rows' is a PPL selection of every field written for Solr's select handler
- operation 't1-34-oldest-100' is a PPL selection of every field written for Solr's select handler
- operation 't2-01-count-all' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-04-two-key-topn' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-05-near-unique-two-key' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-06-three-key-expression' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-07-topn-no-order' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-08-ninety-aggregates' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-09-ten-key-groupby' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-10-twenty-key-groupby' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-11-deep-pagination' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-13-regex-alternation' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-14-rex-extraction-topn' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-15-dedup-latest-per-key' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-16-numeric-point-lookup' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 7 column 9 (char 240)); copied verbatim
- create-collection: OpenSearch index settings dropped, Solr does not read them
- operation 't1-01-status-504' is a PPL selection of every field written for Solr's select handler
- operation 't1-03-5xx-count-5min-by-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-04-status-mix-over-time' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-05-hourly-requests-errors' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-06-5xx-rate' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-07-top-urls-5xx' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-08-5xx-newest-1000' is a PPL selection of every field written for Solr's select handler
- operation 't1-09-elb-vs-target-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-11-requests-per-client' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-13-top-verb-client' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-14-client-elb-url-counts' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-15-safari-urls' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-17-scanner-hunting' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-18-latency-errors-by-consumer' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-19-latency-per-backend' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-20-latency-percentiles-over-time' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-21-p95-latency-per-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-23-avg-processing-times' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-24-slowest-requests' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-27-timechart-by-status' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-28-distinct-clients' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't1-29-bytes-per-client' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-32-traffic-per-lb' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't1-33-one-day-rows' is a PPL selection of every field written for Solr's select handler
- operation 't1-34-oldest-100' is a PPL selection of every field written for Solr's select handler
- operation 't2-01-count-all' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-04-two-key-topn' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-05-near-unique-two-key' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-06-three-key-expression' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-07-topn-no-order' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-08-ninety-aggregates' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-09-ten-key-groupby' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-10-twenty-key-groupby' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-11-deep-pagination' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 't2-13-regex-alternation' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-14-rex-extraction-topn' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-15-dedup-latest-per-key' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 't2-16-numeric-point-lookup' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- procedure 'elb_logs' runs statements of Solr's SQL handler: it is not the default and needs the module sql
- procedure 'elb_logs-test' runs statements of Solr's SQL handler: it is not the default and needs the module sql
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- index.json: the index sort it declares was not applied: only a sort named in a procedure's index settings is carried over, and every procedure here runs on an unsorted collection
- removed inline task of type 'put-settings' in elb-logs-schedule.json
- procedure 'append-no-conflicts-index-only' is the default: the upstream default was left out and a workload needs one
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'elb_logs')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
