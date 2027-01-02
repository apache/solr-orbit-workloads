# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `neural_search`
- **Converted at**: `2026-12-26T11:30:05Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `delete-ingest-pipeline`
- `put-cluster-settings`
- `put-concurrent-segment-search-setting`
- `create-text-embedding-processor-ingest-pipeline`
- `register-ml-model-sentence-transformer`
- `delete-ml-model-sentence-transformer`
- `create-search-pipeline`
- `delete-search-pipeline`
- `delete-bedrock-remote-ml-model`
- `create-ingest-pipeline-multimodal`
- `multimodal-search (not translated: query type ['neural'] has no Solr translation)`
- `create-bedrock-ml-connector`
- `delete-bedrock-ml-connector`
- `register-bedrock-remote-ml-model`
- `create-index-with-semantic-field`
- `neural-search-semantic-field`
- `create-ingest-pipeline-sparse`
- `register-ml-model-sparse`
- `delete-ml-model-sparse`
- `sparse-search (not translated: query type ['neural_sparse'] has no Solr translation)`
- `deploy-ml-model`
- `params/multimodal_search.json (not shipped: its ingest pipeline embeds sparse weights or images, which is left out)`
- `params/sparse_search.json (not shipped: its ingest pipeline embeds sparse weights or images, which is left out)`
- `params/semanticfield/neural_search_semantic_field_dense_model.json (not shipped: its index has a semantic field, which Solr does not have)`
- `params/semanticfield/neural_search_semantic_field_sparse_model.json (not shipped: its index has a semantic field, which Solr does not have)`
- `params/nested/nested_sparse_search.json (not shipped: its ingest pipeline embeds sparse weights or images, which is left out)`
- `raw_data_prep_script.zip (not shipped: it prepares the corpus of the multimodal procedure, which is left out)`

### Why they were left out

- operation type 'delete-pipeline' has no Solr counterpart: `delete-ingest-pipeline`, `delete-search-pipeline`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `put-cluster-settings`, `put-concurrent-segment-search-setting`
- operation type 'put-pipeline' has no Solr counterpart: `create-text-embedding-processor-ingest-pipeline`, `create-ingest-pipeline-multimodal`, `create-ingest-pipeline-sparse`
- an embedding model of OpenSearch runs inside the cluster, and registering it returns the id the pipeline and the query name; a Solr model is a reference to an external embedding service (a class and a baseUrl) uploaded to the collection's text-to-vector model store, which exists once the collection does, and a benchmark cannot know the address of that service: `register-ml-model-sentence-transformer`, `register-ml-model-sparse`
- the model of a Solr collection lives in the collection's own text-to-vector store, which deleting the collection removes: `delete-ml-model-sentence-transformer`, `delete-bedrock-remote-ml-model`, `delete-ml-model-sparse`
- operation type 'create-search-pipeline' has no Solr counterpart: `create-search-pipeline`
- an OpenSearch connector stores the address and the credentials of an external model service inside the cluster; a Solr model carries the address of the service itself, so there is no cluster-side object to create: `create-bedrock-ml-connector`
- Solr has no connector object: the address of an embedding service belongs to the model of a collection, which deleting the collection removes: `delete-bedrock-ml-connector`
- a remote model of OpenSearch is a model served through a connector that is registered in the cluster; a Solr model is a reference to an external embedding service (a class and a baseUrl) in the collection's text-to-vector model store, and a benchmark cannot know the address of that service: `register-bedrock-remote-ml-model`
- it creates an index with a `semantic` field; its dense form is the collection of the semantic-search procedure: `create-index-with-semantic-field`
- it queries a `semantic` field; its dense form is the query of the semantic-search procedure: `neural-search-semantic-field`
- a Solr text-to-vector model is a reference to an external embedding service, so there is no model to load into the cluster: `deploy-ml-model`

## Conversion Issues

- configsets/quora-dense-embedding: the schema also names _id, metadata, title, which the documents carry and the index body, as converted, does not map
- configsets/quora-dense-embedding: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/quora-dense-embedding: documents are embedded by the model 'text-to-vector' of the collection's text-to-vector store (an update chain, from the ingest pipeline the index uses by default): start Solr with --solr-modules=language-models and upload that model to /schema/text-to-vector-model-store before indexing
- operations/hybrid_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- operations/semantic_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- operations/sparse_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- test_procedures/common/create_index_and_ingest_document.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- test_procedures/hybrid_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- test_procedures/multimodal_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- test_procedures/neural_search_semantic_field.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- test_procedures/semantic_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- test_procedures/sparse_search.json: its Jinja2 conditions were decided by the parameters given to the conversion, so the branches those parameters do not take are not in the output
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- create-collection: OpenSearch index settings dropped, Solr does not read them
- workload.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- removed procedure 'multimodal-search': its search is a `neural` query whose text and image a model behind a remote connector (Bedrock) embeds, which the converter does not translate; with the search left out it would only index, under a name that promises a multimodal search
- removed procedure 'multimodal-search-create-resources-and-index-document': its search is a `neural` query whose text and image a model behind a remote connector (Bedrock) embeds, which the converter does not translate; with the search left out it would only index, under a name that promises a multimodal search
- removed task of 'multimodal-search' in multimodal_search.json
- removed procedure 'multimodal-search-query-only' with no task left
- removed procedure 'sparse-search': its search is a `neural_sparse` query over a sparse-encoding model of the cluster, which the converter does not translate; with the search left out it would only index, under a name that promises a sparse search
- removed procedure 'sparse-search-create-resources-and-index-document': its search is a `neural_sparse` query over a sparse-encoding model of the cluster, which the converter does not translate; with the search left out it would only index, under a name that promises a sparse search
- removed task of 'sparse-search' in sparse_search.json
- removed procedure 'sparse-search-query-only' with no task left
- removed task of 'delete-ingest-pipeline' in semantic_search.json
- removed task of 'delete-ml-model-sentence-transformer' in semantic_search.json
- removed task of 'put-cluster-settings' in semantic_search.json
- removed task of 'register-ml-model-sentence-transformer' in semantic_search.json
- removed task of type 'deploy-ml-model' in semantic_search.json
- removed task of 'create-text-embedding-processor-ingest-pipeline' in semantic_search.json
- removed task of 'delete-ingest-pipeline' in semantic_search.json
- removed task of 'delete-ml-model-sentence-transformer' in semantic_search.json
- removed task of 'put-cluster-settings' in semantic_search.json
- removed task of 'register-ml-model-sentence-transformer' in semantic_search.json
- removed task of type 'deploy-ml-model' in semantic_search.json
- removed task of 'create-text-embedding-processor-ingest-pipeline' in semantic_search.json
- removed task of 'delete-search-pipeline' in hybrid_search.json
- removed task of 'delete-ingest-pipeline' in hybrid_search.json
- removed task of 'delete-ml-model-sentence-transformer' in hybrid_search.json
- removed task of 'put-cluster-settings' in hybrid_search.json
- removed task of 'register-ml-model-sentence-transformer' in hybrid_search.json
- removed task of type 'deploy-ml-model' in hybrid_search.json
- removed task of 'create-text-embedding-processor-ingest-pipeline' in hybrid_search.json
- removed task of 'create-search-pipeline' in hybrid_search.json
- removed task of 'delete-search-pipeline' in hybrid_search.json
- removed task of 'delete-ingest-pipeline' in hybrid_search.json
- removed task of 'delete-ml-model-sentence-transformer' in hybrid_search.json
- removed task of 'put-cluster-settings' in hybrid_search.json
- removed task of 'register-ml-model-sentence-transformer' in hybrid_search.json
- removed task of type 'deploy-ml-model' in hybrid_search.json
- removed task of 'create-text-embedding-processor-ingest-pipeline' in hybrid_search.json
- removed task of 'create-search-pipeline' in hybrid_search.json
- removed task of 'put-cluster-settings' in neural_search_semantic_field.json
- removed task of 'neural-search-semantic-field' in neural_search_semantic_field.json
- removed task of 'put-cluster-settings' in neural_search_semantic_field.json
- removed procedure 'neural-search-with-semantic-field-search-only': its search is a `neural` query on a `semantic` field, a field the neural-search plugin fills with the embedding of its text (and with a sparse model, a field of token weights); with a dense model and no chunking the same primitives are the embedding chain and the knn_text_to_vector query of the semantic-search procedure, and with a sparse model they are the sparse search, which is not carried
- removed task of 'put-cluster-settings' in neural_search_semantic_field.json
- removed task of 'neural-search-semantic-field' in neural_search_semantic_field.json
- removed task of 'delete-ml-model-sentence-transformer' in register_and_deploy_dense_model.json
- removed task of 'register-ml-model-sentence-transformer' in register_and_deploy_dense_model.json
- removed task of type 'deploy-ml-model' in register_and_deploy_dense_model.json
- removed task of 'delete-ml-model-sparse' in register_and_deploy_sparse_model.json
- removed task of 'register-ml-model-sparse' in register_and_deploy_sparse_model.json
- removed task of type 'deploy-ml-model' in register_and_deploy_sparse_model.json
- removed procedure 'neural-search-with-semantic-field': every task of common/register_and_deploy_sparse_model.json was left out
- removed procedure 'neural-search-with-semantic-field-deploy-model-and-index-only': every task of common/register_and_deploy_sparse_model.json was left out
- removed procedure 'neural-search-with-semantic-field-deploy-model-and-search-only': every task of common/register_and_deploy_sparse_model.json was left out
- procedure 'semantic-search' is the default: the upstream default was left out and a workload needs one
- common_operations/index_append.json: the upload of the embedding model to the collection's model store is added before the first indexing task; set embedding_base_url to the address of an OpenAI-compatible embedding service (default http://localhost:8000/v1)
- configsets/quora-nested-dense-embedding, operations: the run parameter `nested` indexes each text as one chunk in a child document (update chain on passage_chunk) and asks a block join over the chunk vectors. Each document takes two update requests, since the vectorising processor does not read the children of a block; one chunk holds only for texts under 384 tokens
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'quora-dense-embedding')
- params/hybrid_search.json: index_body, default_ingest_pipeline, index_knn left out, nothing of the converted workload reads them
- params/semantic_search.json: index_body, default_ingest_pipeline, index_knn left out, nothing of the converted workload reads them
- params/nested/nested_semantic_search.json: index_body, default_ingest_pipeline, index_knn left out, nothing of the converted workload reads them
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
