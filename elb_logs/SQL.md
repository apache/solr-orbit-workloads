# The queries of elb_logs as Solr requests

The original runs 38 queries in PPL, `POST /_plugins/_ppl`. Solr has no PPL. Each query is one `raw-request` with the name kept from the original (`t1-*`: the ELB analysis set, `t2-*`: the engine stress set). The conversion writes all of them (`operations/default.json`); `t1-18` is a streaming expression that joins two facets.

* 11 are Solr SQL, `GET /solr/<collection>/sql?stmt=...`: `t1-07`, `t1-11`, `t1-13`, `t1-14`, `t1-23`, `t1-28`, `t2-01`, `t2-04`, `t2-07`, `t2-11`, `t2-16`.
* 4 are select requests: `t1-01`, `t1-08`, `t1-33`, `t1-34`.
* 23 are streaming expressions, `GET /solr/<collection>/stream?expr=...`, where Solr SQL cannot say it: grouping on a computed key (5-minute and hourly buckets, a file extension, a minute of the hour), case-insensitive `like`, percentiles, sums of expressions, the first row of each group, a join.

Both need `SOLR_MODULES=sql` on the node.

## What to know when you read the results

* Solr answers `200` with an `EXCEPTION` row in the body when it refuses a statement, so the error rate of a run does not show a refused request. Read the rows.
* `like` in Solr SQL is case-sensitive and in PPL it is not: the requests that use it are streaming expressions with character classes (`t1-15`, `t1-17`).
* `t2-11` (`head 10 from 10000` over a grouped result) is Solr SQL with `OFFSET 10000 FETCH NEXT 10 ROWS ONLY`. ⚠️ Solr 10.1.0 ignores `OFFSET` on an aggregation without an error (a defect of Solr: the Reference Guide says a query with `ORDER BY` may use `OFFSET`, SOLR-15489 fixed it for a plain `SELECT` only, SOLR-9078 is open since 2016), so until it is fixed the request returns the first page, not the page at 10000, and its time is not that of the real query. The page is not comparable row by row in any case: it sorts by `pv` only and 11,198 groups hold `pv` 7, so which of them make the page is not defined on either engine; the counts of the page are 7 on both (the first rows, 106, 92, 85, are equal on both).
* Percentiles (`t1-18`, `t1-19`, `t1-20`, `t1-21`) are approximate in both engines and the two use different t-digest classes (Solr `AVLTreeDigest`, OpenSearch `MergingDigest`, both compression 100). On a large group they are close; on a small group of repeating values Solr's answer depends on the order the values reach the digest: for the 286 requests with status 404 the exact 95th percentile is 0.032, OpenSearch returns 0.0318 and Solr 0.0603, and loading the same file again can change Solr's value. Counts and averages are equal.
* `t1-27` (`timechart` with the default limit of 10 series) keeps the ten series with the most documents and adds the rest up as `OTHER`, as OpenSearch does.
* `t1-18` groups by `user_agent`, which some documents lack: a second facet keeps their groups under `NULL`, as PPL keeps a null group.
* `t2-07` is `head 10` with no order: both engines return ten groups, not the same ten.
* The sums of `t2-08` are streaming `add` and `mult`, not JSON-facet functions, which compute in 32 bits and lose digits above 16,777,216.
