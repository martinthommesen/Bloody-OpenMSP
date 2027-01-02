# Recover an incident when a process stops

If the operator loses a reply, recover the original request, not a second resolution. If a worker stops, **lease expiry is not proof that the peer did nothing**. Check the committed send marker before resuming.

This is an opt-in Linux lab. Two native Blood application processes use the same [PostgreSQL incident transaction](../../adapters/database/postgres/incidents.blood). A separate controller sends synthetic requests over pipes, observes the database and acts as the offline peer. Workers are independent processes, not threads of the application. They use the real claim, lease validation, [event dispatch](../../worker/delivery.blood) and completion rules. Only the channel to the peer is replaced. There is no HTTP listener, login service, load balancer, remote integration or production store selector. The shipping CLI, listener and workers still use v25.

## Start a clean run

1. Use an unprivileged Linux x86-64 account with `/proc` mounted. Follow the [private build](record-linux.md#exercise-the-private-database) through the locked package fetches and `pgcheck` build. Use the same private `BLOOD_PKG_CACHE` throughout. Do not supply a store, socket, database credentials or child selectors.
2. Replace the example paths with the two sealed, source-built installations. Run serially from the checkout root, after other Blood tests in this checkout have exited. The private runner verifies its peer, synchronous writes, role, schema and empty target. It starts a fresh cluster with a private Unix socket, no TCP listener and an encrypted synthetic source.

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
    BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
    timeout --kill-after=15s 1350s .agents/skills/bin/pgcheck "$bin" "$(id -un)" incident-failover || exit 1
done
```

3. Record the two private paths. Require exit 0, four `FAILOVER` measurements in order, `FAILOVER_REOPEN replayed=2 accepted=4 duplicates=0 held=1 unchanged=true` and exactly one `PostgreSQL incident failover passed.` receipt. The [runner](../../.agents/skills/guide-setup/postgres_incident.blood) checks one executed, passing, uncached native test in each phase and independent owner counts and ciphertext digests. A normal offline pass or the `incident-64` CI check is not failover evidence.
4. On interruption or a missing receipt, stop the trial. Follow [the private shutdown and identity checks](postgres-runner.md#if-the-runner-is-interrupted). Keep both paths if shutdown or ownership is uncertain. Never reuse a retained cluster or aim a cleanup command at a personal store.

## Fail over and return to service

**Operator.** B first checks the authorized request on a fresh connection. A stages resolution of revision 1 with a public comment and an idempotency key. The [controller](../../tests/postgres/failover_process.blood) checks A's backend state and kills A with `SIGKILL`, requiring signal 9 on the owned child and disappearance of that session. A control message identifies the barrier and provisional delivery IDs; A never returns its application reply.

| Stop | Recovery through B | Required evidence |
| --- | --- | --- |
| Acme, before `COMMIT` | Confirm the interrupted transaction is gone, the inventory is unchanged and the receipt is absent. Submit the same request once. | Exactly the two provisional delivery IDs survive: creation and resolution. The uncommitted edit was not lost committed work. |
| West, after `COMMIT` and before reply | Observe the existing receipt, then reauthorize and replay under the company lock. Do not resubmit to repair a missing receipt. | The committed inventory already changed before the stop. Recovery must leave it byte-for-byte intact. |

In both cases, the same request returns the exact v25 result. Another keyed submission and recovery change nothing. Require revision 2, one timeline entry, one receipt and seven journal entries per company. Compare all three restored owners to the independent v25 fixture. If commit is unknown outside a controlled pre-commit stop, **do not infer rollback from a missing reply or receipt**. Fence the old writer and investigate before resubmission. Return A only after checking current authority and the saved reply. Both A and B serve receipt probes while workers are interrupted and again after takeover.

**Worker.** The [worker exercise](../../tests/postgres/failover_worker.blood) first delivers each creation event, then interrupts each original worker on the corresponding resolution. The peer records the actual idempotency key and payload digest in a separate, exclusively created, synced file per ID outside PostgreSQL. A duplicate or mismatched submission fails the trial. No lease goes to the peer. The two real 60-second leases overlap.

| Stop | Replacement | Required evidence |
| --- | --- | --- |
| Acme, after claim but before dispatch authorization | No early grant. After expiry, claim the same ID under a different actor and lease. | No prior peer entry. Reject the old result without changing any sealed record. Deliver once on attempt 2; retain status 204 and clear the lease. |
| West, after peer acceptance but before acknowledgement | The [committed send marker](../../adapters/database/postgres/incident_delivery.blood) blocks dispatch. After expiry a fresh claim returns `reconciliation_required`. | Reject the expired result, compare the held delivery to the peer entry and refuse another claim after restart. Never manufacture a completion or release the hold on a timer. |

Before any send, commit the exact slot under the company lock. If claim or marker commit is uncertain, do not send. Even a stop between that marker and the first byte can require review. A known 503 can schedule an ordinary retry; no response (status zero) does not clear this marker. On review, keep the affected route paused, compare tenant, subscription, delivery ID, original payload digest, attempt and trusted peer records. Escalate missing or inconsistent evidence. Do not rerun an accepted effect. Resume unrelated safe work only after checking its own authority, lease and evidence. This bounded profile holds one possible send per company. It has **no automatic or manual override to release an uncertain send**. Resolution by an independent operator and a supported settlement path remain outside this lab.

Stop and reopen the database. Require both original responses, four unique peer entries, three delivered jobs and one matching held lease. The owner checks 62 records, including 24 audit entries, two work items at revision 2, two receipts and four delivery revisions (2, 3, 3, 4). The sealed header and records must match across restart. A returning worker may neither redeliver an acknowledged job nor repeat an uncertain one.

## Interpret the measurements

Each monotonic clock starts immediately before signalling the process. `operator_ns` ends at the first matching operator reply. `unavailable_ns` ends at that reply for an app or the replacement's confirmed claim or review decision for a worker. `recovery_ns` includes subsequent state, replay or late-result checks through safe completion or reconciliation handoff. All are elapsed upper bounds in this drill, including controller checks, scheduling and reconnection. A successful operator probe during a worker outage does not establish continuous availability. `lost=0` requires equal committed inventories across the kill; replay, restored history, the peer ledger and the separate post-restart digest must also pass. The strict target is **under 900 seconds per interruption**, not a time limit on human reconciliation. Application timestamps are fixed seven seconds apart for deterministic comparison. Worker deadlines use the host wall clock, not accelerated time.

One local Linux x86-64 run per sealed source, Blood 0.0.23. Times in seconds, rounded to milliseconds. The last column counts committed records missing after the kill, not uncommitted work.

| PostgreSQL | Stop | Operator probe | Interrupted task unavailable | Recovery | Lost |
| --- | --- | ---: | ---: | ---: | ---: |
| 17.12 | Before commit | 0.079 | 0.079 | 0.271 | 0 |
| 17.12 | After commit | 0.091 | 0.091 | 0.294 | 0 |
| 17.12 | Before send | 0.064 | 59.906 | 60.096 | 0 |
| 17.12 | After acceptance | 0.072 | 59.728 | 59.834 | 0 |
| 18.7 | Before commit | 0.142 | 0.142 | 0.346 | 0 |
| 18.7 | After commit | 0.114 | 0.114 | 0.345 | 0 |
| 18.7 | Before send | 0.100 | 59.505 | 59.854 | 0 |
| 18.7 | After acceptance | 0.079 | 59.865 | 60.030 | 0 |

### Proposed availability objective, not a guarantee

Measure the real ingress and worker path for a rolling 30-day UTC window. At one-second resolution there are 2,592,000 intervals. A proposed 99.99% time-based objective allows 259.2 unavailable seconds: at most 259 full failed seconds. For each second require an authenticated synthetic incident request and matching receipt within two seconds, and no eligible synthetic delivery more than 65 seconds overdue. Record failures against the originating probe interval; count every second a delivery stays overdue. Agree those thresholds before observation. Count missed samples, failed checks, duplicate or lost effects and planned maintenance as unavailable; take the union of overlapping bad intervals rather than adding them twice. Monitor reconciliation backlog and data loss separately. A single 15-minute outage would exhaust this budget more than three times over.

Both instances, the peer and the only PostgreSQL primary share one host. The drill does not test host, power, disk, primary or network loss, replicas, split brain, cross-host clock skew, concurrent authority changes, a real provider's deduplication or sustained traffic. A database restart is orderly, not a database crash or promotion. Neither this sample nor a green CI job establishes a recovery guarantee, zero data loss for other faults or an availability percentage.

## Verify without a database

```sh
BLOOD_NO_VERDICT_CACHE=1 blood test tests/state/incident_failover.blood tests/state/record_incident.blood \
  tests/state/page_deadline_correlation.blood tests/state/worker_outcomes.blood \
  tests/worker/leases.blood tests/worker/outcomes.blood tests/incident_storage/v25.blood --engine native
(cd .agents/skills && BLOOD_NO_VERDICT_CACHE=1 blood test guide-setup/postgres_failover_model.blood --engine native)
```

Require nonempty exhaustive `Proved` for the [handoff model](../../tests/state/incident_failover.blood), 13 states and 76 generated edges, and the [incident model](../../tests/state/record_incident.blood), 6 states and 26 edges. The former reconstructs one company, one event, two actors and at most one pre-send replacement. It checks the real application and checkpoint decisions for expiry, marking, acceptance, ambiguity, late and repeated reports, completion and serialized restart. It does not explore a third claim, arbitrary clocks, SQL, OS crashes, encryption or the peer. Separate tests cover the 503 retry and malformed or absent replies. Current page and worker outcomes, including cancellation and deadline rules, remain in their own tests. This incident profile admits no linked page or recovery action; the historical `/13` takeover prototype and separate v25 handoff are not live evidence.
