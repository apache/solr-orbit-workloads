## HTTP logs workload

Range queries, date histograms, facets and sorting on web server logs: 247,249,096 requests to the site of the 1998
Football World Cup, about 33 GB of JSON (1.2 GB compressed with `bz2`), in seven document files and one Solr collection
for each (`logs-181998` … `logs-241998`). The source is the
[WorldCup98 trace](http://ita.ee.lbl.gov/html/contrib/WorldCup.html). The workload is the Solr form of `http_logs`,
converted with `solr-orbit convert-workload` (see [CONVERTED.md](CONVERTED.md)).

> **Corpus not currently available for download.** The hosted data corpus has been removed pending a data-license review. Obtain the source data yourself from the original source (https://ita.ee.lbl.gov/html/contrib/WorldCup.html) and provide it locally with `--offline` and a populated data directory.

Modifications to the source data:

* Applied number to IP conversion as suggested in the original readme
* Removed illegal characters in "object_mappings.sort"
* Transformed the source data to a bulk-friendly JSON format (ignoring all entries that contained unrecognised / problematic characters and invalid IP addresses like "0"; around 0.001% of the source data was lost due to this approach)

### Example Document

```json
{
  "@timestamp": 898459201,
  "clientip": "211.11.9.0",
  "request": "GET /english/index.html HTTP/1.0",
  "status": 304,
  "size": 0
}
```

`@timestamp` is in epoch seconds in the files. The runner writes it to Solr as an ISO-8601 instant
(`1998-05-21T19:20:01Z`), which a `pdate` needs, and generates a UUID as `id`. The corpus has no id of its own and some
lines repeat exactly, so an id taken from the content would merge them.

### Schema

One configset for each collection, with the same fields: `configsets/logs-<n>`, plus `logs-<n>_sorted` and
`logs-<n>_geoip`.

| Fields | Type | Used by |
|---|---|---|
| `@timestamp` | date with doc values | time ranges, hourly facets, sorting, index sorting |
| `status`, `size` | int with doc values | filters, facets, sorting, statistics |
| `clientip` | string | terms facets, cardinality |
| `request` | analysed text (standard tokenizer, stop words, lower case; synonyms at query time) | text, phrase, span, interval and query string queries |
| `request_raw` | string with doc values, a copy of `request` | exact match of a whole request |
| `message` | string with doc values | the unparsed log line of `ingest_pipeline: grok` |
| `geoip_country_name`, `geoip_city_name`, `geoip_location` | string, string, spatial point | written by `ingest_pipeline: geoip` |

### Operations

The searches of the default procedure, grouped by the work they do.

| Operations | What Solr does |
|---|---|
| `match-all`, `term` | returns all documents, or those of one exact request line |
| `range`, `200s-in-range`, `400s-in-range` | a time range, alone and with a status |
| `hourly_facet`, `hourly_facet_with_filter`, `hourly_facet_with_filter_and_metrics` | a range facet by hour: of all documents, of status 200, and with statistics of `size` in each hour |
| `multi_term_facet` | nested terms facets on `clientip`, `status` and `size` over four days |
| `desc_sort_size`, `asc_sort_size`, `desc_sort_timestamp`, `asc_sort_timestamp` | sorts all documents |
| `desc_sort_with_cursor_timestamp`, `asc_sort_with_cursor_timestamp`, `cursor_pagination` | returns the page after a given time with `cursorMark`; reads 25 pages of 1,000 documents |

The procedure then force-merges each collection and runs the four timestamp sorts again.

The `intra-segment` procedure runs `intra-*` searches: cardinality, statistics and percentiles, filter, range and terms
facets, significant terms, and text, span and interval queries.

The `update` procedure indexes with the operation `update`, and `append-no-conflicts-index-reindex-only` copies the
collections with the operation `reindex`.

Notes on the Solr side:

* Each collection has one shard by default, while the upstream indexes default to five. Set `num_shards` to 5 to match.
* A search names the seven collections, so it is a distributed request (`intra-significant-terms-facet` and
  `intra-match-significant-terms-facet` search `logs-181998` only, as upstream). Terms facet counts are approximate unless the
  facet asks each shard for more terms than it returns (`overrequest`) and refines them.
* `multi_term_facet` returns every bucket of each level (`limit` -1).
* `relatedness()`, used by `intra-significant-terms-facet`, `intra-match-significant-terms-facet` and
  `intra-terms-significant-terms-facet`, is a different measure from the one significant terms use upstream, so the term
  lists differ. Terms with a score of 0 or less can appear at the end.
* Cardinality is `hll()`, a HyperLogLog estimate.
* Percentiles are approximate, and can differ a little between two identical requests. `intra-percentile-ranks-facet`
  returns the number of documents at or below each value; divide by `size_ranks_count` for a percentage.
* The `variance` and `stddev` of `intra-extended-stats-facet` are the sample ones. `intra-matrix-stats-facet` returns
  sums, from which the reader computes the statistics.
* `intra-adjacency-matrix-facet` also lists the empty intersections, with a count of 0.
* `intra-terms-top-hits-facet` returns the three lowest ids of each status bucket, and `intra-match-top-hits-facet`
  orders documents of equal score in Solr's own order. The documents differ from upstream's.

### Values written by hand

A Solr range facet needs both ends, where upstream's aggregations need none.

* `date_range_start` (default `1998-04-30T19:00:00Z`) and `date_range_end` (default `1998-06-14T21:00:00Z`) are the
  range of the three hourly facets. It holds every document of the corpus, in 1,082 hourly ranges.
* `intra-histogram-facet` counts `size` in ranges of 100 from `size_histogram_start` (0) to `size_histogram_end`
  (2891900; the largest `size` of the corpus is 2,891,887). That is 28,919 ranges, and Solr's cost of a range facet
  grows with their number. Lower the end to make it cheaper.

### Test procedures

* `append-no-conflicts` (default): indexes the corpus, then runs the searches above.
* `append-no-conflicts-original`: the same without `hourly_facet_with_filter`, `hourly_facet_with_filter_and_metrics`
  and `multi_term_facet`.
* `append-no-conflicts-index-only`: indexes only.
* `append-sorted-no-conflicts`: indexes into collections sorted by `@timestamp`, newest first
  (`configsets/<collection>_sorted`, `SortingMergePolicyFactory`).
* `update`: indexes with a share of the ids repeated (`conflict_probability`), so that repeated documents update earlier
  ones.
* `append-index-only-with-ingest-pipeline`: indexes through an update chain chosen by `ingest_pipeline`, then commits
  and optimizes. No queries.
* `append-no-conflicts-index-reindex-only`: indexes, then copies the seven collections into `reindexed-logs`.
* `intra-segment`: indexes, then runs the 29 `intra-*` searches.

### Reindex

The procedure `append-no-conflicts-index-reindex-only` indexes the corpus and then copies the seven collections into one new collection, `reindexed-logs`. Solr's `REINDEXCOLLECTION` takes one source and creates and locks its own target, so the copy is a streaming expression sent to the destination: a `list` of seven copies, each an `update` and `commit` over the `/export` of one source (sorted on `id`), run one after the other. The procedure deletes and creates the destination first, from the config set of the first source, and no other procedure declares it.

* Every stored field that no `copyField` fills is copied; `request_raw` is not read, the destination's `copyField` fills it again. A field without doc values (`request`, `geoip_location`) is read from its stored value (`includeStoredFields`).
* A field name that starts with `@` has to be the last in the field list: `/export` refuses it at the start of a list.
* The request waits for the whole copy (`request-timeout` 7200, as upstream's `request_timeout`).

### Left out

* `grpc-index-append`, `grpc-cbor-index-append` and the procedure `grpc-append-no-conflicts-index-only`: Solr has no gRPC
  request transport.
* The seven `create-http-log-*-search-pipeline` operations and the procedure `search-pipeline`: they measure
  OpenSearch's search pipelines, which Solr does not have.
* The generated-corpus option of upstream (`expand-data-corpus.py`).

### Ingest pipelines

OpenSearch's ingest pipelines are update chains in the `solrconfig.xml` of each config set, each with an update handler of the same name (`/update/http-log-grok-pipeline`); the bulk operation names the handler (`update-handler`). The procedure `append-index-only-with-ingest-pipeline` takes `ingest_pipeline`:

* `baseline` (default): the pipeline of upstream that changes nothing (an `uppercase` of a field that does not exist), as a chain with a processor that matches no field. It measures the cost of going through a chain. The documents are those of the parsed corpus.
* `grok`: the documents of the `unparsed` corpus (`documents-<n>.unparsed.json.bz2`, one `message` field with the log line, the timestamp in the zone -05:00; 247,249,096 lines in all), cut into `clientip`, `@timestamp`, `request`, `status` and `size` by the chain: the field is copied once for each capture, each copy is cut by a regular expression expanded from the grok pattern of upstream, copies that matched nothing are dropped, and the timestamp is parsed. `message` stays in the document. Like the parsed corpus it has to be provided locally (see the note at the top).
* `geoip`: the documents of the parsed corpus, with `geoip_country_name`, `geoip_city_name` and `geoip_location` added from the address in `clientip`, as OpenSearch's `geoip` processor adds `geoip.country_name`, `geoip.city_name` and `geoip.location`. Solr has no update processor that looks an address up in a GeoIP database, so the chain uses a class of this workload (`org.solrorbit.geoip.GeoIpUpdateProcessorFactory`, source in `_tools/geoip`) and **it runs only on a node that has it**: the node must start with a module that holds the jar of that class and MaxMind's reader (`SOLR_MODULES`), and a GeoLite2 City database that you get from MaxMind yourself, at `/opt/geoip/GeoLite2-City.mmdb` or at the path of `-Dgeoip.database`. Without them the creation of the first collection fails (the other values of `ingest_pipeline` are not affected: the chain is only in the config sets `configsets/logs-<n>_geoip`, which the procedure takes for `geoip`). How to build and install it is in `_tools/geoip/README.md`.

How it differs from OpenSearch's grok: a line the pattern does not match fails the document there, and here it is indexed with `message` only; a pattern is matched once there and five times here (once for each field), so the indexing rate of `grok` is not the rate of OpenSearch's pipeline for the same work.

### Parameters

This workload allows the following parameters to be specified using `--workload-params` (a value with a colon, such as an ISO time, needs a JSON file):

* `bulk_size` (default: 5000)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `num_shards` (default: 1)
* `replication_factor` (default: 1)
* `date_range_start` and `date_range_end`: The range of the hourly facets, see above.
* `size_histogram_start` and `size_histogram_end`: The bounds of `intra-histogram-facet`, see above.
* `collection_prefix` (default: empty): Put before every collection name.
* `use_zstd`: Read the `zstd` corpus instead of the `bz2` one.
* `optimize_timeout` (default: `request_timeout`, else 600): Seconds allowed for a force-merge.
* `conflicts`, `on_conflict` and `conflict_probability` (defaults: random, update, 25) and `recency` (default: 0): used by the procedure `update` only.
* `max_segments`: If set, the force-merge after indexing merges down to this number of segments.
* `ingest_pipeline` (default: `baseline`): Only for `append-index-only-with-ingest-pipeline`: `baseline`, `grok` or `geoip`, see above.
* `error_level` (default: "non-fatal"): Available for bulk operations only to specify ignore-response-error-level.
* `warmup_iterations` and `iterations`: For the search operations; each operation also has `<operation>_warmup_iterations` and `<operation>_iterations`.
* `target_throughput` (default: default values for each operation): Number of requests per second; each operation also has `<operation>_target_throughput`.
* `search_clients`: Number of clients that issue search requests; each operation also has `<operation>_search_clients`.

### License

Original license text:

               Copyright (C) 1997, 1998, 1999 Hewlett-Packard Company
                             ALL RIGHTS RESERVED.

      The enclosed software and documentation includes copyrighted works
      of Hewlett-Packard Co. For as long as you comply with the following
      limitations, you are hereby authorized to (i) use, reproduce, and
      modify the software and documentation, and to (ii) distribute the
      software and documentation, including modifications, for
      non-commercial purposes only.

      1.  The enclosed software and documentation is made available at no
          charge in order to advance the general development of
          the Internet, the World-Wide Web, and Electronic Commerce.

      2.  You may not delete any copyright notices contained in the
          software or documentation. All hard copies, and copies in
          source code or object code form, of the software or
          documentation (including modifications) must contain at least
          one of the copyright notices.

      3.  The enclosed software and documentation has not been subjected
          to testing and quality control and is not a Hewlett-Packard Co.
          product. At a future time, Hewlett-Packard Co. may or may not
          offer a version of the software and documentation as a product.

      4.  THE SOFTWARE AND DOCUMENTATION IS PROVIDED "AS IS".
          HEWLETT-PACKARD COMPANY DOES NOT WARRANT THAT THE USE,
          REPRODUCTION, MODIFICATION OR DISTRIBUTION OF THE SOFTWARE OR
          DOCUMENTATION WILL NOT INFRINGE A THIRD PARTY'S INTELLECTUAL
          PROPERTY RIGHTS. HP DOES NOT WARRANT THAT THE SOFTWARE OR
          DOCUMENTATION IS ERROR FREE. HP DISCLAIMS ALL WARRANTIES,
          EXPRESS AND IMPLIED, WITH REGARD TO THE SOFTWARE AND THE
          DOCUMENTATION. HP SPECIFICALLY DISCLAIMS ALL WARRANTIES OF
          MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE.

      5.  HEWLETT-PACKARD COMPANY WILL NOT IN ANY EVENT BE LIABLE FOR ANY
          DIRECT, INDIRECT, SPECIAL, INCIDENTAL OR CONSEQUENTIAL DAMAGES
          (INCLUDING LOST PROFITS) RELATED TO ANY USE, REPRODUCTION,
          MODIFICATION, OR DISTRIBUTION OF THE SOFTWARE OR DOCUMENTATION.
