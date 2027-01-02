# nyc_taxis workload

Range filters, facets, sorts and a boosted geo query over yellow-taxi trip records of New York City in 2015: **165,346,692 documents** (~74 GB of JSON uncompressed).

The dataset originates from the
[NYC Taxi and Limousine Commission Trip Record Data](https://www.nyc.gov/html/tlc/html/about/trip_record_data.shtml).
It has been tested with the 2015 yellow-taxi dump but should work with any annual yellow-taxi
dump and is straightforward to adapt for green-taxi data.

It is the Solr port of the `nyc_taxis` workload of OpenSearch Benchmark.

## Quick start

```bash
# Quick sanity-check against a local Solr cluster (reduced corpus, fewer iterations)
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=nyc_taxis \
  --test-mode

# Full default benchmark (append-no-conflicts test procedure)
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=nyc_taxis

# Provision Solr 10 via Docker and benchmark
solr-orbit run \
  --pipeline=docker \
  --distribution-version=10.1.0 \
  --workload=nyc_taxis
```

## Generating the corpus from raw CSV data

If you are starting from the raw TLC CSV files rather than the pre-built corpus hosted on
CloudFront, generate the JSON documents with the bundled helper script:

```bash
python3 _tools/parse.py json file_name.csv > documents.json
```

Then compress for storage/transfer:

```bash
bzip2 -k documents.json
# or, for faster decompression at benchmark time:
zstd --long documents.json -o documents.json.zst
```

The Solr schema is already defined in `configsets/nyc_taxis/schema.xml` — no generation step
is needed.

## Example document

```json
{
  "total_amount": 6.3,
  "improvement_surcharge": 0.3,
  "pickup_location": [-73.92259216308594, 40.7545280456543],
  "pickup_datetime": "2015-01-01T00:34:42Z",
  "trip_type": "1",
  "dropoff_datetime": "2015-01-01T00:38:34Z",
  "rate_code_id": "1",
  "tolls_amount": 0.0,
  "dropoff_location": [-73.91363525390625, 40.76552200317383],
  "passenger_count": 1,
  "fare_amount": 5.0,
  "extra": 0.5,
  "trip_distance": 0.88,
  "tip_amount": 0.0,
  "store_and_fwd_flag": "N",
  "payment_type": "2",
  "mta_tax": 0.5,
  "vendor_id": "2"
}
```

## Schema

| Fields | Type in the configset | Used by |
|---|---|---|
| `pickup_datetime`, `dropoff_datetime` | date | date histograms (`dropoff_datetime`), index sort (`pickup_datetime`) |
| `total_amount`, `tip_amount`, `trip_distance` | double | range filters, range facet and its metrics, sorting |
| `fare_amount`, `tolls_amount`, `mta_tax`, `extra`, `surcharge`, `improvement_surcharge`, `ehail_fee` | double | |
| `passenger_count` | int | sorting |
| `rate_code_id` | string | `trip_query_boolean` |
| `vendor_id`, `payment_type`, `trip_type`, `store_and_fwd_flag`, `cab_color` | string | |
| `vendor_name` | analysed text | |
| `pickup_location`, `dropoff_location` | spatial prefix tree (point) | `trip_query_boolean` |

## Operations

| Operations | What Solr does |
|---|---|
| `match-all` | returns all documents |
| `range` | filters `total_amount` to 5 or more and less than 15 |
| `distance_amount_facet` | range facet on `trip_distance` (0 to 50, step 1) with `min`, `max`, `sum` and `avg` of `total_amount` per bucket |
| `date_range_facet` | daily histogram of `dropoff_datetime` over 1 to 21 January 2015 |
| `desc_sort_tip_amount`, `asc_sort_tip_amount`, `desc_sort_passenger_count`, `asc_sort_passenger_count` | sorts all documents by a numeric field |
| `trip_query_boolean` | boosted OR of 1, 3 and 5 km circles around a pickup point (Times Square) and a dropoff point (JFK), rate codes and trip distance tiers |

`operations/default.json` also defines `date_range_calendar_interval`, `date_range_calendar_interval_with_tz`, `date_range_fixed_interval`, `date_range_fixed_interval_with_tz` and `date_range_fixed_interval_with_metrics`. No test procedure runs them.

## Notes on the Solr side

* The collection has one shard by default. `num_shards` changes it.
* The circles of `trip_query_boolean` are written as `Intersects(BUFFER(...)) distErrPct=0`, because `geofilt` on this field type matches more than the circle.
* The default procedure and the index-only one use the config set `nyc_taxis_fast`: a soft commit every 30 seconds and a hard commit when the log passes 4 GB. The upstream `index.codec` setting is not carried over.
* Empty strings are kept in string and text fields; a numeric or date field gets no value.
* The four `auto_date_histogram` operations of the upstream workload (`autohisto_agg`, `auto_date_histogram`, `auto_date_histogram_with_tz`, `auto_date_histogram_with_metrics`) are left out: OpenSearch chooses the bucket interval from the matched documents, a Solr range facet takes its `gap` from the request.
* The snapshot operations and the `searchable-snapshot` procedure are left out: Solr declares a backup repository in the node's configuration, which a benchmark cannot set up, and has no searchable snapshots.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts` | ✓ | Indexes the corpus (unique IDs), then runs the operations above. |
| `append-no-conflicts-index-only` | | Indexes the corpus without queries. |
| `append-sorted-no-conflicts-index-only` | | Indexes into a collection whose merge policy sorts the index by `pickup_datetime`, descending (config set `nyc_taxis_sorted`). |
| `update` | | Indexes the corpus while re-using document IDs to simulate updates and conflicts. |
| `search-longevity-test` | | Indexes 50 % of the corpus, optimizes, then indexes while running `match-all`, `range`, `distance_amount_facet`, `date_range_facet` and the two `tip_amount` sorts in parallel. |
| `indexing-search-longevity-test` | | Indexes and queries entirely concurrently for a configurable time period. |

See [TEST_PROCEDURES.md](TEST_PROCEDURES.md) for details on each procedure and its specific
parameters.

## Parameters

Pass parameters with `--workload-params`, either inline or via a JSON file:

```bash
# Inline
solr-orbit run --workload=nyc_taxis \
  --workload-params="bulk_indexing_clients:4,num_shards:2"

# JSON file
solr-orbit run --workload=nyc_taxis \
  --workload-params=/path/to/params.json
```

### Indexing parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bulk_size` | `10000` | Documents per indexing batch |
| `bulk_indexing_clients` | `8` | Parallel indexing clients |
| `ingest_percentage` | `100` | Percentage of corpus to ingest (0–100) |
| `error_level` | `non-fatal` | Error handling for bulk operations (`non-fatal` or `fatal`) |
| `use_zstd` | unset | Download the corpus as `documents.json.zst` instead of `documents.json.bz2` |

### Collection parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `collection_name` | `nyc_taxis` | Name of the collection |
| `num_shards` | `1` | Number of shards for the `nyc_taxis` collection |
| `replication_factor` | `1` | Replication factor for the `nyc_taxis` collection |

### Optimize parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_segments` | unset | The number of segments that the optimize step after indexing leaves; when it is not set, Solr decides |
| `optimize_timeout` | `600` | Seconds the optimize step may take before the benchmark gives up on it; a `request_timeout` that a run sets applies to it too. The longevity test uses a fixed 7200 |

### Search parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `target_throughput` | *(per operation)* | Max requests per second for search operations; `none` for no limit |
| `search_clients` | `1` | Parallel search clients (applies to all search operations unless overridden per operation) |
| `warmup_iterations` | *(per operation)* | Warmup iterations before measurement |
| `iterations` | *(per operation)* | Measured iterations |

Per-operation overrides follow the pattern `<operation_name>_target_throughput`,
`<operation_name>_iterations`, `<operation_name>_warmup_iterations`, and
`<operation_name>_search_clients`. For example:

```bash
--workload-params="match_all_iterations:200,range_target_throughput:1.0"
```

### Longevity test parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `time_period` | `300` | Duration in seconds of the parallel phase; `<operation_name>_time_period` overrides it for one search operation |
| `default_search_timeout` | `-1` (none) | `search-longevity-test` only: set as `timeAllowed` of `/select` and `/query`. Milliseconds, or a number with `ms`, `s`, `m` or `h` |

### Update / conflict parameters (used by the `update` test procedure)

| Parameter | Default | Description |
|-----------|---------|-------------|
| `conflicts` | `random` | ID conflict strategy: `sequential` or `random` |
| `conflict_probability` | `25` | Probability (0–100) that a document re-uses an existing ID |
| `on_conflict` | `update` | Action on conflict: `index` (overwrite) or `update` (partial update) |
| `recency` | `0` | Bias towards recent IDs when choosing conflict targets (0 = uniform, 1 = most-recent) |

## License

The dataset originates from the
[NYC Taxi and Limousine Commission (TLC) Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
and is published by the City of New York under the
[NYC Open Data Law](https://opendata.cityofnewyork.us/open-data-law/) as public domain.
