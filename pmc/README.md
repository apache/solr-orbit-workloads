## PMC workload

Full text benchmark with academic papers from [PMC](https://www.ncbi.nlm.nih.gov/pmc/tools/ftp/): 574,199 articles (23 GB of JSON uncompressed), filtered so that only a subset of the archive is included. The `timestamp` of the articles runs from 2006-02-02 to 2016-04-29.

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

### Schema

| Fields | Type | Used by |
|---|---|---|
| `body` | analysed text (standard tokenizer, lower case) | term and phrase search |
| `journal`, `date`, `volume`, `issue` | analysed text | no operation |
| `name`, `accession` | string with doc values | no operation |
| `timestamp` | date | monthly facet, sorting, index sorting |
| `pmid` | int | sorting |

### Operations

| Operations | What Solr does |
|---|---|
| `index-append`, `index-update` | indexes the corpus; `index-update` writes some documents under an id that was already used |
| `match-all`, `term`, `phrase` | returns all articles, those whose `body` contains the word `physician`, those that contain the phrase `newspaper coverage` |
| `articles_monthly_facet_uncached` | counts the articles per month with a range facet |
| `desc_sort_timestamp`, `asc_sort_timestamp`, `desc_sort_pmid`, `asc_sort_pmid` | returns the first page of all articles ordered by that field |
| `cursor_pagination` | reads 25 pages of 100 documents with a `cursorMark`, sorted by `id` |

### Notes on the Solr side

* A range facet needs both ends of its range, so `start` and `end` are the parameters `date_range_start` and `date_range_end`, set to the range of the corpus. Months without articles are not returned; the corpus has none.
* The upstream cached variant of the monthly facet is left out because Solr does not cache facet results.
* `pmid` is a number, so an empty `pmid` gets no value. Empty strings are kept in string and text fields. A document without a value is placed last when sorting, in both directions.
* The collection has one shard by default, while the upstream workload defaults to five. Set `num_shards` to 5 to match it.
* `default_search_timeout` is set as `timeAllowed` of the collection (`/select` and `/query`).

### Test Procedures

* `append-no-conflicts` (default): indexes the whole corpus, then runs the search operations above.
* `append-no-conflicts-index-only`: indexes only.
* `append-sorted-no-conflicts`: indexes into a collection whose merge policy sorts the index by `timestamp`, newest first (config set `pmc_sorted`).
* `append-fast-with-conflicts`: indexes with `index-update` into six shards with a soft commit every 30 seconds and a hard commit when the transaction log passes 4 GB (config set `pmc_fast`). About a quarter of the documents (`conflict_probability`) replace an earlier document.
* `indexing-querying`: indexes half of the corpus (the initial share is fixed at 50 %), then runs the search operations, without the sorts, while indexing the same half again. The documents of the second pass get new ids and are added to the collection.

### Parameters

This workload allows the following parameters to be specified using `--workload-params`:

* `bulk_size` (default: 500)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested. Not used by `indexing-querying`.
* `warmup_time_period` (default: 120): Seconds of indexing warm-up in `append-sorted-no-conflicts`. The other procedures use a fixed value.
* `conflicts` (default: "random"): Type of id conflicts to simulate in `append-fast-with-conflicts`. Valid values are: 'sequential' (a document id is replaced with a sequentially increasing id), 'random' (a document id is replaced with a random other id).
* `conflict_probability` (default: 25): A number between 0 and 100 that defines the probability of id conflicts.
* `on_conflict` (default: "index"): Whether to use an "index" or an "update" action when simulating an id conflict.
* `recency` (default: 0): A number between 0 and 1 that defines whether to bias the conflicting ids towards more recent ones.
* `collection_name` (default: "pmc")
* `num_shards` (default: 1, in `append-fast-with-conflicts` 6)
* `replication_factor` (default: 1)
* `max_segments`: The number of segments to optimize down to; when it is not set, Solr decides.
* `optimize_timeout` (default: 600): Seconds the optimize operation may take. `indexing-querying` uses 7200.
* `default_search_timeout` (default: -1, no limit): A number of milliseconds, or a value with the unit `ms`, `s`, `m` or `h`. Used by `append-no-conflicts` and `indexing-querying`.
* `date_range_start` (default: 2006-02-01T00:00:00Z) and `date_range_end` (default: 2016-05-01T00:00:00Z): The range of the monthly facet.
* `error_level` (default: "non-fatal"): Available for bulk operations only to specify ignore-response-error-level.
* `warmup_iterations` and `iterations`: For the search operations; each operation also has `<operation>_warmup_iterations` and `<operation>_iterations`. `indexing-querying` uses fixed counts.
* `target_throughput` (default: default values for each operation): Number of requests per second; each operation also has `<operation>_target_throughput`.
* `search_clients` (default: 1): Number of clients that issue search requests; each operation also has `<operation>_search_clients`.

For `match-all` and the sort operations, the per-operation names of the last two are `default_target_throughput` and `default_search_clients`.

### License

All articles that are included are licensed as CC-BY (http://creativecommons.org/licenses/by/2.0/)

This data set is licensed under the same terms. Please refer to http://creativecommons.org/licenses/by/2.0/ for details.
