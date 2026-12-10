# noaa workload

Daily weather measurements from NOAA's Global Historical Climatology Network (GHCN-Daily) for 2014-2016: 33,659,481 documents, one per station and day, with the station's name, country, elevation and location. It is a time-series workload with date ranges, numeric histograms, many terms and statistics aggregations, `top_hits`/`top_metrics` per station, and geo queries and grids.

It is the Solr port of the `noaa` workload of OpenSearch Benchmark. The queries are the upstream ones, translated by the converter into Solr JSON requests (`query` + `facet`).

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

## Quick start

```bash
# Quick sanity check against a local Solr (reduced corpus, fewer iterations)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./noaa --test-mode

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./noaa
```

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts` | ✓ | Indexes the full corpus (unique IDs), then runs the range, conjunction/disjunction and sort queries. |
| `append-no-conflicts-index-only` | | Indexes the full corpus without queries. |
| `aggs` | | Indexes the corpus, then runs the aggregation operations: terms (keyword, numeric, low cardinality), date histograms with nested terms, geohash and geotile grids. |
| `top_metrics` | | Indexes the corpus, then runs the `max_temp` and `last_max_temp` operations, the per-station `top_hits`/`top_metrics` operations and the date histogram and geo operations. |

## Parameters

Pass them with `--workload-params`, inline (`key:value,key:value`) or as a JSON file.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bulk_size` | `5000` | Documents per bulk request |
| `bulk_indexing_clients` | `8` | Clients that send bulk requests |
| `ingest_percentage` | `100` | Percentage (0-100) of the corpus to ingest |
| `error_level` | `non-fatal` | Which response errors a bulk operation ignores |
| `num_shards` | `1` | Shards of the collection |
| `replication_factor` | `1` | Replicas of each shard |
| `max_segments` | | Target segment count for the optimize step |
| `request_timeout` | `60` | Request timeout in seconds |
| `date_range_start` | `1997-05-19T00:00:00Z` | Start of the date histograms (weekly buckets and one 2000-day histogram). Solr's `range` facet needs explicit bounds. |
| `date_range_end` | `2017-01-01T00:00:00Z` | End of the date histograms |
| `TAVG_histogram_start` | `-100` | Lower bound of the `TAVG` histogram |
| `TAVG_histogram_end` | `2730` | Upper bound of the `TAVG` histogram |
| `target_throughput`, `search_clients`, `iterations`, `warmup_iterations` | per operation | Search settings; `<operation>_target_throughput` and the like override one operation |

A Solr `range` facet starts where it is told, while OpenSearch aligns `1w` buckets to Monday and `2000d` buckets to the epoch. `1997-05-19` is a Monday and a multiple of 2000 days from the epoch, so one shared start gives the same buckets in both engines; the defaults cover all measurements in the corpus (the first is later than 1997, the last earlier than 2017-01-01).

## Differences from the OpenSearch workload

Verified by running every translated request against OpenSearch 3.10.0 and Solr 10.1.0 on the same 998,872 documents (`--test-mode` corpus) and comparing the answers:

* `significant_terms` operations return the same terms in a different order and with different scores, because the two engines use different significance heuristics.
* `geohash_grid` is a `heatmap` facet on the spatial field, so cells follow Solr's grid rather than geohash cells at the edges. Precision 3 or less is supported; `geotile_grid` up to precision 4 is one `query` facet per tile.
* An average over an empty bucket is `null` in Solr and `0.0` in OpenSearch.
* `top_hits` and `top_metrics` inside a bucket are a nested `terms` facet on the document id (or on the sort field) with `limit` set to the requested size. When several documents tie on the sort value, which one is returned depends on index order.
* Three `auto_date_histogram` operations and `last_max_temp_per_station_top_metrics_10_sort_by` (sorting stations by a `top_metrics` value) are not part of this workload; Solr has no facet that sorts buckets by a value taken from another document.

## Sample output

Full corpus, `append-no-conflicts`, single node, Solr 10.1.0 in Docker, 8 indexing clients (excerpt):

```
| Metric                       | Task                        |      Value | Unit    |
|------------------------------|-----------------------------|------------|---------|
| Median Throughput            | index                       |    20743.7 | docs/s  |
| error rate                   | index                       |          0 | %       |
| 50th percentile service time | range_field_big_range       |       5.73 | ms      |
| 50th percentile service time | asc_sort_awnd               |       5.98 | ms      |
```

## License

The data is NOAA GHCN-Daily. NOAA publishes it under the
[Creative Commons 1.0 Universal Public Domain Dedication (CC0-1.0)](https://creativecommons.org/publicdomain/zero/1.0/) through the NOAA Open Data Dissemination program ([AWS Registry of Open Data entry](https://registry.opendata.aws/noaa-ghcn/): "There are no restrictions on the use of the data."), and as a US Government work ([usa.gov/government-works](https://www.usa.gov/government-works)).

To acknowledge the dataset, NOAA asks for this citation ([GHCN-Daily README](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt)):

> Menne, M.J., I. Durre, B. Korzeniewski, S. McNeill, K. Thomas, X. Yin, S. Anthony, R. Ray, R.S. Vose, B.E. Gleason, and T.G. Houston, 2012: Global Historical Climatology Network - Daily (GHCN-Daily), Version 3. NOAA National Climatic Data Center. http://doi.org/10.7289/V5D21VHZ
