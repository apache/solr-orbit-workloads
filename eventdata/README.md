## EventData workload

This workload is based on 20 million Apache access log entries generated based on statistics from sample
elastic.co access logs using a generator.

The size of the data file is around 15GB, which gives an average JSON record size of 822 bytes. Mappings have been optimized and some of the fields added through `geoip` and `user-agent` enrichment has been removed to achieve a more compact format.

The purpose of this workload is to provide an efficient way to benchmark indexing of this data type as the generator built into the benchmark-eventdata-workload can be CPU intensive.

### Example Document

```json
{
	"agent": "\"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/48.0.2564.116 Safari/537.36\"",
	"useragent": {
		"os": "Mac OS X 10.10.2",
		"os_name": "Mac OS X",
		"name": "Chrome"
	},
	"geoip": {
		"country_name": "India",
		"location": [80.2833, 13.083300000000008]
	},
	"clientip": "122.178.238.140",
	"referrer": "\"-\"",
	"request": "/apple-touch-icon-144x144.png",
	"bytes": 0,
	"verb": "GET",
	"response": 304,
	"httpversion": "1.1",
	"@timestamp": "2017-07-03T07:51:49.995Z",
	"message": "122.178.238.140 - - [2017-07-03T07:51:49.995Z] \"GET /apple-touch-icon-144x144.png HTTP/1.1\" 304 0 \"-\" \"-\" \"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_2) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/48.0.2564.116 Safari/537.36\""
}
```

### Test Procedures

* `append-no-conflicts` (default): Indexes the whole corpus with unique document IDs, then commits and optimizes.
* `transform`: Indexes the corpus and writes three summary collections, one for each pivot below.

### Parameters

This workload allows the following parameters to be specified using `--workload-params`:

* `bulk_size` (default: 5000)
* `bulk_indexing_clients` (default: 8): Number of clients that issue bulk indexing requests.
* `ingest_percentage` (default: 100): A number between 0 and 100 that defines how much of the document corpus should be ingested.
* `warmup_time_period` (default: 120): Seconds of indexing before measurement starts.
* `num_shards` (default: 1) and `replication_factor` (default: 1): Shards and replicas of the `eventdata` collection.
* `error_level` (default: "non-fatal"): Available for bulk operations only to specify ignore-response-error-level.
* `max_page_search_size` (default: 500): Documents in one batch that a pivot of the `transform` procedure writes to its summary collection.
* `transform_timeout` (default: 1800): Seconds a pivot of the `transform` procedure may run before the benchmark gives up on it.

### Transform

Solr has no background job that rolls a collection up into another, so each pivot is one streaming expression that reads the `eventdata` collection, rolls it up and writes the result with `update`. It returns when the summary collection is written, so there is no task that waits. The summary collection is created empty before it and deleted before that.

* `transform-group-by-terms`: one document for each `useragent.name`, `useragent.os_name` and `geoip.country_name`, with `count`, `avg`, `max` and `min` of `bytes`, the number of requests for each of nine response codes, and the number of distinct `clientip`.
* `transform-group-by-minute`: one document for each minute of `@timestamp`, written as epoch milliseconds in `date_l`, with `count`, the requests with response 200 and 404, the distinct `clientip`, `useragent.name` and `useragent.os_name`, and `avg` and `max` of `bytes`. Minutes without a request have no document.
* `transform-group-by-geo-tile`: one document for each map tile of zoom 15, named `15/x/y`, with the same values as the minute pivot. The tile is computed from `geoip.location` for every document, and a latitude beyond ±85.0511 is placed in the first or last row of tiles.

The fields of a summary document carry the type in their name (`browser_s`, `count_l`, `bytes.avg_d`).

Distinct counts are exact (`countDist`), not estimated.

Each pivot reads the whole collection, so the time of the `transform` procedure grows with the number of documents. On one million documents on a single node with a 1 GB heap the three expressions took 4.2 s, 3.5 s and 29.3 s; on the 20,000,000 of the whole corpus the terms pivot took 132.6 s and the minute pivot 66.7 s. The geo-tile pivot took about 37 minutes there. A node stops an expression after `distribUpdateSoTimeout` (600 s by default, in `solr.xml` or `-DdistribUpdateSoTimeout=<ms>`), so raise it before running that pivot on the whole corpus, and set `transform_timeout` above the expected time.

### License


This is licensed under the Apache License, version 2 ("ALv2"), quoted below.

Copyright 2015-2018 Elasticsearch https://www.elastic.co

Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License. You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0
Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions and limitations under the License.
