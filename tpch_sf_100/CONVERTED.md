# Workload Conversion Record

This workload was automatically converted from OpenSearch Benchmark format to
Solr Orbit format by `solrorbit.conversion.workload_converter`.

## Metadata

- **Source workload**: `tpch_sf_100`
- **Converted at**: `2026-12-26T11:30:10Z`
- **Converter version**: solr.conversion.workload_converter v1.0

## Skipped Operations

- `flush-all`
- `put-settings`

### Why they were left out

- it flushes every index (/_flush), a path Solr does not have, since a commit is per collection; the converter writes a commit of each collection after the bulk operation: `flush-all`
- it sets a cluster setting; only search.default_search_timeout, alone, has a Solr form, a timeAllowed parameter set of the collection: `put-settings`

## Conversion Issues

- operation 'q01-pricing-summary' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q02-minimum-cost-supplier' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q03-shipping-priority' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q04-order-priority-checking' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q05-local-supplier-volume' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q06-forecasting-revenue-change' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q07-volume-shipping' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q08-national-market-share' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q09-product-type-profit-measure' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q10-returned-item-reporting' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q11-important-stock-identification' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q12-shipping-modes-and-order-priority' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q13-customer-distribution' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q14-promotion-effect' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q15-top-supplier' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q16-parts-supplier-relationship' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q17-small-quantity-order-revenue' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q18-large-volume-customer' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q19-discounted-revenue' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q20-potential-part-promotion' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q21-suppliers-who-kept-orders-waiting' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q22-global-sales-opportunity' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- test_procedures/default.json: cannot parse as JSON fragment (Cannot parse as JSON after Jinja2 substitution: Expecting ',' delimiter: line 8 column 5 (char 237)); copied verbatim
- create-collection: OpenSearch index settings dropped, Solr does not read them
- operation 'q01-pricing-summary' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q02-minimum-cost-supplier' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q03-shipping-priority' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q04-order-priority-checking' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q05-local-supplier-volume' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q06-forecasting-revenue-change' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q07-volume-shipping' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q08-national-market-share' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q09-product-type-profit-measure' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q10-returned-item-reporting' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q11-important-stock-identification' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q12-shipping-modes-and-order-priority' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q13-customer-distribution' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q14-promotion-effect' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q15-top-supplier' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q16-parts-supplier-relationship' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q17-small-quantity-order-revenue' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q18-large-volume-customer' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q19-discounted-revenue' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q20-potential-part-promotion' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q21-suppliers-who-kept-orders-waiting' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- operation 'q22-global-sales-opportunity' is a PPL query written as a streaming expression that joins and groups in the stream handler: the smaller sides are held in the memory of one node
- create-collection: OpenSearch index settings dropped, Solr does not read them
- check_cluster_health.json: check-cluster-health reads the cluster state and does not wait for a status: a Solr collection creation has returned when it is read
- optimize.json: the force-merge part is an optimize alone: Solr's optimize returns when the merge is done, so the refresh and the wait for merges that follow it upstream are left out
- removed task of 'flush-all' in default.json
- removed inline task of type 'put-settings' in mustang-settings.json
- removed the collect of ppl/mustang-settings.json from the procedures that keep other tasks: every task of it was left out
- workload_setup.json: the use_snapshot branch is left out, the corpus is always indexed (snapshots need a repository that Solr declares in the node's configuration (a backup repository), which a benchmark cannot set up; searchable snapshots have no Solr counterpart)
- tools/validate_workload.py is copied from the original unchanged and names `flush-all`, which was left out of the converted workload, so it reports failures on it
- the workload parameter index_name is renamed collection_name in the JSON and Markdown files
- the collections take the workload parameter collection_prefix (default empty), config sets included
- common_operations: the setup steps (check_cluster_health.json, delete_collection.json, create_collection.json, optimize.json) are called from ../common_operations, which has to be copied with the workload

## Notes

- Search operation bodies have been translated to Solr JSON Query DSL format.
- Configsets were auto-generated from OpenSearch mappings (review for production use).
- Corpora (dataset files) are unchanged and shared with the source workload.
- Operations with no Solr equivalent were skipped (listed above if any).

Re-running `convert-workload` with `--force` will overwrite this directory.
