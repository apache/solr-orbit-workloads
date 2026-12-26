## Geonames workload

Search, faceting, sorting and function scoring over structured records: 11,396,503 places from the [GeoNames](http://www.geonames.org/) dump [allCountries.zip](http://download.geonames.org/export/dump/allCountries.zip), retrieved on April 27, 2017 (3.5 GB of JSON uncompressed). The data is a fixed snapshot, so runs stay comparable over time.

The original CSV is converted to JSON, and `longitude` and `latitude` are combined into one `location` field (`[longitude, latitude]`).

### Example Document

```json
{
  "geonameid": 2986043,
  "name": "Pic de Font Blanca",
  "asciiname": "Pic de Font Blanca",
  "alternatenames": "Pic de Font Blanca,Pic du Port",
  "feature_class": "T",
  "feature_code": "PK",
  "country_code": "AD",
  "admin1_code": "00",
  "population": 0,
  "dem": "2860",
  "timezone": "Europe/Andorra",
  "location": [1.53335, 42.64991]
}
```

The meaning of each field is described in the [GeoNames dump README](http://download.geonames.org/export/dump/readme.txt).

### Schema

| Fields | Type | Used by |
|---|---|---|
| `name`, `asciiname`, `alternatenames`, `feature_class`, `feature_code`, `country_code`, `admin1_code` to `admin4_code`, `cc2`, `timezone`, `dem` | analysed text (standard tokenizer, lower case) | phrase search, relatedness |
| `<name>_raw` copy of each field above | string with doc values | exact terms, facets, index sorting |
| `population`, `geonameid` | long | sorting, faceting, scoring |
| `elevation` | int | no operation |
| `location` | spatial prefix tree (point) | distance scoring |
| `location_lat`, `location_lon` | double, doc values only, filled from `location` at index time | expression and script scoring |

### Operations

| Operations | What Solr does |
|---|---|
| `index-append` | indexes the corpus |
| `match-all`, `term`, `phrase` | returns all documents, the documents of one country, the documents whose name contains a phrase |
| `large_terms`, `large_filtered_terms`, `large_prohibited_terms` | looks up about 45,000 place names at once: as the query, as a filter on a query, and as an exclusion from a query |
| `country_facet_uncached` | facets all documents by country and sums the population of each |
| `numeric-term-cardinality-facet-high` | facets by `geonameid`, a field with one value per document, and returns 50,000 buckets |
| `desc_sort_population`, `asc_sort_population`, `desc_sort_geonameid`, `asc_sort_geonameid` | sorts all documents by a numeric field |
| `asc_sort_with_cursor_population`, `desc_sort_with_cursor_geonameid`, `asc_sort_with_cursor_geonameid` | returns the page that follows a given sort value, using `cursorMark` |
| `cursor_pagination` | reads 25 pages of 1,000 documents with a cursor |
| `field_value_function_query`, `field_value_script_score` | scores every document by `log10(population * 1.2 + 2)`, as a function query and as a Lucene expression |
| `decay_geo_gauss_function_query`, `decay_geo_gauss_script_score` | scores every document by a gaussian decay of its distance from `52.37,4.8951` (scale 500 km, decay 0.1), as a function query and as a Lucene expression |
| `expression`, `painless_static`, `painless_dynamic` | scores every document by a Lucene expression over `population`, latitude and longitude |
| `relatedness_selective`, `relatedness_unselective` | lists the ten terms of `alternatenames` most characteristic of the matching documents (terms facet sorted by `relatedness()`) |
| `relatedness_sampled_selective`, `relatedness_sampled_unselective` | the same over the 500 best-scoring documents of the query only |

### Notes on the Solr side

* The expressions are registered as `custom_func_<name>` functions in the collection's `solrconfig.xml`.
* The fields `location_lat` and `location_lon` and the update chain that fills them belong to the collection's configuration, so they are part of indexing for every test procedure.
* A cursor mark is the Base64 of the JavaBin encoding of one value per sort clause, here the value to start after and an `id`. A new starting point needs a new mark.
* The sampled relatedness operations take two requests: one for the best documents, one for the facet over them. The sample is 500 documents, which is 100 for each of the five shards of the upstream index. For the unselective query every matching document scores the same, so which documents are sampled follows the index layout.
* The upstream cached variant of the country facet is left out because Solr does not cache facet results.
* The collection has one shard by default, while the upstream workload defaults to five. Set `num_shards` to 5 to match it.
* Facet counts over several shards are approximate. `overrequest` makes each shard return more terms than the facet shows, and `refine` asks the shards again for counts that are missing.
* `relatedness()` is a different measure from the one upstream's significant terms use, so the term lists differ. A facet sorted by it can also return terms whose score is 0 or less, at the end of the list.
* The upstream polling-ingest procedure is left out: Solr has no ingestion that pulls documents from a Kafka topic.

### Test Procedures

* `append-no-conflicts` (default): indexes the corpus, times requests to Solr's Metrics API (`collection-metrics`, `node-metrics`), then runs the search operations above except the relatedness ones.
* `append-no-conflicts-index-only`: indexes only.
* `append-sorted-no-conflicts`: indexes into a collection whose merge policy sorts the index by `country_code_raw`, `admin1_code_raw`, both ascending (config set `geonames_sorted`).
* `append-fast-with-conflicts`: indexes into six shards with a soft commit every 30 seconds and a hard commit when the transaction log passes 4 GB (config set `geonames_fast`). Despite the name it writes no conflicting ids.
* `relatedness`: indexes the corpus, then runs the four relatedness operations.

### Parameters

This workload allows the following parameters via `--workload-params`:

#### Indexing

* `bulk_size` (default: `5000`): Number of documents per bulk indexing request.
* `bulk_indexing_clients` (default: `8`): Number of clients that issue bulk indexing requests.
* `warmup_time_period` (default: `120`): Seconds of indexing warm-up before measurements begin.
* `ingest_percentage` (default: `100`): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `error_level` (default: `"non-fatal"`): Error handling for bulk operations. Use `"fatal"` to abort on any indexing error.

#### Collection

* `collection_name` (default: `geonames`): Name of the Solr collection.
* `num_shards` (default: `1`, in `append-fast-with-conflicts` `6`): Number of shards for the Solr collection.
* `replication_factor` (default: `1`): Number of NRT replica copies per shard.

#### Optimize

* `max_segments`: The number of segments to optimize down to; when it is not set, Solr decides.
* `optimize_timeout` (default: `600`): Seconds the optimize operation may take before the benchmark gives up on it. Without it, a `request_timeout` that a run sets applies.

#### Search

* `target_throughput`: Global default for maximum requests per second across all search operations. Use `none` for no limit. Individual operations can be overridden with `<operation_name>_target_throughput`.
* `search_clients` (default: `1`): Number of clients issuing search requests; also `<operation_name>_search_clients`.
* `warmup_iterations`: Global default warmup iterations before measurement begins; also `<operation_name>_warmup_iterations`.
* `iterations`: Global default number of measured iterations per operation; also `<operation_name>_iterations`.

For `match-all` the per-operation names of the first two are `default_target_throughput` and `default_search_clients`.

### License

The data originates from [GeoNames](https://www.geonames.org/) and is licensed under the
[Creative Commons Attribution 3.0 License](https://creativecommons.org/licenses/by/3.0/).
Use of this data requires crediting GeoNames as the source.

```
This work is licensed under a Creative Commons Attribution 3.0 License,
see http://creativecommons.org/licenses/by/3.0/
The Data is provided "as is" without warranty or any representation of accuracy, timeliness or completeness.
```
