# Workload Conversion Record

- configsets/clickbench: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `clickbench`
- **Converted at**: `2026-12-26T11:29:56Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `flush-index`
- `q43-hourly-pageviews`
- `dsl-q19-user-minute-search (not translated: multi_terms agg 'UserID|m|SearchPhrase' has a setting (an order other than by count or by a sub-aggregation, min_doc_count, missing, a script) that is not translated)`
- `dsl-q28-counter-url-length (not translated: avg aggregation 'l' has a script that is not '_value + N', '_value - N' or '_value * N' on a field's sum)`
- `dsl-q29-referer-analysis (not translated: composite agg 'composite_buckets' has a source that is not a plain terms source)`
- `dsl-q40-traffic-source-analysis (not translated: multi_terms agg 'TraficSourceID|SearchEngineID|AdvEngineID|Src|Dst' has a setting (an order other than by count or by a sub-aggregation, min_doc_count, missing, a script) that is not translated)`
- `wait-for-recovery`
- `restore-snapshot`
- `create-snapshot-repository`
- `put-settings`

### Why they were left out

- it flushes one index to disk after indexing; Solr's commit after indexing already writes the index and makes it searchable in one step: `flush-index`
- it is a search in PPL, the piped query language of OpenSearch's SQL plugin (/_plugins/_ppl), which Solr does not have; the nearest Solr form is its SQL handler (/sql, another language, a module to enable) and needs a translation per query; its statement in Solr's SQL was tried and refused: a group key span() has no form in Solr's SQL, which has no date truncation; a streaming expression was tried too and refused: 'head N from M' has a streaming form only after a count, sum, min, max or avg by group keys: `q43-hourly-pageviews`
- operation type 'wait-for-recovery' has no Solr counterpart: `wait-for-recovery`
- snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart: `restore-snapshot`, `create-snapshot-repository`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `put-settings`

## Conversion Issues

- operation 'q01-count-all' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q02-count-adv-engine' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q03-sum-count-avg' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q04-avg-userid' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q05-distinct-userid' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q06-distinct-searchphrase' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q07-min-max-eventdate' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q08-group-by-adv-engine' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q09-region-users' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q10-region-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q11-mobile-phone-model' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q12-mobile-phone-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q13-search-phrase-count' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q14-search-phrase-users' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q15-search-engine-phrase' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q16-user-activity' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q17-user-search-activity' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q18-user-search-limit' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q19-user-minute-search' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q20-specific-user' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q21-google-urls' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q22-google-search-phrases' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q23-google-title-search' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q24-google-urls-sorted' is a PPL selection of every field written for Solr's select handler
- operation 'q25-search-phrases-by-time' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q26-search-phrases-sorted' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q27-search-phrases-multi-sort' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q28-counter-url-length' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q29-referer-analysis' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q30-resolution-width-sums' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q31-search-engine-client-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q32-watch-client-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q33-watch-client-all' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q34-url-popularity' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q35-url-with-constant' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q36-client-ip-variations' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q37-counter-62-urls' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q38-counter-62-titles' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q39-counter-62-links' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q40-traffic-source-analysis' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q41-url-hash-date' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q42-window-client-dimensions' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- test_procedures/common/snapshot-ops.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 60 column 28 (char 1217)); converted as text, not as JSON
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 7 column 5 (char 208)); copied verbatim
- create-collection: OpenSearch index settings dropped, Solr does not read them
- operation 'q01-count-all' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q02-count-adv-engine' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q03-sum-count-avg' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q04-avg-userid' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q05-distinct-userid' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q06-distinct-searchphrase' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q07-min-max-eventdate' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q08-group-by-adv-engine' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q09-region-users' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q10-region-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q11-mobile-phone-model' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q12-mobile-phone-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q13-search-phrase-count' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q14-search-phrase-users' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q15-search-engine-phrase' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q16-user-activity' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q17-user-search-activity' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q18-user-search-limit' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q19-user-minute-search' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q20-specific-user' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q21-google-urls' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q22-google-search-phrases' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q23-google-title-search' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q24-google-urls-sorted' is a PPL selection of every field written for Solr's select handler
- operation 'q25-search-phrases-by-time' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q26-search-phrases-sorted' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q27-search-phrases-multi-sort' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q28-counter-url-length' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q30-resolution-width-sums' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q31-search-engine-client-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q32-watch-client-stats' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q33-watch-client-all' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q34-url-popularity' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q35-url-with-constant' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q36-client-ip-variations' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q37-counter-62-urls' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q38-counter-62-titles' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q39-counter-62-links' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q40-traffic-source-analysis' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- operation 'q41-url-hash-date' is a PPL query written as a statement of Solr's SQL handler (/sql): start Solr with the module sql
- operation 'q42-window-client-dimensions' is a PPL query written as a streaming expression over /export, which Solr runs without a module
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- procedure 'clickbench' runs statements of Solr's SQL handler: it is not the default and needs the module sql
- procedure 'clickbench-test' runs statements of Solr's SQL handler: it is not the default and needs the module sql
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- common/snapshot-ops.json: the check-cluster-health task written as in the shared parts
- common/snapshot-ops.json: the optimize operation written as in the shared parts
- common/snapshot-ops.json: the commit-after-force-merge task written as in the shared parts
- common/snapshot-ops.json: the wait-until-merges-finish task written as in the shared parts
- index.json: the index sort it declares was not applied: only a sort named in a procedure's index settings is carried over, and every procedure here runs on an unsorted collection
- removed procedure 'datafusion-ppl': upstream runs the queries of the `clickbench` procedure a second time for DataFusion, an engine of OpenSearch
- removed task of 'q43-hourly-pageviews' in test-schedule.json
- removed inline task of type 'put-settings' in mustang-clickbench-schedule.json
- removed task of 'q43-hourly-pageviews' in mustang-clickbench-schedule.json
- removed inline task of type 'put-settings' in clickbench-schedule.json
- removed task of 'q43-hourly-pageviews' in clickbench-schedule.json
- removed task of 'dsl-q19-user-minute-search' in dsl-clickbench-schedule.json
- removed task of 'dsl-q28-counter-url-length' in dsl-clickbench-schedule.json
- removed task of 'dsl-q40-traffic-source-analysis' in dsl-clickbench-schedule.json
- removed task of 'dsl-q19-user-minute-search' in dsl-clickbench-test-schedule.json
- removed task of 'dsl-q28-counter-url-length' in dsl-clickbench-test-schedule.json
- removed task of 'dsl-q40-traffic-source-analysis' in dsl-clickbench-test-schedule.json
- removed test_procedures/ppl/mustang-clickbench-schedule.json: only a procedure that was left out collected it
- procedure 'dsl-clickbench' is the default: the upstream default was left out and a workload needs one
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- a composite aggregation with a date_histogram source is written as the date_histogram facet and its size is not carried: the composite returns the first size non-empty buckets by key, the facet every bucket of the range, so a range with more than size buckets returns more here
- a sum of '_value <op> N' is written as sum(if(exists(f),<op>(f,N),0)): a document without a value adds nothing, as in OpenSearch (a plain sum(add(f,N)) would add N for it)
- a terms or multi_terms aggregation ordered by a sub-aggregation is written as a facet sorted by it: OpenSearch breaks a tie by the key ascending, Solr by its own order, so a bucket at the border of the size may differ where two buckets tie
- cardinality is written as hll(<field>): the facet function hll() has a fixed size (log2m 13) and takes no parameters (the stats component has its own accuracy parameter); the count is exact only for a single-valued string field in one collection, an estimate for a number or a date even on one shard, and an estimate within about 1 % across shards or collections, so it differs from OpenSearch's estimate by the two methods' error once a field has many distinct values
- multi_terms value_type only says how OpenSearch renders a key (a date as epoch milliseconds); the buckets are the same, and Solr renders the key in the field's own type
- timeout is written as timeAllowed: past that time each engine returns the hits it has collected and says so (timed_out in OpenSearch, partialResults in Solr)
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'clickbench')
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
