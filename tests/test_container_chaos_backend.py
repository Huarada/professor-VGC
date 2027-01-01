"""Wiring tests for Container.chaos_repository(): Firestore by default, local files when asked (ADR-160).

patch_firestore_repo (conftest.py) puts a fake client behind FirestoreChaosRepository, so no test needs network or
credentials. A missing project id fails before any network call, so that test needs no fake.
"""

from __future__ import annotations

import json

import pytest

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


def test_missing_local_data_names_the_command_to_run(tmp_path):
    with pytest.raises(ChaosDataError, match="python -m scripts.fetch_usage_data"):
        _local(tmp_path).validate_request(_request("C"))


def test_a_regulation_without_local_data_is_refused_before_the_analysis(tmp_path):
    container = _local(tmp_path, MC)
    with pytest.raises(ChaosDataError, match=f"Reg M-B.*fetch_usage_data --format {MB}"):
        container.validate_request(_request("B"))
    with pytest.raises(ChaosDataError, match=f"fetch_usage_data --format {MB}"):
        container.validate_series(Bo3AnalysisRequest(session_id="s", games=[log()], question="Why did I lose?",
                                                     inference_options=InferenceOptions(enabled=False)))


def test_a_refused_local_file_names_the_download_command(tmp_path):
    container = _local(tmp_path, MC, MB)
    (tmp_path / "data/chaos-cache" / f"{MB}-0.json").write_text('{"info": {"metagame": "gen9championsbssregmb"}}', encoding="utf-8")
    container.chaos_repository()
    assert "scripts.fetch_usage_data" in container.data_warnings()[0]
