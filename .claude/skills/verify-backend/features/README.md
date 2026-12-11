# rag-app backend verification map

This directory is the maintained source for verifying the user-facing behavior of the backend API. Read this index, then use the matching feature file as the recipe.

## Baseline preconditions

- `$V up` has printed `ready:` and `$V doctor` shows no `FAIL` (`V=.claude/skills/verify-backend/scripts/verify.sh`).
- The database is empty after `up` (fresh container, migrated only).
- Never drive an instance this run did not start. The user's dev server and their `localhost:5432` DB are off limits.

## Driving conventions

- Start each recipe from the baseline. Run `down` and then `up` to reset.
- Use the fixed seed id `11111111-1111-1111-1111-111111111111` for rows created through SQL, and `22222222-2222-2222-2222-222222222222` as the id that is known to be missing.
- Give every `call` or `sql` a label `<feature>-<step>` so evidence files sort by feature.

## Proof and skip reporting

- Proof of an HTTP action is the `call` evidence file: method, path, body, status and response.
- Proof of a mutation also needs a `sql` read of the row and a fresh GET.
- Report a 500 with its traceback from `$V logs`. Report a step that cannot run because an earlier step failed as blocked, naming the step that blocked it.
- Do not report an entry point as verified because a different one passed.

## Feature entry contract

Each feature file has an H1, one paragraph, then four H2 sections in this order: `Sub-features`, `How to get to it (user POV)`, `Driving it with verify.sh`, `Gotchas`.

## Features

- [Create a conversation](./create-conversation.md) covers POST, validation and persistence.
- [Read conversations](./read-conversations.md) covers the paginated list (`{items, total, page, size, pages}`), fetching one by id, and 404 and 422 responses.
- [Update a conversation](./update-conversation.md) covers PUT with full and partial bodies, null rejection, persistence, and 404.
- [Delete a conversation](./delete-conversation.md) covers DELETE, persistence, and 404.
