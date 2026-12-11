## StackOverflow workload

Questions and answers from a dump of StackOverflow posts downloaded on June 10th 2016 from
[stackoverflow.com-Posts.7z](https://ia800500.us.archive.org/22/items/stackexchange/stackoverflow.com-Posts.7z): 36,062,278 documents, one per post, in one collection. The workload only indexes them: it has one bulk operation and no search operation.

Each post is a JSON document with these fields; a field with no value is left out.

* `questionId`: the unique ID of a question
* `answerId`: the unique ID of an answer
* `acceptedAnswerId`: the ID of the answer accepted for the question
* `title`: the question title (free text)
* `creationDate`: when the post was created, in UTC, without a zone (`2008-08-01T13:14:33.797`)
* `user`: the ID of the user
* `tags`: an array of tags describing the technologies
* `body`: the text of the question or answer
* `type`: `question` or `answer`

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

### Quick start

```bash
# Quick sanity check against a local Solr (the 1,000-document test corpus)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./so --test-mode

# Full default benchmark (append-no-conflicts)
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 \
  --workload-path=./so
```

### Schema

`tags` is a multi-valued field: most posts carry several tags and Solr refuses a second value in a field that is not multi-valued. `user`, the IDs, `tags` and `type` are strings with doc values; `title` and `body` are text; `creationDate` is a date.

### Test Procedures

* `append-no-conflicts` (default): creates the collection, indexes the whole corpus with unique document IDs, commits and optimizes.

### Parameters

This workload allows the following parameters via `--workload-params`:

* `bulk_size` (default: `5000`): Number of documents per bulk indexing request.
* `bulk_indexing_clients` (default: `8`): Number of clients that issue bulk indexing requests.
* `warmup_time_period` (default: `120`): Seconds of indexing warm-up before measurements begin.
* `ingest_percentage` (default: `100`): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `error_level` (default: `"non-fatal"`): Error handling for bulk operations. Use `"fatal"` to abort on any indexing error.
* `num_shards` (default: `1`): Number of shards of the collection.
* `replication_factor` (default: `1`): Number of replicas of each shard.
* `max_segments`: Target number of segments after the optimize step.
* `request_timeout` (default: `60`): Timeout in seconds of the optimize request.

### How the result was checked

With the 1,000-document test corpus on Solr 10.1.0 (`--test-mode`), all 1,000 documents were indexed with a 0 % error rate on every task. The same 1,000 posts were indexed into OpenSearch 3.10.0 with a mapping of the same field types: the posts, with their tags, were equal, and a count of the posts that carry `c#` (46), `php` (18) and `javascript` (4) was equal. The full corpus (36,062,278 posts, 9.6 GB compressed) was also run once on Solr 10.1.0 with a single node: 35,969,600 posts were indexed (92,678 fewer than the corpus holds), `index-append` reported an error rate of 0.0067 and every other task 0 %. The run took 11,205 seconds.

### License

Same license as the original data: [CC-SA-3.0](http://creativecommons.org/licenses/by-sa/3.0/)
