# Read conversations

A client lists conversations, newest first, one page at a time: `page` (≥1, default 1) and `size` (1–100, default 50). The response `data` is `{"items": [...], "total": N, "page": p, "size": s, "pages": ceil(N/s)}`, and `message` is `<n> conversations were fetched successfully` (`1 conversation was` when there is one). A client can also fetch one conversation by id. An unknown id returns a 404 with a message, and a malformed id returns a 422.

## Sub-features

- `read-list-empty` returns `{"items":[],"total":0,"page":1,"size":50,"pages":0}` on an empty database.
- `read-list-order` returns `items` ordered by `created_at`, newest first.
- `read-list-page` returns the requested page; `total` and `pages` describe the whole list, and a page past the end returns empty `items`.
- `read-list-stable` walks every page exactly once, even when rows share `created_at` and get updated between requests (ties are broken by `id`).
- `read-list-422` returns 422 for `page=0`, `size=0`, or `size=101`.
- `read-one` returns one conversation by id.
- `read-404` returns 404 with `{"message":"Conversation <id> not found","data":null}` for an unknown id.
- `read-422` returns 422 for an id that is not a UUID.

## How to get to it (user POV)

- `GET /api/v1/conversations/?page=<n>&size=<n>`
- `GET /api/v1/conversations/<uuid>`

## Driving it with verify.sh

Preconditions:

- Baseline state. Rows are seeded through SQL because reading is what is being proved.

- **Empty list.** Run `$V call read-empty GET /api/v1/conversations/`. Expect `message` `0 conversations were fetched successfully`, `data` `{"items":[],"total":0,"page":1,"size":50,"pages":0}`, and `HTTP 200`.
- **Seed two rows.** Run `$V sql read-seed "insert into conversation(id,title,description,created_at,updated_at) values ('11111111-1111-1111-1111-111111111111','Older','a',now()-interval '1 hour',now()-interval '1 hour'),('33333333-3333-3333-3333-333333333333','Newer','b',now(),now())"`.
- **List order.** Run `$V call read-list GET /api/v1/conversations/`. Expect `Newer` before `Older` in `items`, `total` 2, `pages` 1.
- **Page.** Run `$V call read-page GET '/api/v1/conversations/?page=2&size=1'`. Expect `items` to hold only `Older`, `total` 2, `pages` 2. Run `$V call read-past-end GET '/api/v1/conversations/?page=3&size=1'` and expect empty `items` with `HTTP 200`.
- **Stable order.** Seed 5 rows with the same `created_at`: `$V sql read-ties "insert into conversation(id,title,description,created_at,updated_at) select gen_random_uuid(),'T'||g,'',timestamp '2026-01-01',timestamp '2026-01-01' from generate_series(1,5) g"`. Fetch `?page=1&size=2`. Update the first title returned with `$V sql read-touch "update conversation set description='touched' where title='<first>'"`. Then fetch pages 2 and 3. The three pages together must hold all 5 titles with no duplicates. Ordering by `created_at` alone failed this on 2026-12-11, showing one title twice and dropping another.
- **Bounds.** Run `$V call read-page-0 GET '/api/v1/conversations/?page=0'` and `$V call read-size-101 GET '/api/v1/conversations/?size=101'`. Expect `HTTP 422` for both.
- **One.** Run `$V call read-one GET /api/v1/conversations/11111111-1111-1111-1111-111111111111`. Expect `HTTP 200` and title `Older`.
- **Missing.** Run `$V call read-404 GET /api/v1/conversations/22222222-2222-2222-2222-222222222222`. Expect `HTTP 404` and `{"message":"Conversation 22222222-2222-2222-2222-222222222222 not found","data":null}`.
- **Malformed id.** Run `$V call read-422 GET /api/v1/conversations/not-a-uuid`. Expect `HTTP 422`.

## Gotchas

- Timestamps come back as UTC with a `Z` suffix. Compare instants, not strings.
- Errors use the envelope, not FastAPI's usual `detail` (see the README). A 422 lists the pydantic errors in `data`.
