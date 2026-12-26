## NOAA Semantic Search workload (hybrid queries over weather data)

The workload measures hybrid queries, alone and with aggregations and sorting, over 33,659,481 daily weather measurements from [NOAA](ftp://ftp.ncdc.noaa.gov/pub/data/ghcn/daily/by_year/) (995 MB compressed, 9.7 GB of JSON). The `--test-mode` files of 1,000 documents are hosted.

**Despite its name there is no embedding, no model and no vector in it.** Every query is a plain `term`, `range` or date range over weather fields; a hybrid query runs them as separate queries and merges the lists with Solr's combiner.

### Example document

```json
{
  "date": "2016-01-01T00:00:00",
  "TAVG": 22.9,
  "station": {
    "elevation": 34.0,
    "name": "SHARJAH INTER. AIRP",
    "country": "United",
    "gsn_flag": "GSN",
    "location": {"lat": 25.333, "lon": 55.517},
    "country_code": "AE",
    "wmo_id": "41196",
    "id": "AE000041196"
  },
  "TMIN": 15.5
}
```

Fields of `station` are indexed as `station_<name>`.

### Schema

| Fields | Type in the config set | Used by |
|---|---|---|
| `date` | date | date condition, sort, `date_histogram`, significant terms |
| `TRANGE` (and `MDTRANGE`) | double range (`DoubleRangeField`, Solr 10.1 or later) | range conditions (`TRANGE` only) |
| `TMIN`, `TMAX`, `TAVG`, `PRCP`, `THIC` | float | aggregations, ranges, sort |
| `station_country_code` | string | country condition |
| `station_id` | string | terms facet |
| `station_location` | spatial prefix tree (point) | geohash grid (`heatmap`) |
| other measurements and `station_*` | float or string | no operation |

A query on `TRANGE` asks for the stored range to intersect the query's range.

### Operations

The three conditions are a country code (`JA`), a `TRANGE` range and a date range. The `-one-subquery` operations have one `TRANGE` condition; `-medium-subset` and `-large-subset` use a range that matches more documents.

| Operations | What Solr does |
|---|---|
| `hybrid-query-only-term-range-date`, `hybrid-query-3-subqueries-no-sort` | merges the three conditions with RRF |
| `hybrid-query-only-range`, `hybrid-query-only-range-medium-subset`, `hybrid-query-only-range-large-subset` | a hybrid query with one range condition |
| `aggs-query-min-avg-sum-hybrid` and its `-one-subquery`, `-one-subquery-medium-subset`, `-one-subquery-large-subset` forms | hybrid query with `max`, `avg` and `sum` |
| `aggs-query-term-min-hybrid` and the same forms | terms facet on `station_id` with `min(TMIN)` |
| `aggs-query-date-histo-geohash-grid-hybrid` and the same forms | monthly date buckets with a `heatmap` in each |
| `aggs-query-range-numeric-significant-terms-hybrid` and the same forms | `TMAX` ranges, each with the dates sorted by `relatedness()` |
| `bool-3-subqueries-no-sort`, `bool-3-subqueries-sort-by-two-fields` | the plain `bool` query, without and with a sort on `PRCP` and `date` |
| `hybrid-query-3-subqueries-sort-by-two-fields` | the hybrid query with that sort |
| `bool-3-subqueries-sort-by-two-fields-search-after`, `hybrid-query-3-subqueries-sort-by-two-fields-search-after` | the page after the sort values `[5, 2]` |

Notes on the Solr side:

* Solr's combiner has only reciprocal rank fusion. The workload merges the lists with it, `rank_constant` 60 (`combiner.rrf.k`), and every list contributes `shards.rows` documents from each shard. The OpenSearch workload merges them with its normalization processor (`min_max`, averaged), so the fused order is not the same.
* The conditions score all matching documents alike (`term` on a string, `range`), so many documents tie. Which 100 come first depends on the internal document order of each engine. Compare these operations by their cost, not by the documents they return.
* On Solr 10.1.0 the `numFound` of a combined query is the count of its largest query, not the number of distinct documents the queries match (SOLR-18550, fixed in 9.12 and 10.2).
* Solr computes the aggregations over every document that any of the queries matches. OpenSearch computes them over a subset that depends on the `size` of the request, so the buckets and values differ, and the time measured is not for the same amount of work.
* The significant terms are ordered by `relatedness()` against the whole collection, a different measure from OpenSearch's, so the term lists differ. A facet sorted by it can also return terms whose score is 0 or less, at the end of the list.
* The geohash grid is a `heatmap` (a matrix of counts, not a list of cells). A point on the edge of a cell lands in the lower cell, where OpenSearch puts it in the upper one.
* The `date_histogram` starts at `date_range_start` and ends at `date_range_end`.
* `bool-3-subqueries-sort-by-two-fields-search-after` uses a `cursorMark` built from the sort values; documents that tie on both sort fields are ordered by `id`.
* Solr 10.1.0 refuses a `cursorMark` next to the combiner, so `hybrid-query-3-subqueries-sort-by-two-fields-search-after` filters on the sort fields instead (`PRCP:[* TO 5.0} OR (PRCP:5.0 AND date:{"1970-01-01T00:00:00.002Z" TO *])`). It selects the documents after the given values, cannot continue from a page it returned, and leaves out documents that lack a sort field.
* The collection has one shard by default; `num_shards` changes it. Facet counts over several shards are approximate; `overrequest` and `refine` make each shard return more terms and recheck them.

### Test procedures

* `hybrid-query-aggs-light` (default): deletes and creates the collection, indexes the corpus, then runs the single-query hybrid and aggregation operations over a small set of documents.
* `hybrid-query-aggs-full`: the same load, then the three-condition operations and the single-query ones over a small, a medium and a large set.
* `create-and-index`: the load only.
* `hybrid-query-aggs-no-index`: the queries of `hybrid-query-aggs-full` against a collection that is already loaded.
* `hybrid-search-sorting`: the three-condition `bool` and hybrid queries with no sort, with a sort on two fields and with `search_after`, against a loaded collection.
* `search-profiling`: `hybrid-query-only-range-medium-subset` and `hybrid-query-only-term-range-date`, against a loaded collection.
* `hybrid-search-create-index-and-complex-queries`: the load, then hybrid queries of one and of three conditions, four with aggregations and two with a sort.

Left out, compared with the OpenSearch workload:

* the `search_after` operation sorted by `_score` next to the `bool` query: OpenSearch answers it with an empty page and Solr would not;
* the `search_after` operation sorted by `_score` ascending next to a hybrid query: OpenSearch refuses it;
* the creation of the search pipeline and the concurrent segment search setting, which Solr does not have;
* the parameter files, which only switch concurrent segment search.

### Parameters

* `num_shards` (default: `1`), `replication_factor` (default: `1`): shape of the collection.
* `max_segments`: segments to optimize to; no limit when it is not set.
* `bulk_size` (default: `5000`), `bulk_indexing_clients` (default: `8`), `ingest_percentage` (default: `100`), `error_level` (default: `non-fatal`).
* `search_clients` (default: `1`), `warmup_iterations` (default: `25`), `test_iterations` (default: `100`), `target_throughput` (default: `2`).
* `date_range_start` (default: `1997-05-01T00:00:00Z`), `date_range_end` (default: `2017-01-01T00:00:00Z`): the bounds of the date buckets.
* In `hybrid-search-create-index-and-complex-queries`, `target_throughput` defaults to `0` (no limit), and each operation also reads `<operation>_warmup_iterations`, `<operation>_test_iteration` and `<operation>_target_throughput`, with the operation's name written with underscores (`aggs_query_term_min_hybrid_target_throughput`).

### License

[US Government Work data license](https://www.usa.gov/government-works)
