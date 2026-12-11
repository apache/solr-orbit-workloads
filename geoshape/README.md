# geoshape workload

> **The corpus is not hosted.** The data is OpenStreetMap, licensed under the [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License), and `workload.json` has no download URL. To run this workload, get the source data from [Planet.osm](https://wiki.openstreetmap.org/wiki/Planet.osm) and write one WKT shape per JSON line in the field `shape` (`_tools/parse.py json <file>` does that for a file of WKT lines). Compress each corpus as `linestrings.json.bz2`, `multilinestrings.json.bz2` and `polygons.json.bz2`, put each in its own directory under `~/.solr-orbit/benchmarks/data/` (`linestrings/`, `multilinestrings/`, `polygons/`) and run with `--offline`. For `--test-mode` the same directories need `linestrings-1k.json.bz2`, `multilinestrings-1k.json.bz2` and `polygons-1k.json.bz2`, files of 1,000 lines.

Lines and polygons of OpenStreetMap ([PlanetOSM](http://wiki.openstreetmap.org/wiki/Planet.osm)): 60,523,283 documents in three collections, `osmlinestrings` (20,532,036), `osmmultilinestrings` (532,036) and `osmpolygons` (39,459,211). Each document has one shape (WKT) in the field `shape`. The two operations are `geo_shape` queries, a polygon and a bounding box, each over the three collections at once.

## Example document

```json
{"shape": "LINESTRING(-1.7995856 52.5292113, -1.7997 52.5288388)"}
```

## Quick start

```bash
# Quick sanity check against a local Solr (the 1,000-document test corpora)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geoshape --test-mode --client-options=timeout:600

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./geoshape --client-options=timeout:600
```

Shapes with thousands of vertices make a bulk request and the commit after it slow, and a request that outlasts the client timeout (60 seconds by default, `--client-options=timeout:<seconds>`) is counted as an error. On the first 1,000 polygons of the corpus, one Solr 10.1.0 node, a bulk request of 100 documents took up to 613 seconds on the default field type and up to 76 seconds with `--shape-field-type rptg`; with `timeout:600` one request of the default type still timed out, with `rptg` none did. The full corpus was not run, so no timeout is known to be enough for it; a smaller `polygon_bulk_size` shortens each request.

## The field type needs JTS on the server

The shapes are polygons and lines, which Solr reads with JTS (`spatialContextFactory="JTS"` on the field type). Solr only finds that library on the server class path: a jar in `solrconfig.xml`, in `sharedLib`, in a modules directory or in the config set is not seen. For the Docker image, mount one file:

```bash
docker run -d -p 8983:8983 \
  -v /path/to/jts-core-1.19.0.jar:/opt/solr/server/lib/ext/jts-core-1.19.0.jar:ro \
  solr:10.1.0 solr start -c -f
```

`jts-core-1.19.0.jar` is in the image itself, under `/opt/solr/modules/sql/lib/`. Without it the collections cannot be created.

The field type is `SpatialRecursivePrefixTreeFieldType` with `validationRule="repairBuffer0"`: OpenSearch accepts self-intersecting polygons (6 of the first 9,973 of this corpus), and without the attribute Solr refuses them and fails the whole bulk request that holds one.

### Checking the geometry exactly

The prefix tree stores a shape as grid cells, so for lines and polygons an answer is a superset of the exact one: on the 199,688 lines sampled from this corpus, `polygon` returned 32,876 documents where OpenSearch returned 32,875, and `bbox` 35,415 against 35,413. To check the stored geometry instead, convert the OpenSearch workload with `--shape-field-type rptg` (`RptWithGeometrySpatialField`). That type needs `jts-core` 1.18.0 or older on the server (1.17.1 was run): with 1.19.0 and 1.20.0 every request that reads a shape fails with an `AbstractMethodError`. With 1.17.1 the same 199,688 lines gave the same documents as OpenSearch for both operations.

## Test procedures

| Name | Default | Description |
|------|---------|-------------|
| `append-no-conflicts` | ✓ | Indexes the three corpora (unique IDs), then runs `polygon` and `bbox`. |

## Search operations

| Operation | What it asks |
|-----------|--------------|
| `polygon` | shapes that intersect a five-corner polygon over Western Europe |
| `bbox` | shapes that intersect a box (48°N to 61°N, 0.1°W to 15°E) |

Both are written with `distErrPct=0`.

## Parameters

Pass them with `--workload-params`, inline (`key:value,key:value`) or as a JSON file.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `linestring_bulk_size`, `multilinestring_bulk_size`, `polygon_bulk_size` | `100` | Documents per bulk request |
| `bulk_indexing_clients` | `8` | Clients that send bulk requests |
| `ingest_percentage` | `100` | Percentage (0-100) of each corpus to ingest |
| `error_level` | `non-fatal` | Which response errors a bulk operation ignores |
| `max_segments` | | Target segment count for the optimize step |
| `polygon_search_clients`, `polygon_target_throughput`, `polygon_iterations`, `polygon_warmup_iterations` | per operation | Search settings of `polygon`; `bbox_*` for `bbox` |

## How the answers were checked

OpenSearch 3.10.0 with a `geo_shape` field and Solr 10.1.0 holding the same documents, the set of matching documents compared by id. Sampled documents, `polygon` and `bbox`: 9,973 polygons (2,502 and 2,703 matches) and 4,973 multilinestrings (1,716 and 1,815) gave the same ids, and the 199,688 lines the same ids except for the extra shapes of the prefix tree described above. Through the runner (`--test-mode`, the three 1,000-document corpora) both operations returned 1,336 and 1,367 documents over the three collections, the counts OpenSearch gives for the same files. Only the default relation (intersects) was compared; other relations and polygons with holes are not translated.

## License

Same license as the original data from PlanetOSM: [Open Database License](http://wiki.openstreetmap.org/wiki/Open_Database_License). [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright) states: *"OpenStreetMap is open data, licensed under the Open Data Commons Open Database License (ODbL) by the OpenStreetMap Foundation (OSMF). In summary: You are free to copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors."*
