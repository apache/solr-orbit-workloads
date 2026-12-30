# wands Workload

Product search on [WANDS](https://github.com/wayfair/WANDS), Wayfair's data set of 42,994 products and 480 real search queries. Unlike the other workloads in this repository, it runs the searches of an online shop: `edismax` over several fields, boosts computed by functions, nested boolean queries, several filters, facets, highlighting, spelling correction and type-ahead. The same filters come back often, so the filter cache is used heavily.

## Example document

```json
{"id": "0", "name": "solid wood platform bed", "description": "good , deep sleep can be quite difficult to have in this busy age ...",
 "product_class": "Beds", "category": ["Furniture", "Bedroom Furniture", "Beds & Headboards", "Beds", "Twin Beds"],
 "feature": ["overallwidth-sidetoside:64.7", "dsprimaryproductstyle:modern"], "rating_count": 15, "review_count": 15, "average_rating": 4.5}
```

## Quick start

The corpus is not hosted, so the workload runs from a checkout with `--workload-path`. It is built once from the data set on GitHub:

```bash
python3 wands/_tools/prepare.py
solr-orbit run --pipeline=benchmark-only --target-hosts=localhost:8983 --workload-path=wands --offline
```

`prepare.py` writes the corpus to `~/.solr-orbit/benchmarks/data/wands` and `queries.json` into the workload directory. The corpus has an action line with the product id before each document, so that Solr Orbit keeps the id.

## Search operations

| Operation | What it runs |
|---|---|
| `name-search` | `edismax` on the product name, for comparison |
| `shop-search` | `edismax` over four fields with `mm`, a phrase boost, a popularity boost by function, a category filter, facets, highlighting |
| `nested-search` | `bool` over three `edismax` clauses, OR and negative filters, multi-select facets |
| `function-search` | ranking by a function of text score, review count, rating and category match |
| `spellcheck-search` | the query with two letters swapped, with spelling suggestions and collations |
| `suggest` | type-ahead on product names from the first four letters of the query |

Each call takes one of the 480 queries. The order is pseudo-random and the same in every run. 189 of the queries also filter on a product class: the class that most of the exactly matching products of the query belong to, from the WANDS judgements. `shop-search` and `nested-search` use it as a tagged filter, so that the class facet still counts the other classes. `nested-search` also leaves out the 455 school furniture products.

Queries that match nothing: 1, 22, 24 and 17 of 480 for the first four operations. `spellcheck-search` gets a collation for 359 of the 480 mistyped queries, `suggest` returns names for 479. The shapes are meant to load Solr; their ranking is not tuned.

The configset has no `queryResultCache`: with 480 queries most calls would be answered from it. The suggester dictionary is built by one `suggest-build` task after the commit, not on each commit during indexing.

## Workload parameters

| Parameter | Default | Meaning |
|---|---|---|
| `iterations` | 2000 | measured calls of each search operation |
| `warmup_iterations` | 500 | calls before measuring |
| `search_clients` | 1 | concurrent search clients |
| `target_throughput` | not set | calls per second; unlimited when not set |
| `bulk_size` | 2000 | documents per indexing request |
| `bulk_indexing_clients` | 4 | concurrent indexing clients |
| `max_segments` | not set | segments after the optimize step |
| `num_shards`, `replication_factor` | 1, 1 | collection layout |

## Test procedures

| Procedure | What it does |
|---|---|
| `index-and-search` (default) | creates the collection, indexes, commits, optimizes, builds the suggester, runs the six search operations |

## Sample output

Solr 10.1.0, one node, 4 GB heap, on a laptop with 12 CPUs, as printed by the run:

```
|                         Metric |                  Task |    Value |   Unit |
|-------------------------------:|----------------------:|---------:|-------:|
|              Median Throughput |                 index |  12239.5 | docs/s |
|                     error rate |                 index |        0 |      % |
|              Median Throughput |           name-search |    426.5 |  ops/s |
|   50th percentile service time |           name-search |  1.86969 |     ms |
|   99th percentile service time |           name-search |  3.18797 |     ms |
|                     error rate |           name-search |        0 |      % |
|              Median Throughput |           shop-search |   267.52 |  ops/s |
|   50th percentile service time |           shop-search |  3.17717 |     ms |
|   99th percentile service time |           shop-search |  6.29547 |     ms |
|                     error rate |           shop-search |        0 |      % |
|              Median Throughput |         nested-search |   361.64 |  ops/s |
|   50th percentile service time |         nested-search |  2.40473 |     ms |
|   99th percentile service time |         nested-search |  5.07918 |     ms |
|                     error rate |         nested-search |        0 |      % |
|              Median Throughput |       function-search |   303.74 |  ops/s |
|   50th percentile service time |       function-search |  2.89473 |     ms |
|   99th percentile service time |       function-search |  7.96152 |     ms |
|                     error rate |       function-search |        0 |      % |
|              Median Throughput |     spellcheck-search |   425.34 |  ops/s |
|   50th percentile service time |     spellcheck-search |  2.03185 |     ms |
|   99th percentile service time |     spellcheck-search |  3.78775 |     ms |
|                     error rate |     spellcheck-search |        0 |      % |
|              Median Throughput |               suggest |  1082.44 |  ops/s |
|   50th percentile service time |               suggest |  0.78675 |     ms |
|   99th percentile service time |               suggest |   1.4904 |     ms |
|                     error rate |               suggest |        0 |      % |
```

## License

The data set is published by Wayfair under the MIT License, see [the repository](https://github.com/wayfair/WANDS):

```
MIT License

Copyright (c) 2021 ecir2022

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
