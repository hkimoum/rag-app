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
                  \*   "none"     - nowhere
                  \*   "handler"  - inside the repo or service, before return
                  \*   "teardown" - in get_session, after `yield`
  DepScope,       \* scope of Depends(get_session): "request" | "function"
  CommitMayFail   \* can COMMIT fail (lost connection, serialization error)?

ASSUME CommitAt \in {"none", "handler", "teardown"}
ASSUME DepScope \in {"request", "function"}
ASSUME CommitMayFail \in BOOLEAN

NoOne == <<"nobody", "none">>  \* a tuple, so TLC can compare it with request ids
TitleBeforeAnyPut  == "seed"
Undecided == 0
Reqs  == {<<c, k>> : c \in Clients, k \in {"put", "get"}}
Put(c) == <<c, "put">>
Get(c) == <<c, "get">>

VARIABLES
  committed, rowLockHolder, uncommittedPuts,
  opened, worked, sent, closed,
  status, titleReadByGet, clientState, titleReceived

vars == <<committed, rowLockHolder, uncommittedPuts, opened, worked, sent, closed, status, titleReadByGet, clientState, titleReceived>>

LatestCommitted == committed[Len(committed)]

Init ==
  /\ committed = <<TitleBeforeAnyPut>>
  /\ rowLockHolder = NoOne
  /\ uncommittedPuts = {}
  /\ opened = [r \in Reqs |-> FALSE]
  /\ worked = [r \in Reqs |-> FALSE]
  /\ sent   = [r \in Reqs |-> FALSE]
  /\ closed = [r \in Reqs |-> FALSE]
  /\ status = [r \in Reqs |-> Undecided]
  /\ titleReadByGet   = [r \in Reqs |-> TitleBeforeAnyPut]
  /\ clientState  = [c \in Clients |-> "start"]
  /\ titleReceived = [c \in Clients |-> TitleBeforeAnyPut]

----------------------------------------------------------------------------
SendPut(c) ==
  /\ clientState[c] = "start"
  /\ clientState' = [clientState EXCEPT ![c] = "putSent"]
  /\ opened' = [opened EXCEPT ![Put(c)] = TRUE]
  /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts, worked, sent, closed, status, titleReadByGet, titleReceived>>

RecvPut(c) ==
  /\ clientState[c] = "putSent"
  /\ sent[Put(c)]
  /\ clientState' = [clientState EXCEPT ![c] = IF status[Put(c)] = 200 THEN "putOk" ELSE "putFailed"]
  /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts, opened, worked, sent, closed, status, titleReadByGet, titleReceived>>

SendGet(c) ==
  /\ clientState[c] = "putOk"
  /\ clientState' = [clientState EXCEPT ![c] = "getSent"]
  /\ opened' = [opened EXCEPT ![Get(c)] = TRUE]
  /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts, worked, sent, closed, status, titleReadByGet, titleReceived>>

RecvGet(c) ==
  /\ clientState[c] = "getSent"
  /\ sent[Get(c)]
  /\ clientState' = [clientState EXCEPT ![c] = "getDone"]
  /\ titleReceived' = [titleReceived EXCEPT ![c] = titleReadByGet[Get(c)]]
  /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts, opened, worked, sent, closed, status, titleReadByGet>>

----------------------------------------------------------------------------
WorkGet(r) ==
  /\ r[2] = "get" /\ opened[r] /\ ~worked[r]
  /\ worked' = [worked EXCEPT ![r] = TRUE]
  /\ titleReadByGet'   = [titleReadByGet EXCEPT ![r] = LatestCommitted]
  /\ status' = [status EXCEPT ![r] = 200]
  /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts, opened, sent, closed, clientState, titleReceived>>

\* PUT: the UPDATE at flush waits for the row lock (Postgres blocks the second writer).
WorkPut(r) ==
  /\ r[2] = "put" /\ opened[r] /\ ~worked[r]
  /\ rowLockHolder = NoOne
  /\ worked' = [worked EXCEPT ![r] = TRUE]
  /\ IF CommitAt = "handler"
       THEN \/ /\ committed' = Append(committed, r[1])
               /\ status' = [status EXCEPT ![r] = 200]
               /\ UNCHANGED <<rowLockHolder, uncommittedPuts>>
            \/ /\ CommitMayFail
               /\ status' = [status EXCEPT ![r] = 500]
               /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts>>
       ELSE /\ rowLockHolder' = r
            /\ uncommittedPuts' = uncommittedPuts \union {r}
            /\ status' = [status EXCEPT ![r] = 200]
            /\ UNCHANGED committed
  /\ UNCHANGED <<opened, sent, closed, titleReadByGet, clientState, titleReceived>>

Send(r) ==
  /\ worked[r] /\ ~sent[r]
  /\ DepScope = "request" \/ closed[r]
  /\ sent' = [sent EXCEPT ![r] = TRUE]
  /\ UNCHANGED <<committed, rowLockHolder, uncommittedPuts, opened, worked, closed, status, titleReadByGet, clientState, titleReceived>>

Close(r) ==
  /\ worked[r] /\ ~closed[r]
  /\ DepScope = "function" \/ sent[r]
  /\ closed' = [closed EXCEPT ![r] = TRUE]
  /\ IF r \in uncommittedPuts /\ CommitAt = "teardown"
       THEN \/ /\ committed' = Append(committed, r[1])
               /\ UNCHANGED status
            \/ /\ CommitMayFail
               /\ UNCHANGED committed
               \* Exit code raising before the response is sent turns it into a 500.
               /\ status' = IF sent[r] THEN status ELSE [status EXCEPT ![r] = 500]
       ELSE UNCHANGED <<committed, status>>
  /\ uncommittedPuts' = uncommittedPuts \ {r}
  /\ rowLockHolder' = IF rowLockHolder = r THEN NoOne ELSE rowLockHolder
  /\ UNCHANGED <<opened, worked, sent, titleReadByGet, clientState, titleReceived>>

Done ==
  /\ \A c \in Clients : clientState[c] \in {"putFailed", "getDone"}
  /\ \A r \in Reqs : opened[r] => closed[r]

Next ==
  \/ \E c \in Clients : SendPut(c) \/ RecvPut(c) \/ SendGet(c) \/ RecvGet(c)
  \/ \E r \in Reqs : WorkGet(r) \/ WorkPut(r) \/ Send(r) \/ Close(r)
  \/ (Done /\ UNCHANGED vars)

Spec == Init /\ [][Next]_vars

----------------------------------------------------------------------------
Pos(v) == {i \in 1..Len(committed) : committed[i] = v}

AckedPutIsDurable ==
  \A c \in Clients :
    (sent[Put(c)] /\ status[Put(c)] = 200 /\ closed[Put(c)]) => Pos(c) # {}

ReadYourWrites ==
  \A c \in Clients :
    clientState[c] = "getDone" => \E i \in Pos(c), j \in Pos(titleReceived[c]) : j >= i

TypeOK ==
  /\ rowLockHolder \in Reqs \union {NoOne}
  /\ uncommittedPuts \subseteq Reqs
  /\ \A r \in Reqs : status[r] \in {Undecided, 200, 500}
=============================================================================
