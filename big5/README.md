# big5 workload

This workload indexes a synthetic corpus of 116,000,000 log documents (about 100 GB as JSON) and runs
queries from five areas against the resulting Solr collection: text querying, sorting, date
histograms, range queries and terms aggregations. It is the Solr form of the _Big5_ workload, derived
from the Elasticsearch vs. OpenSearch comparison benchmark.

## The "Big 5" areas

1. **Text querying.** Free-text and phrase queries, `query_string` queries, a `term` query on a path.
2. **Sorting.** Sorts on a date, a number and a string, with and without a query, and paging by cursor.
3. **Date histogram.** Hourly and minute range facets over the 12 days of the corpus, a daily composite.
4. **Range queries.** Numeric and date ranges, ranges combined with terms, range facets with statistics.
5. **Terms aggregation.** Terms facets of low and high cardinality, `multi_terms`, composite terms, `cardinality`,
   significant terms and field collapsing.

## Prerequisites

- Solr 10.1.0 on one node or more. The `sql` test procedure needs the `sql` module: start Solr with `SOLR_MODULES=sql`.
- Disk for the corpus: 6.0 GB compressed (`bz2`, the default) or 7.3 GB (`zstd`, with `use_zstd:true`), 100 GB as JSON.
  The collection takes about 55 GB with the default schema.
- A client timeout that is long enough: some operations of the full corpus take longer than a minute.

## Quick start

```bash
# Check the setup on 1,000 documents and with one iteration per operation
solr-orbit run \
  --pipeline=benchmark-only \
  --target-hosts=localhost:8983 \
  --workload-path=big5 \
  --test-mode \
  --workload-params="replication_factor:1"

# The full corpus, the default test procedure
solr-orbit run \
  --pipeline=benchmark-only \
  --target-hosts=localhost:8983 \
  --workload-path=big5 \
  --workload-params="replication_factor:1"
```

`replication_factor` is 2 by default, which a collection on one node cannot have.

## Example document

The corpus holds nested JSON documents. Solr's `/update/json/docs` flattens an object into fields named
after its path, so `metrics.size` is the field `metrics_size`, and `message` and `tags` hold more than one value.

```json
{
  "@timestamp": "2023-01-01T00:21:29.000Z",
  "aws.cloudwatch": {"log_stream": "bronzeshirt", "ingestion_time": "2024-03-13T06:40:26.768Z", "log_group": "/var/log/messages"},
  "cloud": {"region": "ap-east-1"},
  "log.file.path": "/var/log/messages/bronzeshirt",
  "input": {"type": "aws-cloudwatch"},
  "data_stream": {"namespace": "default", "type": "logs", "dataset": "generic"},
  "process": {"name": "httpd"},
  "message": "2024-03-13T06:40:26.768Z Mar 13 06:40:26 ip-104-225-84-201 httpd: horse palm lancer frillsalmon",
  "event": {"id": "yellowterrier", "ingested": "2024-03-13T05:46:12.768635619Z", "dataset": "generic"},
  "host": {"name": "torchmoth"},
  "metrics": {"size": 3573, "tmin": 923},
  "agent": {"id": "9d0fd4b2-0cf1-4b9b-9ad1-61e46657134d", "name": "torchmoth", "type": "filebeat", "version": "8.8.0",
            "ephemeral_id": "9d0fd4b2-0cf1-4b9b-9ad1-61e46657134d"},
  "tags": ["preserve_original_event"]
}
```

What the corpus holds, for choosing the values of a query: `@timestamp` runs from 2023-01-01T00:00:00Z to
2023-01-13T01:59:58Z, `metrics.size` from 1000 to 9999, `metrics.tmin` from 1 to 1999, and each
`aws.cloudwatch.log_stream` has 4,000, 8,000, 12,000 or 16,000 documents.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `big5` | ✓ | Creates the collection, indexes the corpus, force-merges, then runs 51 search tasks. |
| `test` | | The same setup, then two tasks, `match-all` and `term`: a short run to check the setup. |
| `sql` | | The setup, then 44 requests written as Solr SQL (`/sql`) and streaming expressions (`/stream`). Needs `SOLR_MODULES=sql`. See [SQL.md](SQL.md). |
| `intra-segment` | | The setup, then 28 tasks that exercise a single segment: statistics, filters, span and interval queries, significant terms. See [INTRA-SEGMENT.md](INTRA-SEGMENT.md). |

## Search operations

The operations are defined in `operations/default.json`, `operations/intra-segment.json` and `operations/sql.json`.

| Area | Operations | Notes |
|------|------------|-------|
| Text | `term`, `query-string-on-message`, `query-string-on-message-filtered`, `query-string-on-message-filtered-sorted-num`, `high-frequency-and-count`, `high-frequency-or-count`, `prefix-count`, `wildcard-count`, `regexp-count` | The default field of a `query_string` is set, so that an unfielded word searches `message`; the last five count the documents (`size` 0, exact total) of two terms, a prefix, a wildcard and a regular expression over the terms of `message` |
| Sorting | `desc_sort_timestamp`, `asc_sort_timestamp`, `sort_numeric_*`, `sort_keyword_*`, `*_with_cursor_timestamp`, `cursor_pagination` | A `search_after` is a `cursorMark` that holds the instant in milliseconds; the sort has the `id` as its tie-break |
| Date histogram | `date_range_hourly_facet`, `date_range_hourly_with_filter_facet`, `date_range_minute_facet`, `composite-date_range-daily` | The hourly window is `date_range_start` to `date_range_end`, 2023-01-01T00:00:00Z to 2023-01-13T02:00:00Z, the whole corpus (290 buckets) |
| Range | `range`, `range-numeric`, `range_field_*`, `range-facet-1`, `range-facet-2`, `range-with-metrics` | The values of five of them are changed, see [VALUES.md](VALUES.md) |
| Terms | `keyword-terms`, `keyword-terms-low-cardinality`, `multi_terms-keyword`, `composite-terms`, `composite_terms-keyword`, `cardinality-facet-*`, `field-collapsing-*` | `cardinality` is `hll()`; collapsing is Solr's grouping |
| Significant terms | `terms-significant-1`, `terms-significant-2` | Defined; no test procedure schedules them |

Not in this workload: the two `auto_date_histogram` operations (Solr's range facet takes its interval in the
request, so they would measure a different thing), `top_hits` under `terms`, and the gRPC procedure (Solr has no
gRPC front end for requests). The PPL queries are the operations of `sql`.

## Parameters

Pass parameters with `--workload-params`, inline or as a JSON file. A value that holds a colon needs a
`solr-orbit` that splits `key:value` on the first colon.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `collection_name` | `big5` | The collection to create and query |
| `corpus_size` | `100` | The corpus in GiB: `60` (69,223,950 documents), `100` (116,000,000), `880` or `1000`. Only `100` has been run |
| `use_zstd` | unset | Read the `zstd` corpus instead of the `bz2` one |
| `document_url`, `document_file`, `document_count`, `document_compressed_size_in_bytes` | | An alternate corpus |
| `num_shards` | `1` | Shards of the collection |
| `replication_factor` | `2` | Replicas of each shard, the leader included |
| `bulk_size` | `500` | Documents per request while indexing |
| `bulk_indexing_clients` | `8` | Clients that index |
| `ingest_percentage` | `100` | How much of the corpus is indexed, 0 to 100 |
| `error_level` | `non-fatal` | The level of response error that the bulk operation ignores |
| `warmup_time_period` | `120` | Seconds of warm-up for indexing |
| `max_segments` | unset | The number of segments that the force-merge leaves |
| `search_clients` | `1` | Clients that search |
| `warmup_iterations` | `200` | Warm-up iterations of each search task |
| `test_iterations` | `100` | Measured iterations of each search task |
| `target_throughput` | `2` | Requests per second of each search task; `0` or `""` does not throttle |
| `date_range_start`, `date_range_end` | 2023-01-01T00:00:00Z, 2023-01-13T02:00:00Z | The window of the hourly facets |

## Sample output

A run in test mode (1,000 documents, one iteration per task, one node, one shard) of the `big5` test procedure on Solr 10.1.0; `index-append`
sends the documents through `/update/json/docs`. The times of 1,000 documents say nothing about the full corpus: the run is the check that every task runs.

```
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 --workload-path=big5 --test-mode --workload-params="replication_factor:1"
[INFO] ✅ SUCCESS (took 44 seconds)
```

| Task | error rate | throughput (documents/s for `index-append`, requests/s for the others) |
|------|-----------|-----------|
| index-append | 0 % | 5193 |
| match-all | 0 % | 78 |
| desc_sort_timestamp | 0 % | 113 |
| term | 0 % | 97 |
| date_range_hourly_facet | 0 % | 41 |
| keyword-terms | 0 % | 68 |
| range-numeric | 0 % | 63 |
| cardinality-facet-high | 0 % | 165 |
| composite-terms | 0 % | 144 |
| field-collapsing-low-cardinality | 0 % | 67 |
| query-string-on-message | 0 % | 73 |
| range-facet-1 | 0 % | 143 |

All 52 tasks of the run, the six of the setup and the 46 searches, have an error rate of 0 %. `test` (8 tasks), `intra-segment` (34) and `sql` (50) run the same way.

## Considerations when using larger corpora

- Record the metrics in an external store; the in-memory store of a long run grows without limit.
- Use a load generator with 8 cores and 32 GB of memory, and disk for the corpus.
- Give the collection shards and replicas that spread the data evenly over several nodes.
- Set the client timeout to a value that the slowest operations fit in.
- Time: the 44 search tasks that were run on the full corpus on one node and one shard, with one warm-up and three
  iterations each and no throttling, took 9 minutes. With the defaults (200 warm-up and 100 measured iterations at 2 requests per second)
  a task takes five minutes or more, so a full run takes hours. Indexing through `index-append` has not been timed at this size.

## License

The corpus is synthetic log data produced by the data generator of the
[Elasticsearch vs. OpenSearch comparison benchmark](https://github.com/elastic/elasticsearch-opensearch-benchmark)
(Copyright 2023 Elastic, Apache License 2.0). See `LICENSE.txt` and `THIRD-PARTY.txt`.
