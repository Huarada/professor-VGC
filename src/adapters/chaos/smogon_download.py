"""Smogon's published usage data: what each month holds, and the download to local files (ADR-160, ADR-176).

Standard library only: the monthly sync image installs no more than the Firestore client."""

from __future__ import annotations

import gzip
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from src.adapters.chaos.chaos_tier_index import info_mismatch
from src.domain.exceptions import ChaosDataError

STATS_ROOT = "https://www.smogon.com/stats/"
_MONTH_RE = re.compile(r'href="(\d{4}-\d{2})/"')
# Smogon has served chaos files both gzipped (``.json.gz``, through 2026-07)
# and plain (``.json``, from 2026-08 on): accept either.
_FILE_RE = re.compile(r'href="([^"]+\.json(?:\.gz)?)"')
_GZIP_MAGIC = b"\x1f\x8b"
# An honest User-Agent: some servers block urllib's default one.
_USER_AGENT = "ProfessorVGC-chaos-sync/1.0 (+https://github.com/Huarada/professor-VGC)"
_FETCH_TIMEOUT_SECONDS = 30.0
_MONTHS_SEARCHED = 12


class NotPublishedError(ChaosDataError):
    """Smogon answered, and it has no usage data for the format."""


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=_FETCH_TIMEOUT_SECONDS) as response:
            return response.read()  # type: ignore[no-any-return]
    except OSError as exc:  # no connection, an HTTP error or a timeout
        raise ChaosDataError(f"Unable to fetch {url}: {exc}") from exc


def months() -> list[str]:
    """Every published month, newest first."""
    found = _MONTH_RE.findall(fetch(STATS_ROOT).decode("utf-8", errors="replace"))
    if not found:
        raise ChaosDataError(f"No month directories found at {STATS_ROOT}")
    return sorted(found, reverse=True)  # "YYYY-MM" sorts correctly as a plain string


def _is_current_gen_vgc(filename: str) -> bool:
    """Current-generation VGC formats only — matches this project's own
    scope (CLAUDE.md: VGC-only; PROFESSORVGC_CALC_GEN=9).

    Deliberately a loose "starts with gen9 and mentions vgc" check, not a
    strict regulation-name regex: Smogon adds format variants (a Bo3 split
    alongside the regular Bo1 format, a new regulation letter every couple
    months, ...) whose names this project's own
    chaos_tier_index.parse_tier_id doesn't always fully parse into
    (gen, franchise, year, reg) — those still degrade gracefully to a
    standalone, independently-queryable tier there (see its own docstring),
    just outside the regulation-fallback chain for the "main" line, which is
    the right degrade for something that's a parallel variant, not an older
    regulation. Being permissive HERE and precise on the READ side is the
    right split of responsibility — this filter never needs updating as
    Smogon's own naming conventions shift.
    """
    name = tier_id(filename)
    return name.startswith("gen9") and "vgc" in name


def tier_id(filename: str) -> str:
    """``gen9championsvgc2026regmc-1760.json[.gz]`` -> ``gen9championsvgc2026regmc-1760``."""
    return filename.removesuffix(".gz").removesuffix(".json")


def metagame(filename: str) -> str:
    """The format id of a chaos file, without its rating cutoff."""
    return tier_id(filename).rsplit("-", 1)[0]


def decode_payload(raw: bytes) -> Any:
    """Parse a chaos file body, gunzipping it first when its magic bytes say so, whatever its extension."""
    if raw[:2] == _GZIP_MAGIC:
        raw = gzip.decompress(raw)
    return json.loads(raw)


def list_vgc_files(month: str) -> list[str]:
    html = fetch(f"{STATS_ROOT}{month}/chaos/").decode("utf-8", errors="replace")
    return sorted({f for f in _FILE_RE.findall(html) if _is_current_gen_vgc(f)})


def _newest_files(format_id: str | None) -> tuple[str, list[str]]:
    """The newest month with the format (any regulation when None), and its files.
    Champions only, and no Bo3 files: a Bo3 game uses its Bo1 data (ADR-043, ADR-035)."""
    for month in months()[:_MONTHS_SEARCHED]:
        files = [name for name in list_vgc_files(month) if "champions" in name
                 and not metagame(name).endswith("bo3") and format_id in (None, metagame(name))]
        if files:
            return month, files
    raise NotPublishedError(f"Smogon has no usage data for {format_id or 'VGC'} in its last {_MONTHS_SEARCHED} months.")


def download_usage_data(format_id: str | None, out: Path) -> list[str]:
    """Download and check every file first, then save them, so a failure changes nothing. Returns the saved names.

    Raises:
        NotPublishedError: No month has the format.
        ChaosDataError: Smogon cannot be reached, or a file holds another format's data.
    """
    month, names = _newest_files(format_id)

    def body(name: str) -> bytes:
        payload = decode_payload(fetch(f"{STATS_ROOT}{month}/chaos/{name}"))
        if reason := info_mismatch(metagame(name), payload.get("info")):
            raise ChaosDataError(f"{name} {reason}. Nothing was saved.")
        return json.dumps(payload, separators=(",", ":")).encode()

    with ThreadPoolExecutor(4) as pool:
        bodies = list(pool.map(body, names))
    saved = [f"{tier_id(name)}.json" for name in names]
    try:
        out.mkdir(parents=True, exist_ok=True)
        for name, content in zip(saved, bodies):
            partial = out / f"{name}.part"
            partial.write_bytes(content)
            os.replace(partial, out / name)
    except OSError as exc:
        raise ChaosDataError(f"The usage data could not be saved to {out}: {exc}") from exc
    return saved
