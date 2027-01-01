# Connect the coach to usage data

The [replay viewer](../getting-started.md#replay-viewer) works without a database. To run full analyses on your computer you do not need one either: use [local usage data](../getting-started.md#full-application). Firestore is for the cloud deployment, or for a local app that shares its data. Run all commands from the repository root. For a fresh installation, use the [sync tool](data-pipeline.md) or import an existing Chaos dump.

## Configure the database

1. A GCP project with a Firestore database (Native mode, for example in `us-central1`) and a service account scoped to
   `roles/datastore.user` (read/write on Firestore only — never grant
   project-wide Editor/Owner for this).
2. Use Application Default Credentials for local access. For example, run `gcloud auth application-default login` with an authorized identity. If a key file is necessary, keep it outside the repository.
3. Set the project, database and collection in the app's local `.env`. Use the ID of the database you created.

   ```env
   PROFESSORVGC_FIRESTORE_PROJECT_ID=your-project-id
   PROFESSORVGC_FIRESTORE_DATABASE_ID=(default)
   PROFESSORVGC_FIRESTORE_CHAOS_COLLECTION=chaos_tiers
   ```

4. Load data with [the Smogon sync](data-pipeline.md) or use an existing `data/chaos/*.json` dump. For a local dump, replace the project and database below. Confirm the preview, then remove `--dry-run` to write the data.

   ```sh
   python -m scripts.migrate_chaos_to_firestore --project-id YOUR_PROJECT --database "(default)" --dry-run
   ```

   A key file, if needed, is passed to the loader with `--credentials` and to the app through `PROFESSORVGC_FIRESTORE_CREDENTIALS_PATH`.

**Storage layout** (see `src/adapters/chaos/firestore_chaos_repository.py`'s
own docstring for the full rationale): one small document per tier
(`chaos_tiers/{metagame}-{cutoff}`, e.g. `chaos_tiers/gen9championsvgc2026regmb-1760`)
holding just the original `info` block, and one document PER SPECIES under a
`species` subcollection, keyed by a normalized species id, holding that
species' Chaos JSON object **verbatim** (Abilities/Items/Moves/Spreads/
Teammates/Checks and Counters/Raw count — unchanged shape, just relocated).
A real tier file is 250-300+ species and 2.5-4.5MB — one document per FILE
would risk Firestore's 1MiB document-size limit and force every lookup to
download species nobody asked about; one document per species means a
lookup is always a single, direct, cheap read by id.

**Cost planning** · Check reads, writes, storage and indexes for the actual database. The historical sample below is a measurement of one migration.

**Live-verified** (2026-08-26, against a real GCP project): migrated all 4
shipped tiers (1,145 species documents), then confirmed
`ChaosAdapter(repository=FirestoreChaosRepository(...))` returns
byte-for-byte identical `MetaContext` output to the local-file backend for
the same species/rating query, including a forme-stripped lookup
(`Raichu-Mega-Y`). Two real things this surfaced, both already fixed in
`migrate_chaos_to_firestore.py`, not left as known issues:
- **Every species' Chaos data has a `"": <weight>` entry under `Moves`**
  (Smogon's own export convention for "no confirmed extra move slot", not a
  real move — `ChaosAdapter` already drops it when reading locally). Firestore
  rejects an empty string as a map key outright, which crashed the very
  first migration attempt — the script now strips it (and any other
  empty-keyed entry, at any depth) before writing, preserving every real
  key/value unchanged. See `migrate_chaos_to_firestore.py`'s own
  `_strip_empty_keys` docstring.
- **A fresh (just-created) Firestore collection can reject a burst of rapid
  writes** with `ABORTED: Too much contention on these documents` — expected
  behavior while its automatic sharding warms up, not a real error. The
  script retries a failed batch commit with exponential backoff and uses a
  smaller batch size (50, not Firestore's 500-write hard limit) to make this
  a non-issue in practice; only ever hit during the one-time migration,
  never by the running app (reads only).

**Security rules:** Firestore's "Security Rules" only gate CLIENT-side SDK
access (a browser/mobile app authenticating end-users via Firebase Auth).
This project only ever talks to Firestore server-side, via a service
account's IAM role — that path bypasses Security Rules entirely. Leave the
database in its default "production mode" (deny-all) rules; there is no
reason to open them for this project's access pattern.

**Troubleshooting: `SSL_ERROR_SSL ... CERTIFICATE_VERIFY_FAILED` /
`unable to get local issuer certificate` when connecting.** grpc (what
`google-cloud-firestore` is built on) uses its own bundled TLS root
certificates, independent of Python's `ssl` module — so `pip install
pip-system-certs` (the fix this repo already documents for the same class of
error from `openai`/`httpx`, see `scripts/faithfulness_benchmark/README.md`)
does **not** fix this one. The real cause is almost always something on the
machine TLS-intercepting outbound HTTPS with its own locally-installed root
certificate — most commonly a security suite's "web/SSL scanning" feature
(Avast, Kaspersky, ESET, ...) or a corporate proxy. Fix:

1. Find the offending root cert (Windows, PowerShell):
   ```powershell
   Get-ChildItem Cert:\CurrentUser\Root | Where-Object { $_.Subject -match "scanning|proxy|<your antivirus name>" }
   ```
2. Export it and append it to a copy of `certifi`'s own bundle (never
   replace — grpc's `GRPC_DEFAULT_SSL_ROOTS_FILE_PATH` REPLACES its default
   roots entirely, so the file must still contain the normal public CA set):
   ```powershell
   $cert = Get-ChildItem Cert:\CurrentUser\Root | Where-Object { $_.Subject -match "..." } | Select-Object -First 1
   $b64 = [Convert]::ToBase64String($cert.RawData, [System.Base64FormattingOptions]::InsertLineBreaks)
   "-----BEGIN CERTIFICATE-----`n$b64`n-----END CERTIFICATE-----" | Out-File your-root.pem -Encoding ascii
   ```
   ```bash
   python -c "import certifi; print(certifi.where())"   # find certifi's bundle
   cat <certifi-bundle> your-root.pem > combined-ca-bundle.pem
   ```
3. Point the app at the combined file: `PROFESSORVGC_FIRESTORE_GRPC_CA_BUNDLE_PATH=path/to/combined-ca-bundle.pem`
   in `.env` (or `--ca-bundle` for `migrate_chaos_to_firestore.py`). Store it
   next to your service account key, outside the repo — it's machine-specific,
   not project config, and isn't a secret either way.
