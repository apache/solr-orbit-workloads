# The queries of elb_logs as Solr requests

The original runs 37 queries in PPL, `POST /_plugins/_ppl`. Solr has no PPL. The 37 operations of `operations/sql.json` are the same queries, one `raw-request` each, with the name kept from the original (`t1-*`: the ELB analysis set, `t2-*`: the engine stress set):

* 8 are Solr SQL, `GET /solr/<collection>/sql?stmt=...`: `t1-07`, `t1-11`, `t1-23`, `t1-28`, `t2-01`, `t2-04`, `t2-07`, `t2-16`.
* 29 are streaming expressions, `GET /solr/<collection>/stream?expr=...`, where Solr SQL cannot say it: grouping on a computed key (5-minute and hourly buckets, a file extension, a minute of the hour), case-insensitive `like`, percentiles, sums of expressions, the first row of each group, a join.

Both need `SOLR_MODULES=sql` on the node.

## What to know when you read the results

* Solr answers `200` with an `EXCEPTION` row in the body when it refuses a statement, so the error rate of a run does not show a refused request. Read the rows.
* `like` in Solr SQL is case-sensitive and in PPL it is not: the requests that use it are streaming expressions with character classes (`t1-15`, `t1-17`).
* Solr SQL ignores `OFFSET` without an error, and a streaming expression has no offset, so `t2-11` (`head 10 from 10000` over a grouped result) is left out.
* Percentiles (`t1-18`, `t1-19`, `t1-20`, `t1-21`) are approximate in both engines and differ in method: on a group of a few dozen requests Solr interpolates toward the largest value.
* `t1-27` (`timechart` with the default limit of 10 series) lumps the rest into `OTHER` in OpenSearch; Solr keeps every status.
* `t2-07` is `head 10` with no order: both engines return ten groups, not the same ten.
* The sums of `t2-08` are streaming `add` and `mult`, not JSON-facet functions, which compute in 32 bits and lose digits above 16,777,216.
