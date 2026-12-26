## Nested workload

Search over parent and child documents: questions of Stack Overflow with their answers, from a [dump of the posts](https://ia800500.us.archive.org/22/items/stackexchange/stackoverflow.com-Posts.7z) retrieved as of June 10, 2016: 11,203,029 questions and 18,218,667 answers, created between 2008-07-31 and 2016-03-06 (3.6 GB of JSON uncompressed). Each question and its answers are one JSON document.

Solr indexes a question and its answers as one block of documents: the question is the parent and each answer is a child of it. The collection holds 29,421,696 documents.

### Example Document

```json
{
  "title": "Are these LAMP permissions secure?",
  "qid": "10000023",
  "answers": [
    {
      "date": "2012-04-04T12:56:34.433",
      "user": "larsks (147356)"
    }
  ],
  "tag": [
    "linux",
    "apache",
    "security"
  ],
  "user": "Jenny (1103279)",
  "creationDate": "2012-04-04T12:36:56.457"
}
```

A date carries no zone and is read as UTC. A question with no answer has `"answers": []` (1,360,766 of the 11,203,029).

### Schema

| Fields | Type | Used by |
|---|---|---|
| `qid` | string with doc values: the ID of the question | no operation |
| `title` | analysed text: the question title | no operation |
| `tag` | string, multi-valued: the technologies of the question | tag searches |
| `user` | string with doc values: screen name and ID, of the asker or the answerer | no operation |
| `creationDate` | date: when the question was asked | no operation |
| `date` (on answers) | date: when the answer was written | block joins, sorting, monthly facet |
| `answer_count` | int | no operation |
| `_nest_path_` | nest path: marks the answers | telling questions from answers |

### Operations

| Operations | What Solr does |
|---|---|
| `index-append` | indexes the corpus |
| `match-all` | counts the questions |
| `randomized-term-queries` | returns the questions with a tag |
| `randomized-sorted-term-queries` | returns the questions with a tag, ordered by the date of their latest answer, newest first (`childfield` over the answers of the block) |
| `randomized-nested-queries` | returns the questions with a tag that have an answer dated up to a day (block join) |
| `randomized-nested-queries-with-inner-hits_default`, `randomized-nested-queries-with-inner-hits_default_big_size` | the same, with the matching answers returned beside each question: up to 3 answers for 10 questions, and up to 100 answers for 100 questions |
| `nested-date-histo` | counts the answers per month of the answer |

The randomized operations draw a tag, and the nested ones also a date, from `queries.csv` with a fixed seed. `workload.py` writes their requests.

### Notes on the Solr side

* `-_nest_path_:*` selects the questions and `_nest_path_:*` the answers. Every search of this workload is limited to the questions, so a count is a count of questions.
* A question with no answer comes last in `randomized-sorted-term-queries`.
* `nested-date-histo` is a range facet, which needs both ends of its range, so `start` and `end` are the parameters `date_range_start` and `date_range_end`, set to the range of the corpus. Months without answers are not returned.
* The collection has one shard by default; `num_shards` changes it.

### Test Procedures

* `nested-search-test-procedure` (default): indexes the whole corpus, then runs the search operations above.
* `index-only`: indexes only.

### Parameters

This workload allows the following parameters to be specified using `--workload-params`:

* `bulk_size` (default: 5000)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `warmup_time_period` (default: 120): Seconds of indexing warm-up before measurements begin.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `collection_name` (default: "sonested")
* `num_shards` (default: 1)
* `replication_factor` (default: 1)
* `max_segments`: The number of segments to optimize down to; when it is not set, Solr decides.
* `optimize_timeout` (default: 600): Seconds the optimize operation may take.
* `date_range_start` (default: 2008-07-01T00:00:00Z) and `date_range_end` (default: 2016-04-01T00:00:00Z): The range of the monthly facet.
* `error_level` (default: "non-fatal"): Available for bulk operations only to specify ignore-response-error-level.
* `warmup_iterations` and `iterations`: For the search operations; each operation also has `<operation>_warmup_iterations` and `<operation>_iterations`.
* `target_throughput` (default: default values for each operation): Number of requests per second; each operation also has `<operation>_target_throughput`.
* `search_clients` (default: 2): Number of clients that issue search requests; each operation also has `<operation>_search_clients`.

### License

We use the same license for the data as the original data: [CC-SA-3.0](http://creativecommons.org/licenses/by-sa/3.0/)
