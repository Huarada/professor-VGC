# Publishing the React app on Google Cloud

**Release goal** — A player opens the domain on a phone, pastes a replay and receives a review without configuring a cloud account or entering a provider key.

[Try the examples](demo.md) · [Build the static demo](getting-started.md#demo-with-recorded-examples) · [Set up locally](getting-started.md) · [Understand the architecture](architecture.md)

## Before announcing the domain

- Verify the final HTTPS URL, including any Cloudflare routing. Check the full browser flow on desktop and mobile.
- Test **Review a battle** with a known Protect turn, **Improve my team** with the same replay and **Compare a series** with a 2–0 set. Confirm the returned results match each question.
- Check the public API, private worker, quota response and deletion action. Verify the privacy contact and retention settings in the deployed environment.
- Record the tested commit, date, URL and rollback revision. Only then replace the offline notices in the [README](../README.md) and [Portuguese guide](guia-jogadores.md).
- Set instance limits and billing alerts. A budget alert alone does not stop requests. If the demo is retired, review scheduled jobs, storage, images, secrets and database retention separately.

## Deployment status

`scripts/deploy_web.sh` creates or updates everything the public site needs: a public `pvgc-api` service and a private
`pvgc-worker` service from one `Dockerfile.web` image, the task queue, the private bucket and the retention rules.

**Status: never run against a real project.** The script was only checked with `DRY_RUN=1`, and its `gcloud` options
were not compared with the current reference. Use a test project first and finish the checklist below before you share
the address.

Do not publish with `gcloud run deploy --source .`: it builds `Dockerfile`, which is the deprecated Streamlit app.

## 1. Once per project

1. [Create the Firestore database](data/firestore-setup.md) and [load usage data](data/data-pipeline.md). The site uses the same database.
2. Create the three secrets. Type each value at the prompt so it stays out of the shell history:

   ```bash
   for secret in pvgc-gemini-key pvgc-openai-key pvgc-quota-secret; do
     read -rsp "$secret: " value && printf %s "$value" |
       gcloud secrets create "$secret" --data-file=- --project="$PROJECT"; echo
   done
   ```

   `pvgc-quota-secret` is a long random value, for example from `openssl rand -hex 32`.
3. **Set a spending limit at each model provider.** The daily limits below count analyses, not money, and one analysis
   can make several calls. The provider's own limit is the last barrier if the app has a mistake:
   - Google: a budget with alerts on the project that owns the Gemini key, and a low request quota for the Gemini API. A
     budget alert only sends a message; the request quota is what stops the calls.
   - OpenAI: a monthly budget on the project that owns the key, and a key used only by this site.
4. Read the data terms of the Gemini key you use. Free keys may allow Google to use the content to improve its
   products. The privacy notice does not say that, so use a paid key or change the notice.

## 2. Deploy

From a Bash shell at the repository root, with every change committed:

```bash
export PROJECT=your-project PRIVACY_CONTACT=privacy@example.org
export GEMINI_DAILY_LIMIT=5 OPENAI_DAILY_LIMIT=3 TOTAL_DAILY_LIMIT=100
DRY_RUN=1 bash scripts/deploy_web.sh   # read the commands
bash scripts/deploy_web.sh
```

`REGION`, `DATABASE`, `BUCKET`, `QUEUE` and `MAX_WORKERS` have defaults at the top of the script. `PRIVACY_CONTACT` is
shown to every visitor.

The page opens on OpenAI (ADR-173), so `OPENAI_DAILY_LIMIT` is the limit most visitors meet.

`MAX_WORKERS` is how many analyses run at the same time. Each worker instance runs one, because a job already uses four
table workers and three parallel reviews. If you raise the Cloud Run concurrency, raise `PROFESSORVGC_WEB_WORKER_JOBS`
with it.

## 3. Check before you share the address

- [ ] The page opens and a BO1 and a BO3 finish. Their logs show `timing=`.
- [ ] A question over the visitor limit gets the "Daily limit reached" message.
- [ ] Opening the worker's address without a token returns 403.
- [ ] Stop a worker revision during an analysis. The job must end as failed after about 20 to 25 minutes, and the same
      browser must be able to start another.
- [ ] "Reset and delete my data" removes the job's files from the bucket.
- [ ] Two days later, `web-jobs/` holds no old files and Firestore no old `web_analysis_jobs` documents.
- [ ] The Privacy section shows your contact.

## What is kept, and for how long

| Data | Where | Removed |
|---|---|---|
| Replays, teamsheets, questions, answers | Private bucket, `web-jobs/` | Unreadable after 1 day; deleted by the bucket rule, normally by day 2 |
| Job records | Firestore `web_analysis_jobs`, `web_analysis_jobs_owners` | Unreadable after 1 day; Firestore TTL deletes them, normally within 1 more day |
| BO1 follow-up conversation | Firestore `web_conversations` | Same |
| Daily counters, keyed by an HMAC of the address | Firestore `usage_quota` | About 2 days after the last analysis |

The visitor can delete the first three at once in Settings. Automatic deletion is not immediate: never promise that it
is. The notice in `web/src/Privacy.tsx` describes this table for visitors; change both together. It is a plain
description, not legal advice.
