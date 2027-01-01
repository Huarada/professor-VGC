# Refresh usage statistics

Team suggestions depend on the regulation and rating tier of the data. [Check the source format](../../DATA.md) and [set up Firestore](firestore-setup.md) before loading it. A scheduled job is optional.

## Automated Smogon sync (Cloud Run Job) — keep Firestore current automatically

`scripts/sync_smogon_chaos_to_firestore.py` fetches current-generation VGC
Chaos stats **directly from Smogon's own stats site**
(`https://www.smogon.com/stats/<month>/chaos/`) — no local files, no manual
download — reads each file (plain `.json` from 2026-08 on, gzipped `.json.gz`
before that; both are accepted), and upserts into Firestore through
the same writer (`chaos_firestore_writer.py`) as the
[local migration](firestore-setup.md). Same storage layout, same
sanitization, same idempotent overwrite-in-place semantics.

Run a preview first. Replace the project and database with your own. Remove `--dry-run` only when ready to write. Run `python -m scripts.sync_smogon_chaos_to_firestore --help` for optional month, format and credential settings.

```sh
python -m scripts.sync_smogon_chaos_to_firestore --project-id YOUR_PROJECT --database "(default)" --dry-run
```

`--formats` (or `$PROFESSORVGC_SYNC_FORMATS`) limits a run to exact format
ids — e.g. load a new regulation without rewriting the ones already in
Firestore. A requested format the month doesn't have fails the run. As of
2026-09 (published 2026-10-01) Reg M-C adds 8 more tiers
(`gen9championsvgc2026regmc*` + Bo3), 2,184 species documents.

**Scope: current-gen VGC only** (filename starts with `gen9` and contains
`vgc`) — Smogon publishes ~150 other formats a month (every OU/Ubers/
Randoms/... across every generation) this project has no use for and that
would blow well past Firestore's free tier for zero product benefit. As of
2026-07 this is 8 files (`gen9championsvgc2026regmb*` and its Bo3-format
sibling, at 4 rating cutoffs each), ~2,165 species documents total — still
comfortably free-tier.

**No history kept.** Each run overwrites the CURRENT regulation's species
documents with whatever Smogon most recently published for that same tier
id — there is no per-month snapshot. This project's own regulation-fallback
mechanism (walking OLDER regulations, not older MONTHS of the same
regulation) already covers "what if this species has no current data"; a
month-over-month trend history is a different feature this script doesn't
attempt.

### Why a scheduled Cloud Run Job, not Pub/Sub

Pub/Sub fits when something WE control emits an event we can subscribe to
(e.g. a new object landing in our own GCS bucket). Smogon's static file
server has no webhook/event mechanism at all — there is nothing to
subscribe to on the ingestion side. The right pattern for "poll an external
source that only publishes, never notifies" is a scheduled, idempotent job:

```
Cloud Scheduler (cron) --HTTP POST (OAuth)--> Cloud Run Jobs API --run--> Cloud Run Job --> Firestore
```

A weekly schedule checks for new monthly data. Review the execution log after each release.

### Deploy runbook

This optional deployment creates billable resources. Run from the repository root in Bash. The build file defaults to `us-central1`. Set the target project and database explicitly. Confirm the service account exists before deploying.

```bash
export PROJECT_ID="your-project-id"
export DATABASE_ID="your-firestore-database"
export REGION="us-central1"
export IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/professorvgc-images/chaos-sync:latest"
```

**1. Enable the needed APIs:**

```bash
gcloud services enable run.googleapis.com artifactregistry.googleapis.com \
    cloudscheduler.googleapis.com cloudbuild.googleapis.com \
    --project=${PROJECT_ID}
```

**2. Create an Artifact Registry repo for the image (one time):**

```bash
gcloud artifacts repositories create professorvgc-images \
    --repository-format=docker --location=${REGION} \
    --project=${PROJECT_ID}
```

**3. Build and push the image** (Cloud Build — no local Docker needed):

```bash
gcloud builds submit --config scripts/cloudbuild.chaos-sync.yaml --substitutions="_IMAGE=${IMAGE}" \
    --project=${PROJECT_ID} .
```

**4. Create the Cloud Run Job**, reusing the SAME `professorvgc-firestore`
service account already scoped to `roles/datastore.user` from the manual
[migration setup](firestore-setup.md) — no key file needed here at all, Cloud Run attaches
this identity's credentials automatically:

```bash
gcloud run jobs create chaos-sync \
    --image="${IMAGE}" \
    --region=${REGION} \
    --service-account=professorvgc-firestore@${PROJECT_ID}.iam.gserviceaccount.com \
    --set-env-vars="PROFESSORVGC_FIRESTORE_PROJECT_ID=${PROJECT_ID},PROFESSORVGC_FIRESTORE_DATABASE_ID=${DATABASE_ID},PROFESSORVGC_FIRESTORE_CHAOS_COLLECTION=chaos_tiers" \
    --max-retries=1 --task-timeout=600 \
    --project=${PROJECT_ID}
```

**5. Test it manually once** before scheduling anything:

```bash
gcloud run jobs execute chaos-sync --region=${REGION} --project=${PROJECT_ID} --wait
```

**6. Grant that same service account permission to BE invoked** (a
DIFFERENT permission than reading/writing Firestore — scoped to just this
one job, not project-wide):

```bash
gcloud run jobs add-iam-policy-binding chaos-sync \
    --region=${REGION} --project=${PROJECT_ID} \
    --member="serviceAccount:professorvgc-firestore@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/run.invoker"
```

**7. Create the weekly Cloud Scheduler trigger:**

```bash
gcloud scheduler jobs create http chaos-sync-weekly \
    --location=${REGION} \
    --schedule="0 6 * * 1" \
    --uri="https://run.googleapis.com/v2/projects/${PROJECT_ID}/locations/${REGION}/jobs/chaos-sync:run" \
    --http-method=POST \
    --oauth-service-account-email=professorvgc-firestore@${PROJECT_ID}.iam.gserviceaccount.com \
    --project=${PROJECT_ID}
```

(`0 6 * * 1` = every Monday at 06:00 in the scheduler's configured
timezone — `gcloud scheduler jobs create http` also takes a `--time-zone`
flag if you want a specific one; it defaults to UTC.)

**Updating after a code change:** re-run steps 3 (rebuild/push) then

```bash
gcloud run jobs update chaos-sync \
    --image="${IMAGE}" \
    --region=${REGION} --project=${PROJECT_ID}
```

**Checking logs / history:** Cloud Run Jobs execution history and logs are
in the Console (Cloud Run > Jobs > chaos-sync > Executions/Logs), or
`gcloud run jobs executions list --job=chaos-sync --region=${REGION} --project=${PROJECT_ID}`.

**Cost planning** · Track job executions, scheduler requests, builds, retained images, database reads and writes. Check the billing report after the first scheduled run.

### Optional follow-up: disable automatic indexing on the `species` collection

Every field of every Firestore document is automatically indexed by
default. This project **never queries** `species` documents by content —
every read is a direct `document(normalized_id).get()`
(`FirestoreChaosRepository.mon_data`) — so those automatic indexes are
pure waste: extra write cost on every sync (this is what live-migrating
Smogon's July 2026 dump ran into: `write_tier`'s adaptive commit-splitting,
above, exists specifically because index-entry overhead pushed some
batches' real wire size well past their raw-JSON estimate) and extra
storage, for indexes nothing ever uses. Exempting the collection fixes
both, permanently:

```bash
gcloud firestore indexes fields update '*' \
    --collection-group=species \
    --database=${DATABASE_ID} \
    --disable-indexes \
    --project=${PROJECT_ID}
```

Not required for correctness (the adaptive splitting in
`chaos_firestore_writer.py` already handles oversized commits regardless),
but recommended — cheaper and faster syncs going forward, and the honest
reflection of how this data is actually accessed.
