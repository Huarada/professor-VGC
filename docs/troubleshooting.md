# Help with a replay

**Can't start a review?** First check the selected goal and replay link. The most common setup differences are between a single game and a series.

| What you see | What to try |
|---|---|
| I only have one replay | Select **Review a battle** or **Improve my team**. Paste the Showdown replay link. |
| My series has only two games | A 2–0 is complete. Choose **Compare a series**, paste both links in order and select **Import BO3**. [Import help](bo3-import.md) |
| The coach reviews the other player | Pick your name under **Which player are you?**. A player's name in the question comes first, so check that it does not name the other player. |
| I want advice about my team | Pick **Improve my team** and a replay against the threat. Ask about the four you brought before trying a replacement. |
| The question is rejected | Use English or select a suggested question. [Perguntas em português com tradução](guia-jogadores.md) |
| A stat range is wide | The observed hits may fit several builds. [How to read the ranges](bo3-inference/README.md) |
| My old analysis is unavailable | Check the browser session. A deleted or expired review may require a new submission. |

## Local installation and credentials

- **Missing environment or web build** · Follow [the setup guide](getting-started.md) from the repository root. Use `python scripts/run_web_local.py` for React. To change ports, append `--port 8504`.
- **Missing calculator** · Run `npm --prefix node_calc ci` and `npm --prefix node_calc test`. Confirm Node is available in the same terminal.
- **Missing usage data, local files** · The app downloads it by itself. If it says that it could not, check the internet connection and submit the battle again. Data of a new regulation comes out at the start of the next month.
- **Missing usage data, Firestore** · Check the [Firestore project, database, collection and credentials](data/firestore-setup.md). Confirm that [the sync](data/data-pipeline.md) loaded your regulation.
- **Provider errors** · Check the selected model in **Settings** and the corresponding environment variable. Restart the local server after changing configuration. Never paste a key into a bug report.
- **Hosted worker stuck** · Use the [deployment checks](web-deployment.md) to inspect delivery, permissions and storage.

## Windows certificate errors

Use the web launcher so public replay imports use the configured trust roots.

Windows runtime bootstrap loads `truststore` before network SDKs so operator-installed
Windows roots are honored with TLS verification enabled. An optional existing
`docker/extra-ca-certs/local-avast-bundle.pem` can additionally be supplied to the
child's Requests/Node/gRPC trust settings. Explicit operator settings are retained.
No certificate is downloaded, added to the OS or committed. Environment changes
are child-only. No `verify=False` or TLS-verification bypass is used.

## Historical checks from October 2026

| Check | Result |
|---|---|
| Complete suite in isolated Windows environment and system trust profile | **658 passed**, no skips |
| Node engine suite and smoke calculation | **17 passed**, smoke succeeded |
| Offline inference corpus | **26/26** series, **78** synthetic games |
| Independent analytic oracle | **17/17** cases |
| Strict mypy, Ruff F and Vulture | Passed |
| Isolated dependency consistency | No broken requirements |
| Domain/services/UI import boundaries | No violations found in the inspected source tree |
| Local Streamlit startup and health endpoint | Passed on a temporary free port; test server terminated |
| Verified public replay HTTPS with Windows system trust | HTTP 200 |

Without Windows system trust, the live replay integration check was skipped for
certificate verification failure. After enabling verified system trust in the
isolated child, the entire suite passed without skips. The local certificate
setup is installation-specific; a Linux/Cloud Run deployment retains its normal
trust configuration.

Regression coverage includes rejected allocation recovery, disabled inference,
unchanged BO1 context, source-evidence immutability, numeric-table preservation,
mechanical HP/speed quantities, bounded calls and logging without raw model text.

No paid model requests or production database writes were used for this audit.
Live provider narrative quality and current Firestore credentials/IAM were not
revalidated by making production requests. Synthetic retention remains a
consistency/search measure, not real-game spread-identification accuracy.

## Gemini internal server errors

`Gemini request failed: 500 Internal error encountered` means a model request
returned a provider-side error. Successful replay import does not establish that
the subsequent BO3 analysis completed. This error is distinct from the numerical
investment narration guard and does not establish interference from another project.

The shared native Gemini adapter (also used for BO3 series synthesis) makes at
most three attempts on typed 500/503/504 errors, waits one then two seconds, and
limits each attempt to 90 seconds and the whole call, waits included, to 180 seconds
by default (ADR-067), with nested SDK retries disabled. Invalid requests
and permission failures are not retried. Exhaustion still raises `LLMProviderError`;
the application does not present an invented successful analysis. This change does
not alter ADK's separate model retry policy or refund a consumed daily slot.

Restart the local application after updating the code. Offline regression tests
cover transient recovery, persistent failure, permanent failure and empty output;
they do not prove current live provider availability.

## OpenAI/ADK reports a missing MCP module

With LiteLLM 1.106.4, an OpenAI completion containing ordinary function tools
imports the optional LiteLLM MCP proxy before checking whether any MCP tool
exists. Without the optional `mcp` package this becomes
`APIConnectionError: OpenAIException - No module named 'mcp'`, before the OpenAI
HTTP request. A clean `pip check` does not detect this optional import path.

The ProfessorVGC ADK OpenAI factory passes `_skip_mcp_handler=True` to LiteLLM:
this application exposes local function tools, not MCP gateway tools. The private
LiteLLM option is consumed locally and is not sent to OpenAI. A regression test
uses the installed LiteLLM dispatcher, blocks MCP imports, and supplies an offline
HTTP response while verifying that the damage-calculator function declaration
still reaches the request. Recheck this compatibility option when upgrading LiteLLM.

Restart the web server after changing the environment to rebuild cached model instances.
