# Values changed from the original big5 operations

Nine operations of the original `big5` match no document in the real corpus (116,000,000 documents), so their timing measures nothing. In `operations/default.json` and, for the same operations, in `operations/sql.json`, the values are changed to ones that hit data. The shape of each query is kept (the same clauses, `must` or `should`, and the same width of range); only the values differ. The other engine's results for the original values are the same empty answer, see opensearch-project/opensearch-benchmark-workloads#692.

What the corpus holds: `metrics.size` runs from 1000 to 9999; the streams of `aws.cloudwatch.log_stream` have 4,000, 8,000, 12,000 or 16,000 documents each; `meta.file` is in no document.

| Operation | Original | Here |
|---|---|---|
| `range-numeric` | `metrics_size` 20..200 | 2000..2200 |
| `range_field_conjunction_big_range_big_term_query` | `process_name:systemd` and `metrics_size` 1..100 | 1000..5000 |
| `range_field_disjunction_big_range_small_term_query` | `indigodagger` or 1..100 | `abaloneape` or 1000..5000 |
| `range_field_conjunction_small_range_small_term_query` | `indigodagger` or 10..20 (a `should`, as in the original) | `abaloneape` or 2000..2010 |
| `range_field_conjunction_small_range_big_term_query` | 20..30 | 2000..2010 |
| `sort_numeric_desc_with_match`, `sort_numeric_asc_with_match` | `log_file_path` `/var/log/messages/solarshark` (0 documents) | `/var/log/messages/quartzheron` (16,000 documents) |
| `sort_keyword_can_match_shortcut`, `sort_keyword_no_can_match_shortcut` | sort on `meta_file` (empty) | sort on `aws_cloudwatch_log_stream` |

The `sql-` operations of `sql.json` for the same nine carry the same values. Timings of these nine are therefore not comparable with runs of the original values.
