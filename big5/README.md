# big5 workload

Text search, sorting, date histograms, range queries and terms facets on log data: a synthetic corpus of 116,000,000
log documents, about 100 GB as JSON, in one Solr collection. It is the Solr form of the _Big5_ workload, derived from
the Elasticsearch vs. OpenSearch comparison benchmark, converted with `solr-orbit convert-workload` (see
[CONVERTED.md](CONVERTED.md)). Nine operations have other query values than the original, see [VALUES.md](VALUES.md).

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

`replication_factor` is 2 by default. On one node Solr puts both copies of the shard there: every document is indexed twice, and a query with no sort, or with equal sort values, can return other documents depending on which copy answers.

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

## Schema

One configset, `configsets/big5`.

| Fields | Type | Used by |
|---|---|---|
| `@timestamp` | date with doc values | range queries, sorting, date histograms |
| `message` | analysed text (standard tokenizer, stop words, lower case; synonyms at query time) | text queries, counts, the query of field collapsing |
| `process_name`, `cloud_region`, `aws_cloudwatch_log_stream`, `log_file_path`, `host_*`, `agent_name`, `event_id` | string with doc values | term queries, terms facets, sorting, grouping, cardinality |
| `metrics_size`, `metrics_tmin` | long with doc values | numeric ranges, sorting, statistics |
| `event_ingested` (date), `tags` and the other `agent_*`, `aws_cloudwatch_*`, `data_stream_*`, `ecs_version`, `event_dataset`, `input_type`, `meta_file` (string) | | stored and indexed |

## Operations

The searches of the default procedure, grouped by the work they do.

| Operations | What Solr does |
|---|---|
| `match-all`, `term`, `query-string-on-message`, `query-string-on-message-filtered`, `query-string-on-message-filtered-sorted-num` | returns documents: all, those of one log path, those that match a few words (also within a time window, also sorted by time) |
| `high-frequency-and-count`, `high-frequency-or-count`, `prefix-count`, `wildcard-count`, `regexp-count` | counts the matches of two terms, a prefix, a wildcard and a regular expression on `message`, returns no documents |
| `range`, `range-numeric`, `keyword-in-range`, `range_field_conjunction_big_range_big_term_query`, `range_field_disjunction_big_range_small_term_query`, `range_field_conjunction_small_range_small_term_query`, `range_field_conjunction_small_range_big_term_query`, `range_with_asc_sort`, `range_with_desc_sort` | date and number ranges, alone, with terms and with a sort |
| `desc_sort_timestamp`, `asc_sort_timestamp`, `desc_sort_timestamp_can_match_shortcut`, `asc_sort_timestamp_can_match_shortcut` | sorts by time |
| `sort_numeric_desc`, `sort_numeric_asc`, `sort_numeric_desc_with_match`, `sort_numeric_asc_with_match`, `sort_keyword_can_match_shortcut` | sorts by a number or a string |
| `desc_sort_with_cursor_timestamp`, `asc_sort_with_cursor_timestamp`, `cursor_pagination` | returns the page after a given time with `cursorMark`; reads 25 pages of 1,000 documents |
| `date_range_hourly_facet`, `date_range_hourly_with_filter_facet`, `date_range_minute_facet`, `composite-date_range-daily` | range facets on `@timestamp` by hour, minute and day |
| `range-facet-1`, `range-facet-2`, `range-with-metrics` | range facets on `metrics_size`, the last one with statistics per range |
| `keyword-terms`, `keyword-terms-low-cardinality`, `multi_terms-keyword`, `composite-terms`, `composite_terms-keyword` | terms facets, the last three nested over two or three fields |
| `cardinality-facet-low`, `cardinality-facet-high`, `cardinality-facet-high-2` | counts distinct values with `hll()` |
| `field-collapsing-high-cardinality`, `field-collapsing-low-cardinality` | groups the matches of a query by one field (Solr result grouping) |

The `sql` procedure runs the PPL queries of the original as Solr requests, see [SQL.md](SQL.md): `select-*` (select
handler), `sql-*` (SQL handler) and `stream-*` (streaming expressions). The `intra-segment` procedure runs `intra-*`
searches: statistics, filter and nested facets, span and interval queries, significant terms. See
[INTRA-SEGMENT.md](INTRA-SEGMENT.md).

Left out:

- `range-auto-date-histo`, `range-auto-date-histo-with-metrics` and their two PPL forms: Solr's range facet takes its
  interval in the request and cannot choose it from the data.
- The gRPC operations: Solr has no gRPC front end for requests.

## Notes on the Solr side

- The collection has one shard by default, as the upstream index. Set `num_shards` for more. Facet counts over several
  shards are approximate; `overrequest` and `refine` are what make each shard return more terms.
- The upstream `*_no_can_match_shortcut` operations are left out: they turn off a shard pre-filter that Solr does not
  have, so each would send the same request as its `can_match_shortcut` twin.
- `relatedness()`, used by `intra-significant-terms-facet`, is a different measure from the one significant terms use
  upstream, so the term lists differ. Terms with a score of 0 or less can appear at the end.
- `sql-terms-significant-1` and `sql-terms-significant-2` count pairs of values. They compute no significance score.
- Cardinality is `hll()`. On the string fields used here it is exact on a one-shard collection and a HyperLogLog
  estimate across shards.
- Percentiles are approximate. `intra-percentile-ranks-facet` returns the number of documents at or below each value,
  not a percentage.
- The variance and standard deviation of `intra-extended-stats-facet` are the sample ones.
  `intra-matrix-stats-facet` returns sums, from which the reader computes the statistics.
- `intra-terms-top-hits-facet` returns the three lowest ids of each bucket, not the documents upstream returns.
- `intra-min-score-facet` applies its threshold to Solr's score, so it keeps other documents than upstream.
- `intra-search-after-facet` continues among equal sort values by `id`.
- `/sql` and `/stream` can answer HTTP 200 with an `EXCEPTION` row for a refused statement, so the error rate of a run
  does not show it. Read the rows.

## Test procedures

| Name | Description |
|------|-------------|
| `big5` (default) | Creates the collection, indexes the corpus, force-merges, then runs the 48 searches. |
| `test` | The same setup, then `match-all` and `term`: a short run to check the setup. |
| `sql` | The setup, then 44 requests in Solr SQL, streaming expressions and select requests. Needs `SOLR_MODULES=sql`. |
| `sql-test` | The setup, then `select-default` only. |
| `intra-segment` | The setup, then 29 `intra-*` searches. |

## Parameters

Pass parameters with `--workload-params`, inline or as a JSON file. A value that holds a colon needs a
`solr-orbit` that splits `key:value` on the first colon.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `collection_name` | `big5` | The collection to create and query |
| `corpus_size` | `100` | The corpus in GiB: `60` (69,223,950 documents), `100` (116,000,000), `880` or `1000`. Only `100` has been run |
| `use_zstd` | unset | Read the `zstd` corpus instead of the `bz2` one |
| `document_url`, `document_file`, `document_count`, `document_compressed_size_in_bytes`, `document_uncompressed_size_in_bytes` | | An alternate corpus |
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
| `metrics_size_histogram_start`, `metrics_size_histogram_end` | `1000`, `10000` | Bounds of `intra-histogram-facet` |
| `optimize_timeout` | `request_timeout`, else `600` | Seconds allowed for the force-merge |
| `configset_path`, `configset_name` | `configsets/big5`, unset | Another configset |

## Considerations when using larger corpora

- Record the metrics in an external store; the in-memory store of a long run grows without limit.
- Use a load generator with 8 cores and 32 GB of memory, and disk for the corpus.
- Give the collection shards and replicas that spread the data evenly over several nodes.
- Set the client timeout to a value that the slowest operations fit in.

## License

The corpus is synthetic log data produced by the data generator of the
[Elasticsearch vs. OpenSearch comparison benchmark](https://github.com/elastic/elasticsearch-opensearch-benchmark)
(Copyright 2023 Elastic, Apache License 2.0). See `LICENSE.txt` and `THIRD-PARTY.txt`.
