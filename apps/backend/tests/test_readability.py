"""Fails when new code breaks the readability rules; existing offenders sit in the allowlist."""

import ast
from pathlib import Path

APP_DIRECTORY = Path(__file__).resolve().parents[1] / "app"
ALLOWLIST_FILE = Path(__file__).with_name("readability_allowlist.txt")
ALLOWED_SHORT_NAMES = {"i", "j", "x", "y", "_"}
BANNED_VAGUE_NAMES = {
    "data",
    "item",
    "items",
    "result",
    "info",
    "obj",
    "val",
    "tmp",
    "res",
    "ctx",
    "cfg",
    "msg",
    "resp",
    "req",
}
MAX_FUNCTION_LINES = 60
MAX_PARAMETERS = 5


def find_violations() -> set[str]:
    """Return one `file rule detail` line per violation, without line numbers."""
    violations = set()
    for path in APP_DIRECTORY.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        relative = path.relative_to(APP_DIRECTORY).as_posix()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            for rule in violated_rules(node):
                violations.add(f"{relative} {rule}")
    return violations


def violated_rules(node: ast.AST) -> list[str]:
    """Name every readability rule the given syntax node breaks."""
    rules = []
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
        if len(node.id) == 1 and node.id not in ALLOWED_SHORT_NAMES:
            rules.append(f"single-letter name {node.id}")
        if node.id in BANNED_VAGUE_NAMES:
            rules.append(f"vague name {node.id}")
    if (
        isinstance(node, ast.arg)
        and len(node.arg) == 1
        and node.arg not in ALLOWED_SHORT_NAMES
    ):
        rules.append(f"single-letter parameter {node.arg}")
    if isinstance(node, ast.IfExp) and (
        isinstance(node.body, ast.IfExp) or isinstance(node.orelse, ast.IfExp)
    ):
        rules.append("nested ternary")
    if isinstance(node, ast.NamedExpr):
        rules.append("walrus operator")
    if isinstance(node, ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp):
        condition_count = sum(len(generator.ifs) for generator in node.generators)
        if len(node.generators) > 1 or condition_count > 1:
            rules.append("comprehension with several for/if clauses")
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
        length = node.end_lineno - node.lineno + 1
        if length > MAX_FUNCTION_LINES:
            rules.append(f"function {node.name} is over {MAX_FUNCTION_LINES} lines")
        parameter_count = len(node.args.args) + len(node.args.kwonlyargs)
        if parameter_count > MAX_PARAMETERS:
            rules.append(f"function {node.name} has over {MAX_PARAMETERS} parameters")
    return rules


def test_code_is_human_readable() -> None:
    allowed = set(ALLOWLIST_FILE.read_text(encoding="utf-8").splitlines())
    assert sorted(find_violations() - allowed) == []
