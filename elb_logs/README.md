# elb_logs workload

Access logs of an Application Load Balancer: 56,048,585 documents (2.76 GB compressed), one per request, with the request line broken out into method, URL, host, path and query. This workload is the OpenSearch Benchmark workload of the same name, converted with `solr-orbit convert-workload`, with one addition: the 37 queries of the original are written in PPL, which Solr does not have, so they are rewritten by hand as Solr requests (see `SQL.md`).

## The corpus

`base-url` points at the corpus of the original workload; Solr Orbit downloads `documents.json.bz2` the first time. With `--test-mode` the workload reads `documents-1k.json.bz2`, the first 1,000 documents.

## Quick start

The queries need the `sql` module on the Solr node (`SOLR_MODULES=sql`).

```bash
# Short check: indexes 1,000 documents and runs each of the 37 requests once
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=elb_logs \
  --test-procedure=sql-test \
  --test-mode

# The whole corpus and the queries
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=elb_logs \
  --test-procedure=sql
```

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts-index-only` | ✓ | Indexes the whole corpus. No queries, so it needs no module. |
| `sql` | | Indexes the corpus, then runs the 37 requests in `SQL.md`. |
| `sql-test` | | The same, with one iteration of each request: a short run to check the setup. |

The upstream default runs the PPL queries and is left out, with `put-settings`.

## Parameters

* `bulk_indexing_clients` (default: 8), `bulk_size` (5000), `ingest_percentage` (100): indexing
* `collection_name` (default: `elb_logs`), `num_shards` (1), `replication_factor` (2), `configset_path`: the collection
* `cluster_health` (default: `green`), `request_timeout` (60), `error_level` (`non-fatal`)
* `search_clients` (default: 1), `target_throughput` (2), `warmup_iterations` (100), `test_iterations` (100): the queries
* `date_range_start`, `date_range_end` (default: `2026-09-14T05:05:00Z`, `2026-10-09T21:00:00Z`, the span of the corpus): the window of the query `t1-20`

## License & Attribution

The corpus is generated data of the original workload, hosted by it, and carries no license statement there. The JSON configurations, the Solr configuration set, the operations and the test procedures of this directory are converted from the OpenSearch Benchmark workload `elb_logs` (https://github.com/opensearch-project/opensearch-benchmark-workloads), under Apache License 2.0, which applies here too.
