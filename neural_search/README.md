## Neural Search workload (dense semantic search and hybrid search)

The workload indexes the Quora Question Pairs corpus with a vector for each question's `text`, then runs one semantic query: the text of the query is embedded and the nearest question vectors are returned.

It also runs a hybrid query: a match on the text and the same nearest-vector query, whose two result lists Solr merges with reciprocal rank fusion (`combiner=true`, `combiner.algorithm=rrf`).

OpenSearch's workload of this name also benchmarks sparse and multimodal search, and a hybrid search whose lists are normalised and averaged (its default). Those are not part of this workload: Solr has no counterpart for them yet, and the procedures that would only index under their names are left out.

### Dataset

- Quora website: https://www.quora.com/q/quoradata/First-Quora-Dataset-Release-Question-Pairs
- Dataset: https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/quora.zip

522,931 documents. The workload also declares the ABO corpus of the multimodal procedures; no procedure here uses it.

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

`_id` is kept as a field of its own next to Solr's `id`, which the JSON docs handler gives each document.

### The embedding service

The documents and the queries are embedded by a model that this workload does **not** start. In Solr, the model is a reference to an external embedding service that speaks the OpenAI embeddings API (`/v1/embeddings`); the workload uploads that reference to the collection's `text-to-vector` model store and reloads the collection so that every replica sees it. Run a service before you run the workload, and give its address with `embedding_base_url`.

* The model must produce **768-dimensional** vectors: the field is a `DenseVectorField` of 768 dimensions with Euclidean similarity, as in the OpenSearch workload.
* The OpenSearch workload uses `all-mpnet-base-v2` run inside the cluster, which **truncates the input at 128 tokens**. A service that truncates at a different length embeds long questions differently and the results are not comparable.
* Solr must run with the `language-models` module (`SOLR_MODULES=language-models`, or `--solr-modules=language-models`). The hybrid procedures need Solr 10.1 or later: the combiner they use is not in 10.0.
* `--test-mode` cannot run this workload: the 1,000-document files it asks for are not hosted. Use `ingest_percentage` (for example 0.5) to index a part of the corpus.
* A document whose embedding fails is still indexed, without a vector, and the update succeeds. To check a run, count the documents that have one: `passage_embedding:[* TO *]` must equal the number of documents.
* Embedding is the slow part of indexing: the request of a bulk takes as long as the service needs for all of its documents, so lower `bulk_size` when the service is slow: a request that takes longer than the client's 60 seconds is counted as an error, although Solr finishes it.

### Procedures

#### `semantic-search`

Deletes the collection, creates it from the config set, uploads the embedding model, reloads the collection, indexes the corpus (Solr embeds each document with the update chain `text-to-vector`), commits, optimizes, then runs `match-all` and `semantic-search`.

#### `semantic-search-create-resources-and-index-document`

The same, up to the commit.

#### `semantic-search-query-only`

Runs `semantic-search` against a collection that is already loaded.

### Parameters

The workload needs the parameters of `params/semantic_search.json` (the collection name, the corpus, `k`, `query_size`, `variable_queries`); pass the file with `--workload-params`.

* `embedding_base_url` (default: `http://localhost:8000/v1`): address of the OpenAI-compatible embedding service, as seen from the Solr nodes.
* `embedding_model_name` (default: `all-mpnet-base-v2`): the model name sent to the service.
* `embedding_api_key` (default: `none`): the key sent to the service.
* `k` (default in the file: `100`): neighbours returned by each query (`topK`).
* `query_size` (default in the file: `100`): rows returned.
* `variable_queries` (default in the file: `10000`): above 0, each request asks a random query of the corpus's query file (downloaded once next to `workload.py`); 0 asks the one the operation holds.
* `bulk_size` (default: `100`), `bulk_indexing_clients` (default: `8`), `ingest_percentage` (default: `100`), `error_level` (default: `"non-fatal"`).
* `num_shards` (default: `1`), `replication_factor` (default: `2`): shape of the collection.
* `warmup_iterations` / `iterations` (default: `100` each), `search_clients` (default: `1`), `target_throughput`.

### Hybrid search

The `hybrid-search` procedure runs `hybrid-search-with-search-pipeline` and `hybrid-search-with-temporary-pipeline`. In OpenSearch they differ in where the search pipeline is kept, in Solr they are the same request, since the combination is a parameter of it.

* Each of the two queries returns `query_size` documents from every shard, and `rank_constant` (60 by default) is `combiner.rrf.k`.
* The config set answers `/query` with `CombinedQuerySearchHandler`, which answers a request without `combiner` as the plain handler does.
* Both engines compute the same score from their own lists: the score of a document is the sum of `1 / (rank_constant + rank)` over the lists that hold it. The lists differ in two ways: documents whose BM25 scores are equal come in a different order, which moves their ranks, and the nearest-vector search is approximate in both engines. At a window of 100, the first ten scores of a hybrid query were the same in 14 of 60 queries, and the two engines returned the same documents for 99.2 % of the 100 in each answer.
* `hybrid-search-complex-with-search-pipeline` merges five lists: the text as a phrase (slop 2), its longer words as a fuzzy match (fuzziness `AUTO`, written per term as `word~N`), the nearest vectors, and the first two pairs of words as phrases (slop 1). The boosts are written as in OpenSearch; they do not change a rank, so they do not change the merged score. The phrase of the whole text matched no document in any of 60 queries in either engine, so that list is empty; the fuzzy list had the same scores in 57 of 60 queries, the pair lists in 60 of 60, and the merged answers shared 97 % of their documents.

### What is not here: score normalisation

OpenSearch merges the lists of a hybrid query by default with its `normalization-processor`: each list is scaled to 0..1 (`min_max`) and the scaled scores are averaged. Solr 10.1's combiner has one built-in algorithm, reciprocal rank fusion, and no normalising one, so this workload runs RRF only (OpenSearch's `score-ranker-processor`) and the conversion of the workload with its default parameters leaves the hybrid procedures out.

A normalising combiner can be added to Solr as a plugin: a class that extends `org.apache.solr.handler.component.combine.QueryAndResponseCombiner` (`combine` takes the documents of each list and returns the merged list; `getExplanations` explains a score), is put in a jar on the server's class path, and is declared in `solrconfig.xml` under the `combiners` of the `combined_query` component, then chosen with `combiner.algorithm`. Such a class that scales each list by `(score - min) / (max - min)`, gives a document at the lowest score 0.001, and averages over the lists returned scores that matched OpenSearch's in 40 of 40 queries (largest difference 2e-06). The class is not part of this workload because a workload ships a config set and a config set cannot carry a jar.

