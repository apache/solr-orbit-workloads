# tpch_sf_100 workload

The 22 queries of TPC-H (joins, grouping and aggregation over a sales data model) at scale factor 100: 8 tables, one
Solr collection each, 866,037,932 rows, about 287 GB of JSON. This is the Solr form of the OpenSearch Benchmark workload
`tpch_sf_100`, converted with `solr-orbit convert-workload` (see [CONVERTED.md](CONVERTED.md)). The original writes the
queries in PPL, which Solr does not have, so each one is written as a streaming expression.

## The corpus

`base-url` points at the corpus of the original workload. Solr Orbit downloads `lineitem.json.bz2`, `orders.json.bz2` and `partsupp.json.bz2` (3.6 to 16.6 GB each, compressed) and `part.json`, `customer.json`, `supplier.json`, `nation.json` and `region.json` the first time. The dates are plain days (`1996-03-13`); the bulk task lists them under `zoneless-date-fields`, so the runner indexes them as UTC midnight.

## Quick start

```bash
# indexes the 8 tables, then runs the 22 queries (1 warm-up and 3 iterations each)
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=tpch_sf_100

# the queries only, on collections that are already loaded
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=tpch_sf_100 \
  --test-procedure=tpch_sf_100-query-only
```

## Schema

One configset for each table, `configsets/<table>`. The columns keep their TPC-H names.

| Tables | Columns | Type | Used by |
|---|---|---|---|
| `lineitem`, `orders`, `partsupp`, `part`, `customer`, `supplier`, `nation`, `region` | `*key` | long | joins |
| the same | dates, quantities, prices, discounts, balances, sizes | date, int, double | filters, sums and averages |
| the same | names, flags, statuses, priorities, modes, brands, types, containers, phones | string | filters, grouping, sorting |
| the same | `*_comment`, `*_address` | analysed text | read back as stored values, and matched as whole strings |

## Operations

Each operation is a `GET /solr/<collection>/stream?expr=...` request. It filters and reads rows through `/export`, joins
them and groups them in the stream handler. The joins, and the order in which they are made, are chosen from the document
counts of the corpora.

| Operations | Work |
|---|---|
| `stream-q01-pricing-summary`, `stream-q06-forecasting-revenue-change` | filter and aggregate `lineitem`, no join |
| `stream-q03-shipping-priority`, `stream-q04-order-priority-checking`, `stream-q10-returned-item-reporting`, `stream-q12-shipping-modes-and-order-priority`, `stream-q13-customer-distribution`, `stream-q18-large-volume-customer`, `stream-q22-global-sales-opportunity` | orders and customers |
| `stream-q05-local-supplier-volume`, `stream-q07-volume-shipping`, `stream-q08-national-market-share`, `stream-q09-product-type-profit-measure` | revenue and profit over joins of many tables |
| `stream-q02-minimum-cost-supplier`, `stream-q11-important-stock-identification`, `stream-q15-top-supplier`, `stream-q16-parts-supplier-relationship`, `stream-q20-potential-part-promotion`, `stream-q21-suppliers-who-kept-orders-waiting` | suppliers and their stock |
| `stream-q14-promotion-effect`, `stream-q17-small-quantity-order-revenue`, `stream-q19-discounted-revenue` | parts and their line items |

Left out: `put-settings` (the settings of OpenSearch's analytics engine) and `flush-all`, since Solr commits each
collection. The description in `workload.json` and in the procedures is the original's.

## Notes on the Solr side

* A streaming expression that Solr refuses is answered with `200` and an `EXCEPTION` document. A raw request to `/stream`
  reads the body, so such a request is a failed task and shows in the error rate.
* The joins and the grouping run in the stream handler. `hashJoin` reads the whole `hashed` side into the memory of the
  node that runs the expression. In these requests the `hashed` side is a whole table or a filtered part of one, and
  `orders` is 150,000,000 rows at scale factor 100; give the node the heap for it.
* Each `hashed` side is wrapped in `sort`, so that it is read to its end before the other side is opened. Without this,
  an `/export` response can wait unread for longer than the idle timeout of the node (60 s by default) and the request
  fails.
* Each collection has one shard by default. Set `num_shards` for more.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `tpch_sf_100` | ✓ | Deletes and creates the 8 collections, indexes the corpus, commits and optimizes each collection, then runs the 22 queries. |
| `tpch_sf_100-query-only` | | Only the 22 queries, on collections that are already loaded. |

## Test mode

`--test-mode` does not work with this workload. It reads `<table>-1k` files of 1,000 lines, and the corpus host does not serve them (HTTP 403 for all eight). The files would not fit either: `nation` has 25 rows and `region` has 5, and the runner stops on `Expected [1000] lines but got [25]`.

## Parameters

* `bulk_indexing_clients` (default: 8), `bulk_size` (5000), `ingest_percentage` (100), `warmup_time_period` (120), `error_level` (`non-fatal`): indexing
* `num_shards` (default: 1), `replication_factor` (1): the collections; `optimize_timeout` (600 s, or `request_timeout` when a run sets it) is the timeout of each `optimize`, which at scale factor 100 may need more
* `search_clients` (default: 1), `warmup_iterations` (1), `test_iterations` (3), and `<name>_iterations`, `<name>_warmup_iterations`, `<name>_clients` per query, with the name of the query and `-` written as `_` (`stream_q01_pricing_summary_iterations`)
* `collection_prefix` (default: empty): put before the name of each collection

## License & Attribution

The corpus is generated data of the original workload, hosted by it. The JSON configurations, the Solr configuration sets, the operations and the test procedures of this directory are converted from the OpenSearch Benchmark workload `tpch_sf_100` and written for Solr, and are licensed under the Apache License 2.0 like this repository.
