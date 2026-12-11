# clickbench workload

ClickBench is the web analytics benchmark of ClickHouse: about 100 million page hits from Yandex.Metrica (99,997,497 documents, 23.7 GB compressed) and a set of analytical queries over them: counts, distinct counts, group-bys with sorts and limits, URL and search phrase filters. This workload is the OpenSearch Benchmark workload of the same name, converted with `solr-orbit convert-workload` and shipped as it was written, with no edit.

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

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `dsl-clickbench` | ✓ | Indexes the whole corpus and runs the 42 queries, each in its own task. |
| `dsl-clickbench-test` | | The same, as a short run to check the setup. |
| `streaming-agg-clickbench` | | Indexes the corpus and runs the aggregation queries the upstream workload names streaming-eligible. |

The upstream workload has more: two procedures that run the 43 queries as PPL, the piped query language of OpenSearch's SQL plugin, which Solr does not have, and a `clickbench-test` of the same. They are left out, and so is `put-settings`, the snapshot operations and `wait-for-recovery`. `dsl-clickbench` is the default here because the upstream default is the PPL one.

## Queries

The 46 `dsl` operations upstream are ClickBench queries as the search requests that OpenSearch's SQL plugin writes for them. 42 are here, converted to Solr JSON requests and facets:

* `q19` (the minute of `EventTime` as the second key of a `multi_terms`), `q29` (`REGEXP_REPLACE(Referer, ...)` as the group key) and `q40` (a `CASE` as the group key) have no form in Solr's JSON facets, and `q28` (`AVG(CHAR_LENGTH(URL))`) averages a script. They are left out, and `CONVERTED.md` of a conversion says why.
* A distinct count is `hll()`, an estimate, as `cardinality` is on OpenSearch, and the two engines differ by about 2 % on the 189,390-document sample (UserID: 35,769 exact, 35,604 on OpenSearch, 36,379 on Solr).
* The index sort that upstream declares in `index.json` is not applied: every procedure runs on an unsorted collection.

## Parameters

* `bulk_indexing_clients` (default: 8), `bulk_size` (5000), `ingest_percentage` (100): indexing
* `collection_name` (default: `clickbench`), `num_shards` (1), `replication_factor` (2), `configset_path`: the collection
* `cluster_health` (default: `green`), `request_timeout` (60), `error_level` (`non-fatal`)
* `search_clients` (default: 1), `target_throughput` (2), `warmup_iterations` (100), `test_iterations` (100), `time_period` (300), `warmup_time_period` (120): the queries
* `date_range_start`, `date_range_end`: the range of the streaming aggregation of `streaming-agg-clickbench`; the default is a placeholder to be replaced

## Checks

Converted from the upstream workload and run with `--test-mode` on Solr 10.1.0 with no parameter: `dsl-clickbench`, `dsl-clickbench-test` and `streaming-agg-clickbench` index the 1,000 documents and run every task with no error. The 42 queries select the same documents as on OpenSearch 3.10.0, and their aggregations are equal key by key, except for the distinct counts above, on 189,390 documents of the first part of the corpus and seven added so that the queries that select nothing there select something (apache/solr-orbit#229). Not run: the whole corpus and more than one node.

## License & Attribution

### Dataset license

**Source**: the ClickHouse hits dataset from Yandex.Metrica, https://datasets.clickhouse.com/hits_compatible/hits.json.gz
**License**: CC BY-NC-SA 4.0 (Creative Commons Attribution-NonCommercial-ShareAlike 4.0)
**Copyright**: © Yandex LLC

The dataset is not in this repository and is not hosted by it; it is downloaded by the user from the source above, under its license, which does not allow commercial use. When benchmark results are published: credit the ClickHouse/Yandex.Metrica dataset, link the source, state the CC BY-NC-SA 4.0 license and describe the modifications made.

### Workload configuration license

Apache License 2.0. It applies to the JSON configurations, the Solr configuration set, the operations and the test procedures of this directory, which are converted from the OpenSearch Benchmark workload `clickbench` (https://github.com/opensearch-project/opensearch-benchmark-workloads), also under Apache License 2.0.
