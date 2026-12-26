## Trec-Covid Semantic Search workload

The workload measures semantic search over Trec-Covid, a collection of 129,192 documents about COVID-19 (51 MB compressed, 212 MB of JSON). It indexes each document with a vector of its `text`; a query embeds its text and returns the nearest document vectors.

- Trec-Covid website: https://ir.nist.gov/covidSubmit/index.html
- Dataset: https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/trec-covid.zip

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

### Schema

| Fields | Type in the config set | Used by |
|---|---|---|
| `passage_embedding` | `DenseVectorField`, 768 dimensions, Euclidean, HNSW; filled at index time from `text` by the update chain `text-to-vector` | `semantic-search` |
| `text`, `title` | analysed text | returned (`text` is also embedded) |
| `metadata_url`, `metadata_pubmed_id` (from `metadata.url`, `metadata.pubmed_id`) | analysed text | returned |
| `_id` | string, kept next to Solr's `id` | returned |

### Operations

| Operations | What Solr does |
|---|---|
| `index-append` | indexes the corpus; Solr embeds each document |
| `match-all` | returns all documents |
| `semantic-search` | `knn_text_to_vector`: embeds the query text and returns the `k` nearest documents |

Notes on the Solr side:

* `knn_text_to_vector` embeds the text with the model and runs Lucene's k-NN search, as OpenSearch's `neural` query does with the `lucene` engine. The k-NN methods of OpenSearch other than HNSW on Lucene, and the filter, `min_score` and `max_distance` options of the `neural` query, are not carried.
* The query asks `topK` equal to `k` (default 10), so Solr searches the graph with the least effort it allows. The graph search of each engine is approximate, so the returned neighbours can differ.
* Solr 10.1 cannot exclude a field from the result, so the query names the fields it returns.
* `num_variable_queries` works here. In the OpenSearch workload the operation defines `num-variable-queries` but the parameter source reads `variable-queries`, so every request asks the one fixed query.
* The collection has one shard by default; `num_shards` changes it.

### The embedding service

The documents and the queries are embedded by a model that this workload does **not** start. In Solr, the model is a reference to an external embedding service that speaks the OpenAI embeddings API (`/v1/embeddings`); the workload uploads that reference to the collection's `text-to-vector` model store and reloads the collection so that every replica sees it. Run a service before you run the workload, and give its address with `embedding_base_url`.

* The model must produce **768-dimensional** vectors, as in the OpenSearch workload.
* The OpenSearch workload uses `all-mpnet-base-v2` run inside the cluster, which **truncates the input at 128 tokens**. A service that truncates at a different length (the sentence-transformers default for this model is 384) embeds the long documents differently and the results are not comparable. Set the service to 128 tokens to compare with OpenSearch.
* Solr must run with the `language-models` module (`SOLR_MODULES=language-models`, or `--solr-modules=language-models`).
* A document whose embedding fails is still indexed, without a vector, and the update succeeds. To check a run, count the documents that have one: `passage_embedding:[* TO *]` must equal the number of documents.
* Embedding is the slow part of indexing: the request of a bulk takes as long as the service needs for all of its documents, so lower `bulk_size` or raise `request_timeout` when the service is slow.

### Test procedures

* `index-merge-search` (default): deletes and creates the collection, uploads the embedding model, reloads the collection, indexes the corpus, commits, optimizes, then runs `match-all` and `semantic-search`. The collection uses the config set `treccovid_fast` (soft commit every 5 seconds).

### Parameters

* `embedding_base_url` (default: `http://localhost:8000/v1`): address of the OpenAI-compatible embedding service, as seen from the Solr nodes.
* `embedding_model_name` (default: `all-mpnet-base-v2`): the model name sent to the service.
* `embedding_api_key` (default: `none`): the key sent to the service.
* `bulk_size` (default: `100`): documents per bulk request.
* `bulk_indexing_clients` (default: `1`): clients that send bulk requests.
* `ingest_percentage` (default: `100`): how much of the corpus to ingest.
* `error_level` (default: `non-fatal`): error handling for bulk operations.
* `optimize_timeout` (default: `request_timeout`, else `600`): seconds the `optimize` may take.
* `num_shards` (default: `1`), `replication_factor` (default: `1`): shape of the collection.
* `max_segments`: target number of segments after the optimize.
* `k` (default: `10`): number of nearest neighbours returned.
* `num_variable_queries` (default: `0`): above 0, each `semantic-search` request asks one of the 50 queries of the corpus; `0` asks the fixed query.
* `search_clients` (default: `1`), `target_throughput` (default: `100` for `match-all`, `10` for `semantic-search`), `warmup_iterations`, `iterations`.

### License

We use the same license for the data as the original data.
```
               Apache License
           Version 2.0, January 2004
         http://www.apache.org/licenses/
```
Covid-trec [1] is part of the COVID-19 Open Research dataset [2], which is licensed under Apache 2.0.  
[1] https://arxiv.org/pdf/2005.04474v1.pdf  
[2] https://github.com/allenai/cord19/ 
