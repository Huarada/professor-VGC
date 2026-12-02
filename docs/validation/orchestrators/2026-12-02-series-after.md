| | adk | langchain | native |
|---|---|---|---|
| cases | 18 | 18 | 18 |
| errors | 0 | 0 | 0 |
| fact_problems | 0 | 0 | 0 |
| needs_met | 0/0 | 0/0 | 0/0 |
| text_answers | 0 | 0 | 0 |
| text_contradictions | 0 | 0 | 0 |
| first_reply_valid | 0/0 | 0/0 | 0/0 |
| seconds_median | 19.8 | 19.9 | 19.7 |
| seconds_p90 | 35.5 | 36.4 | 35.1 |
| calls_per_answer | 3.61 | 3.61 | 3.61 |
| tokens_per_answer | 8472 | 8432 | 8430 |
| calls_without_tokens | 0 | 0 | 0 |
| failed_calls | 0 | 0 | 0 |
| retried_calls | 0 | 0 | 0 |
| cost_usd | 0.0235 | 0.0234 | 0.0234 |

Tokens by stage (input / output):

| stage | adk | langchain | native |
|---|---|---|---|
| fact_choice | 47 calls, 82775 / 787 | 47 calls, 81976 / 806 | 47 calls, 81976 / 795 |
| series_summary | 18 calls, 68414 / 529 | 18 calls, 68414 / 581 | 18 calls, 68414 / 549 |

Same facts shown (mean Jaccard per case): adk vs langchain n/a, adk vs native n/a, langchain vs native n/a
