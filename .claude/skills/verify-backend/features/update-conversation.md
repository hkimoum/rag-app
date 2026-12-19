# Update a conversation

A client changes a conversation's title and/or description with PUT (`ConversationUpdate`, all fields optional). Fields left out of the body keep their stored values, `updated_at` moves forward, and an explicit `null` is rejected. The change must still be there on a later read.

## Sub-features

- `update-ok` returns 200 with the new values.
- `update-persist` keeps the new values, so SQL and a fresh GET show them.
- `update-404` returns 404 for an unknown id.
- `update-partial` changes only the fields sent.
- `update-422` returns 422 for an invalid body, such as an empty title or `null` for either field.

## How to get to it (user POV)

- `PUT /api/v1/conversations/<uuid>` with a `ConversationCreate` body.

## Driving it with verify.sh

Preconditions:

- Baseline state plus one seeded row: `$V sql update-seed "insert into conversation(id,title,description,created_at,updated_at) values ('11111111-1111-1111-1111-111111111111','Seeded','seed row',now(),now())"`.

- **Update.** Run `$V call update-ok PUT /api/v1/conversations/11111111-1111-1111-1111-111111111111 '{"title":"Renamed","description":"edited"}'`. Expect `HTTP 200`, `message` `Conversation updated successfully`, and `data` with title `Renamed` and description `edited`.
- **Persistence.** Run `$V sql update-row "select title,description,updated_at from conversation where id='11111111-1111-1111-1111-111111111111'"` and `$V call update-get GET /api/v1/conversations/11111111-1111-1111-1111-111111111111`. Both must show `Renamed` and `edited`.
- **Partial.** Run `$V call update-partial PUT /api/v1/conversations/11111111-1111-1111-1111-111111111111 '{"title":"Renamed again"}'` and `$V sql update-partial-row "select title,description,updated_at>created_at as bumped from conversation where id='11111111-1111-1111-1111-111111111111'"`. Expect title `Renamed again`, description still `edited`, and `bumped` `t`.
- **Null.** Run `$V call update-null PUT /api/v1/conversations/11111111-1111-1111-1111-111111111111 '{"title":null}'`. Expect `HTTP 422`, not 500.
- **Missing.** Run `$V call update-404 PUT /api/v1/conversations/22222222-2222-2222-2222-222222222222 '{"title":"x"}'`. Expect `HTTP 404`.
- **Invalid body.** Run `$V call update-422 PUT /api/v1/conversations/11111111-1111-1111-1111-111111111111 '{"title":""}'`. Expect `HTTP 422`.

## Gotchas

- At `3d0aa12`, PUT returned 200 but nothing was committed. Fixed: `ConversationRepository.update_conversation` commits.
- `updated_at` is never bumped on update at commit `3d0aa12`. Note it if a change claims to fix it.
- A partial body used to reset the description to its default, because the full create schema was validated into the entity. Fixed by `ConversationUpdate` with `model_dump(exclude_unset=True)`. The Partial step catches a regression.
- `{"title":null}` returned 500 (`NotNullViolation`), as it does in the FastAPI template. Fixed by a validator in `ConversationUpdate`. The Null step catches a regression.
