# Check a local commit outcome

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Exercise the internal local commit boundary in [the database adapter](../../adapters/database/transactions.blood) and [store initialization](../../adapters/database/initialize.blood) on disposable v25 stores.

```sh
blood test tests/store_audit/command_commit.blood
blood test tests/state/command_commit.blood --engine native
```

## Gateway reply boundary

The [finite model](../../tests/state/gateway_replies.blood) uses the production JSON counter, reply guard, SQLite transaction and replay checks with simulated time, entropy and disk. It scales the byte cap to a small ticket, then varies the description or the cap by one byte. It reconstructs the three reachable outcomes and tries four actions from each. A `Proved` verdict must include all 3 states and 12 transitions.

The [native trials](../../tests/transport/reply.blood) use disposable stores, a local TLS peer and a ticket description containing multibyte text, quotes, a backslash and a newline. The requests fit within the request cap. These are encoded response body lengths, not character counts:

| Candidate reply | Publication point and caller result | On reconnect |
| --- | --- | --- |
| 4,194,305 bytes | Before partition writes: 422 `reply_too_large`, diagnostic below 256 bytes | Same snapshot, no new ticket, receipt, journal entry or delivery |
| 4,194,304 bytes | Same key, one padding byte removed: `COMMIT` then 200, all bytes received | One ticket, one receipt, two new journal entries and one delivery. Replaying returns the saved result without changing the snapshot. |
| Small reply lost after publication | Fail the first response write after the application returns 200. The remote CLI reports `503 commit_unknown`. | One ticket, receipt and delivery. The original request recovers the same ticket; changed input with that key gets 409. Neither changes the snapshot. |

Separate [plaintext probes](../../tests/transport/plaintext.blood) inspect live, nonempty storage after the volatile wipe and before release, including growth, cancellation, limit refusal and interrupted output. [Framing checks](../../tests/transport/framing.blood) exercise split chunks, `100 Continue`, route limits, one-request close, `HEAD` and oversized fallback replies. [Startup checks](../../tests/transport/startup.blood) remove capacity before binding, after two forks and after all four forks, exercise inline execution, then rebind and exchange a real request. The [paired listener check](../../tests/transport/paired_startup.blood) verifies combined capacity and one release of the listener root. These are bounded native observations, not proofs of OS scheduling, thread creation, library-owned memory erasure or interruption of an active commit. The [TMF limit checks](../../tests/tmf/limits.blood) cover oversized detail and list reads, cached `304` and reduced-field responses, no-op edits and both saved patch replay paths. The [reply checks](../../tests/transport/reply.blood) also verify ambiguous CLI and edge replies stop a write instead of retrying it.

## Finish a transaction

`transact` and `run_command` end a write through `finish_commit`. A successful `COMMIT` returns the command result. If SQLite reports an error, the adapter refuses only when rollback is established: the connection is not poisoned, `ROLLBACK` succeeds, and the connection is no longer in a transaction. Only then can the original error be classified. `bsqlite.Error.Busy` remains `503 store_busy` because the transaction was discarded; other definite refusals retain the existing `500 internal` mapping.

Any other COMMIT result is uncertain. This includes an I/O, full, corruption or other error after SQLite may have published the transaction, a poisoned connection, a failed rollback, or a connection that still has an open transaction after rollback. `run_command` returns:

```json
{"status":503,"code":"commit_unknown","message":"local commit outcome unknown; stop writers and inspect the store with the original key before any keyed retry; reconcile no_receipt commands and external effects without repeating them"}
```

The adapter never retries a command or its COMMIT, matching the [local execution model](../architecture.md#from-caller-to-commit). `store_busy` before the transaction starts remains unchanged: opening the store may back off and report `503 store_busy` without executing a command or publishing a commit. Only a confirmed pre-publication COMMIT refusal reuses the `store_busy` response.

`create_store` routes its final commit through the same `finish_commit` boundary. A successful `COMMIT` completes initialization. A confirmed rollback propagates the original database error and retains the existing initialization conflict refusal; `require_unused_store` still refuses an existing file or SQLite sidecar before opening the writer and again after `BEGIN IMMEDIATE`. An uncertain initialization returns:

```json
{"status":503,"code":"commit_unknown","message":"store initialization outcome unknown; stop writers, preserve the selected file and check read-only status with the original key; do not delete the file or automatically repeat init-store"}
```

The initialization path never deletes the selected file or retries creation. Its guidance is separate from command retry guidance because there is no saved receipt or idempotency key for `init-store`.

A read-only command keeps ordinary read-close semantics. It releases its snapshot before evaluating the command against the loaded records, never enters the write commit boundary and never reports `commit_unknown` for a read.

## Reconcile an uncertain outcome

Stop writers and preserve the store before inspecting it with the original key. `verify-store` and [store recovery](../store-recovery.md) describe the read-only inspection path. Confirm the store identity and whether the command committed before considering any retry. Provider directory replacement and epoch rules are outside this local boundary and unchanged by this slice.

After an uncertain `init-store`, stop writers, preserve the selected file and any sidecars, and run read-only `status` with the original key. Do not delete the file and do not automatically repeat `init-store`. If `status` reports the store ready, continue with that initialized store; if it fails, preserve the file and investigate the selected directory and volume. There is no automatic recourse for an unknown initialization result.

For a keyed command, a matching retry after a confirmed commit passes current authorization and returns the saved result without another write, receipt, delivery or external effect. Reuse the original request and key; a changed body under that key returns `409`. Never automatically retry a write after `commit_unknown` and never change the key to bypass a storage error or repeat an uncertain outcome. If inspection shows the command did not commit, the unchanged request may be retried with its original key subject to current authorization. The original key is useful only when a receipt exists.

Commands without a saved receipt (`no_receipt`, or any `replay`/`omit_secret` write sent without an `idempotency_key`) have no saved reply to recover. Inspect the lease, delivery, action or record state directly. External effects require independent reconciliation and must not be repeated automatically; blindly repeating an unkeyed write can duplicate its effect. The [worker guide](../worker.md#wait-for-other-writers) describes the persistent worker's `store_busy` retry and why an unconfirmed claim is never dispatched or repeated.

## Isolated test faults and unsupported paths

Production code has no commit probe type, switch or path-mutating test helper. The native tests inject commit-boundary faults only through isolated test layers and wrappers. The test `CommitFaultFs` layer intercepts `stat` for the armed store path and returns `NotFound` once, so bsqlite's real COMMIT precheck observes a missing main name and refuses with `Busy` before sealing; the transaction is then rolled back by production `finish_commit` and no store path is renamed, written or removed. A test-only wrapper stages the command through the production transaction helpers and arms that one-shot effect immediately before `finish_commit`. Another test-only wrapper performs a real `run_command` publication and then discards its acknowledgement, returning the production `commit_unknown` guidance; it does not change production code.

The native poison scenarios use the same offline `std.sys.Fs` test provider to fail a real directory-drain operation before or after publication. A pre-publication failure leaves the armed journal for fresh-open recovery and publishes nothing; a post-publication failure poisons the connection while the committed records and receipt remain visible after a fresh open. Store initialization uses the same provider: the pre-publication fault leaves an empty selected file and armed genesis journal that read-only `status` and `verify-store` cannot authenticate; the post-publication fault leaves one initialized empty provider directory that reopens cleanly. The failed-ROLLBACK and still-open-transaction branches remain conservative mappings; pinned bsqlite performs ROLLBACK without durable I/O, so the native provider does not force those branches directly.

Edge control accepts a structured `503` body up to 16 KiB with a matching `Fault` status. `commit_unknown` keeps its canonical reconciliation message. A persistent edge worker resends the exact control request on `store_busy`. It also recognizes the gateway admission message with `Retry-After: 1` on `429` or `503`, and waits one second before resending. A refused completion keeps its original observation and lease. Other `503` bodies stop the loop without echoing response text. The workspace failure page renders `commit_unknown` guidance. SCIM, TMF, gateway RPC and CLI error paths preserve the structured fault status and guidance.

The boundary covers command transactions in `transact` and `run_command` and final store initialization in `create_store`. Read-only snapshot verification in [verification.blood](../../adapters/database/verification.blood) commits a read snapshot directly and does not write records. Separate source-verification and PostgreSQL qualification slices are not covered here; this page makes no claim about them. Provider directory replacement and epoch rules are outside this local boundary.

## Evidence

The native scenarios in [command_commit.blood](../../tests/store_audit/command_commit.blood) use the real v25 writer on disposable stores, including `incident_storage_fixture`; the read-only scenario initializes its own disposable store and creates a tenant. They check:

- A real pre-publication database refusal returns `503 store_busy`, leaves the encrypted bytes, receipt pages, journal, work, delivery and another company unchanged, and leaves the original key available for a real retry.
- A lost reply after a real `COMMIT` returns `503 commit_unknown` with inspection guidance. A fresh open sees the complete resolved work, one receipt page, journal entries and the new delivery. The same key returns the saved result after current authorization without another write, receipt or delivery; the changed body returns `409`; the unrelated company and original rows remain unchanged.
- A `no_receipt` `ClaimDelivery` lost reply returns the same uncertain result without creating a receipt, while the real claim remains durable. Repeating the claim while it is leased returns idle and cannot create another attempt.
- A real pre-publication directory-drain failure poisons the connection, returns `503 commit_unknown`, recovers the old state from the armed journal on a fresh open and allows one successful retry of the unchanged request.
- A real post-publication directory-drain failure returns `503 commit_unknown` but retains the complete committed result. Replaying the key returns the saved result without another effect; a changed body returns `409`.
- Read-only `ListTeams` calls still return ordinary results and leave the store unchanged.
- A pre-publication `init-store` directory-drain fault returns `503 commit_unknown` with initialization-specific guidance. The selected empty file is preserved, read-only `status` and `verify-store` refuse it, another `init-store` returns the existing-file conflict without changing the file, and an unrelated initialized store is unchanged.
- A post-publication `init-store` directory-drain fault returns the same uncertain guidance. Read-only `status` and `verify-store` authenticate one empty initialized store, a second `init-store` returns the existing-file conflict without changing the store, and an unrelated initialized store is unchanged.
- The [edge scenarios](../../tests/edge/regression.blood) compare completion fingerprints across a busy store and two admission refusals. The persistent worker sends one provider call and saves its receipt. One-shot operation stops at the first refusal. A separate persistent cycle injects a post-publication commit fault and checks one provider call, one report attempt and immediate stop with reconciliation guidance.
- A public workspace form submit injects a real post-publication commit fault and proves the `503` HTML shows `Commit outcome unknown` and canonical reconciliation text without a “try again later” invitation, one persisted receipt, and same-key replay without a duplicate write.

The finite store initialization model in [command_commit.blood](../../tests/state/command_commit.blood) binds the production `initialize_store`, `store_status`, `inspect_store` and `CommitFaultFs` directory-drain faults across four reachable states (absent, published, preserved blocked file and preexisting file) and sixteen transitions: clean creation, pre-publication fault, post-publication fault and preexisting-file refusal from each state. Its invariant checks clean one-shot publication, preserved pre-publication uncertainty and refusal of a second creation, post-publication uncertainty with one authenticating initialized store and refusal of a second creation, unchanged existing files on refusal, unchanged unrelated stores and the exact initialization `commit_unknown` guidance without automatic repetition advice. Its limits are the disposable simulated volume, synthetic directory-drain faults before and after publication, and a preexisting regular file; the native readiness scenarios cover missing volumes and SQLite sidecar refusals.

The finite command model in [command_commit.blood](../../tests/state/command_commit.blood) binds the production transaction helpers through the isolated test wrappers for before-publication refusal and lost reply, the real `run_command` path for clean, poisoned before- and after-publication failures, wrong-receipt and read-only actions, keyed `UpsertTeam` outcomes, the no-receipt `ClaimDelivery` path and read-only `ListTeams`; it pins the exact `UpsertTeam` and `ClaimDelivery` route metadata, and the native scenario pins `TransitionWorkItem` and `ClaimDelivery`. It has two reachable durable states (uncommitted and committed) and sixteen transitions: clean, real before-publication refusal, lost reply, poisoned pre-publication failure, poisoned post-publication failure, changed-body wrong receipt, no-receipt lost reply/repeat and read-only calls from each state. Its invariant checks the exact `store_busy` refusal, unchanged state on confirmed rollback, zero teams after rollback from the uncommitted state, `commit_unknown` guidance without blind retry advice, old-receipt replay without duplicate effects, one retained receipt and team on a real commit, one retained receipt and team after a post-publication fault with replay without duplicate effects, and one durable claim with no receipt or repeated attempt on a lost no-receipt claim.

The finite models in [command_observers.blood](../../tests/state/command_observers.blood) check `edge_control_fault`, `edge_retryable` and `retry_edge_request` across 17 reply cases (17 states, 289 edges) and `failure_page` across 7 fault cases (7 states, 49 edges). They cover representative status, body and delay combinations, the 16 KiB fault-body cap and page rendering. They exclude real TLS transport, arbitrary JSON depth or size, concurrent workers, external provider effects and the separate read-only snapshot verification commit.
