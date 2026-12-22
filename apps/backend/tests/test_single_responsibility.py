"""Fails when a private top-level helper lives outside a `utils/` package."""

import ast
from pathlib import Path

APP_DIRECTORY = Path(__file__).resolve().parents[1] / "app"


def find_private_helpers_outside_utils() -> list[str]:
    """Return `file:function` for every private module-level function outside `utils/`."""
    offenders = []
    for path in APP_DIRECTORY.rglob("*.py"):
        relative_parts = path.relative_to(APP_DIRECTORY).parts
        if "utils" in relative_parts or "__pycache__" in relative_parts:
            continue
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            is_function = isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
            if is_function and node.name.startswith("_"):
                offenders.append(f"{Path(*relative_parts).as_posix()}:{node.name}")
    return offenders


def test_no_private_helpers_outside_utils() -> None:
    assert find_private_helpers_outside_utils() == []
