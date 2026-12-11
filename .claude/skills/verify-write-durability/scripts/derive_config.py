"""Read apps/backend and print the WriteAck constants that describe it: CommitAt and DepScope.

Exit 0 and print `CommitAt=<v> DepScope=<v>` when the code matches a shape the model covers.
Exit 2 and explain when it does not: the model must be updated before any check result means anything.
"""

import ast
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[4] / "apps" / "backend"
SKIP_DIRS = {".venv", "migrations", ".verify", "__pycache__"}
# Functions that run inside the PUT path operation, before the response is built.
PUT_HANDLER_PATH = {
    "app/conversation/api/v1/conversation.py:update_conversation",
    "app/conversation/service/conversation_service.py:ConversationService.update_conversation",
    "app/conversation/repo/conversation_repo.py:ConversationRepository.update_conversation",
}
SESSION_DEP = "core/database.py:get_session"
# The @transactional decorator commits before the decorated method returns, so before the response.
TRANSACTIONAL_DECORATOR = "common/transactional.py:transactional"


def python_files():
    for path in BACKEND.rglob("*.py"):
        if not SKIP_DIRS.intersection(path.relative_to(BACKEND).parts):
            yield path


def functions_with_qualname(tree):
    stack = [(node, "") for node in tree.body]
    while stack:
        node, prefix = stack.pop()
        if isinstance(node, ast.ClassDef):
            stack.extend((child, f"{prefix}{node.name}.") for child in node.body)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield node, f"{prefix}{node.name}"


def commit_calls(function):
    return [
        node for node in ast.walk(function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "commit"
    ]


def first_yield_line(function):
    lines = [node.lineno for node in ast.walk(function) if isinstance(node, (ast.Yield, ast.YieldFrom))]
    return min(lines) if lines else None


def is_transactional(function):
    return any(getattr(decorator, "id", None) == "transactional" for decorator in function.decorator_list)


def depends_scopes(tree):
    for node in ast.walk(tree):
        is_depends = isinstance(node, ast.Call) and getattr(node.func, "id", None) == "Depends"
        if is_depends and node.args and getattr(node.args[0], "id", None) == "get_session":
            scope = next((kw.value.value for kw in node.keywords if kw.arg == "scope"), "request")
            yield scope


def main():
    unmodeled = []
    commit_sites = []
    scopes = set()
    found_session_dep = False

    for path in python_files():
        rel = path.relative_to(BACKEND).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        scopes.update(depends_scopes(tree))
        if "AUTOCOMMIT" in path.read_text(encoding="utf-8"):
            unmodeled.append(f"{rel}: AUTOCOMMIT isolation is not modeled")
        for function, qualname in functions_with_qualname(tree):
            site = f"{rel}:{qualname}"
            found_session_dep |= site == SESSION_DEP
            if site in PUT_HANDLER_PATH and is_transactional(function):
                commit_sites.append(("handler", f"@transactional {site}", function.lineno))
            for call in commit_calls(function):
                if site == TRANSACTIONAL_DECORATOR:
                    continue  # counted where it is applied, above
                if site in PUT_HANDLER_PATH:
                    commit_sites.append(("handler", site, call.lineno))
                elif site == SESSION_DEP:
                    yield_line = first_yield_line(function)
                    if yield_line is not None and call.lineno > yield_line:
                        commit_sites.append(("teardown", site, call.lineno))
                    else:
                        unmodeled.append(f"{site}:{call.lineno}: commit before `yield` is not modeled")
                elif rel.startswith(("app/conversation/repo/", "app/conversation/service/")):
                    print(f"# commit() ignored, not on the PUT path: {site}:{call.lineno}", file=sys.stderr)
                else:
                    unmodeled.append(f"{site}:{call.lineno}: commit outside the modeled PUT path")

    if not found_session_dep:
        unmodeled.append(f"{SESSION_DEP} not found: the session lifecycle moved")
    if len(scopes) > 1:
        unmodeled.append(f"get_session is used with several scopes {sorted(scopes)}")

    if unmodeled:
        print("UNMODELED: the code no longer matches WriteAck.tla; update the model first:", file=sys.stderr)
        for line in unmodeled:
            print(f"  - {line}", file=sys.stderr)
        sys.exit(2)

    placements = {placement for placement, _, _ in commit_sites}
    # A commit in the handler runs first, so a later teardown commit has nothing left to commit.
    commit_at = "handler" if "handler" in placements else "teardown" if "teardown" in placements else "none"
    dep_scope = scopes.pop() if scopes else "request"
    for placement, site, line in commit_sites:
        print(f"# commit() found: {site}:{line} ({placement})", file=sys.stderr)
    print(f"CommitAt={commit_at} DepScope={dep_scope}")


if __name__ == "__main__":
    main()
