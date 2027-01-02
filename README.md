Apache Solr Orbit Workloads
---------------------------

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

This repository contains the default workload specifications for
[Apache Solr Orbit](https://github.com/apache/solr-orbit),
the macrobenchmarking framework for [Apache Solr](https://solr.apache.org/).

You do not need to interact with this repository directly unless you want to inspect existing
workloads, run benchmarks with a custom workload, or contribute a new workload.

## Documentation

Full documentation — including how to run workloads, workload structure, operation types,
parameters, and how to write custom workloads — is available on the
**[Apache Solr Orbit documentation site](https://apache.github.io/solr-orbit/)**.

## Quick start

```bash
# Run the default nyc_taxis workload against a local Solr cluster
solr-orbit run \
  --pipeline=benchmark-only \
  --target-host=localhost:8983 \
  --workload=nyc_taxis \
  --test-mode

# Or provision Solr via Docker and benchmark
solr-orbit run \
  --pipeline=docker \
  --distribution-version=10.1.0 \
  --workload=nyc_taxis \
  --test-mode
```

## Workloads in this repository

### General

| Workload | Description |
|----------|-------------|
| [`geonames`](geonames/README.md) | 11M places: search, faceting, sorting, function scoring |
| [`nested`](nested/README.md) | 11M questions with their answers: search over parent and child documents |
| [`pmc`](pmc/README.md) | 574K academic articles: full-text search |
| [`so`](so/README.md) | Stack Overflow posts: indexing |

### Logs

| Workload | Description |
|----------|-------------|
| [`http_logs`](http_logs/README.md) | 247M web server requests: range queries, date histograms, facets, sorting |
| [`elb_logs`](elb_logs/README.md) | 56M load balancer requests: log analysis queries |
| [`eventdata`](eventdata/README.md) | 20M access log entries: indexing and rollups |
| [`big5`](big5/README.md) | 116M log events: text search, sorting, date histograms, range queries, terms facets |

### Analytics

| Workload | Description |
|----------|-------------|
| [`nyc_taxis`](nyc_taxis/README.md) | 165M taxi trips: range filters, facets, sorting |
| [`noaa`](noaa/README.md) | 34M weather measurements: range filters, facets, geo grids |
| [`clickbench`](clickbench/README.md) | web analytics: the ClickBench queries |
| [`tpch_sf_100`](tpch_sf_100/README.md) | TPC-H at scale factor 100: joins and aggregations over 8 tables |

### Geospatial

| Workload | Description |
|----------|-------------|
| [`geopoint`](geopoint/README.md) | 61M points: polygon, box and distance queries |
| [`geopointshape`](geopointshape/README.md) | the same points as shapes: polygon and box queries |
| [`geoshape`](geoshape/README.md) | 61M lines and polygons: shape queries |

### Vector and semantic search

| Workload | Description |
|----------|-------------|
| [`vectorsearch`](vectorsearch/README.md) | k-nearest-neighbour search and recall |
| [`neural_search`](neural_search/README.md) | semantic and hybrid search over 523K questions |
| [`treccovid_semantic_search`](treccovid_semantic_search/README.md) | semantic search over 129K COVID-19 documents |
| [`noaa_semantic_search`](noaa_semantic_search/README.md) | hybrid queries over weather measurements |

## How to contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to test your changes locally, open a pull request,
and contribute a new workload.

## Getting help

- Questions and discussion: [dev@solr.apache.org](https://lists.apache.org/list.html?dev@solr.apache.org)
- Bug reports and feature requests: [GitHub Issues](https://github.com/apache/solr-orbit-workloads/issues)
- Benchmark tool documentation: [Apache Solr Orbit docs](https://apache.github.io/solr-orbit/)

## Data hosting

> **FIXME (pre-ASF):** The corpus data files referenced by the workloads in this repository are
> currently hosted on a CloudFront distribution that is not operated by the Apache Software
> Foundation. Before or shortly after the ASF donation, the data must be migrated to
> ASF-managed infrastructure or another stable, community-controlled host.

## License

This repository is licensed under the [Apache License 2.0](LICENSE).
Individual workloads may incorporate datasets with additional licensing terms;
see each workload's `README.md` for details.
