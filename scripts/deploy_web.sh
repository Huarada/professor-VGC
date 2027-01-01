#!/usr/bin/env bash
# Deploys the React app: a public API service and a private worker service from one Dockerfile.web image (ADR-141).
# Safe to run again. Read docs/web-deployment.md first; DRY_RUN=1 prints the commands without running them.
set -euo pipefail

: "${PROJECT:?Set PROJECT to the Google Cloud project id}"
: "${PRIVACY_CONTACT:?Set PRIVACY_CONTACT to the address visitors can write to about their data}"
: "${GEMINI_DAILY_LIMIT:?Set GEMINI_DAILY_LIMIT, the Gemini analyses one visitor may run per day}"
: "${OPENAI_DAILY_LIMIT:?Set OPENAI_DAILY_LIMIT, the OpenAI analyses one visitor may run per day}"
: "${TOTAL_DAILY_LIMIT:?Set TOTAL_DAILY_LIMIT, the analyses all visitors together may run per day}"
REGION="${REGION:-us-central1}"
DATABASE="${DATABASE:-firestore-professorvgc}"
BUCKET="${BUCKET:-${PROJECT}-web-jobs}"
QUEUE="${QUEUE:-pvgc-analyses}"
MAX_WORKERS="${MAX_WORKERS:-3}"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT}/professorvgc-images/web:$(git rev-parse --short HEAD)"
API_ACCOUNT="pvgc-api@${PROJECT}.iam.gserviceaccount.com"
WORKER_ACCOUNT="pvgc-worker@${PROJECT}.iam.gserviceaccount.com"
TASK_ACCOUNT="pvgc-tasks@${PROJECT}.iam.gserviceaccount.com"

run() { # every change goes through here, so a dry run shows all of them
  printf '+'; printf ' %q' "$@"; printf '\n'
  [[ -n "${DRY_RUN:-}" ]] || "$@"
}
missing() { # true when a "describe" command finds nothing; a dry run assumes a new project
  [[ -n "${DRY_RUN:-}" ]] || ! "$@" >/dev/null 2>&1
}
cloud() { run gcloud "$@" --project="$PROJECT"; }

if [[ -z "${DRY_RUN:-}" && -n "$(git status --porcelain --untracked-files=no)" ]]; then
  echo "Commit your changes first: the image is tagged with the commit it was built from." >&2
  exit 1
fi

cloud services enable run.googleapis.com cloudtasks.googleapis.com secretmanager.googleapis.com \
  cloudbuild.googleapis.com artifactregistry.googleapis.com firestore.googleapis.com storage.googleapis.com
for secret in pvgc-gemini-key pvgc-openai-key pvgc-quota-secret; do
  if [[ -z "${DRY_RUN:-}" ]] && missing gcloud secrets describe "$secret" --project="$PROJECT"; then
    echo "Create the secret $secret first (docs/web-deployment.md, step 1)." >&2
    exit 1
  fi
done

if missing gcloud artifacts repositories describe professorvgc-images --location="$REGION" --project="$PROJECT"; then
  cloud artifacts repositories create professorvgc-images --repository-format=docker --location="$REGION"
fi
for account in pvgc-api pvgc-worker pvgc-tasks; do
  if missing gcloud iam service-accounts describe "${account}@${PROJECT}.iam.gserviceaccount.com" --project="$PROJECT"; then
    cloud iam service-accounts create "$account"
  fi
done
for account in "$API_ACCOUNT" "$WORKER_ACCOUNT"; do
  run gcloud projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$account" \
    --role=roles/datastore.user --condition=None
done
cloud secrets add-iam-policy-binding pvgc-quota-secret --member="serviceAccount:$API_ACCOUNT" \
  --role=roles/secretmanager.secretAccessor
for secret in pvgc-gemini-key pvgc-openai-key; do # only the worker calls the models
  cloud secrets add-iam-policy-binding "$secret" --member="serviceAccount:$WORKER_ACCOUNT" \
    --role=roles/secretmanager.secretAccessor
done

# Submitted replays contain player names: private bucket, deleted after a day, and no soft-deleted copies.
if missing gcloud storage buckets describe "gs://$BUCKET" --project="$PROJECT"; then
  cloud storage buckets create "gs://$BUCKET" --location="$REGION" --uniform-bucket-level-access \
    --public-access-prevention --soft-delete-duration=0
fi
cloud storage buckets update "gs://$BUCKET" --lifecycle-file=scripts/web_storage_lifecycle.json --soft-delete-duration=0
for account in "$API_ACCOUNT" "$WORKER_ACCOUNT"; do
  cloud storage buckets add-iam-policy-binding "gs://$BUCKET" --member="serviceAccount:$account" \
    --role=roles/storage.objectUser
done
for group in web_analysis_jobs web_analysis_jobs_owners web_conversations messages usage_quota; do
  cloud firestore fields ttls update expires_at --collection-group="$group" --enable-ttl --database="$DATABASE" --async
done

# Retries must outlast a dead worker's 20-minute lease (src/api/cloud_jobs.py), or its job would never be ended.
queue=(--location="$REGION" --max-attempts=-1 --max-retry-duration=3600s --min-backoff=30s --max-backoff=300s
  --max-concurrent-dispatches="$MAX_WORKERS")
if missing gcloud tasks queues describe "$QUEUE" --location="$REGION" --project="$PROJECT"; then
  cloud tasks queues create "$QUEUE" "${queue[@]}"
else
  cloud tasks queues update "$QUEUE" "${queue[@]}"
fi
cloud tasks queues add-iam-policy-binding "$QUEUE" --location="$REGION" --member="serviceAccount:$API_ACCOUNT" \
  --role=roles/cloudtasks.enqueuer
cloud iam service-accounts add-iam-policy-binding "$TASK_ACCOUNT" --member="serviceAccount:$API_ACCOUNT" \
  --role=roles/iam.serviceAccountUser

cloud builds submit --config scripts/cloudbuild.web.yaml \
  --substitutions="_IMAGE=${IMAGE},_PRIVACY_CONTACT=${PRIVACY_CONTACT}" .

if [[ -n "${DRY_RUN:-}" ]]; then
  WORKER_URL="https://pvgc-worker-PROJECT_NUMBER.${REGION}.run.app"
else
  number="$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')"
  WORKER_URL="https://pvgc-worker-${number}.${REGION}.run.app" # Cloud Run's fixed address, known before the first deploy
fi
common="PROFESSORVGC_WEB_BACKEND=cloud,PROFESSORVGC_FIRESTORE_PROJECT_ID=${PROJECT}"
common+=",PROFESSORVGC_FIRESTORE_DATABASE_ID=${DATABASE},PROFESSORVGC_WEB_ARTIFACT_BUCKET=${BUCKET}"
common+=",PROFESSORVGC_WEB_WORKER_URL=${WORKER_URL},PROFESSORVGC_WEB_TASK_SERVICE_ACCOUNT=${TASK_ACCOUNT}"
common+=",PROFESSORVGC_WEB_TASK_LOCATION=${REGION},PROFESSORVGC_WEB_TASK_QUEUE=${QUEUE}"

# One job per instance: a job already uses four table workers and three parallel reviews.
cloud run deploy pvgc-worker --image="$IMAGE" --region="$REGION" --no-allow-unauthenticated \
  --service-account="$WORKER_ACCOUNT" --concurrency=1 --max-instances="$MAX_WORKERS" --cpu=4 --memory=4Gi \
  --timeout=1800 --cpu-boost --set-env-vars="PROFESSORVGC_WEB_ROLE=worker,PROFESSORVGC_WEB_WORKER_JOBS=1,${common}" \
  --set-secrets="PROFESSORVGC_GEMINI_API_KEY=pvgc-gemini-key:latest,PROFESSORVGC_OPENAI_API_KEY=pvgc-openai-key:latest"
cloud run services add-iam-policy-binding pvgc-worker --region="$REGION" \
  --member="serviceAccount:$TASK_ACCOUNT" --role=roles/run.invoker

limits="PROFESSORVGC_GEMINI_DAILY_ANALYSIS_LIMIT=${GEMINI_DAILY_LIMIT}"
limits+=",PROFESSORVGC_OPENAI_DAILY_ANALYSIS_LIMIT=${OPENAI_DAILY_LIMIT}"
limits+=",PROFESSORVGC_TOTAL_DAILY_ANALYSIS_LIMIT=${TOTAL_DAILY_LIMIT}"
cloud run deploy pvgc-api --image="$IMAGE" --region="$REGION" --allow-unauthenticated \
  --service-account="$API_ACCOUNT" --concurrency=20 --max-instances=2 --cpu=1 --memory=2Gi --timeout=120 \
  --cpu-boost --set-env-vars="PROFESSORVGC_WEB_ROLE=api,${limits},${common}" \
  --set-secrets="PROFESSORVGC_USAGE_QUOTA_SECRET=pvgc-quota-secret:latest"
