"""The dependency rule of CLAUDE.md section 3: only the composition root knows the adapters (ADR-091)."""

from __future__ import annotations

import ast
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_FORBIDDEN = {
    "domain": ("adapters", "services", "ui", "api"),
    "adapters": ("services", "ui", "api"),
    "services": ("adapters", "ui", "api"),
    "ui": ("adapters", "api"),
    "api": ("adapters", "ui"),
}


def _imports(source: str) -> set[str]:
    """Every imported module, including imports inside functions."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found |= {node.module} | {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
    return found


def _violations(layer: str, source: str) -> list[str]:
    return sorted(name for name in _imports(source)
                  if any(name == f"src.{other}" or name.startswith(f"src.{other}.") for other in _FORBIDDEN[layer]))


def test_no_layer_imports_outward() -> None:
    root = _ROOT / "src" / "services" / "container.py"
    broken = {str(path.relative_to(_ROOT)): found for layer in _FORBIDDEN
              for path in sorted((_ROOT / "src" / layer).rglob("*.py")) if path != root
              if (found := _violations(layer, path.read_text(encoding="utf-8")))}
    assert broken == {}


def test_the_rule_sees_every_import_form() -> None:
    for source in ("from src.adapters.memory import x", "import src.adapters.memory", "from src import adapters",
                   "def f():\n    from src.adapters.calc import y"):
        assert _violations("api", source), source
    assert _violations("api", "from src.services.container import Container") == []
