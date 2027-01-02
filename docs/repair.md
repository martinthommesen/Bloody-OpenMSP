# Rehearse one automated repair

Use a [local build](development.md#build-and-test), Bash and `jq`. This drill uses the [supplier stage](supplier-rollout.md) for site A only. Each invocation is a new process. The exercise clock, actors, worker lease, controller and observations are synthetic. They do not authenticate anyone or configure a live [agent action](actions.md).

## Simulate before approving

Run `./openmsp rehearse-repair` to inspect the plan without writing a file. To keep the simulation across restarts, use a **new** absolute `.repair` filename in a private temporary directory. The file stores plain synthetic data. Never use real observations, secrets or a live store. `simulate` refuses to replace an existing file. Omitting the step reads status.

```sh
dir=$(mktemp -d)
trial="$dir/branch.repair"
./openmsp rehearse-repair "$trial" simulate
```

Check `enabled: false`, zero calls, the trigger, `policy.scope.deliveries`, the expected outcome and stop conditions. The failed primary `sid:device:a-primary` serves `branch-a` with a healthy radio backup. The only permitted change is `standard` to `reserve` on `rev-19`, binding 3, once. Policy 1 expires at second 130, inside the supplier window `[100,160)`. The worker lease expires earlier at 110. The failure sample from second 99 must be less than 15 seconds old.

An independent reviewer approves that single policy. The owner acts as the simulated worker. Check the returned `dispatch` against the current synthetic facts. In this example nothing changed, so use the exact snapshot. Changing the target, profile, revision, observation, binding, policy, approval, remaining budget or lease refuses dispatch. To stop instead, submit `{"actor":"OWNER","at":101,"action":"STOP"}`. There is no resume, budget reset or replacement approval in the same exercise.

## Lose the reply and restart

```sh
approved=$(./openmsp rehearse-repair "$trial" '{"actor":"REVIEWER","at":100,"action":"APPROVE","policy_version":1}')
send=$(jq -c '{actor:"OWNER",at:101,action:"APPLY",dispatch,delivery:"LOST"}' <<<"$approved")
./openmsp rehearse-repair "$trial" "$send"
./openmsp rehearse-repair "$trial"
```

The [worker](../adapters/database/repair.blood) commits the reservation before the simulated call and checks it again under the writer lock. Only the reserving invocation can send. A restart never resumes a reservation, even if the interruption came before the call. In that case the attempt is spent but the supplier has zero calls. Preserve the file and investigate; no record means no confirmation.

If SQLite cannot confirm a commit (`503 commit_unknown`), stop writers and inspect with `./openmsp rehearse-repair "$trial"`. Do not resend: even the result may already be on disk. `503 repair_held` means the reservation committed but the result did not. In either case keep the original exercise for reconciliation. `503 store_busy` means this invocation could not write; check status once the other writer finishes.

Here the controller applied the change and dropped its reply. Expect `reserved_at: 101`, `supplier_calls: 1`, `RECONCILE_EFFECT`, no confirmed revision and no successful recovery. Try the same dispatch in this synthetic drill only: `./openmsp rehearse-repair "$trial" "$send"` must exit nonzero. Read status again. The hold and call count are unchanged. Do not use a missing reply to infer failure or to reverse.

```sh
./openmsp rehearse-repair "$trial" '{"actor":"REVIEWER","at":102,"action":"RECONCILE","reference":"log/a/2"}'
./openmsp rehearse-repair "$trial" - <<'JSON'
{"actor":"PROBE_A","at":103,"action":"OBSERVE","reference":"telemetry/a/3",
 "reading":{"target_uri":"sid:device:a-primary","revision":"rev-19.n","observed_at":103,"signal":"HEALTHY"}}
JSON
```

The reviewer checks the separate controller record. The first command leaves `VERIFY_SERVICE`; the second records `VERIFIED_HEALTHY`. `history` retains the lost reply, reconciliation and independent observation. Only probe A can supply a fresh post-change reading for the confirmed target and revision. Use a reference distinct from the failure, readiness, supplier, readback and earlier probes. The drill accepts up to 16 readings.

## Compare the exercise with expectations

Start each row in a new file. Change `delivery` in the dispatch and use the indicated readings. For an acknowledgement, omit reconciliation. For a second reading, advance both times to 104 and use a new reference.

| Path | Recovery or next action | Attempts | Successes | False recoveries | Reversals | Human interventions |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `STOP` before dispatch | Do not dispatch | 0 | 0 | 0 | 0 | 1 |
| `ACKNOWLEDGED`, `HEALTHY` | Verified healthy | 1 | 1 | 0 | 0 | 0 |
| `ACKNOWLEDGED`, `FAILED` | Investigate unhealthy | 1 | 0 | 0 | 0 | 0 |
| `ACKNOWLEDGED`, `CHECK_TIMEOUT` at 116 | Verify service, no retry | 1 | 0 | 0 | 0 | 0 |
| `ACKNOWLEDGED`, `HEALTHY` then `FAILED` | Withdraw the earlier recovery | 1 | 0 | 1 | 0 | 0 |
| `TIMEOUT` or `LOST`, restart | Reconcile effect, no retry | 1 | 0 | 0 | 0 | 0 |
| `LOST`, reconcile, `HEALTHY` | Verified healthy | 1 | 1 | 0 | 0 | 1 |

`metrics` counts a contradicted recovery once, not a failed first check. Human interventions count recorded stops and reconciliations, not initial approval or outstanding work (`needs_intervention`). Timeout simulates a supplier applying the change but not answering before the deadline; the same hold applies to a lost reply.

For a **verification** timeout instead, acknowledge the change but withhold telemetry. Submit `{"actor":"OWNER","at":116,"action":"CHECK_TIMEOUT"}`. After 15 seconds from confirmation or reconciliation, this marks verification overdue without discarding the confirmed change. Only a new probe taken after that check can clear the outstanding verification.

`site_b_calls` stays zero and `can_continue` stays false. The inverse requires the [separate supplier review](supplier-rollout.md#decide-whether-to-reverse-or-continue) of a confirmed effect; this worker cannot execute it. A recovery here does not invoke [incident settlement](recovery.md), close a case or affect billing. Neither `OPENMSP_DB` nor `OPENMSP_SECRET` is used.

Run `blood test tests/suppliers/repair.blood tests/state/suppliers/repair.blood --engine native` for the [bounded checks and exclusions](verification/actions.md#reach-a-worker-or-supplier).
