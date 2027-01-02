## Neural Search workload (dense semantic search and hybrid search)

The workload measures semantic and hybrid search over the Quora Question Pairs corpus: 522,931 questions (10.7 MB compressed, 63 MB of JSON), each indexed with a vector of its `text`. A semantic query embeds the text of a query and returns the nearest question vectors. A hybrid query runs a match on the text and the same nearest-vector query, and Solr merges the two result lists with reciprocal rank fusion (`combiner=true`, `combiner.algorithm=rrf`).

- Quora website: https://www.quora.com/q/quoradata/First-Quora-Dataset-Release-Question-Pairs
- Dataset: https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/quora.zip

The workload also declares the ABO corpus of the multimodal procedures; no procedure here uses it.

### Example document and query

```json
{
  "_id": "22",
  "title": "",
  "text": "What are some of the things technicians can tell about the durability and reliability of Laptops and its components?",
  "metadata": {}
}
```

```
{!knn_text_to_vector model=text-to-vector f=passage_embedding topK=100}What are some of the best science projects?
```

### Schema

| Fields | Type in the config set | Used by |
|---|---|---|
| `passage_embedding` | `DenseVectorField`, 768 dimensions, Euclidean, HNSW; filled at index time from `text` by the update chain `text-to-vector` | semantic and hybrid queries |
| `text` | analysed text | hybrid queries, term facet |
| `title` | analysed text | returned |
| `_id` | string, kept next to Solr's `id` | returned |
| `metadata_*` | string (dynamic) | returned |

### Operations

| Operations | What Solr does |
|---|---|
| `index-append` | indexes the corpus; Solr embeds each document |
| `match-all` | returns all documents |
| `semantic-search` | nearest-vector query of the embedded query text |
| `hybrid-search-with-search-pipeline`, `hybrid-search-with-temporary-pipeline` | merges a match on the text and a nearest-vector query with RRF |
| `hybrid-search-complex-with-search-pipeline` | merges a phrase, a fuzzy match and a nearest-vector query with RRF |
| `hybrid-search-complex-aggs-with-search-pipeline` | a `sampled-search`: term facet over the 1,000 best documents of the same three lists, and two counts |
| `hybrid-search-bool` | one query string with two optional clauses (match and nearest vectors), scores added, no combiner |

Notes on the Solr side:

* Each query of a hybrid search returns `query_size` documents from every shard. `rank_constant` (default 60) is `combiner.rrf.k`.
* OpenSearch merges the lists of a hybrid query by default with its `normalization-processor` (`min_max`, averaged). Solr 10.1's combiner has only reciprocal rank fusion, so the fused order and scores are not those of the `min_max` pipeline.
* `hybrid-search-with-search-pipeline` and `hybrid-search-with-temporary-pipeline` are the same request in Solr, since the combination is a parameter of it. In OpenSearch they differ in where the search pipeline is kept.
* With `variable_queries` above 0, `hybrid-search-complex-with-search-pipeline` also adds phrase queries for the first two pairs of words, up to five lists. With the fixed query it merges three.
* `hybrid-search-complex-aggs-with-search-pipeline` takes two requests: the 1,000 best documents of the merged request, then the facet over them. The two counts (`stock`, `trading`) are not sampled; their domain is the union of the three lists.
* The collection has one shard by default; `num_shards` changes it. Facet counts over several shards are approximate unless the facet asks each shard for more terms than it returns (`overrequest`) and refines them.

### The embedding service

The documents and the queries are embedded by a model that this workload does **not** start. In Solr, the model is a reference to an external embedding service that speaks the OpenAI embeddings API (`/v1/embeddings`); the workload uploads that reference to the collection's `text-to-vector` model store and reloads the collection so that every replica sees it. Run a service before you run the workload, and give its address with `embedding_base_url`.

* The model must produce **768-dimensional** vectors, as in the OpenSearch workload.
* The OpenSearch workload uses `all-mpnet-base-v2` run inside the cluster, which **truncates the input at 128 tokens**. A service that truncates at a different length embeds long questions differently and the results are not comparable.
* Solr must run with the `language-models` module (`SOLR_MODULES=language-models`, or `--solr-modules=language-models`). The hybrid procedures need Solr 10.1 or later: the combiner they use is not in 10.0.
* `--test-mode` cannot run this workload: the 1,000-document files it asks for are not hosted. Use `ingest_percentage` (for example 0.5) to index a part of the corpus.
* A document whose embedding fails is still indexed, without a vector, and the update succeeds. To check a run, count the documents that have one: `passage_embedding:[* TO *]` must equal the number of documents.
* Embedding is the slow part of indexing: the request of a bulk takes as long as the service needs for all of its documents, so lower `bulk_size` when the service is slow: a request that takes longer than the client's 60 seconds is counted as an error, although Solr finishes it.

### Test procedures

* `semantic-search` (default): deletes and creates the collection, uploads the embedding model, reloads the collection, indexes the corpus, commits, optimizes, then runs `match-all` and `semantic-search`.
* `semantic-search-create-resources-and-index-document`: the same, up to the optimize.
* `semantic-search-query-only`: `semantic-search` against a collection that is already loaded.
* `hybrid-search`: loads the collection in the same way, then runs `match-all`, `hybrid-search-with-search-pipeline`, `hybrid-search-complex-with-search-pipeline` and `hybrid-search-with-temporary-pipeline`.
* `hybrid-search-create-resources-and-index-document`: the load only.
* `hybrid-search-query-only`: the five hybrid operations against a loaded collection.

The sparse, multimodal and semantic-field procedures of the OpenSearch workload are left out: Solr has no counterpart for them.

### Parameters

Pass `params/semantic_search.json`, `params/hybrid_search.json` or `params/nested/nested_semantic_search.json` with `--workload-params` (they set the collection name, the corpus, `k`, `query_size` and `variable_queries`).

* `embedding_base_url` (default: `http://localhost:8000/v1`): address of the OpenAI-compatible embedding service, as seen from the Solr nodes.
* `embedding_model_name` (default: `all-mpnet-base-v2`): the model name sent to the service.
* `embedding_api_key` (default: `none`): the key sent to the service.
* `k` (in the files: `100`): neighbours returned by each nearest-vector query (`topK`).
* `query_size` (default: `10`, in the files: `100`): rows returned.
* `variable_queries` (default: `0`, in the files: `10000`): above 0, each request asks a random query of the corpus's query file (downloaded once next to `workload.py`); 0 asks the one the operation holds.
* `rank_constant` (default: `60`).
* `bulk_size` (default: `100`), `bulk_indexing_clients` (default: `8`), `ingest_percentage` (default: `100`), `warmup_time_period` (default: `120`, in the files: `5`), `error_level` (default: `non-fatal`).
* `num_shards` (default: `1`), `replication_factor` (default: `1`): shape of the collection. A request of the combiner goes to the `/combined` handler of the config set, every other one to `/query`.
* `nested` (default: `false`, `true` in `params/nested/nested_semantic_search.json`): index each text as one chunk in a child document that holds the vector, and search the chunks with a block join, for `semantic-search`. Each document takes two update requests, because Solr embeds a document that is added or updated itself, not the children of a block. One chunk per text holds for texts under 384 tokens, which every text of this corpus is.
* `max_segments`, `optimize_timeout` (default: `request_timeout`, else `600`): the optimize.
* `warmup_iterations`, `iterations` (default: `100` each, `500` for `match-all`), `search_clients` (default: `1`), `target_throughput`.

### License

- For quora and abo dataset, we use the same license for the data as the original data: [CC-SA-4.0](https://creativecommons.org/licenses/by-sa/4.0/), also see the LICENSE.txt file within this workload for the license information
