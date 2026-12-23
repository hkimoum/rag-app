# Message feedback — design

## Intent

Let the user mark an assistant reply as good or bad (thumbs up / down) and keep
that choice across reloads. UI-only: no analytics, no LangSmith forwarding.

## Goals / non-goals

- Goal: persist `feedback` per message; thumbs reflect the saved value after navigation/reload.
- Non-goals: reason text, feedback timestamps, LangSmith run linkage, feedback on user messages.
- Anti-goal: clicking a thumb on a just-streamed answer fails (404) because ids don't match.

## Approaches (frontend state while saving)

- **A. `mutation.variables` + patch `useChat` on success** — single source of truth, but extra plumbing to reach `setMessages`.
- **B. Local `useState` in the button + mutation (picked)** — smallest diff. The route loader re-fetches messages
  on every navigation (`fetchQuery`, staleTime 0), so the DB value comes back anyway; no need to sync `useChat`.
- **C. `onMutate` on the `['messages', …]` query cache** — dropped: `useChat` reads that cache only once at init,
  so the screen would not change.

## Design

### Backend

- `Feedback(StrEnum)`: `NEUTRAL="neutral" | POSITIVE="positive" | NEGATIVE="negative"`.
- `message.feedback` column via explicit `sa_column` — SQLModel's default for an Enum field is `sa.Enum(type_)`,
  i.e. a **native** PG enum storing member **names** (`NEUTRAL`). Instead:
  `sa.Enum(Feedback, name="message_feedback", native_enum=False, create_constraint=True,
  values_callable=lambda e: [m.value for m in e])` → VARCHAR(8) + named CHECK, NOT NULL,
  server default `'neutral'`. Non-native so a new value later needs no `ALTER TYPE` outside a transaction;
  `values_callable` so the DB stores `neutral`, not `NEUTRAL`; explicit `name` because SQLAlchemy docs strongly
  recommend naming the CHECK. Alembic `op.add_column` emits the type's CHECK itself (alembic `toimpl.add_column`).
  Existing rows become `neutral`. `tests/test_migrations.py` (`alembic check`) guards model/migration drift.
- `MessageRead` exposes `feedback`.
- `MessageFeedbackUpdate` body schema: `{ "feedback": Feedback }` (required).
- `PATCH /api/v1/conversations/{conversation_id}/messages/{message_id}` → `ApiResponse[MessageRead]`.
  404 when the message does not exist in that conversation; 422 on an invalid value.
- **Id fix:** `chat.py` creates `assistant_message_id = uuid4()` before streaming; the stream's `start` chunk
  carries it as `messageId` (instead of LangChain's `lc_run--…` id); `create_assistant_message` saves the row
  with that id. Client id == DB primary key from the first chunk. Per AI SDK persistence docs: "for persistence,
  you should use IDs that are stable before messages are stored"; the `start` part's `messageId` "is used as the
  ID of the assistant message on the client".

### Frontend

- `MessageResponse.feedback` → `toUIMessage` maps to `message.metadata.feedback`.
- `updateMessageFeedback(conversationId, messageId, feedback)` in `messages/api/api.ts`;
  `updateMessageFeedbackMutationOptions` in `messages/api/mutations.ts` (`mutationOptions`, same as conversation).
- `FeedbackMessageAction` gets `messageId`, `initialFeedback`, `disabled`; reads `conversationId` with
  `useParams({ from: '/$conversationId' })`.
  - `const [saved, setSaved] = useState(initialFeedback)` — last value the server confirmed.
  - `useMutation({ ...updateMessageFeedbackMutationOptions, onSuccess: (m) => setSaved(m.feedback), onError: toast })`.
  - Shown value: `mutation.isPending ? mutation.variables.feedback : saved` — TanStack v5 "optimistic updates via
    the UI" pattern (one place shows the value). Nothing to roll back on error: pending ends, `saved` is untouched.
  - Clicking the active thumb sends `neutral`.
  - Buttons disabled while the mutation is pending (prevents out-of-order responses from rapid clicks) and while
    the message is streaming (row not saved yet).
- Considered React 19 `useOptimistic`: same effect, but needs `startTransition` + `mutateAsync`; the TanStack
  `variables` pattern does it inside the mutation the feature asks for.

## Left to the builder

- Exact test names/locations (follow existing `tests/message/*`).
- Toast copy.
