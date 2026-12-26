# elb_logs workload

Queries of log analysis on the access logs of an Application Load Balancer: 56,048,585 documents, one per request, with
the request line broken out into method, URL, host, path and query (86 GB of JSON, 2.76 GB compressed). This is the Solr
form of the OpenSearch Benchmark workload `elb_logs`, converted with `solr-orbit convert-workload` (see
[CONVERTED.md](CONVERTED.md)). The 38 queries of the original are written in PPL, which Solr does not have, so the
conversion writes them as Solr requests (see [SQL.md](SQL.md)).

## The corpus

`base-url` points at the corpus of the original workload; Solr Orbit downloads `documents.json.bz2` the first time. With `--test-mode` the workload reads `documents-1k.json.bz2`, the first 1,000 documents.

## Quick start

The queries need the `sql` module on the Solr node (`SOLR_MODULES=sql`).

```bash
# Short check: indexes 1,000 documents and runs each of the 38 requests once
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=elb_logs \
  --test-procedure=elb_logs-test \
  --test-mode

# The whole corpus and the queries
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=elb_logs \
  --test-procedure=elb_logs
```

## Schema

One configset, `configsets/elb_logs`.

| Fields | Type | Used by |
|---|---|---|
| `@timestamp` | date with doc values | time windows, time buckets, sorting |
| `elb_status_code`, `target_status_code`, `client_port` | int with doc values | filters, grouping, counts |
| `request_processing_time`, `target_processing_time`, `response_processing_time` | double with doc values | averages, percentiles, slowest requests |
| `received_bytes`, `sent_bytes` | long with doc values | sums, grouping |
| `client_ip`, `target_ip`, `elb`, `http_method`, `url_path`, `request`, `request_url`, `user_agent`, `trace_id`, `conn_trace_id` and others | string with doc values | grouping, distinct counts, regular expressions, sorting |
| `request_creation_time` (date), `target_port`, `matched_rule_priority` (int) | | grouping or stored only |

## Operations

The 38 requests of the `elb_logs` procedure. The name starts with the Solr handler: `select-` (select handler), `sql-`
(SQL handler), `stream-` (streaming expression). `t1-*` is the ELB analysis set, `t2-*` the engine stress set.

| Operations | What Solr does |
|---|---|
| `select-t1-01-status-504`, `select-t1-08-5xx-newest-1000`, `select-t1-33-one-day-rows`, `select-t1-34-oldest-100` | returns rows, filtered and sorted |
| `stream-t1-03-5xx-count-5min-by-status`, `stream-t1-04-status-mix-over-time`, `stream-t1-05-hourly-requests-errors`, `stream-t1-27-timechart-by-status` | counts per time bucket |
| `stream-t1-18-latency-errors-by-consumer`, `stream-t1-19-latency-per-backend`, `stream-t1-20-latency-percentiles-over-time`, `stream-t1-21-p95-latency-per-status`, `sql-t1-23-avg-processing-times`, `stream-t1-24-slowest-requests` | latency: averages, percentiles, slowest requests |
| `sql-t1-07-top-urls-5xx`, `stream-t1-09-elb-vs-target-status`, `sql-t1-11-requests-per-client`, `sql-t1-13-top-verb-client`, `sql-t1-14-client-elb-url-counts`, `stream-t1-29-bytes-per-client`, `stream-t1-32-traffic-per-lb`, `sql-t2-04-two-key-topn`, `stream-t2-05-near-unique-two-key`, `stream-t2-06-three-key-expression`, `sql-t2-07-topn-no-order`, `stream-t2-09-ten-key-groupby`, `stream-t2-10-twenty-key-groupby`, `sql-t2-11-deep-pagination`, `stream-t2-15-dedup-latest-per-key` | groups by one or more columns, up to twenty |
| `stream-t1-06-5xx-rate`, `sql-t1-28-distinct-clients`, `sql-t2-01-count-all`, `stream-t2-08-ninety-aggregates`, `sql-t2-16-numeric-point-lookup` | totals over the collection or a filter |
| `stream-t1-15-safari-urls`, `stream-t1-17-scanner-hunting`, `stream-t2-13-regex-alternation`, `stream-t2-14-rex-extraction-topn` | regular expressions over strings |

Left out: the upstream default procedure, which runs the PPL queries, and `put-settings`, which sets a cluster setting.

## Notes on the Solr side

- Solr drops `OFFSET` on an aggregation without an error. `sql-t2-11-deep-pagination` therefore returns the first page,
  not the page at 10000, and its time is not that of the deep page. See [SQL.md](SQL.md).
- Percentiles (`t1-18`, `t1-19`, `t1-20`, `t1-21`) are approximate, and the two engines use different t-digest classes.
  On a small group or a long tail the values can differ a lot, the rows that a sort by a percentile puts first can
  differ, and Solr's value can change after the same file is loaded again.
- `sql-t2-07-topn-no-order` asks for ten groups with no order. Which ten come back is not defined.
- Solr answers `200` with an `EXCEPTION` row when it refuses a statement, so the error rate of a run does not show it.
  Read the rows.
- The collection has one shard by default. Set `num_shards` for more.

## Test procedures

| Name | Description |
|------|-------------|
| `append-no-conflicts-index-only` (default) | Indexes the whole corpus. No queries, so it needs no module. |
| `elb_logs` | Indexes the corpus, then runs the 38 requests. |
| `elb_logs-test` | The same, with one iteration of each request: a short run to check the setup. |

## Parameters

* `bulk_indexing_clients` (default: 8), `bulk_size` (5000), `ingest_percentage` (100): indexing
* `collection_name` (default: `elb_logs`), `num_shards` (1), `replication_factor` (1), `configset_path`: the collection
* `error_level` (`non-fatal`). `optimize_timeout` (600) is the timeout of each `optimize`; a `request_timeout` that a run sets applies to it too
* `search_clients` (default: 1), `target_throughput` (2), `warmup_iterations` (100), `test_iterations` (100): the queries
* `date_range_start`, `date_range_end` (default: `2026-09-14T00:00:00Z`, `2026-10-10T00:00:00Z`, the days the corpus covers): the window of the query `t1-20`

## License & Attribution

The corpus is generated data of the original workload, hosted by it, and carries no license statement there. The JSON configurations, the Solr configuration set, the operations and the test procedures of this directory are converted from the OpenSearch Benchmark workload `elb_logs` (https://github.com/opensearch-project/opensearch-benchmark-workloads), under Apache License 2.0, which applies here too.
