# geopointshape workload

`geo_shape` queries over points of OpenStreetMap ([PlanetOSM](http://wiki.openstreetmap.org/wiki/Planet.osm)): 60,844,404 documents, each point written as a shape (WKT) in one field, `location` (2.8 GB of JSON uncompressed). It holds the same data as the geopoint workload. The two operations are a polygon and a bounding box.

## The corpus

The data is OpenStreetMap, licensed under the [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License). `workload.json` names a download URL for it. If you cannot download it, get the source data from [Planet.osm](https://wiki.openstreetmap.org/wiki/Planet.osm) and write one WKT point per JSON line in the field `location`, as in the example below. Compress it as `documents.json.bz2`, put it in `~/.solr-orbit/benchmarks/data/geopointshape/` and run with `--offline`. For `--test-mode` the same directory needs `documents-1k.json.bz2`, a file of 1,000 lines.

## Quick start

```bash
# Quick sanity check against a local Solr (the 1,000-document test corpus)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geopointshape --test-mode

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geopointshape
```

## Example document

```json
{
  "location": "POINT (-0.1485188 51.5250666)"
}
```

## Schema

| Field | Type in the configset | Used by |
|---|---|---|
| `location` | `SpatialRecursivePrefixTreeFieldType` with JTS | `polygon`, `bbox` |

## Operations

| Operations | What Solr does |
|---|---|
| `polygon` | returns the points inside a six-corner polygon over Western Europe |
| `bbox` | returns the points inside a box (48°N to 61°N, 0.1°W to 15°E) |

## Notes on the Solr side

* The collection has one shard by default. `num_shards` changes it.
* Both queries use `distErrPct=0`. Solr's `Intersects` still includes points on the query edge, or less than 5e-7 degrees (about 5 cm) outside it, so it can return a few points more than the upstream `geo_shape` query.

## The polygon operation needs JTS on the server

`polygon` reads a polygon with JTS (`spatialContextFactory="JTS"` on the field type), and Solr only finds that library on the server class path: a jar in `solrconfig.xml`, in `sharedLib`, in a modules directory or in the config set is not seen. For the Docker image, mount one file:

```bash
docker run -d -p 8983:8983 \
  -v /path/to/jts-core-1.19.0.jar:/opt/solr/server/lib/ext/jts-core-1.19.0.jar:ro \
  solr:10.1.0 solr start -c -f
```

`jts-core-1.19.0.jar` is in the image itself, under `/opt/solr/modules/sql/lib/`. Without it the collection cannot be created, so no operation of the workload runs.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts` | ✓ | Indexes the corpus, then runs `polygon` and `bbox`. |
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
| `collection_name` | `osmgeoshapes` | Name of the collection |
| `num_shards` | `1` (`6` in `append-fast-with-conflicts`) | Shards of the collection |
| `replication_factor` | `1` | Replicas of each shard |
| `max_segments` | | Target segment count for the optimize step |
| `request_timeout` | `60` | Request timeout in seconds |
| `optimize_timeout` | `600` | Seconds each `optimize` may take; a `request_timeout` that a run sets applies to it too |
| `target_throughput`, `search_clients`, `iterations`, `warmup_iterations` | per operation | Search settings; `<operation>_target_throughput` and the like override one operation |

## License

Same license as the original data from PlanetOSM: [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License). [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright) states: *"OpenStreetMap is open data, licensed under the Open Data Commons Open Database License (ODbL) by the OpenStreetMap Foundation (OSMF). In summary: You are free to copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors."*
