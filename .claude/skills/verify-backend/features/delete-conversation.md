# Delete a conversation

A client deletes a conversation by id and gets `{"message":"Conversation deleted successfully","data":null}`. The conversation must then be gone from every read. Deleting an unknown id returns 404.

## Sub-features

- `delete-ok` returns 200 with body `{"message":"Conversation deleted successfully","data":null}`.
- `delete-persist` removes the row, so SQL counts 0 and a GET by id returns 404.
- `delete-404` returns 404 for an unknown or already deleted id.

## How to get to it (user POV)

- `DELETE /api/v1/conversations/<uuid>`

## Driving it with verify.sh

Preconditions:

- Baseline state plus one seeded row: `$V sql delete-seed "insert into conversation(id,title,description,created_at,updated_at) values ('11111111-1111-1111-1111-111111111111','Seeded','seed row',now(),now())"`.

- **Delete.** Run `$V call delete-ok DELETE /api/v1/conversations/11111111-1111-1111-1111-111111111111`. Expect `{"message":"Conversation deleted successfully","data":null}` and `HTTP 200`.
- **Persistence.** Run `$V sql delete-count "select count(*) from conversation where id='11111111-1111-1111-1111-111111111111'"`, which must be `0`, and `$V call delete-get GET /api/v1/conversations/11111111-1111-1111-1111-111111111111`, which must return `HTTP 404`.
- **Repeat delete.** Run `$V call delete-404 DELETE /api/v1/conversations/11111111-1111-1111-1111-111111111111`. Expect `HTTP 404`.

## Gotchas

- At `3d0aa12`, DELETE returned `true` but the row stayed (nothing was committed). Fixed: `ConversationRepository.delete_conversation` commits. Always check the count in SQL.
