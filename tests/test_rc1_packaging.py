"""rc1 (§35): packaging regressions.

The wheel must carry libraries.yaml (force-included into the
package data directory) and the registry path resolution must
work from a source checkout and from an installed wheel alike.
Before this fix the MCP/web servers resolved libraries.yaml
only relative to the source tree, so an installed server could
not find the registry.
"""
from __future__ import annotations

from pathlib import Path

import global_library_mcp.adapters  # noqa: F401  (import order)
from global_library_mcp.registry import Registry, default_registry_path


def test_default_registry_path_resolves_and_loads():
    path = default_registry_path()
    assert path.is_file(), path
    registry = Registry(path)
    assert len(registry.list()) >= 31


def test_pyproject_force_includes_registry_in_wheel():
    root = Path(__file__).resolve().parents[1]
    pyproject = (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "force-include" in pyproject
    assert '"libraries.yaml" = "global_library_mcp/data/libraries.yaml"' in pyproject
    assert (root / "libraries.yaml").is_file()
