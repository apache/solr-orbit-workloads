# geopointshape workload

> **The corpus is not hosted.** The data is OpenStreetMap, licensed under the [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License), and `workload.json` has no download URL. To run this workload, get the source data from [Planet.osm](https://wiki.openstreetmap.org/wiki/Planet.osm) and write one WKT point per JSON line in the field `location`, as in the example below. Compress it as `documents.json.bz2`, put it in `~/.solr-orbit/benchmarks/data/geopointshape/` and run with `--offline`. For `--test-mode` the same directory needs `documents-1k.json.bz2`, a file of 1,000 lines.

Points of OpenStreetMap ([PlanetOSM](http://wiki.openstreetmap.org/wiki/Planet.osm)), 60,844,404 documents, each point written as a shape (WKT) in one field, `location`. It holds the same data as the geopoint workload; the two operations are `geo_shape` queries, a polygon and a bounding box.

## Example document

```json
{
  "location": "POINT (-0.1485188 51.5250666)"
}
```

## Quick start

```bash
# Quick sanity check against a local Solr (the 1,000-document test corpus)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geopointshape --test-mode

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geopointshape
```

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
| `append-no-conflicts` | ✓ | Indexes the corpus (unique IDs), then runs `polygon` and `bbox`. |
| `append-no-conflicts-index-only` | | Indexes the corpus without queries. |
| `append-fast-with-conflicts` | | Indexes the corpus with a share of repeated IDs (see `conflicts`, `conflict_probability`, `on_conflict`, `recency`). |

## Search operations

| Operation | What it asks |
|-----------|--------------|
| `polygon` | points inside a six-corner polygon over Western Europe |
| `bbox` | points inside a box (48°N to 61°N, 0.1°W to 15°E) |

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

On 1,000,079 points sampled from this corpus (OpenSearch 3.10.0 with a `geo_shape` field and Solr 10.1.0 holding the same points), the set of matching documents was equal for `polygon` (189,229) and `bbox` (203,688). Both queries are written with `distErrPct=0`: with the prefix tree's default error Solr returned 5,552 and 5,505 more points. Only the default relation (intersects) was compared, with a polygon of one ring and a box; other relations, polygons with holes and other shapes are not translated.

## Sample output

Full corpus, `append-no-conflicts`, one Solr 10.1.0 node in Docker with an 8 GB heap, 8 indexing clients:

```
| Metric                       | Task         |    Value | Unit   |
|------------------------------|--------------|----------|--------|
| Median Throughput            | index-append | 39186.70 | docs/s |
| 50th percentile service time | index-append |   740.89 | ms     |
| error rate                   | index-append |     0.00 | %      |
| Median Throughput            | polygon      |     1.93 | ops/s  |
| 50th percentile service time | polygon      |     3.53 | ms     |
| error rate                   | polygon      |     0.00 | %      |
| Median Throughput            | bbox         |     2.00 | ops/s  |
| 50th percentile service time | bbox         |     3.24 | ms     |
| error rate                   | bbox         |     0.00 | %      |
```

The whole procedure took 38 minutes for 60,844,404 documents, with a 0.00 % error rate on all 8 tasks.

## License

Same license as the original data from PlanetOSM: [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License). [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright) states: *"OpenStreetMap is open data, licensed under the Open Data Commons Open Database License (ODbL) by the OpenStreetMap Foundation (OSMF). In summary: You are free to copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors."*
