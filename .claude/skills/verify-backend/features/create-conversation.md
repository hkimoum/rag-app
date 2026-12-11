# Create a conversation

A client creates a conversation by posting a title and an optional description. It gets back the stored conversation with a server-assigned `id`, `created_at` and `updated_at`, and the conversation then appears in later reads.

## Sub-features

- `create-ok` returns 200 with the new conversation, including the `id` and timestamps.
- `create-default-description` fills in `"Description of the conversation"` when the description is left out.
- `create-validation` returns 422 for an empty or missing title, or for a title or description over 255 characters.
- `create-persist` stores the row, so a later list, a GET by id and SQL all show it.

## How to get to it (user POV)

- `POST /api/v1/conversations/` with a JSON body.
- The Swagger UI at `http://127.0.0.1:<api-port>/docs`, which sends the same request.

## Driving it with verify.sh

Preconditions:

- Baseline state (empty table).

- **Create.** Run `$V call create-ok POST /api/v1/conversations/ '{"title":"Verify run","description":"created by verify-backend"}'`. Expect `HTTP 200`, `message` `Conversation created successfully`, and `data` with a UUID `id`, the same title and description, and `created_at` equal to `updated_at`.
- **Default description.** Run `$V call create-default POST /api/v1/conversations/ '{"title":"No description"}'`. Expect `HTTP 200` with `"description":"Description of the conversation"`.
- **Validation.** Run `$V call create-422-empty POST /api/v1/conversations/ '{"title":""}'` and `$V call create-422-missing POST /api/v1/conversations/ '{}'`. Expect `HTTP 422` with `loc` `["body","title"]`.
- **Persistence.** Run `$V sql create-rows "select id,title,description from conversation order by created_at"` and `$V call create-list GET /api/v1/conversations/`. Both must show the conversations created above.

## Gotchas

- At `3d0aa12`, POST returned 500 (`UnmappedInstanceError`: the request schema was passed to `session.add`). Fixed: `ConversationRepository.create_conversation` maps with `Conversation.model_validate`. If it returns, report it, and do not seed through SQL to get past it.
- At `3d0aa12`, nothing was committed, so even a 200 did not persist. Fixed: the repository commits each write. The Persistence step is the one that catches a regression.
- The collection path needs its trailing slash. Without it, `/api/v1/conversations` redirects with a 307.
