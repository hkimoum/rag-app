# Message Feedback Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Persist thumbs up/down on assistant messages (`feedback`: `neutral | positive | negative`) via a PATCH route, driven by a TanStack mutation in the UI.

**Architecture:** New VARCHAR+CHECK `message.feedback` column (non-native SQLAlchemy Enum). `PATCH /conversations/{cid}/messages/{mid}` sets it through repo → service → router, following the conversation feature's layering. The chat endpoint generates the assistant message UUID up front and sends it as the stream's `start.messageId`, so the client id equals the DB primary key. Frontend button keeps the server-confirmed value in local state and shows `mutation.variables` while pending.

**Tech Stack:** FastAPI 0.166, SQLModel 0.0.50, SQLAlchemy 2.1, Alembic 1.20, Postgres; React 19, TanStack Query 5.108, TanStack Router, AI SDK 7 `useChat`.

**Spec:** `docs/superpowers/specs/2026-12-23-message-feedback-design.md`

## Global Constraints

- Feedback values, exactly: `neutral`, `positive`, `negative`. Default `neutral`. Stored lowercase.
- Column type: `sa.Enum(Feedback, name="message_feedback", native_enum=False, create_constraint=True, values_callable=lambda e: [m.value for m in e])`, NOT NULL, `server_default="neutral"`.
- Route: `PATCH /api/v1/conversations/{conversation_id}/messages/{message_id}`, body `{"feedback": "<value>"}`, returns `ApiResponse[MessageRead]`; 404 if the message is not in that conversation; 422 on invalid/missing value.
- No new dependencies (backend or frontend). No frontend test framework is added; frontend is verified by typecheck/lint/build + manual run.
- Backend files obey `tests/test_single_responsibility.py` (no private module-level functions outside `utils/`) and `tests/test_readability.py`.
- Commit style: `feature(feedback): <what>`.

## Review Focus

1. **Like on an answer that was just streamed (no reload)** → must persist (200), not 404. Pinned by Task 3 mapper + service tests; checked end-to-end in Task 4 Step 6.
2. **Answer stopped mid-stream, then liked** → row is saved in `chat.py`'s `finally` with the same pre-generated id, so PATCH works. Covered by the same id plumbing (Task 3); manual check in Task 4 Step 6.
3. **Message id from another conversation** → 404, never updates the other row. Test in Task 2.
4. **Invalid value (`"great"`) or missing `feedback`** → 422, row unchanged. Tests in Task 2.
5. **Reload/navigate back** → thumbs show DB value (route loader `fetchQuery` re-reads). Manual check in Task 4 Step 6.

---

### Task 1: `feedback` column, enum, migration, exposed on read

**Files:**
- Create: `apps/backend/app/message/schema/feedback.py`
- Modify: `apps/backend/app/message/schema/message_base.py`
- Modify: `apps/backend/app/message/model/message.py`
- Create: `apps/backend/migrations/versions/e2b7d4a9c610_add_message_feedback.py`
- Test: `apps/backend/tests/message/test_message_api.py`, `apps/backend/tests/message/test_message_repo.py`

**Interfaces:**
- Produces: `class Feedback(StrEnum)` in `app.message.schema.feedback` with members `NEUTRAL="neutral"`, `POSITIVE="positive"`, `NEGATIVE="negative"`. `MessageBase.feedback: Feedback = Feedback.NEUTRAL` (so `MessageRead.feedback` exists). `Message.feedback` mapped with the Global Constraints column type.

- [ ] **Step 1: Write the failing tests**

In `tests/message/test_message_api.py`, extend `test_get_messages_returns_messages_for_conversation`:
```python
    assert body["data"][0]["feedback"] == "neutral"
```
In `tests/message/test_message_repo.py`:
```python
def test_feedback_is_stored_as_lowercase_value(insert_conversation):
    conversation = insert_conversation(title="Feedback storage")
    with Session(engine) as session:
        message = MessageRepository(session).create_message(
            MessageCreate(conversation_id=conversation.id, role="assistant", content="Hi")
        )
        raw = session.execute(
            text("SELECT feedback FROM message WHERE id = :id"), {"id": message.id}
        ).scalar_one()
    assert raw == "neutral"
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd apps/backend && uv run pytest tests/message -v`
Expected: FAIL (`KeyError: 'feedback'` / column `feedback` does not exist).

- [ ] **Step 3: Implement**

- `feedback.py`: the `Feedback` StrEnum (module docstring: one line on what feedback means).
- `message_base.py`: `feedback: Feedback = Feedback.NEUTRAL`.
- `message.py`: override `feedback` with `Field(default=Feedback.NEUTRAL, sa_column=Column(<Global Constraints type>, nullable=False, server_default="neutral"))`, same pattern as `parts`.
- Migration `e2b7d4a9c610`, `down_revision = "c3e8b51f7a20"`, Create Date `2026-12-23`: `op.add_column("message", sa.Column("feedback", sa.Enum("neutral", "positive", "negative", name="message_feedback", native_enum=False, create_constraint=True), nullable=False, server_default="neutral"))`; downgrade `op.drop_column("message", "feedback")` (Postgres drops the CHECK with the column).

- [ ] **Step 4: Run to verify they pass, including migration drift check**

Run: `cd apps/backend && uv run pytest tests/message tests/test_migrations.py -v`
Expected: PASS (`test_migrations_match_models` proves model == migration).

- [ ] **Step 5: Commit**

```bash
git add apps/backend/app/message apps/backend/migrations/versions/e2b7d4a9c610_add_message_feedback.py apps/backend/tests/message
git commit -m "feature(feedback): add message feedback column"
```

---

### Task 2: PATCH route to update feedback

**Files:**
- Create: `apps/backend/app/message/schema/message_feedback_update.py`
- Modify: `apps/backend/app/message/repo/message_repo.py`
- Modify: `apps/backend/app/message/service/message_service_base.py`, `apps/backend/app/message/service/message_service.py`
- Modify: `apps/backend/app/message/api/v1/message.py`
- Test: `apps/backend/tests/message/test_message_api.py`

**Interfaces:**
- Consumes: `Feedback` (Task 1).
- Produces:
  - `class MessageFeedbackUpdate(SQLModel): feedback: Feedback` (required, no default).
  - `MessageRepository.get_message(conversation_id: UUID, message_id: UUID) -> Message | None` — select where both ids match.
  - `MessageRepository.update_feedback(db_message: Message, feedback: Feedback) -> Message` — sets `feedback` and `updated_at=get_datetime_utc()`, commit, refresh.
  - `MessageServiceBase.update_feedback(conversation_id: uuid.UUID, message_id: uuid.UUID, feedback: Feedback) -> MessageRead` (abstract) + implementation raising `NotFoundException(f"Message {message_id} not found")`.
  - Route `@router.patch("/{message_id}")` `update_message_feedback(conversation_id: UUID, message_id: UUID, feedback_in: MessageFeedbackUpdate, service: MessageServiceDep) -> ApiResponse[MessageRead]`, message `"Message feedback updated successfully"`.

- [ ] **Step 1: Write the failing tests** (in `test_message_api.py`; add a small local helper fixture-free: create messages via `MessageRepository` as the existing test does)

```python
FEEDBACK_URL = "/api/v1/conversations/{}/messages/{}"

def test_patch_feedback_updates_message(client, insert_conversation):
    conversation = insert_conversation(title="Feedback")
    message = <create assistant message "Hi" in conversation>
    response = client.patch(FEEDBACK_URL.format(conversation.id, message.id), json={"feedback": "positive"})
    assert response.status_code == 200
    assert response.json()["message"] == "Message feedback updated successfully"
    assert response.json()["data"]["feedback"] == "positive"
    assert client.get(URL.format(conversation.id)).json()["data"][0]["feedback"] == "positive"

def test_patch_feedback_back_to_neutral(client, insert_conversation):
    # set "negative" then "neutral"; final GET shows "neutral"

def test_patch_feedback_unknown_message_returns_404(client, insert_conversation):
    conversation = insert_conversation(title="Missing")
    response = client.patch(FEEDBACK_URL.format(conversation.id, uuid.uuid4()), json={"feedback": "positive"})
    assert response.status_code == 404

def test_patch_feedback_message_of_other_conversation_returns_404(client, insert_conversation):
    # message in conversation B, PATCH under conversation A → 404; GET B still "neutral"

@pytest.mark.parametrize("body", [{"feedback": "great"}, {}, {"feedback": None}])
def test_patch_feedback_rejects_invalid_body(client, insert_conversation, body):
    # → 422; GET still "neutral"
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd apps/backend && uv run pytest tests/message/test_message_api.py -v`
Expected: new tests FAIL with 405 Method Not Allowed.

- [ ] **Step 3: Implement** the Produces list above. Service: `get_message` → `None` → raise; else `update_feedback` → `MessageRead.model_validate`.

- [ ] **Step 4: Run full backend suite + lint**

Run: `cd apps/backend && uv run pytest && uv run ruff check . && uv run ruff format --check .`
Expected: all PASS, no lint/format diffs.

- [ ] **Step 5: Commit**

```bash
git add apps/backend/app/message apps/backend/tests/message
git commit -m "feature(feedback): patch route to update message feedback"
```

---

### Task 3: Server-generated assistant message id

**Files:**
- Modify: `apps/backend/app/ui/mapper.py` (`__init__`, `_message_start`)
- Modify: `apps/backend/app/message/repo/message_repo.py` (`create_message`)
- Modify: `apps/backend/app/message/service/message_service_base.py`, `message_service.py` (`create_assistant_message`)
- Modify: `apps/backend/app/chat/api/v1/chat.py`
- Create: `apps/backend/tests/ui/test_mapper.py`
- Test: `apps/backend/tests/message/test_message_service.py`

**Interfaces:**
- Produces:
  - `UIMessageStreamMapper.__init__(self, message_id: str)` — the `start` chunk is `{"type": "start", "messageId": self.message_id}`; the LangChain `payload["id"]` is no longer used.
  - `MessageRepository.create_message(message_in: MessageCreate, message_id: UUID | None = None) -> Message` — when given, `id=message_id` goes into the `update` dict.
  - `create_assistant_message(self, conversation_id: uuid.UUID, message_in: AssistantMessageCreate, message_id: uuid.UUID | None = None)` on base + implementation, `message_id` passed through to the repo. `AssistantMessageCreate(SQLModel)` in `app/message/schema/assistant_message_create.py` holds `content`, `parts`, `metadata`. (Changed during implementation: adding `message_id` to the old signature exceeded the readability test's 5-parameter limit; user chose a parameter object over allowlisting.)
  - `chat.py`: `assistant_message_id = uuid.uuid4()` before streaming; `UIMessageStreamMapper(str(assistant_message_id))`; `create_assistant_message(..., message_id=assistant_message_id)` in `finally`.

- [ ] **Step 1: Write the failing tests**

`tests/ui/test_mapper.py`:
```python
def message_start_event(run_id: str) -> dict:
    return {"method": "messages", "params": {"namespace": [], "data": [
        {"event": "message-start", "role": "ai", "id": run_id, "metadata": {}}, {}]}}

def test_start_chunk_uses_given_message_id_not_langchain_id():
    mapper = UIMessageStreamMapper("4f9c2a1e-0000-4000-8000-000000000001")
    chunks = mapper.map(message_start_event("lc_run--abc"))
    assert chunks[0] == {"type": "start", "messageId": "4f9c2a1e-0000-4000-8000-000000000001"}

def test_second_model_call_does_not_restart_message():
    mapper = UIMessageStreamMapper("id-1")
    mapper.map(message_start_event("lc_run--a"))
    assert {"type": "start", "messageId": "id-1"} not in mapper.map(message_start_event("lc_run--b"))
```
`tests/message/test_message_service.py`:
```python
def test_assistant_message_uses_given_id(insert_conversation):
    conversation = insert_conversation(title="Fixed id")
    fixed_id = uuid.uuid4()
    with Session(engine) as session:
        service = MessageService(MessageRepository(session))
        created = service.create_assistant_message(conversation.id, "Answer", message_id=fixed_id)
        stored = service.get_messages(conversation.id)[0]
    assert created.id == fixed_id
    assert stored.id == fixed_id
```

- [ ] **Step 2: Run to verify they fail**

Run: `cd apps/backend && uv run pytest tests/ui/test_mapper.py tests/message/test_message_service.py -v`
Expected: FAIL (`TypeError: __init__() takes 1 positional argument` / unexpected kwarg `message_id`).

- [ ] **Step 3: Implement** the Produces list above.

- [ ] **Step 4: Run full backend suite + lint**

Run: `cd apps/backend && uv run pytest && uv run ruff check . && uv run ruff format --check .`
Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add apps/backend/app apps/backend/tests
git commit -m "feature(feedback): stream assistant message with its database id"
```

---

### Task 4: Frontend feedback mutation

**Files:**
- Modify: `apps/frontend/src/features/messages/message.type.ts`
- Modify: `apps/frontend/src/features/messages/utils/index.ts` (`toUIMessage`)
- Modify: `apps/frontend/src/features/messages/api/api.ts`
- Create: `apps/frontend/src/features/messages/api/mutations.ts`
- Modify: `apps/frontend/src/features/messages/components/actions/feedback-message-action.tsx`
- Modify: `apps/frontend/src/features/messages/components/assisstant-message.tsx` (`<FeedbackMessageAction />` call)

**Interfaces:**
- Consumes: PATCH route (Task 2); DB id == client id (Task 3).
- Produces:
  - `export type Feedback = 'neutral' | 'positive' | 'negative'`; `MessageMetadata.feedback?: Feedback`; `MessageResponse.feedback: Feedback`.
  - `toUIMessage` sets `metadata.feedback = message.feedback`.
  - `export interface UpdateMessageFeedback { conversationId: string; messageId: string; feedback: Feedback }`
  - `updateMessageFeedback(update: UpdateMessageFeedback): Promise<Feedback>` — `PATCH ${MESSAGES_API}${conversationId}/messages/${messageId}`, JSON body `{ feedback }`, throws `Error('Failed to update feedback')` when `!response.ok`, returns `body.data.feedback`.
  - `updateMessageFeedbackMutationOptions = mutationOptions({ mutationFn: updateMessageFeedback })`.
  - `FeedbackMessageAction({ messageId, initialFeedback, disabled }: { messageId: string; initialFeedback: Feedback; disabled: boolean })`.

- [ ] **Step 1: Types, mapping, API function, mutation options** as listed in Produces.

- [ ] **Step 2: Rewrite `FeedbackMessageAction`**

- `conversationId` from `useParams({ from: '/$conversationId' })`.
- `const [saved, setSaved] = useState(initialFeedback)`.
- `useMutation({ ...updateMessageFeedbackMutationOptions, onSuccess: setSaved, onError: (error) => toast.add({ type: 'error', title: 'Failed to save feedback', description: error.message }) })`.
- `const shown = mutation.isPending ? mutation.variables.feedback : saved`.
- Thumbs up: `aria-pressed={shown === 'positive'}`, click → `mutate({ conversationId, messageId, feedback: shown === 'positive' ? 'neutral' : 'positive' })`; thumbs down mirrors with `'negative'`. Filled icon when pressed (keep current `fill-current` styling). Both `disabled={disabled || mutation.isPending}`.

- [ ] **Step 3: Wire it** in `assisstant-message.tsx`: `<FeedbackMessageAction messageId={message.id} initialFeedback={message.metadata?.feedback ?? 'neutral'} disabled={isStreaming} />`.

- [ ] **Step 4: Static checks**

Run: `cd apps/frontend && npm run check && npm run lint && npm run typecheck && npm run build`
Expected: all exit 0.

- [ ] **Step 5: Commit**

```bash
git add apps/frontend/src/features/messages
git commit -m "feature(feedback): like and dislike assistant messages"
```

- [ ] **Step 6: End-to-end check (Review Focus 1, 2, 5)** — backend `uvicorn` + `alembic upgrade head`, frontend `npm run dev`:
  1. Send a prompt; after it finishes, click 👍 → network shows `PATCH …/messages/<id>` 200; icon filled.
  2. Click 👍 again → PATCH body `neutral`, icon unfilled. Click 👎 → `negative`.
  3. Reload → 👎 still filled (DB value).
  4. Send a prompt, stop mid-stream, click 👍 → 200.
  5. Stop backend, click 👍 → icon reverts to previous state, error toast shows.

## Final verification

`cd apps/backend && uv run pytest && uv run ruff check . && uv run ruff format --check .` and
`cd apps/frontend && npm run check && npm run lint && npm run typecheck && npm run build` — all green.
