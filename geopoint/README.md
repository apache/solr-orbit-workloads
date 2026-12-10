# geopoint workload

Points of OpenStreetMap ([PlanetOSM](http://wiki.openstreetmap.org/wiki/Planet.osm)), 60,844,404 documents with one field, `location`. The operations are four geo queries: a polygon, a bounding box, a distance, and the count of points in a ring of distances.

## The corpus is not shipped

The upstream benchmark withdrew its hosted copy of the data for a licence review, and `workload.json` has no `base-url`. To run the workload, build `documents.json.bz2` yourself from the PlanetOSM data (one JSON document per line, as below) and put it where the benchmark looks for the corpus of `geopoint` (`~/.solr-orbit/benchmarks/data/geopoint/`), or pass `--offline` with that directory. `--test-mode` reads `documents-1k.json.bz2`, the first 1,000 lines of it.

## Example document

```json
{
  "location": [
    -0.1485188,
    51.5250666
  ]
}
```

The array is `[lon, lat]`; the bulk operation writes it as `"lat,lon"` into the `location` field.

## Quick start

```bash
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geopoint --test-mode --offline
```

## The polygon operation needs JTS on the server

`polygon` reads shapes with JTS (`spatialContextFactory="JTS"` on the field type), and Solr only finds that library on the server class path: a jar in `solrconfig.xml`, in `sharedLib`, in a modules directory or in the config set is not seen. For the Docker image, mount one file:

```bash
docker run -d -p 8983:8983 \
  -v /path/to/jts-core-1.19.0.jar:/opt/solr/server/lib/ext/jts-core-1.19.0.jar:ro \
  solr:10.1.0 solr start -c -f
```

`jts-core-1.19.0.jar` is in the image itself, under `/opt/solr/modules/sql/lib/`. Without it the collection cannot be created, so no operation of the workload runs.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts` | ✓ | Indexes the corpus (unique IDs), then runs `polygon`, `bbox`, `distance` and `distanceRange`. |
| `append-no-conflicts-index-only` | | Indexes the corpus without queries. |
| `append-fast-with-conflicts` | | Indexes the corpus with a share of repeated IDs (see `conflicts`, `conflict_probability`, `on_conflict`, `recency`). |

## Search operations

| Operation | What it asks |
|-----------|--------------|
| `polygon` | points inside a six-corner polygon over Western Europe |
| `bbox` | points inside a box (48°N to 61°N, 0.1°W to 15°E) |
| `distance` | points within 200 km of 55°N 7°E |
| `distanceRange` | the number of points 200 km or more, and less than 400 km, from 55°N 7°E |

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
| `conflicts`, `conflict_probability`, `on_conflict`, `recency` | `random`, `25`, `index`, `0` | Repeated IDs, for `append-fast-with-conflicts` |
| `target_throughput`, `search_clients`, `iterations`, `warmup_iterations` | per operation | Search settings; `<operation>_target_throughput` and the like override one operation |

## How the answers were checked

On 1,000,079 points sampled from the same PlanetOSM data (OpenSearch 3.10.0 and Solr 10.1.0 holding the same points), the set of matching documents was equal for `polygon` (189,229), `bbox` (203,688) and `distance` (4,070), and the ring of `distanceRange` held 46,964 points in both. Two settings of the field types matter for that: `bbox` and `distance` read `location_ll`, a lat/lon point field filled from `location` (the prefix-tree type of `location` returns about 8 % more points near the rim of a distance), and `polygon` is asked with `distErrPct=0` (the prefix tree otherwise returns about 3 % more). No point of the sample lies on the edge of the ring, so whether a point at exactly 200 km or 400 km is counted was not compared.

## Sample output

`--test-mode` (1,000 documents), Solr 10.1.0 in Docker, error rate of each task:

```
| Metric     | Task          |  Value | Unit |
|------------|---------------|--------|------|
| error rate | index-append  |      0 | %    |
| error rate | polygon       |      0 | %    |
| error rate | bbox          |      0 | %    |
| error rate | distance      |      0 | %    |
| error rate | distanceRange |      0 | %    |
```

A run on the full corpus was not made: the corpus is not available.

## License

Same license as the original data from PlanetOSM: [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License). [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright) states: *"OpenStreetMap is open data, licensed under the Open Data Commons Open Database License (ODbL) by the OpenStreetMap Foundation (OSMF). In summary: You are free to copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors."*
