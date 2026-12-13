## Trec-Covid Semantic Search workload

Trec-Covid is a collection of documents about COVID-19. The workload indexes it with a vector for each document's `text`, then runs one semantic query: the text of the query is embedded and the nearest document vectors are returned.

### Dataset

- Trec-Covid website: https://ir.nist.gov/covidSubmit/index.html
- Dataset: https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/trec-covid.zip

129,192 documents.

### Example document and query

```json
{
  "_id": "2b73a28n",
  "title": "Role of endothelin-1 in lung disease",
  "text": "Endothelin-1 (ET-1) is a 21 amino acid peptide with diverse biological activity that has been implicated in numerous diseases.....",
  "metadata": {
    "url": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC59574/",
    "pubmed_id": "11686871"
  }
}
```

```
{!knn_text_to_vector model=text-to-vector f=passage_embedding topK=10}what types of rapid testing for Covid-19 have been developed?
```

`metadata.url` and `metadata.pubmed_id` are indexed as `metadata_url` and `metadata_pubmed_id`; `_id` is kept as a field of its own next to Solr's `id`.

### The embedding service

The documents and the queries are embedded by a model that this workload does **not** start. In Solr, the model is a reference to an external embedding service that speaks the OpenAI embeddings API (`/v1/embeddings`); the workload uploads that reference to the collection's `text-to-vector` model store and reloads the collection so that every replica sees it. Run a service before you run the workload, and give its address with `embedding_base_url`.

* The model must produce **768-dimensional** vectors: the field is a `DenseVectorField` of 768 dimensions with Euclidean similarity, as in the OpenSearch workload.
* The OpenSearch workload uses `all-mpnet-base-v2` run inside the cluster, which **truncates the input at 128 tokens**. A service that truncates at a different length (the sentence-transformers default for this model is 384) embeds the long documents differently and the results are not comparable. Set the service to 128 tokens to compare with OpenSearch.
* Solr must run with the `language-models` module (`SOLR_MODULES=language-models`, or `--solr-modules=language-models`).
* A document whose embedding fails is still indexed, without a vector, and the update succeeds. To check a run, count the documents that have one: `passage_embedding:[* TO *]` must equal the number of documents.
* Embedding is the slow part of indexing: the request of a bulk takes as long as the service needs for all of its documents, so lower `bulk_size` or raise `request_timeout` when the service is slow.

### Procedures

#### `index-merge-search`

Deletes the collection, creates it from the config set, uploads the embedding model, reloads the collection, indexes the corpus (Solr embeds each document with the update chain `text-to-vector`), commits, optimizes, then runs `semantic-search`.

### Parameters

This workload allows the following parameters via `--workload-params`:

* `embedding_base_url` (default: `http://localhost:8000/v1`): address of the OpenAI-compatible embedding service, as seen from the Solr nodes.
* `embedding_model_name` (default: `all-mpnet-base-v2`): the model name sent to the service.
* `embedding_api_key` (default: `none`): the key sent to the service.
* `bulk_size` (default: `100`): Number of documents per bulk indexing request.
* `bulk_indexing_clients` (default: `1`): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: `100`): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `error_level` (default: `"non-fatal"`): Error handling for bulk operations.
* `request_timeout` (default: `60`): Seconds a client waits for one request.
* `num_shards` (default: `1`), `replication_factor` (default: `2`): shape of the collection.
* `max_segments`: Target number of segments after the optimize.
* `k` (default: `10`): Number of nearest neighbours returned.
* `num_variable_queries` (default: `0`): Number of different query texts used by `semantic-search`; `0` is the fixed query, the maximum is 50.
* `search_clients` (default: `1`), `target_throughput`, `warmup_iterations`, `iterations`: as for any search task.

### Differences from the OpenSearch workload

* The model is not registered and deployed by the workload but supplied by a service (above).
* Vectors are searched by `knn_text_to_vector`, a Solr query parser that embeds the text with the same model and runs Lucene's k-NN search, as OpenSearch's `neural` query does with the `lucene` engine. The k-NN methods of OpenSearch other than HNSW on Lucene, and the filter, `min_score` and `max_distance` options of the `neural` query, are not carried.
* Solr 10.1 cannot exclude a field from the result, so the query names the fields it returns.
* On 1,000 documents embedded by the same model truncated at 128 tokens, the document vectors of the two engines are equal to 5e-5, the ordered top 10 is identical for 47 of 51 queries and the top 10 overlap is 0.99 on average; the difference is the approximate graph search of each engine.
* `num_variable_queries` works here. In the OpenSearch workload the operation defines `num-variable-queries` but the parameter source reads `variable-queries`, so the value never reaches it and every request asks the one fixed query.
