"""The usage-data download for running the app without Firestore (ADR-160); Smogon is a dict here."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.adapters.chaos import smogon_download
from src.adapters.chaos.chaos_repository import ChaosRepository
from src.domain.exceptions import ChaosDataError

STATS = "https://www.smogon.com/stats/"
MB, MC = "gen9championsvgc2026regmb", "gen9championsvgc2026regmc"


def _dump(metagame, species="Garchomp"):
    return json.dumps({"info": {"metagame": metagame}, "data": {species: {"Raw count": 1}}}).encode()


@pytest.fixture
def smogon(monkeypatch):
    """Three months: the newest has no VGC files yet, and Reg M-B was last played in the oldest."""
    pages = {
        STATS: b'<a href="2026-09/"> <a href="2026-11/"> <a href="2026-12/">',
        f"{STATS}2026-12/chaos/": b'<a href="gen9ou-0.json">',
        f"{STATS}2026-11/chaos/": f'<a href="{MC}-0.json"> <a href="{MC}-1760.json"> <a href="{MC}bo3-0.json"> '
                                     '<a href="gen9vgc2024regg-0.json">'.encode(),
        f"{STATS}2026-09/chaos/": f'<a href="{MB}-1760.json"> <a href="{MC}-1760.json">'.encode(),
        f"{STATS}2026-11/chaos/{MC}-0.json": _dump(MC),
        f"{STATS}2026-11/chaos/{MC}-1760.json": _dump(MC),
        f"{STATS}2026-09/chaos/{MB}-1760.json": _dump(MB),
    }
    monkeypatch.setattr(smogon_download, "fetch", pages.__getitem__)
    return pages


def _names(folder):
    return sorted(path.name for path in folder.iterdir())


def test_downloads_the_newest_month_that_has_vgc_data(smogon, tmp_path):
    out = tmp_path / "cache"
    smogon_download.download_usage_data(None, out)
    assert _names(out) == [f"{MC}-0.json", f"{MC}-1760.json"]  # no Bo3 copy, no other game
    assert ChaosRepository(out).metagames() == {MC}


def test_an_older_regulation_is_found_in_its_last_month_and_kept_beside_the_newest(smogon, tmp_path):
    smogon_download.download_usage_data(None, tmp_path)
    smogon_download.download_usage_data(MB, tmp_path)
    assert ChaosRepository(tmp_path).metagames() == {MB, MC}


def test_running_again_replaces_an_older_month(smogon, tmp_path):
    (tmp_path / f"{MC}-1760.json").write_bytes(_dump(MC, "Old"))
    smogon_download.download_usage_data(None, tmp_path)
    assert "Garchomp" in json.loads((tmp_path / f"{MC}-1760.json").read_bytes())["data"]


def test_data_of_another_format_is_refused_and_changes_nothing(smogon, tmp_path):
    smogon[f"{STATS}2026-11/chaos/{MC}-1760.json"] = _dump("gen9championsbssregmc")
    with pytest.raises(ChaosDataError, match="gen9championsbssregmc"):
        smogon_download.download_usage_data(None, tmp_path)
    assert _names(tmp_path) == []


def test_a_format_smogon_does_not_publish_is_an_error(smogon, tmp_path):
    with pytest.raises(ChaosDataError, match="gen9typo"):
        smogon_download.download_usage_data("gen9typo", tmp_path)


def test_the_command_runs_from_any_folder_without_the_project_packages(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts" / "fetch_usage_data.py"
    clean = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    done = subprocess.run([sys.executable, "-S", str(script), "--help"], cwd=tmp_path, env=clean, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
