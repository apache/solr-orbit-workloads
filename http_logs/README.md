## HTTP logs workload

This workload is based on [Web server logs from the 1998 Football world cup](http://ita.ee.lbl.gov/html/contrib/WorldCup.html): 247,249,096 requests in seven document files, one Solr collection for each (`logs-181998` … `logs-241998`).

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

`@timestamp` is in epoch seconds in the files; the runner writes it to Solr as an ISO-8601 instant (`1998-05-21T19:20:01Z`), which a `pdate` needs, and the generated `id` is a UUID. The corpus has no id of its own and 832 lines of a 999,890-line sample repeat another line exactly, so an id taken from the content would merge them.

### Test Procedures

* `append-no-conflicts` (default): indexes the whole corpus, then runs the search operations of `operations/default.json`.
* `append-no-conflicts-original`: the same with the earlier, shorter set of searches: without `hourly_facet_with_filter`, `hourly_facet_with_filter_and_metrics` and `multi_term_facet`.
* `append-no-conflicts-index-only`: indexes the whole corpus, no queries.
* `append-sorted-no-conflicts`: indexes the whole corpus into collections whose index is sorted by `@timestamp`, newest first. Each collection gets a config set of its own (`configsets/<collection>_sorted`) whose merge policy is `SortingMergePolicyFactory`; the procedure only passes the suffix `_sorted`.
* `update`: indexes the corpus with a quarter of the ids repeated (`conflict_probability`, default 25), so that the repeated documents update the earlier ones; on the 7,000-line test corpus of `--test-mode` it leaves 5,212 documents.
* `intra-segment`: indexes the whole corpus, then runs the 27 operations of `operations/intra-segment.json` (facets, cardinality, percentiles, significant terms, span and interval queries, a histogram of `size`, …).

### Values written by hand

The converter writes a marker where OpenSearch needed no value and Solr does; these are the values of the shipped files, each measured on the whole corpus (247,249,096 documents):

* `date_range_start` (default `1998-04-30T19:00:00Z`) and `date_range_end` (default `1998-06-14T21:00:00Z`): the range of the three hourly facets (`hourly_facet`, `hourly_facet_with_filter`, `hourly_facet_with_filter_and_metrics`). A Solr range facet needs both ends. The first document is at 1998-04-30T19:30:17Z and the last at 1998-06-14T20:00:00Z, so the range holds every document in 1,082 hourly ranges.
* `intra-histogram-facet` counts `size` in ranges of 100 from `start` 0 to `end` 2891900: the largest `size` of the corpus is 2,891,887. That is 28,919 ranges, and Solr's cost of a range facet grows with their number: **3.7 s per request on Solr against 0.06 s on OpenSearch** (999,890-document sample, 7 collections). It is a different cost from OpenSearch's for the same answer, not a defect of the run; lower `end` to make it cheaper.

### Operations that do not answer as in OpenSearch

* `intra-significant-terms-facet`, `intra-match-significant-terms-facet`, `intra-terms-significant-terms-facet`: OpenSearch scores with JLH and drops the terms that are not significant; Solr ranks by `relatedness` and returns the top five, so the lists differ (with the whole index as foreground and background OpenSearch returns nothing, Solr five terms). The work is comparable, the answer is not the same.
* `intra-cardinality-*` and `intra-percentiles-facet`: both engines estimate (HyperLogLog, t-digest). Against the exact distinct `clientip` (425,569) OpenSearch says 419,125 and Solr 434,458; Solr's percentile of the 25th is further from the exact value than OpenSearch's. `intra-percentile-ranks-facet` counts exactly in Solr, where OpenSearch estimates.
* `intra-extended-stats-facet`: Solr's `variance` and `stddev` are the sample ones, OpenSearch's `variance_sampling` and `std_deviation_sampling`.
* `intra-adjacency-matrix-facet`: Solr also lists the empty intersections, with a count of 0.
* `multi_terms` facet: Solr refines every level, so its counts are exact; OpenSearch's default is approximate on seven shards.

### Left out

* `grpc-index-append`, `grpc-cbor-index-append` and the procedure `grpc-append-no-conflicts-index-only`: Solr has no gRPC request transport.
* The seven `create-http-log-*-search-pipeline` operations and the procedure `search-pipeline`: they measure OpenSearch's search-pipeline framework, which Solr does not have.
* The four ingest-pipeline operations and the procedure `append-index-only-with-ingest-pipeline`: Solr has no grok or GeoIP processor.
* `reindex` and the procedure `append-no-conflicts-index-reindex-only`: `REINDEXCOLLECTION` takes one source and creates its own target, and the operation copies seven indexes into one. The collection `reindexed-logs`, which only the reindex filled, is not declared either.
* `intra-terms-top-hits-facet`, `intra-match-top-hits-facet`: a `top_hits` aggregation per facet bucket has no counterpart in Solr's JSON facets.
* The generated-corpus option of upstream (`expand-data-corpus.py`) and the `unparsed` data set belong to the ingest pipelines and are not part of this workload.

### Parameters

This workload allows the following parameters to be specified using `--workload-params` (a value with a colon, such as an ISO time, needs a JSON file):

* `bulk_size` (default: 5000)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `num_shards` (default: 1)
* `replication_factor` (default: 2)
* `date_range_start` and `date_range_end`: The range of the hourly facets, see above.
* `conflicts`, `on_conflict` and `conflict_probability` (defaults: random, update, 25): used by the procedure `update` only.
* `max_segments`: If set, the force-merge after indexing merges down to this number of segments.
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
