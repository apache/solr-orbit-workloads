# searchbench Workload

Search over OpenTelemetry logs: the 92 queries of [SearchBench](https://github.com/serenedb/searchbench), a public benchmark of search engines, on the first 10 million rows of its data. It covers full text (boolean, phrase, proximity, regexp, fuzzy, wildcard), BM25 top 100, facets, the newest matching lines and joins on the trace id. Few other workloads run joins, phrase or multi-term queries.

## Example document

```json
{"id": "0", "Timestamp": "2025-09-23T00:00:00.000Z", "TraceId": "0ce994d55ca67ef4890f49805d0f379a", "ServiceName": "frontend", "SeverityText": "error", "SeverityNumber": 0, "Body": "Failed to place order", "ScopeName": "node-logger"}
```

Solr Orbit replaces `id` with a hash of the line when it indexes. The `id` in the corpus keeps identical log lines apart.

## Quick start

The corpus is not hosted, so the workload runs from a checkout with `--workload-path`. It is built once from the public Parquet file and needs `pyarrow` and `requests`:

```bash
python3 searchbench/_tools/prepare.py
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 --workload-path=searchbench --offline
```

`prepare.py` reads only the first rows of the file over HTTP and writes about 2.6 GB to `~/.solr-orbit/benchmarks/data/searchbench`.

For a larger corpus, up to the one billion rows of the file, give both commands the same count: `prepare.py --rows 100000000` and `--workload-params=document_count:100000000`. 100 million rows take about 26 GB as JSON, before the index.

Start Solr with `-Dsolr.searchThreads=-1` to search segments in parallel. The queries ask for it with `multiThreaded=true`, which does nothing without that setting.

## Operations

One operation for each query, named after its number and kind.

| Operations | Work |
|---|---|
| `q01-count` to `q32-count` | terms, boolean, minimum match, phrase, proximity, regexp, prefix, fuzzy, wildcard, negation, time window |
| `q33-top-k` to `q53-top-k` | the 100 best matches by BM25 |
| `q54-group-by` to `q67-group-by` | JSON facets: terms, per minute, two levels |
| `q68-recent` to `q83-recent` | the newest matching lines |
| `q84-join` to `q92-join` | `{!join method=topLevelDV}` on `TraceId` and `unique(TraceId)` |

## Workload parameters

| Parameter | Default | Meaning |
|---|---|---|
| `document_count` | 10000000 | rows in the corpus, as given to `prepare.py --rows` |
| `iterations` | 100 | measured calls of each query |
| `warmup_iterations` | 20 | calls before measuring |
| `search_clients` | 1 | concurrent search clients |
| `target_throughput` | not set | calls per second; unlimited when not set |
| `bulk_size` | 5000 | documents per indexing request |
| `bulk_indexing_clients` | 4 | concurrent indexing clients |
| `max_segments` | 10 | segments after the optimize step |
| `replication_factor` | 1 | replicas of the one shard; the shard count is fixed at 1, because the joins run inside a shard |

## Test procedures

| Procedure | What it does |
|---|---|
| `index-and-search` (default) | creates the collection, indexes, commits, optimizes, runs all 92 queries |
| `count`, `top-k`, `group-by`, `recent`, `join` | the same, with the queries of one kind |

## Limits

10 million rows cover 18 seconds of logs, so the time ranges in the queries keep almost every row. The segment layout depends on how merging went during indexing, and query times depend on it: compare versions over several runs. Between two full runs on the machine below, the 50th percentile of a query changed by 8% at the median, and by more than 20% for 16 of the 92 queries. The corpus keeps the columns the queries read; SearchBench loads all of them.

## Sample output

Solr 10.1.0, one node, 8 GB heap, `-Dsolr.searchThreads=-1`, on a laptop with 12 CPUs. The index task and the first query of each kind, as printed by the run; the whole default procedure took 13 minutes.

```
|                         Metric |                  Task |   Value |   Unit |
|-------------------------------:|----------------------:|--------:|-------:|
|              Median Throughput |                 index |  130748 | docs/s |
|                     error rate |                 index |       0 |      % |
|   50th percentile service time |             q01-count | 1.28162 |     ms |
|   99th percentile service time |             q01-count | 5.94881 |     ms |
|                     error rate |             q01-count |       0 |      % |
|   50th percentile service time |             q33-top-k | 10.5214 |     ms |
|   99th percentile service time |             q33-top-k | 11.5788 |     ms |
|                     error rate |             q33-top-k |       0 |      % |
|   50th percentile service time |          q54-group-by | 20.3549 |     ms |
|   99th percentile service time |          q54-group-by | 21.4768 |     ms |
|                     error rate |          q54-group-by |       0 |      % |
|   50th percentile service time |            q68-recent | 11.6609 |     ms |
|   99th percentile service time |            q68-recent | 13.2032 |     ms |
|                     error rate |            q68-recent |       0 |      % |
|   50th percentile service time |              q84-join | 43.3067 |     ms |
|   99th percentile service time |              q84-join | 47.4394 |     ms |
|                     error rate |              q84-join |       0 |      % |
```

## License

The queries come from SearchBench, Apache License 2.0. The data are synthetic logs of the OpenTelemetry demo application, published by [ClickHouse TextBench](https://github.com/ClickHouse/TextBench). No licence for the data files was found: the TextBench repository is under the Apache License 2.0, but neither it, the S3 bucket nor the Parquet file says which licence covers the data. The workload does not redistribute the data; `prepare.py` downloads it from that bucket.
