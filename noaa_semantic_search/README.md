## NOAA Semantic Search workload (hybrid queries over weather data)

The workload indexes a daily weather measurement dataset from [NOAA](ftp://ftp.ncdc.noaa.gov/pub/data/ghcn/daily/by_year/) and compares a hybrid query with the plain `bool` query over the same three conditions.

**Despite its name there is no embedding, no model and no vector in it.** Every query is a plain `term`, `range` or date range over weather fields; a hybrid query runs them as separate queries and merges the lists with Solr's combiner.

### Dataset

33,659,481 documents (995,480,468 bytes compressed). The `--test-mode` files of 1,000 documents are hosted.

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

`TRANGE` is a range field: a document holds its two bounds, and a query on it asks for the stored range to intersect the query's.

### Procedures

* `hybrid-query-aggs-light` (the default): deletes and creates the collection, indexes the corpus, then runs the single-query hybrid and aggregation operations over a small set of documents.
* `hybrid-query-aggs-full`: the same, followed by the multi-query operations and the single-query ones over a medium and a large set.
* `create-and-index`: creates the collection and indexes the corpus, no queries.
* `hybrid-query-aggs-no-index`: the queries of `hybrid-query-aggs-full` against a collection that is already loaded.
* `hybrid-search-sorting`: the three-condition `bool` and hybrid queries, each with and without a sort on two fields, against a loaded collection.
* `search-profiling`: two hybrid queries, for looking at what a request does.
* `hybrid-search-create-index-and-complex-queries`: indexes the corpus, then runs hybrid queries of one and of three conditions, two with aggregations and one with a sort.

### Parameters

* `num_shards` (default: `1`), `replication_factor` (default: `1`): shape of the collection.
* `max_segments`: segments to optimize to; the optimize runs without a segment limit when it is not set.
* `bulk_size` (default: `5000`), `bulk_indexing_clients` (default: `8`), `ingest_percentage` (default: `100`), `error_level` (default: `non-fatal`).
* `search_clients` (default: `1`), `warmup_iterations` (default: `25`), `test_iterations` (default: `100`), `target_throughput` (default: `2`).
* Each hybrid and aggregation operation also reads `<operation>_warmup_iterations`, `<operation>_test_iteration` and `<operation>_target_throughput`, with the operation's name written with underscores (`aggs_query_term_min_hybrid_target_throughput`).

### Hybrid queries

Solr's combiner has one built-in algorithm, reciprocal rank fusion. The workload merges the lists with it, `rank_constant` 60 (`combiner.rrf.k`), and every list contributes `shards.rows` documents from each shard. The OpenSearch workload of this name merges them with its normalization processor, which scales each list to 0..1 (`min_max`) and averages the scores. The fused order is therefore not the one the `min_max` pipeline gives. Against OpenSearch 3.10.0 running its own reciprocal rank fusion on the first 100,000 documents, the six hybrid operations without aggregations returned the same set of documents; the order beyond the first ten differed in the two that merge three conditions without a sort.

A hybrid query with one query is accepted. The combiner takes up to five (`maxCombinerQueries`).

### Aggregations next to a hybrid query

The `min`, `max`, `avg` and `sum` aggregations, a `terms` aggregation that holds them, a `range` on `TMAX` with `significant_terms` on `date` inside, and a monthly `date_histogram` with a `geohash_grid` of precision 2 inside run as JSON facets. Solr computes them over every document that any of the queries matches. OpenSearch 3.10.0 computes them over a subset whose size depends on the `size` of the request (7,876 of 46,633 documents at `size` 100 on the first 100,000 documents), so the buckets and values of the two engines are not equal, and a time measured here is not a time for the same amount of work. Against OpenSearch's plain query over the same union of conditions, the same 100,000 documents give equal document counts in every `TMAX` range, and 98.5 to 98.7 % of the (month, geohash cell) counts equal; a point on the edge of a cell lands in the lower cell in Solr's `heatmap` and in the upper one in OpenSearch. The `significant_terms` are ordered by `relatedness()` against the whole collection, not by OpenSearch's JLH score, so the ten dates of a bucket overlap only partly (5 to 10 of 10). The `date_histogram` starts at `date_range_start` and ends at `date_range_end`, which default to the data's range.

### Sorting with `search_after`

`bool-3-subqueries-sort-by-two-fields-search-after` (sort on `PRCP` descending and `date` ascending after `[5, 2]`) runs as a `cursorMark` built from those values, and returned the same 100 documents in the same order as OpenSearch on the first 100,000 documents.

### Left out

* the `search_after` operation sorted by `_score` next to the `bool` query: OpenSearch 3.10.0 answers it with an empty page (the scores of that query stay below 5) and Solr's scores reach 5.39, so the two engines would not answer the same;
* the two `search_after` operations next to a hybrid query: Solr 10.1.0 refuses a `cursorMark` with the combiner, and OpenSearch 3.10.0 itself refuses the one sorted by `_score` ascending;
* the creation of the search pipeline and the concurrent segment search setting, which Solr does not have.

The parameter files of the OpenSearch workload are not shipped: all four exist to switch concurrent segment search.
