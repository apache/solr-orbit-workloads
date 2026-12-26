# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `treccovid_semantic_search`
- **Converted at**: `2026-12-25T17:37:35Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `delete-ingest-pipeline`
- `create-ingest-pipeline`
- `register-ml-model`
- `delete-ml-model`
- `put-settings`
- `deploy-ml-model`

### Why they were left out

- operation type 'delete-pipeline' has no Solr counterpart: `delete-ingest-pipeline`
- operation type 'put-pipeline' has no Solr counterpart: `create-ingest-pipeline`
- an embedding model of OpenSearch runs inside the cluster, and registering it returns the id the pipeline and the query name; a Solr model is a reference to an external embedding service (a class and a baseUrl) uploaded to the collection's text-to-vector model store, which exists once the collection does, and a benchmark cannot know the address of that service: `register-ml-model`
- the model of a Solr collection lives in the collection's own text-to-vector store, which deleting the collection removes: `delete-ml-model`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `put-settings`
- a Solr text-to-vector model is a reference to an external embedding service, so there is no model to load into the cluster: `deploy-ml-model`

## Conversion Issues

- configsets/treccovid: the schema also names _id, metadata, title, which the documents carry and the index body, as converted, does not map
- configsets/treccovid: the config set declares no filterCache or queryResultCache or documentCache, since the index body turns the cache off by default; a run that sets query_cache_enabled or requests_cache_enabled does not turn it on
- configsets/treccovid: documents are embedded by the model 'text-to-vector' of the collection's text-to-vector store (an update chain, from the ingest pipeline the index uses by default): start Solr with --solr-modules=language-models and upload that model to /schema/text-to-vector-model-store before indexing
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 52 column 9 (char 1454)); converted as text, not as JSON
- create-collection: OpenSearch index settings dropped, Solr does not read them
- workload.py: imports osbenchmark, which Solr Orbit cannot load, so the file is not copied; the operations that name its param sources or runners need a Solr Orbit version of it
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- config set treccovid_fast: a soft commit every 5000 ms and a hard commit when the log passes 1g, as default.json asks
- removed task of 'delete-ingest-pipeline' in default.json
- removed task of type 'deploy-ml-model' in default.json
- removed task of 'create-ingest-pipeline' in default.json
- test_procedures/default.json: the upload of the embedding model to the collection's model store is added before the first indexing task; set embedding_base_url to the address of an OpenAI-compatible embedding service (default http://localhost:8000/v1)
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the steps that delete, create and fill the collection take the workload parameter collection_name (default 'treccovid')
- common_operations: the setup steps (check_cluster_health.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
