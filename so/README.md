## StackOverflow workload

An indexing benchmark: questions and answers from a dump of StackOverflow posts downloaded on June 10th 2016 from
[stackoverflow.com-Posts.7z](https://ia800500.us.archive.org/22/items/stackexchange/stackoverflow.com-Posts.7z): 36,062,278 documents, one per post, in one collection (35.6 GB of JSON uncompressed, 9.6 GB compressed). The workload only indexes them: it has one bulk operation and no search operation. Each post is a JSON document; a field with no value is left out.

### Quick start

```bash
# Quick sanity check against a local Solr (the 1,000-document test corpus)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./so --test-mode

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./so
```

### Example Document

```json
{
  "user": "45",
  "tags": ["c#", "linq", ".net-3.5"],
  "questionId": "59",
  "creationDate": "2008-08-01T13:14:33.797",
  "title": "How do I get a distinct, ordered list of names from a DataTable using LINQ?",
  "acceptedAnswerId": "43110",
  "type": "question",
  "body": "Let's say I have a DataTable with a Name and Surname column..."
}
```

### Schema

| Fields | Type | Content |
|---|---|---|
| `questionId`, `answerId`, `acceptedAnswerId` | string with doc values | the ID of a question, of an answer, and of the answer accepted for the question |
| `title` | analysed text | the question title |
| `body` | analysed text | the text of the question or answer |
| `tags` | string with doc values, multi-valued | the technologies; most posts carry several |
| `user` | string with doc values | the ID of the user |
| `type` | string with doc values | `question` or `answer` |
| `creationDate` | date | when the post was created, in UTC, without a zone (`2008-08-01T13:14:33.797`) |

### Operations

| Operations | What Solr does |
|---|---|
| `index-append` | indexes the corpus |

### Notes on the Solr side

* The collection has one shard by default, while the upstream workload defaults to five. Set `num_shards` to 5 to match it.

### Test Procedures

* `append-no-conflicts` (default): creates the collection, indexes the whole corpus with unique document IDs, commits and optimizes.

### Parameters

This workload allows the following parameters via `--workload-params`:

* `bulk_size` (default: `5000`): Number of documents per bulk indexing request.
* `bulk_indexing_clients` (default: `8`): Number of clients that issue bulk indexing requests.
* `warmup_time_period` (default: `120`): Seconds of indexing warm-up before measurements begin.
* `ingest_percentage` (default: `100`): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `error_level` (default: `"non-fatal"`): Error handling for bulk operations. Use `"fatal"` to abort on any indexing error.
* `collection_name` (default: `so`): Name of the collection.
* `num_shards` (default: `1`): Number of shards of the collection.
* `replication_factor` (default: `1`): Number of replicas of each shard.
* `max_segments`: Target number of segments after the optimize step.
* `optimize_timeout` (default: `600`): Timeout in seconds of the optimize request. Without it, a `request_timeout` that a run sets applies.

### License

Same license as the original data: [CC-SA-3.0](http://creativecommons.org/licenses/by-sa/3.0/)
