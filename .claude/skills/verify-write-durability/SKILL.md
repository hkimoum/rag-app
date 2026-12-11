---
name: verify-write-durability
description: Model-check (TLA+/TLC) that a 200 from the rag-app backend's PUT /api/v1/conversations/{id} means the write is committed and that the client's next GET sees it. Use whenever a change touches the DB session lifecycle (core/database.py get_session, SessionDep and its Depends scope), any session.commit()/rollback, transaction or isolation settings, or the update path in the conversation router/service/repo.
---

# Verify write durability (TLA+)

**Property.** Once a client gets a 200 for its PUT, the new title is in the database. It is never lost (`AckedPutIsDurable`), and that client's next GET returns it, or a title committed later (`ReadYourWrites`).

**Harm if broken.** The API tells users their edit was saved when it was not, or a client that refreshes right after saving sees the old value.

**Why a model checker.** The bad case depends on ordering: FastAPI sends the response, a `yield` dependency's exit code runs, and a second request reads, all in some order. `TestClient` tests finish the teardown before they return, so they never see the window. TLC tries every interleaving of two clients, each doing a PUT then a GET, with commit failure allowed.

## Coverage record

The model is `model/WriteAck.tla`. Each modeled step maps to this code:

| Model step | Code |
|---|---|
| `open` / `Close` | `apps/backend/core/database.py` `get_session` (`with Session(engine)`, exit code after `yield`), and `SessionDep`'s `Depends(get_session[, scope=...])` |
| `WorkPut` (one atomic step: select, setattr, flush/UPDATE takes the row lock, refresh, plus the commit when `CommitAt="handler"`) | `app/conversation/service/conversation_service.py` `ConversationService.update_conversation` (loads the row with `session.get`, returns 404 if missing), then `app/conversation/repo/conversation_repo.py` `ConversationRepository.update_conversation` (`sqlmodel_update`, `add`, `commit`, `refresh`, in the style of the FastAPI full-stack template's `crud.py`), called from `app/conversation/api/v1/conversation.py` `update_conversation` |
| `WorkGet` (READ COMMITTED snapshot) | `ConversationRepository.get_conversation` and its service and router callers |
| `Send` before or after `Close` | FastAPI: the exit code of a `yield` dependency runs **after** the response is sent with `scope="request"` (the default) and **before** it with `scope="function"` (FastAPI ≥ 0.121) |

**Sync commit: `3d0aa12`.** The model was last confirmed to describe the files above at this commit. It was re-confirmed on 2026-12-11 against the uncommitted rework to the FastAPI-template style, where the repository commits each write. Move the sync commit to the commit that lands that rework. If any of them changed after it (`git diff 3d0aa12 -- apps/backend/core/database.py apps/backend/app/conversation`), re-read them against the table before you trust a pass. Move the sync commit forward only after you have confirmed that the model still describes the code at the new commit.

## Run it

From the repo root, in bash (Git Bash on Windows). It needs Java 11+ and Python 3. The pinned `tla2tools.jar` v1.7.4 is downloaded into `.tools/` on first use and its checksum verified.

```bash
.claude/skills/verify-write-durability/scripts/check.sh
```

The script runs `scripts/derive_config.py`, which reads the real code to find where `session.commit()` runs on the PUT path (`none`; `handler` = a commit in the update path or `@transactional` on one of its functions; or `teardown` = after `yield` in `get_session`) and the `Depends(get_session)` scope. It then runs TLC with those constants and finishes in a few seconds.

Exit codes:
- `0`: both properties hold.
- `12`: a property is violated. TLC prints the shortest counterexample.
- `2`: `UNMODELED`. The code has a shape the model does not cover, for example a commit in a middleware, a commit before `yield`, `AUTOCOMMIT`, or `get_session` moved. Update the model and the extractor first, then the coverage table.

To try a design before you write it, run `check.sh <CommitAt> <DepScope> [CommitMayFail]`, for example `check.sh teardown function`. Pass `FALSE` as the third argument to rule out commit failures, which isolates `ReadYourWrites`.

Read every result with the pstack `/statechart` skill. For a violation it explains the shortest path in plain words. For a pass it draws how requests move between states.

## Status

`ConversationRepository.update_conversation` commits before returning, so `check.sh` derives `CommitAt=handler DepScope=request` and exits 0. A short-lived `@transactional` version on 2026-12-11 also passed, and removing its decorator made the check exit 12.

### Finding at `3d0aa12` (fixed)

`check.sh` exited 12 with `AckedPutIsDurable`. The code had no `commit()` anywhere, so `get_session` closes the session after the response and the UPDATE is rolled back. The steps are:

1. The client PUTs.
2. The repo flushes the UPDATE.
3. FastAPI sends 200.
4. The session closes and rolls back.

The 200 was a lie. The live API shows the same thing: `verify-backend`'s update and delete recipes show a 200 while SQL still has the old row.

Design results, all checked with two clients and commits allowed to fail:

| Fix | Result |
|---|---|
| `session.commit()` after `yield` in `get_session`, default `scope="request"` (the obvious fix) | **Fails both properties.** With commits that never fail, `ReadYourWrites` breaks: the client gets 200, sends its GET, and the GET runs before the PUT's commit, so it reads the old title. If the commit fails, the client already holds a 200 for a write that never lands. |
| Commit after `yield` with `Depends(get_session, scope="function")` | Holds. A failed commit becomes a 500 before anything is sent. |
| Commit inside the repo/service update before returning | Holds. |

## Real bug or modeling error?

When TLC reports a violation, walk the counterexample against the coverage table. For each step, find the line of code that performs it.

- If every step maps to code that does exactly that, in that order, it is a real bug. Report it in the code's words and leave the product code unchanged unless the user asks.
- If a step does something the code cannot do, it is a modeling error. Examples: a PUT working while another holds the row lock, which Postgres blocks, or a GET seeing an uncommitted value. Fix the model, never the property, and show the check still fails on a broken variant (see below).

## When you change the model

Every property must stay able to fail. After any edit to the model, confirm that:

- `check.sh none request` still fails `AckedPutIsDurable`;
- `check.sh teardown request FALSE` still fails `ReadYourWrites`;
- the intended design passes.

Then update the coverage table and the sync commit.

## Scope and limits

- **Covered:** PUT on one existing row, then a GET by the same client. Two concurrent clients. Commits may fail. Postgres READ COMMITTED with row locks on UPDATE.
- **Not covered:**
  - POST (it currently returns 500 for an unrelated reason; see `verify-backend`) and DELETE. Commits in their repo methods are ignored by the extractor.
  - More than two clients, and clients that retry.
  - Multi-row transactions.
  - Liveness (only safety invariants are checked).
  - Whether `session.commit()` works when called.
- **Assumption about FastAPI.** The model relies on FastAPI's documented scope behavior. Re-check it after a major FastAPI upgrade.
- **Extractor.** It is a heuristic over the AST. It recognizes `.commit()` calls and `@transactional` in the functions listed in the coverage table, and `.commit()` after `yield` in `get_session`. Anything else exits 2 rather than guessing.

## Files

- `model/WriteAck.tla`: spec and properties. Each step's comment names the code it models.
- `scripts/derive_config.py`: code → constants (`CommitAt`, `DepScope`). It also counts a `@transactional` decorator on the update path as `handler`, should one come back.
- `scripts/check.sh`: fetches the pinned TLC, writes `.tools/WriteAck.cfg`, runs TLC.
