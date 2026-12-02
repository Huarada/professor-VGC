"""Benchmarks trust the operator's certificate store before any model call (ADR-125)."""

import scripts.local_runtime as local_runtime
from scripts.faithfulness_benchmark.bench_container import build_container


def test_building_a_benchmark_container_configures_certificate_trust(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(local_runtime, "configure_trust", lambda *, windows: calls.append(windows))
    build_container(str(tmp_path))
    assert len(calls) == 1
