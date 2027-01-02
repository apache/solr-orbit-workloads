# noaa workload

Range filters, sorting, facets, aggregations and geo grids over daily weather measurements from NOAA's Global Historical Climatology Network (GHCN-Daily) for 2014-2016: 33,659,481 documents (9.7 GB of JSON uncompressed), one per station and day, with the station's name, country, elevation and location.

It is the Solr port of the `noaa` workload of OpenSearch Benchmark. The queries are the upstream ones, translated by the converter into Solr JSON requests (`query` + `facet`).

## Quick start

```bash
# Quick sanity check against a local Solr (reduced corpus, fewer iterations)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./noaa --test-mode

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./noaa
```

## Generating the corpus from raw data

The source files are on the [NOAA GHCN-Daily server](https://www.ncei.noaa.gov/pub/data/ghcn/daily/):

1. Download `by_year/2014.csv.gz`, `by_year/2015.csv.gz`, `by_year/2016.csv.gz`, `ghcnd-stations.txt`, `ghcnd-countries.txt` and `ghcnd-states.txt`.
2. Decompress the measurement files. For example: `gunzip 2016.csv.gz`
3. Sort the files by station. For example: `sort --field-separator=',' --key=1,2 -o 2016-sorted.csv 2016.csv`
4. Run `_tools/process.py` to create the JSON documents.
5. Shuffle the documents (the script writes the measurements of one station next to each other): `shuf documents.json > documents1.json`
6. Compress: `bzip2 -9 -c documents1.json > documents.json.bz2`

## Example document

```json
{
  "date": "2016-01-01T00:00:00",
  "TAVG": 22.9,
  "station": {
    "elevation": 34.0,
    "name": "SHARJAH INTER. AIRP",
    "country": "United",
    "gsn_flag": "GSN",
    "location": {
      "lat": 25.333,
      "lon": 55.517
    },
    "country_code": "AE",
    "wmo_id": "41196",
    "id": "AE000041196"
  },
  "TMIN": 15.5
}
```

## Schema

The fields of the `station` object are written as `station_<name>`, and the two bounds of a temperature range as two fields.

| Fields | Type in the configset | Used by |
|---|---|---|
| `date` | date | date histograms, latest document per station |
| `TMAX`, `TMIN`, `TAVG` and other measurements | float (a few measurements, such as `SNOW` and `SNWD`, and the flags `WT01` to `WT18` are strings) | statistics, sorting (`AWND`), numeric facets |
| `TRANGE`, `MDTRANGE` | double range (`DoubleRangeField`, Solr 10.1 or later) | range filters (`TRANGE`) |
| `station_id`, `station_country`, `station_country_code` | string with doc values | facets and filters |
| other `station_*` text fields | string with doc values | |
| `station_elevation` | float | filter of the per-station operations |
| `station_location` | spatial prefix tree (point) | heatmap of the geohash grid |
| `station_location_ll` | `LatLonPointSpatialField`, copied from `station_location` | bounding box filter, geotile grid |

## Operations

| Procedure | Operations | What Solr does |
|---|---|---|
| `append-no-conflicts` | `range_field_big_range`, `range_field_small_range`, `range_field_conjunction_*` (four), `range_field_disjunction_*` (two) | filters by the temperature range, alone or combined with a country code |
| `append-no-conflicts` | `asc_sort_awnd`, `desc_sort_awnd` | sorts all documents by wind speed |
| `top_metrics` | `max_temp`, `last_max_temp_top_hits`, `last_max_temp_top_metrics` | the highest temperature, or the latest document, of the stations above 1000 m |
| `top_metrics` | `max_temp_per_station_10`, `max_temp_per_station_10_depth_first`, `max_temp_per_station_5000` | the highest temperature per station |
| `top_metrics` | `last_max_temp_per_station_top_hits_*`, `last_max_temp_per_station_top_metrics_*`, `last_min_and_max_temp_per_station_top_metrics_*`, `last_five_max_temp_per_station_top_metrics_*`, `last_country_code_per_station_top_metrics_5000` | the latest values per station, as nested terms facets |
| `top_metrics` | `last_max_temp_per_station_top_metrics_10_sort_by` | the ten stations whose latest document has the highest `TMAX`, as a streaming expression |
| `aggs` | `keyword-terms`, `keyword-terms-low-cardinality`, `keyword-terms-min`, `keyword-terms-low-cardinality-min`, `keyword-terms-numeric-terms`, `numeric-terms-numeric-terms` | terms facets, some with a metric or a nested facet |
| `aggs` | `date-histo-entire-range`, `date-histo-numeric-terms`, `date-histo-histo`, `date-histo-string-terms-via-*`, `date-histo-string-significant-terms-via-*` | date histograms, with nested terms, numeric histograms or `relatedness()` |
| `aggs` | `date-histo-geohash-grid`, `date-histo-geotile-grid` | date histogram with a geo grid per bucket, over a box |
| `aggs` | `range-aggregation`, `range-numeric-significant-terms`, `range-date-histo`, `range-date-histo-with-metrics` | `TMAX` ranges, alone or with a nested facet |

## Notes on the Solr side

* The collection has one shard by default. `num_shards` changes it. Terms facet counts over several shards are approximate; `overrequest` and `refine` make each shard return more terms.
* The `significant_terms` operations are a terms facet sorted by `relatedness()`. It is a different measure from the upstream one, so the term lists differ: Solr also returns terms that upstream does not find significant, and terms with a score of 0 or less can appear at the end.
* `geohash_grid` is a `heatmap` facet, so cells follow Solr's grid and can differ at the edges. `geotile_grid` is one query facet per tile.
* An average over a bucket whose documents have no value is `0.0` in Solr and `null` upstream. `min` and `max` are left out.
* `top_hits` and `top_metrics` inside a bucket are a nested terms facet. When several documents tie on the sort value, which one is returned depends on index order.
* `last_max_temp_top_hits` and `last_max_temp_top_metrics` send the same request (sorted by `date desc`, `limit 1`), because Solr has no `top_metrics` aggregation.
* `last_max_temp_per_station_top_metrics_10_sort_by` exports every matching document, so it is slow. A refused expression answers HTTP 200 with an `EXCEPTION` tuple, which the runner does not count as an error.
* Empty strings are kept in string fields only; a numeric or date field gets no value.
* On the full corpus `date-histo-string-significant-terms-via-global-ords`, `date-histo-string-significant-terms-via-default-strategy` and `date-histo-geohash-grid` take several minutes, longer than the 60 s default socket timeout of the runner. Raise it, for example with `--client-options=timeout:900`, or they report errors.
* The three `auto_date_histogram` operations of the upstream workload are left out: OpenSearch chooses the interval from the matched data, Solr's range facet takes it from the request.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts` | ✓ | Indexes the corpus, then runs the range and sort operations. |
| `append-no-conflicts-index-only` | | Indexes the corpus without queries. |
| `aggs` | | Indexes the corpus, then runs the aggregation operations. |
| `top_metrics` | | Indexes the corpus, then runs the `max_temp`, latest-document and per-station operations. |

## Parameters

Pass them with `--workload-params`, inline (`key:value,key:value`) or as a JSON file.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bulk_size` | `5000` | Documents per bulk request |
| `bulk_indexing_clients` | `8` | Clients that send bulk requests |
| `ingest_percentage` | `100` | Percentage (0-100) of the corpus to ingest |
| `error_level` | `non-fatal` | Which response errors a bulk operation ignores |
| `collection_name` | `weather-data-2016` | Name of the collection |
| `num_shards` | `1` | Shards of the collection |
| `replication_factor` | `1` | Replicas of each shard |
| `max_segments` | | Target segment count for the optimize step |
| `request_timeout` | `60` | Request timeout in seconds |
| `optimize_timeout` | `600` | Seconds each `optimize` may take; a `request_timeout` that a run sets applies to it too |
| `date_range_start` | `1997-05-19T00:00:00Z` | Start of the date histograms (weekly buckets and one 2000-day histogram). Solr's `range` facet needs explicit bounds. |
| `date_range_end` | `2017-01-01T00:00:00Z` | End of the date histograms |
| `TAVG_histogram_start` | `-130` | Lower bound of the `TAVG` histogram |
| `TAVG_histogram_end` | `3050` | Upper bound of the `TAVG` histogram |
| `target_throughput`, `search_clients`, `iterations`, `warmup_iterations` | per operation | Search settings; `<operation>_target_throughput` and the like override one operation |

A Solr `range` facet starts where it is told, while OpenSearch aligns `1w` buckets to Monday and `2000d` buckets to the epoch. `1997-05-19` is a Monday and a multiple of 2000 days from the epoch, so one shared start gives the same buckets in both engines; the defaults cover all measurements in the corpus (the first is later than 1997, the last earlier than 2017-01-01).

## License

The data is NOAA GHCN-Daily. NOAA publishes it under the
[Creative Commons 1.0 Universal Public Domain Dedication (CC0-1.0)](https://creativecommons.org/publicdomain/zero/1.0/) through the NOAA Open Data Dissemination program ([AWS Registry of Open Data entry](https://registry.opendata.aws/noaa-ghcn/): "There are no restrictions on the use of the data."), and as a US Government work ([usa.gov/government-works](https://www.usa.gov/government-works)).

To acknowledge the dataset, NOAA asks for this citation ([GHCN-Daily README](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt)):

> Menne, M.J., I. Durre, B. Korzeniewski, S. McNeill, K. Thomas, X. Yin, S. Anthony, R. Ray, R.S. Vose, B.E. Gleason, and T.G. Houston, 2012: Global Historical Climatology Network - Daily (GHCN-Daily), Version 3. NOAA National Climatic Data Center. http://doi.org/10.7289/V5D21VHZ
