| | adk | langchain | native |
|---|---|---|---|
| cases | 160 | 160 | 160 |
| errors | 0 | 0 | 0 |
| fact_problems | 0 | 0 | 0 |
| needs_met | 142/144 | 140/144 | 140/144 |
| text_answers | 16 | 16 | 16 |
| text_contradictions | 0 | 0 | 0 |
| first_reply_valid | 109/111 | 108/111 | 108/111 |
| seconds_median | 1.8 | 1.6 | 2.2 |
| seconds_p90 | 9.3 | 7.5 | 8.7 |
| calls_per_answer | 0.93 | 0.93 | 0.94 |
| tokens_per_answer | 4336 | 4237 | 4545 |
| calls_without_tokens | 0 | 0 | 0 |
| failed_calls | 0 | 0 | 0 |
| retried_calls | 0 | 0 | 0 |
| cost_usd | 0.111 | 0.1086 | 0.1167 |

Tokens by stage (input / output):

| stage | adk | langchain | native |
|---|---|---|---|
| explanation | 21 calls, 478637 / 11738 | 21 calls, 467721 / 11632 | 24 calls, 515520 / 13151 |
| fact_choice | 111 calls, 175115 / 2493 | 111 calls, 173228 / 2429 | 111 calls, 173228 / 2447 |
| selection | 16 calls, 24523 / 1240 | 16 calls, 21643 / 1230 | 16 calls, 21643 / 1244 |

Same facts shown (mean Jaccard per case): adk vs langchain 0.81, adk vs native 0.79, langchain vs native 0.89
