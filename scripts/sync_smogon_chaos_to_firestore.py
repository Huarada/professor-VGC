"""Fetch the latest month's current-gen VGC Chaos stats directly from
Smogon (https://www.smogon.com/stats/) and sync them into Firestore.

    python -m scripts.sync_smogon_chaos_to_firestore --project-id YOUR_PROJECT \
        [--month 2026-07] [--formats gen9championsvgc2026regmc,...] \
        [--credentials path/to/key.json] [--dry-run]

Designed to run as a **scheduled Cloud Run Job** (Cloud Scheduler -> Cloud
Run Job, no Pub/Sub — see DATA.md's "Automated Smogon sync" section for why,
and for the full deploy runbook), and equally runnable locally for testing.
Idempotent: re-running simply overwrites each tier's species documents with
Smogon's latest published numbers for that SAME tier id, exactly like a
manual re-run of migrate_chaos_to_firestore.py would — there is no
"history" concept here (a deliberate choice: this project's regulation
fallback already covers "old data", and Smogon's own site doesn't keep a
changelog we could diff against anyway).

**Scope: current-generation VGC formats only.** Smogon publishes stats for
~150 other formats a month (every gen's OU, Ubers, Randoms, Monotype, ...)
this project has no use for and that would blow well past Firestore's free
tier for zero product benefit — see `smogon_download._is_current_gen_vgc`.

Every actual Firestore write (batching, retry-on-contention, the
empty-string-key sanitizer) is shared with `migrate_chaos_to_firestore.py`
via `chaos_firestore_writer.py`, not reimplemented here — this module's own
job is only "get the right bytes from Smogon."
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root, for `src`/`scripts` imports

from scripts.chaos_firestore_writer import build_firestore_client, write_tier
from src.adapters.chaos.smogon_download import STATS_ROOT, decode_payload, fetch, list_vgc_files, metagame, months, tier_id

def _select_formats(filenames: list[str], formats: list[str] | None) -> list[str]:
    """Keep only the files of the requested format ids (all when ``formats``
    is empty). Every requested format must exist in the month, so a typo or a
    format Smogon hasn't published yet fails loudly instead of syncing
    nothing."""
    if not formats:
        return filenames
    missing = sorted(set(formats) - {metagame(f) for f in filenames})
    if missing:
        raise SystemExit(f"Format(s) not published for this month: {', '.join(missing)}")
    return [f for f in filenames if metagame(f) in formats]


def sync(
    *,
    project_id: str,
    month: str | None,
    formats: list[str] | None,
    collection: str,
    database_id: str,
    credentials_path: str | None,
    ca_bundle_path: str | None,
    dry_run: bool,
) -> None:
    resolved_month = month or months()[0]
    print(f"Smogon stats month: {resolved_month}")

    filenames = list_vgc_files(resolved_month)
    if not filenames:
        raise SystemExit(
            f"No current-gen VGC files found for {resolved_month} at "
            f"{STATS_ROOT}{resolved_month}/chaos/ — check the month actually exists."
        )
    filenames = _select_formats(filenames, formats)
    print(f"Found {len(filenames)} current-gen VGC file(s): {', '.join(filenames)}")

    client: Any = None
    if not dry_run:
        client = build_firestore_client(project_id, database_id, credentials_path, ca_bundle_path)

    total_species = 0
    for filename in filenames:
        tier = tier_id(filename)
        url = f"{STATS_ROOT}{resolved_month}/chaos/{filename}"
        print(f"=== {tier} ===")
        raw = fetch(url)
        payload = decode_payload(raw)
        info = payload.get("info") or {}
        species_data: dict[str, Any] = payload.get("data") or {}
        print(f"  downloaded ({len(raw)} bytes, {len(species_data)} species)")
        if dry_run:
            total_species += len(species_data)
            continue
        total_species += write_tier(client, collection, tier, info, species_data)

    verb = "Would sync" if dry_run else "Synced"
    print(
        f"\n{verb} {len(filenames)} tier(s), {total_species} species document(s) "
        f"from Smogon {resolved_month} to Firestore collection '{collection}' "
        f"(project={project_id})."
    )
    if client is not None:
        client.close()


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    # Every flag also reads a PROFESSORVGC_*-prefixed env var default, so the
    # SAME container image works unchanged as a Cloud Run Job configured
    # entirely via --set-env-vars, with no per-invocation args needed.
    parser.add_argument(
        "--project-id", default=os.environ.get("PROFESSORVGC_FIRESTORE_PROJECT_ID", ""),
        help="GCP project id (default: $PROFESSORVGC_FIRESTORE_PROJECT_ID)",
    )
    parser.add_argument(
        "--month", default=os.environ.get("PROFESSORVGC_SYNC_MONTH") or None,
        help="YYYY-MM (default: $PROFESSORVGC_SYNC_MONTH, else the latest month Smogon has published)",
    )
    parser.add_argument(
        "--formats", default=os.environ.get("PROFESSORVGC_SYNC_FORMATS") or None,
        help="comma-separated format ids to sync, e.g. gen9championsvgc2026regmc,"
             "gen9championsvgc2026regmcbo3 (default: $PROFESSORVGC_SYNC_FORMATS, "
             "else every current-gen VGC format of the month)",
    )
    parser.add_argument(
        "--credentials", default=os.environ.get("PROFESSORVGC_FIRESTORE_CREDENTIALS_PATH") or None,
        help="service account JSON key path (omit for Application Default Credentials — "
             "the normal case inside Cloud Run, via its attached runtime service account)",
    )
    parser.add_argument(
        "--ca-bundle", default=os.environ.get("PROFESSORVGC_FIRESTORE_GRPC_CA_BUNDLE_PATH") or None,
        help="local-machine-only TLS workaround — see migrate_chaos_to_firestore.py's own flag; "
             "never needed inside Cloud Run itself",
    )
    parser.add_argument(
        "--collection",
        default=os.environ.get("PROFESSORVGC_FIRESTORE_CHAOS_COLLECTION", "chaos_tiers"),
    )
    parser.add_argument(
        "--database", default=os.environ.get("PROFESSORVGC_FIRESTORE_DATABASE_ID", "(default)")
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="list + download + count only — no Firestore connection, no writes",
    )
    args = parser.parse_args()

    if not args.project_id:
        raise SystemExit(
            "A GCP project id is required: --project-id or $PROFESSORVGC_FIRESTORE_PROJECT_ID"
        )

    sync(
        project_id=args.project_id,
        month=args.month,
        formats=[f.strip() for f in args.formats.split(",") if f.strip()] if args.formats else None,
        collection=args.collection,
        database_id=args.database,
        credentials_path=args.credentials,
        ca_bundle_path=args.ca_bundle,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
