| | adk | langchain | native |
|---|---|---|---|
| cases | 160 | 160 | 160 |
| errors | 0 | 0 | 0 |
| fact_problems | 0 | 0 | 0 |
| needs_met | 139/144 | 139/144 | 139/144 |
| text_answers | 16 | 16 | 16 |
| text_contradictions | 0 | 0 | 0 |
| first_reply_valid | 108/111 | 108/111 | 108/111 |
| seconds_median | 3.5 | 3.1 | 3.8 |
| seconds_p90 | 10.8 | 9.6 | 10.9 |
| calls_per_answer | 1.82 | 1.82 | 1.82 |
| tokens_per_answer | 7389 | 7279 | 7261 |
| calls_without_tokens | 0 | 0 | 0 |
| failed_calls | 0 | 0 | 0 |
| retried_calls | 0 | 0 | 0 |
| cost_usd | 0.1888 | 0.1865 | 0.1863 |

Tokens by stage (input / output):

| stage | adk | langchain | native |
|---|---|---|---|
| explanation | 20 calls, 686509 / 10872 | 21 calls, 698760 / 11493 | 21 calls, 695432 / 11985 |
| fact_choice | 111 calls, 216669 / 2496 | 111 calls, 214782 / 2411 | 111 calls, 214782 / 2406 |
| selection | 160 calls, 253688 / 12043 | 160 calls, 224888 / 12366 | 160 calls, 224888 / 12311 |

Same facts shown (mean Jaccard per case): adk vs langchain 0.81, adk vs native 0.81, langchain vs native 0.92
