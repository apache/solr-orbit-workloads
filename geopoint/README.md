# geopoint workload

Geo queries over points of OpenStreetMap ([PlanetOSM](http://wiki.openstreetmap.org/wiki/Planet.osm)): 60,844,404 documents with one field, `location` (2.4 GB of JSON uncompressed). The operations are a polygon, a bounding box, a distance, and the count of points in a ring of distances.

## The corpus is not shipped

The upstream benchmark withdrew its hosted copy of the data for a licence review, and `workload.json` has no `base-url`. To run the workload, build `documents.json.bz2` yourself from the PlanetOSM data (one JSON document per line, as below) and put it where the benchmark looks for the corpus of `geopoint` (`~/.solr-orbit/benchmarks/data/geopoint/`), or pass `--offline` with that directory. `--test-mode` reads `documents-1k.json.bz2`, the first 1,000 lines of it.

## Quick start

```bash
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geopoint --test-mode --offline
```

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

## Schema

| Field | Type in the configset | Used by |
|---|---|---|
| `location` | `SpatialRecursivePrefixTreeFieldType` with JTS | `polygon` |
| `location_ll` | `LatLonPointSpatialField` with doc values, copied from `location` at index time | `bbox`, `distance`, `distanceRange` |

## Operations

| Operations | What Solr does |
|---|---|
| `polygon` | returns the points inside a six-corner polygon over Western Europe |
| `bbox` | returns the points inside a box (48°N to 61°N, 0.1°W to 15°E) |
| `distance` | returns the points within 200 km of 55°N 7°E |
| `distanceRange` | counts the points 200 km or more, and less than 400 km, from 55°N 7°E (a query facet over `geodist()`) |

## Notes on the Solr side

* The collection has one shard by default, while the upstream workload defaults to five. `num_shards` changes it.
* `bbox`, `distance` and `distanceRange` read `location_ll` because the prefix tree of `location` matches more points near the edge of a shape.
* `polygon` is asked with `distErrPct=0` for the same reason.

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
| `append-no-conflicts` | ✓ | Indexes the corpus, then runs `polygon`, `bbox`, `distance` and `distanceRange`. |
| `append-no-conflicts-index-only` | | Indexes the corpus without queries. |
| `append-fast-with-conflicts` | | Indexes into six shards (`num_shards`) with a soft commit every 30 seconds. Despite the name it writes no repeated IDs. |

## Parameters

Pass them with `--workload-params`, inline (`key:value,key:value`) or as a JSON file.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bulk_size` | `5000` | Documents per bulk request |
| `bulk_indexing_clients` | `8` | Clients that send bulk requests |
| `ingest_percentage` | `100` | Percentage (0-100) of the corpus to ingest |
| `warmup_time_period` | `120` | Warmup of the indexing task, in seconds |
| `error_level` | `non-fatal` | Which response errors a bulk operation ignores |
| `collection_name` | `osmgeopoints` | Name of the collection |
| `num_shards` | `1` (`6` in `append-fast-with-conflicts`) | Shards of the collection |
| `replication_factor` | `1` | Replicas of each shard |
| `max_segments` | | Target segment count for the optimize step |
| `request_timeout` | `60` | Request timeout in seconds |
| `optimize_timeout` | `600` | Seconds each `optimize` may take; a `request_timeout` that a run sets applies to it too |
| `target_throughput`, `search_clients`, `iterations`, `warmup_iterations` | per operation | Search settings; `<operation>_target_throughput` and the like override one operation |

## License

Same license as the original data from PlanetOSM: [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License). [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright) states: *"OpenStreetMap is open data, licensed under the Open Data Commons Open Database License (ODbL) by the OpenStreetMap Foundation (OSMF). In summary: You are free to copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors."*
