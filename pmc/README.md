## PMC workload

Full text benchmark with academic papers from [PMC](https://www.ncbi.nlm.nih.gov/pmc/tools/ftp/): 574,199 articles, filtered so that only a subset of the archive is included. The `timestamp` of the articles runs from 2006-02-02 to 2016-04-29.

### Example Document

The `body` is much longer in the corpus and is shortened here.

```json
{
  "name": "3_Biotech_2015_Dec_13_5(6)_1007-1019",
  "journal": "3 Biotech",
  "date": "2015 Dec 13",
  "volume": "5(6)",
  "issue": "1007-1019",
  "accession": "PMC4624133",
  "timestamp": "2015-10-30 20:08:11",
  "pmid": "",
  "body": "\n==== Front\n3 Biotech3 Biotech3 Biotech2190-572X2190-5738Springer ..."
}
```

`pmid` is empty in 205,992 of the 574,199 articles.

### Test Procedures

* `append-no-conflicts` (default): Indexes the whole corpus, then runs the search operations below.
* `append-no-conflicts-index-only`: Indexes the whole corpus, no queries.
* `append-sorted-no-conflicts`: Indexes the whole corpus into a collection whose merge policy sorts the index by `timestamp`, newest first. It uses the config set `pmc_sorted`, which is `pmc` plus that merge policy, under a name of its own so that Solr does not serve the plain config set from its cache.
* `append-fast-with-conflicts`: Indexes the whole corpus with `index-update`: about a quarter of the documents (`conflict_probability`) are written under an id that was already used and replace that document.
* `indexing-querying`: Indexes half of the corpus (`ingest_percentage` 50), then runs the search operations while indexing another 50 % of it.

### Operations

* `match-all`, `term` (`body:physician`) and `phrase` (`body:"newspaper coverage"`) match every article, the articles whose `body` contains the word `physician`, and those that contain the phrase `newspaper coverage`.
* `articles_monthly_facet_uncached` and `articles_monthly_facet_cached` count the articles per month with a range facet. A range facet needs both ends of its range, so `start` and `end` are the workload parameters `date_range_start` and `date_range_end`, set to the range of the corpus (2006-02-01 to 2016-05-01). Months without articles are not returned; the corpus has none.
* `cursor_pagination` reads 25 pages of 100 documents with a `cursorMark`. Solr requires the unique key `id` in the sort when a cursor is used, so the operation sorts by it.
* `asc_sort_timestamp`, `desc_sort_timestamp`, `asc_sort_pmid` and `desc_sort_pmid` return the first page of the whole corpus ordered by that field. A document without a value is placed last in both directions: the numeric and date field types of the schema set `sortMissingLast`.

### Parameters

This workload allows the following parameters to be specified using `--workload-params`:

* `bulk_size` (default: 500)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `conflicts` (default: "random"): Type of id conflicts to simulate in `append-fast-with-conflicts`. Valid values are: 'sequential' (a document id is replaced with a sequentially increasing id), 'random' (a document id is replaced with a random other id).
* `conflict_probability` (default: 25): A number between 0 and 100 that defines the probability of id conflicts.
* `on_conflict` (default: "index"): Whether to use an "index" or an "update" action when simulating an id conflict.
* `recency` (default: 0): A number between 0 and 1 that defines whether to bias the conflicting ids towards more recent ones.
* `num_shards` (default: 1)
* `replication_factor` (default: 1)
* `max_segments`: The number of segments to optimize down to; when it is not set, Solr decides.
* `collection_name` (default: "pmc")
* `date_range_start` (default: 2006-02-01T00:00:00Z) and `date_range_end` (default: 2016-05-01T00:00:00Z): The range of the monthly facets.
* `error_level` (default: "non-fatal"): Available for bulk operations only to specify ignore-response-error-level.
* `warmup_iterations` and `iterations`: For the search operations; each operation also has `<operation>_warmup_iterations` and `<operation>_iterations`.
* `target_throughput` (default: default values for each operation): Number of requests per second; each operation also has `<operation>_target_throughput`.
* `search_clients`: Number of clients that issue search requests; each operation also has `<operation>_search_clients`.

### License

All articles that are included are licensed as CC-BY (http://creativecommons.org/licenses/by/2.0/)

This data set is licensed under the same terms. Please refer to http://creativecommons.org/licenses/by/2.0/ for details.
