# clickbench workload

ClickBench is the web analytics benchmark of ClickHouse: analytical queries (counts, distinct counts, group-bys with
sorts and limits, URL and search phrase filters) over page hits from Yandex.Metrica, 99,997,497 documents (233 GB of
JSON, 23.7 GB compressed). This is the Solr form of the OpenSearch Benchmark workload `clickbench`, converted with
`solr-orbit convert-workload` (see [CONVERTED.md](CONVERTED.md)).

## The corpus is not hosted

There is no `base-url`: the corpus has to be downloaded by the user from the source, `https://datasets.clickhouse.com/hits_compatible/hits.json.gz`, and placed where Solr Orbit looks for it, `~/.solr-orbit/benchmarks/data/clickbench/hits.json.gz`, then run with `--offline`. With `--test-mode` the workload reads `hits-1k.json.gz` in the same directory, which is the first 1,000 lines of the corpus compressed.

## Quick start

```bash
# Sanity check against a local Solr: the 1,000 documents of the test-mode corpus
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=clickbench \
  --offline \
  --test-mode

# The whole corpus
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=clickbench \
  --offline
```

## Schema

One configset, `configsets/clickbench`, with one field for each column of the dataset.

| Fields | Type | Used by |
|---|---|---|
| `URL`, `Referer`, `Title`, `SearchPhrase`, `MobilePhoneModel` and the other text columns | string with doc values | pattern filters, grouping, distinct counts, sorting |
| `CounterID`, `AdvEngineID`, `RegionID`, `ResolutionWidth`, `IsRefresh` and the other integer columns | int or long with doc values | filters, grouping, sums and averages |
| `UserID`, `WatchID`, `URLHash`, `RefererHash` | long with doc values | grouping, distinct counts, filters |
| `EventDate`, `EventTime` | date with doc values | filters, sorting, minute buckets |

## Operations

Each query of ClickBench has a number, `q01` onwards. The workload has two sets of them.

* `dsl-q*`: Solr JSON requests with facets, from the search requests of the upstream workload.
* `sql-q*`, `stream-q*`, `select-q*`: Solr SQL (`/sql`), streaming expressions (`/stream`) and a select request, from
  the PPL queries of the upstream workload.

| Queries | Work |
|---|---|
| `q01` to `q07` | counts, sums, averages, distinct counts, minimum and maximum over the collection |
| `q08` to `q19` | groups by one or more columns, sorted by a count, a distinct count or the key |
| `q20` to `q24` | point lookup and `google` pattern filters on `URL` and `Title` |
| `q25` to `q27` | rows sorted by time and search phrase |
| `q28` to `q30` | aggregates over computed values, and sums |
| `q31` to `q36` | groups with many distinct keys |
| `q37` to `q43` | page views of one counter in one month, grouped and paged |
| `q44`, `q45` | several range filters together (`dsl` only) |
| `dsl-streaming-nested-string-terms` | terms facet on `URL` under a terms facet on `SearchPhrase` |

Left out:

* `dsl-q19`, `dsl-q29` and `dsl-q40` group by a computed key, and `dsl-q28` averages a script. Solr's JSON facets have
  no form for these. Their PPL forms are here as `stream-q19-user-minute-search`, `stream-q28-counter-url-length`,
  `stream-q40-traffic-source-analysis` and `stream-q29-referer-analysis`. No procedure runs the last one, as upstream
  does not schedule it.
* The PPL form of `q43`: Solr SQL has no date truncation. `q43` exists as `dsl-q43-hourly-pageviews`.
* `put-settings`, the snapshot operations and `wait-for-recovery`.
* The upstream `datafusion-ppl` procedure, which runs the queries of `clickbench` a second time for DataFusion, an engine
  of OpenSearch.

## Notes on the Solr side

* Solr drops `OFFSET` on an aggregation without an error. `sql-q39-counter-62-links` and `sql-q41-url-hash-date` return
  the first page, not the page at the offset.
* `stream-q40-traffic-source-analysis` and `stream-q42-window-client-dimensions` have no way to skip rows. They return
  the first 1,010 and 10,010 groups; the page the query asks for is the last 10.
* `/sql` and `/stream` answer `200` with an `EXCEPTION` row when they refuse a request, so the error rate of a run does
  not show it. Read the rows. SQL needs `SOLR_MODULES=sql`.
* Streaming expressions read the matching documents through `/export`: a large corpus needs heap on the node.
  `stream-q29-referer-analysis` also sorts the rows in the memory of one node.
* In the `dsl` queries a distinct count is `hll()`. Over a number, such as `UserID`, it is an estimate, and it differs
  from the upstream estimate.
* The `dsl` operations set `timeAllowed` to 60000. A search that takes longer than a minute returns partial results.
* Empty strings are kept in string fields only. A numeric or date field gets no value.
* The index sort that upstream declares is not applied: every procedure runs on an unsorted collection.
* The collection has one shard by default. Set `num_shards` for more. Facet counts over several shards are approximate;
  `overrequest` and `refine` are what make each shard return more terms.

## Test procedures

| Name | Description |
|------|-------------|
| `dsl-clickbench` (default) | Indexes the corpus and runs 41 `dsl-q*` queries, each in its own task. |
| `dsl-clickbench-test` | The same with one iteration of each query: a short run to check the setup. |
| `clickbench` | Indexes the corpus and runs 41 `sql-q*`, `stream-q*` and `select-q*` queries. Needs `SOLR_MODULES=sql`. |
| `clickbench-test` | The same with one iteration of each query. |
| `streaming-agg-clickbench` | Indexes the corpus and runs the aggregation queries the upstream workload names streaming-eligible: `q13`, `q16`, `q22`, `q34` to `q39` and `dsl-streaming-nested-string-terms`. |

The upstream default runs PPL. `dsl-clickbench` is the default here.

## Parameters

* `bulk_indexing_clients` (default: 8), `bulk_size` (5000), `ingest_percentage` (100): indexing
* `collection_name` (default: `clickbench`), `num_shards` (1), `replication_factor` (2), `configset_path`: the collection
* `error_level` (`non-fatal`). `optimize_timeout` (600) is the timeout of each `optimize`; a `request_timeout` that a run sets applies to it too
* `search_clients` (default: 1), `target_throughput` (2), `warmup_iterations` (100), `test_iterations` (100), `warmup_time_period` (120): the queries
* `date_range_start`, `date_range_end`: the range of the buckets of `dsl-q43-hourly-pageviews`, a count by minute (default: `2013-07-01T00:00:00Z` to `2013-08-02T00:00:00Z`, the month the hits were collected in). Rows with an `EventTime` outside the range are in no bucket

## License & Attribution

### Dataset license

**Source**: the ClickHouse hits dataset from Yandex.Metrica, https://datasets.clickhouse.com/hits_compatible/hits.json.gz
**License**: CC BY-NC-SA 4.0 (Creative Commons Attribution-NonCommercial-ShareAlike 4.0)
**Copyright**: © Yandex LLC

The dataset is not in this repository and is not hosted by it; it is downloaded by the user from the source above, under its license, which does not allow commercial use. When benchmark results are published: credit the ClickHouse/Yandex.Metrica dataset, link the source, state the CC BY-NC-SA 4.0 license and describe the modifications made.

### Workload configuration license

Apache License 2.0. It applies to the JSON configurations, the Solr configuration set, the operations and the test procedures of this directory, which are converted from the OpenSearch Benchmark workload `clickbench` (https://github.com/opensearch-project/opensearch-benchmark-workloads), also under Apache License 2.0.
