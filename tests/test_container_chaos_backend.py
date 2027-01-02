"""Wiring tests for Container.chaos_repository(): Firestore by default, local files when asked (ADR-160).

patch_firestore_repo (conftest.py) puts a fake client behind FirestoreChaosRepository, so no test needs network or
credentials. A missing project id fails before any network call, so that test needs no fake.
"""

from __future__ import annotations

import json

import pytest

from src.adapters.chaos import smogon_download
from src.adapters.chaos.chaos_repository import ChaosRepository
from src.adapters.chaos.firestore_chaos_repository import FirestoreChaosRepository
from src.config import Settings
from src.domain.exceptions import ChaosDataError, ConfigurationError
from src.domain.bo3_inference.models import InferenceOptions
from src.domain.models import AnalysisRequest
from src.domain.series import Bo3AnalysisRequest
from src.services.container import Container
from tests.test_bo3_inference import log


def test_chaos_repository_is_firestore_by_default(patch_firestore_repo):
    container = Container(Settings(_env_file=None, firestore_project_id="test-project"))
    assert isinstance(container.chaos_repository(), FirestoreChaosRepository)


def test_chaos_repository_is_cached_and_shared_between_adapters(patch_firestore_repo):
    container = Container(Settings(_env_file=None, firestore_project_id="test-project"))
    repo = container.chaos_repository()
    assert container.chaos_repository() is repo  # cached, not rebuilt
    assert container.chaos()._repo is repo
    assert container._chaos_strategy()._repo is repo


def test_missing_project_id_raises_configuration_error_with_no_network():
    container = Container(Settings(_env_file=None, firestore_project_id=None))
    with pytest.raises(ConfigurationError):
        container.chaos_repository()


def test_shutdown_clears_the_cached_chaos_repository(patch_firestore_repo):
    container = Container(Settings(_env_file=None, firestore_project_id="test-project"))
    container.chaos_repository()
    container.shutdown()
    assert container._chaos_repo is None


MB, MC = "gen9championsvgc2026regmb", "gen9championsvgc2026regmc"
LOG = "|player|p1|Ana|\n|player|p2|Bob|\n|tier|[Gen 9 Champions] VGC 2026 Reg M-{}\n|turn|1"


def _local(tmp_path, *metagames):
    """A container on local files, with an empty tier for each metagame."""
    folder = tmp_path / "data" / "chaos-cache"
    for metagame in metagames:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{metagame}-0.json").write_text(json.dumps({"info": {"metagame": metagame}, "data": {}}), encoding="utf-8")
    return Container(Settings(_env_file=None, chaos_source="local", project_root=tmp_path))


def _request(letter):
    return AnalysisRequest(session_id="s", replay_raw_text=LOG.format(letter), question="Why did I lose?")


def test_local_source_reads_the_downloaded_files_without_a_project(tmp_path):
    container = _local(tmp_path, MC)
    repo = container.chaos_repository()
    assert isinstance(repo, ChaosRepository) and repo.metagames() == {MC}
    container.validate_request(_request("C"))
    container.shutdown()
    assert container._chaos_repo is None


@pytest.fixture
def smogon(monkeypatch):
    """Smogon's newest month has both regulations; ``asked`` lists every address read."""
    month = f"{smogon_download.STATS_ROOT}2026-12/chaos/"
    pages = {smogon_download.STATS_ROOT: b'<a href="2026-12/">', month: f'<a href="{MB}-0.json"> <a href="{MC}-0.json">'.encode(),
             **{f"{month}{name}-0.json": json.dumps({"info": {"metagame": name}, "data": {}}).encode() for name in (MB, MC)}}
    asked: list[str] = []

    def fetch(url):
        asked.append(url)
        if url not in pages:
            raise ChaosDataError("offline")
        return pages[url]

    monkeypatch.setattr(smogon_download, "fetch", fetch)
    return pages, asked


def test_a_regulation_without_local_data_is_downloaded_once_and_the_analysis_goes_on(tmp_path, smogon):
    container = _local(tmp_path, MC)
    container.validate_request(_request("B"))
    assert container.chaos_repository().metagames() == {MB, MC}
    smogon[1].clear()
    container.validate_request(_request("B"))
    container.validate_series(Bo3AnalysisRequest(session_id="s", games=[log()], question="Why did I lose?",
                                                 inference_options=InferenceOptions(enabled=False)))
    assert smogon[1] == []


def test_checking_a_request_does_not_read_the_data_files(tmp_path, monkeypatch):
    """Reading them took 7 s on every submission."""
    container = _local(tmp_path, MC)
    monkeypatch.setattr(container, "chaos_repository", lambda: pytest.fail("read the files"))
    container.validate_request(_request("C"))


def test_a_new_clone_without_any_data_downloads_it_too(tmp_path, smogon):
    container = _local(tmp_path)
    container.validate_request(_request("C"))
    assert container.chaos_repository().metagames() == {MC}


def test_a_running_app_sees_data_downloaded_by_another_container(tmp_path, smogon):
    """Each job thread keeps its container, so without this the app needed a restart."""
    worker = _local(tmp_path, MC)
    first = worker.chaos_repository()
    assert worker.chaos_repository() is first
    _local(tmp_path).validate_request(_request("B"))
    assert worker.chaos_repository().metagames() == {MB, MC}


def test_without_a_connection_the_error_says_what_to_do_and_gives_no_command(tmp_path, smogon):
    smogon[0].clear()
    with pytest.raises(ChaosDataError, match="Reg M-B.*internet connection and try again") as error:
        _local(tmp_path, MC).validate_request(_request("B"))
    assert "python" not in str(error.value)


def test_a_regulation_smogon_has_not_published_says_when_it_comes(tmp_path, smogon):
    with pytest.raises(ChaosDataError, match="Smogon has not published.*Reg M-Z.*start of each month"):
        _local(tmp_path, MC).validate_request(_request("Z"))


def test_a_refused_local_file_names_the_download_command(tmp_path):
    container = _local(tmp_path, MC, MB)
    (tmp_path / "data/chaos-cache" / f"{MB}-0.json").write_text('{"info": {"metagame": "gen9championsbssregmb"}}', encoding="utf-8")
    container.chaos_repository()
    assert "scripts/fetch_usage_data.py" in container.data_warnings()[0]
