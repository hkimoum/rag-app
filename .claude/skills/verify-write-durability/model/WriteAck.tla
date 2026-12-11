------------------------------ MODULE WriteAck ------------------------------
(***************************************************************************)
(* The promise: once a client gets a 200 for a write, the write is stored. *)
(* Two parts: it is never lost (AckedPutIsDurable), and the same client's  *)
(* next GET sees it (ReadYourWrites).                                      *)
(*                                                                         *)
(* Scope: PUT /api/v1/conversations/{id} on one existing row, then a GET   *)
(* by the same client, with several clients running at once. The whole    *)
(* request lifecycle is modeled:                                           *)
(*   open  - get_session enters `with Session(engine)` (core/database.py)  *)
(*   work  - the path operation runs the service and repo. For PUT this is *)
(*           ConversationRepository.update_conversation: select, setattr,  *)
(*           flush (UPDATE, which takes the Postgres row lock), refresh.   *)
(*           The status code is decided here.                              *)
(*   send  - FastAPI writes the response to the client.                    *)
(*   close - exit code after `yield` in get_session: the with-block ends   *)
(*           and Session.close() rolls back any uncommitted tx and frees   *)
(*           the lock, unless a commit() runs first.                       *)
(* FastAPI runs close AFTER send for Depends(scope="request") (the default *)
(* for yield deps) and BEFORE send for Depends(scope="function").          *)
(* Postgres runs READ COMMITTED: other sessions see only `committed`.      *)
(***************************************************************************)
EXTENDS Naturals, Sequences

CONSTANTS
  Clients,        \* each client PUTs its own name as the title, then GETs
  CommitAt,       \* where session.commit() runs on the PUT path:
                  \*   "none"     - nowhere (code at sync commit)
                  \*   "handler"  - inside the repo or service, before return
                  \*   "teardown" - in get_session, after `yield`
  DepScope,       \* scope of Depends(get_session): "request" | "function"
  CommitMayFail   \* can COMMIT fail (lost connection, serialization error)?

ASSUME CommitAt \in {"none", "handler", "teardown"}
ASSUME DepScope \in {"request", "function"}
ASSUME CommitMayFail \in BOOLEAN

NoOne == <<"nobody", "none">>  \* a tuple, so TLC can compare it with request ids
Seed  == "seed"                                   \* title before any PUT
Reqs  == {<<c, k>> : c \in Clients, k \in {"put", "get"}}
Put(c) == <<c, "put">>
Get(c) == <<c, "get">>

VARIABLES
  committed,  \* titles in commit order. Last(committed) is what other sessions read.
  lock,       \* request holding the row lock (taken by UPDATE at flush), or NoOne
  pending,    \* requests whose open tx holds an uncommitted UPDATE
  opened, worked, sent, closed,  \* lifecycle flags, one per request
  status,     \* HTTP status each request will answer (0 = not decided yet)
  seen,       \* title a GET read inside its session
  cl,         \* client progress
  got         \* title each client received from its GET

vars == <<committed, lock, pending, opened, worked, sent, closed, status, seen, cl, got>>

Init ==
  /\ committed = <<Seed>>
  /\ lock = NoOne
  /\ pending = {}
  /\ opened = [r \in Reqs |-> FALSE]
  /\ worked = [r \in Reqs |-> FALSE]
  /\ sent   = [r \in Reqs |-> FALSE]
  /\ closed = [r \in Reqs |-> FALSE]
  /\ status = [r \in Reqs |-> 0]
  /\ seen   = [r \in Reqs |-> Seed]
  /\ cl  = [c \in Clients |-> "start"]
  /\ got = [c \in Clients |-> Seed]

----------------------------------------------------------------------------
(* Client side *)

SendPut(c) ==
  /\ cl[c] = "start"
  /\ cl' = [cl EXCEPT ![c] = "putSent"]
  /\ opened' = [opened EXCEPT ![Put(c)] = TRUE]
  /\ UNCHANGED <<committed, lock, pending, worked, sent, closed, status, seen, got>>

RecvPut(c) ==
  /\ cl[c] = "putSent"
  /\ sent[Put(c)]
  /\ cl' = [cl EXCEPT ![c] = IF status[Put(c)] = 200 THEN "putOk" ELSE "putFailed"]
  /\ UNCHANGED <<committed, lock, pending, opened, worked, sent, closed, status, seen, got>>

\* The race window: the client only sends its GET after it has the PUT's 200.
SendGet(c) ==
  /\ cl[c] = "putOk"
  /\ cl' = [cl EXCEPT ![c] = "getSent"]
  /\ opened' = [opened EXCEPT ![Get(c)] = TRUE]
  /\ UNCHANGED <<committed, lock, pending, worked, sent, closed, status, seen, got>>

RecvGet(c) ==
  /\ cl[c] = "getSent"
  /\ sent[Get(c)]
  /\ cl' = [cl EXCEPT ![c] = "getDone"]
  /\ got' = [got EXCEPT ![c] = seen[Get(c)]]
  /\ UNCHANGED <<committed, lock, pending, opened, worked, sent, closed, status, seen>>

----------------------------------------------------------------------------
(* Server side *)

\* GET: one SELECT in a fresh session. Under READ COMMITTED it sees only committed data.
WorkGet(r) ==
  /\ r[2] = "get" /\ opened[r] /\ ~worked[r]
  /\ worked' = [worked EXCEPT ![r] = TRUE]
  /\ seen'   = [seen EXCEPT ![r] = committed[Len(committed)]]
  /\ status' = [status EXCEPT ![r] = 200]
  /\ UNCHANGED <<committed, lock, pending, opened, sent, closed, cl, got>>

\* PUT: the UPDATE at flush waits for the row lock (Postgres blocks the second writer).
WorkPut(r) ==
  /\ r[2] = "put" /\ opened[r] /\ ~worked[r]
  /\ lock = NoOne
  /\ worked' = [worked EXCEPT ![r] = TRUE]
  /\ IF CommitAt = "handler"
       THEN \/ /\ committed' = Append(committed, r[1])      \* commit succeeds, lock freed
               /\ status' = [status EXCEPT ![r] = 200]
               /\ UNCHANGED <<lock, pending>>
            \/ /\ CommitMayFail                              \* commit raises -> 500
               /\ status' = [status EXCEPT ![r] = 500]
               /\ UNCHANGED <<committed, lock, pending>>
       ELSE /\ lock' = r                                     \* flushed, not committed
            /\ pending' = pending \union {r}
            /\ status' = [status EXCEPT ![r] = 200]
            /\ UNCHANGED committed
  /\ UNCHANGED <<opened, sent, closed, seen, cl, got>>

Send(r) ==
  /\ worked[r] /\ ~sent[r]
  /\ DepScope = "request" \/ closed[r]
  /\ sent' = [sent EXCEPT ![r] = TRUE]
  /\ UNCHANGED <<committed, lock, pending, opened, worked, closed, status, seen, cl, got>>

\* Exit code after `yield` in get_session.
Close(r) ==
  /\ worked[r] /\ ~closed[r]
  /\ DepScope = "function" \/ sent[r]
  /\ closed' = [closed EXCEPT ![r] = TRUE]
  /\ IF r \in pending /\ CommitAt = "teardown"
       THEN \/ /\ committed' = Append(committed, r[1])
               /\ UNCHANGED status
            \/ /\ CommitMayFail
               /\ UNCHANGED committed
               \* Exit code raising before the response is sent turns it into a 500.
               /\ status' = IF sent[r] THEN status ELSE [status EXCEPT ![r] = 500]
       ELSE UNCHANGED <<committed, status>>                  \* close() rolls back
  /\ pending' = pending \ {r}
  /\ lock' = IF lock = r THEN NoOne ELSE lock
  /\ UNCHANGED <<opened, worked, sent, seen, cl, got>>

Done ==
  /\ \A c \in Clients : cl[c] \in {"putFailed", "getDone"}
  /\ \A r \in Reqs : opened[r] => closed[r]

Next ==
  \/ \E c \in Clients : SendPut(c) \/ RecvPut(c) \/ SendGet(c) \/ RecvGet(c)
  \/ \E r \in Reqs : WorkGet(r) \/ WorkPut(r) \/ Send(r) \/ Close(r)
  \/ (Done /\ UNCHANGED vars)

Spec == Init /\ [][Next]_vars

----------------------------------------------------------------------------
(* Properties *)

Pos(v) == {i \in 1..Len(committed) : committed[i] = v}

\* A 200 for a PUT whose request has fully finished means the title was committed.
AckedPutIsDurable ==
  \A c \in Clients :
    (sent[Put(c)] /\ status[Put(c)] = 200 /\ closed[Put(c)]) => Pos(c) # {}

\* After a 200 for its PUT, a client's GET returns its own title or one committed later.
ReadYourWrites ==
  \A c \in Clients :
    cl[c] = "getDone" => \E i \in Pos(c), j \in Pos(got[c]) : j >= i

TypeOK ==
  /\ lock \in Reqs \union {NoOne}
  /\ pending \subseteq Reqs
  /\ \A r \in Reqs : status[r] \in {0, 200, 500}
=============================================================================
