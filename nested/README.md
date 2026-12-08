## Nested workload

Questions of Stack Overflow with their answers, from a [dump of the posts](https://ia800500.us.archive.org/22/items/stackexchange/stackoverflow.com-Posts.7z) retrieved as of June 10, 2016: 11,203,029 questions and 18,218,667 answers, created between 2008-07-31 and 2016-03-06. Each question and its answers are one JSON document:

* `qid`: a unique ID for a question
* `title`: a free-text field with the question title
* `creationDate`: the date the question was asked
* `user`: the user's screen name and unique ID combined into a single string
* `tag`: an array of tags describing the technologies
* `answers`: an array of objects, one per answer, with `date` (the date of the answer) and `user` (the answerer's screen name and unique ID combined into a single string)

Solr indexes a question and its answers as one block of documents: the question is the parent and each answer is a child of it. `-_nest_path_:*` selects the questions and `_nest_path_:*` the answers, and every request of this workload is limited to the questions, so that a count is a count of questions: 11,203,029 questions, 29,421,696 documents in the collection. The fields of an answer are named as they are in the document, `date` and `user`.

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

### Test Procedures

* `nested-search-test-procedure` (default): Indexes the whole corpus, then runs the search operations below.
* `index-only`: Indexes the whole corpus, no queries.

### Operations

The four randomized operations draw a tag, and the last three a date, from `queries.csv` with a fixed seed, so that two runs ask the same questions. `workload.py` writes their requests.

* `randomized-term-queries`: the questions with a tag.
* `randomized-sorted-term-queries`: the questions with a tag, ordered by the date of their latest answer, newest first (`childfield` over the answers of the block). A question with no answer comes last.
* `randomized-nested-queries`: the questions with a tag that have an answer dated up to a day (a block join: the answers that match are selected, and their questions returned).
* `randomized-nested-queries-with-inner-hits_default` and `..._big_size`: the same, with the answers that matched returned beside each question: 3 answers for 10 questions, and 100 answers for 100 questions.
* `match-all`: counts the questions.
* `nested-date-histo`: counts the answers per month of the answer. The facet needs both ends of its range, so `start` and `end` are the workload parameters `date_range_start` and `date_range_end`, set to the range of the corpus (2008-07-01 to 2016-04-01). Months without answers are not returned.

### Parameters

This workload allows the following parameters to be specified using `--workload-params`:

* `bulk_size` (default: 5000)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `num_shards` (default: 1)
* `replication_factor` (default: 1)
* `date_range_start` (default: 2008-07-01T00:00:00Z) and `date_range_end` (default: 2016-04-01T00:00:00Z): The range of the monthly facet.
* `error_level` (default: "non-fatal"): Available for bulk operations only to specify ignore-response-error-level.
* `warmup_iterations` and `iterations`: For the search operations; each operation also has `<operation>_warmup_iterations` and `<operation>_iterations`.
* `target_throughput` (default: default values for each operation): Number of requests per second; each operation also has `<operation>_target_throughput`.
* `search_clients`: Number of clients that issue search requests; each operation also has `<operation>_search_clients`.

### License

We use the same license for the data as the original data: [CC-SA-3.0](http://creativecommons.org/licenses/by-sa/3.0/)
