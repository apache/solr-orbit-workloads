# tpch_sf_100 workload

TPC-H at scale factor 100: 8 tables (`lineitem`, `orders`, `partsupp`, `part`, `customer`, `supplier`, `nation`, `region`; 866,037,932 rows), one Solr collection each, and the 22 TPC-H queries as Solr streaming expressions.

## The corpus

`base-url` points at the corpus of the original workload. Solr Orbit downloads `lineitem.json.bz2`, `orders.json.bz2` and `partsupp.json.bz2` (3.6 to 16.6 GB each, compressed) and `part.json`, `customer.json`, `supplier.json`, `nation.json` and `region.json` the first time. The dates are plain days (`1996-03-13`); the bulk task lists them under `zoneless-date-fields`, so the runner indexes them as UTC midnight.

## Quick start

```bash
# indexes the 8 tables and stops
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=tpch_sf_100

# indexes the 8 tables, then runs the 22 queries (1 warm-up and 3 iterations each)
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=tpch_sf_100 \
  --test-procedure=streaming

# the queries only, on collections that are already loaded
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=tpch_sf_100 \
  --test-procedure=streaming-query-only
```

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `tpch_sf_100` | ✓ | Deletes and creates the 8 collections, indexes the corpus, commits and optimizes each collection, and stops. |
| `streaming` | | The same, then the 22 queries. |
| `streaming-query-only` | | Only the 22 queries, on collections that are already loaded. |

The original writes the queries in PPL, which Solr does not have, so the converter leaves them out, with `put-settings` (the settings of OpenSearch's analytics engine) and the flush of every index, and `tpch_sf_100` is what it keeps of the original procedure. The description in `workload.json` and in that procedure is the original's. The 22 requests of `operations/streaming.json` are the same queries, with the names of the original, written by hand as `GET /solr/lineitem/stream?expr=...`, and `streaming` and `streaming-query-only` run them. The handler answers on any collection of the node.

## What to know when you read the results

* A streaming expression that Solr refuses is answered with `200` and an `EXCEPTION` document. A raw request to `/stream` reads the body, so such a request is a failed task and shows in the error rate.
* `hashJoin` reads the whole `hashed` side into the memory of the node that runs the expression before it reads the first row of the other side. In these requests the `hashed` side is a whole table or a filtered part of one, and `orders` is 150,000,000 rows at scale factor 100; give the node the heap for it.
* An expression with two nested `hashJoin`s can fail without any change in its input. On a single Solr 10.1.0 node at scale factor 0.1, a variant of q18 failed in 4 of 10 runs at exactly the client idle timeout (60 s by default) and answered in about a second in the others; the node's log ends in `HashJoinStream.open`, reading a `/export` response. With `-DsocketTimeout=600000` on the node the same variant failed in 7 of 10 runs, after 120 s, the idle timeout of the node's Jetty connector (`solr.jetty.http.idleTimeout`). A failed request is a failed task in the run.
* A literal in `select` (`1 as g`) is dropped without an error; the requests use `add(0, 1) as g` for a constant key.
* The answers were compared with DuckDB's `pragma tpch` on a scale factor of 0.1 (600,572 `lineitem` rows): all 22 equal, row by row and in order. Scale factor 100 was not run.

## Test mode

`--test-mode` does not work with this workload. It reads `<table>-1k` files of 1,000 lines, and the corpus host does not serve them (HTTP 403 for all eight). The files would not fit either: `nation` has 25 rows and `region` has 5, and the runner stops on `Expected [1000] lines but got [25]`.

## Parameters

* `bulk_indexing_clients` (default: 8), `bulk_size` (5000), `ingest_percentage` (100), `warmup_time_period` (120), `error_level` (`non-fatal`): indexing
* `num_shards` (default: 1), `replication_factor` (2): the collections; `request_timeout` (60 s) is the timeout of each `optimize`, which at scale factor 100 will need more
* `search_clients` (default: 1), `warmup_iterations` (1), `test_iterations` (3), and `<name>_iterations`, `<name>_warmup_iterations`, `<name>_clients` per query, with the name of the query and `-` written as `_` (`q01_pricing_summary_iterations`)

## License & Attribution

The corpus is generated data of the original workload, hosted by it. The JSON configurations, the Solr configuration sets, the operations and the test procedures of this directory are converted from the OpenSearch Benchmark workload `tpch_sf_100` and written for Solr, and are licensed under the Apache License 2.0 like this repository.
