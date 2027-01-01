| | adk | langchain | native |
|---|---|---|---|
| cases | 18 | 18 | 18 |
| errors | 0 | 0 | 0 |
| fact_problems | 0 | 0 | 0 |
| needs_met | 0/0 | 0/0 | 0/0 |
| text_answers | 0 | 0 | 0 |
| text_contradictions | 0 | 0 | 0 |
| first_reply_valid | 0/0 | 0/0 | 0/0 |
| seconds_median | 18.5 | 20.4 | 20.0 |
| seconds_p90 | 36.2 | 35.7 | 37.9 |
| calls_per_answer | 6.22 | 6.22 | 6.22 |
| tokens_per_answer | 14882 | 14361 | 14366 |
| calls_without_tokens | 0 | 0 | 0 |
| failed_calls | 0 | 0 | 0 |
| retried_calls | 0 | 0 | 0 |
| cost_usd | 0.0425 | 0.041 | 0.0411 |

Tokens by stage (input / output):

| stage | adk | langchain | native |
|---|---|---|---|
| fact_choice | 47 calls, 102191 / 913 | 47 calls, 101392 / 843 | 47 calls, 101392 / 816 |
| selection | 47 calls, 73788 / 3788 | 47 calls, 65328 / 3790 | 47 calls, 65328 / 3936 |
| series_summary | 18 calls, 86724 / 465 | 18 calls, 86724 / 420 | 18 calls, 86724 / 393 |

Same facts shown (mean Jaccard per case): adk vs langchain n/a, adk vs native n/a, langchain vs native n/a
