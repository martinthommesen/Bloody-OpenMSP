# Stop a supplier rollout at the first site

Use a [local build](development.md#build-and-test). `rehearse-supplier` runs two synthetic sites in memory. It does not read a database, use credentials, call a remote supplier or enable a worker. Actors, seconds, observations and controller records are exercise inputs, not authenticated evidence.

To limit a simulated repair to one attempt at A and restart the worker after losing a reply, use the [single-site repair drill](repair.md).

## Preview the decision

Run `./openmsp rehearse-supplier` without arguments. Both sites have zero calls. Check `preview.scope`, `protected_backups`, `conflicts`, `rule`, `reasons` and `reversal` for each site.

- A's `branch-a` has a healthy radio backup. The one standard rule allows `sid:device:a-primary`, `standard` to `reserve`, `rev-19`, binding 3, during seconds 100 through 159. `ELIGIBLE_FOR_PREAUTHORIZATION` is not a dispatch. The owner still has to select the rule for this exact proposal.
- B also serves `warehouse-b` without a backup. It needs `APPROVE` by `REVIEWER`, not the owner. B cannot borrow A's authorization.
- To vary the proposal, copy the complete `preview.scope` into the `scope` of an owner `PREVIEW` step. Add `{"resource_uri":"sid:device:a-radio","window":{"starts_at":150,"ends_at":170}}` to `reservations` to see a conflict. A reservation starting at 160 does not overlap. Missing or expired evidence, an unknown backup reading or a conflict holds the request even for a reviewer. A different target within the site, profile, revision, binding, window or delivery requires independent review.

The drill starts at second 100. Pass an ordered JSON list of up to 32 steps, directly or on stdin with `-`. Each invocation starts fresh: keep the synthetic list and append decisions to replay a longer history. Only `OWNER` can replace the plan with `PREVIEW`. An optional `scope` on `APPLY` represents the current snapshot. Otherwise the drill uses the last plan. It compares the entire snapshot, including evidence and reservations, with the approval and rechecks time before each write.

Each window accepts only `starts_at` and `ends_at`, including in reservations. Syntax errors, duplicate fields and document limits reject the whole input before replay. Otherwise the drill checks one step at a time. The first invalid or refused step exits nonzero with its number, reason and `unchanged` report as of the last accepted step.

## Compare a failure with a missing reply

```sh
./openmsp rehearse-supplier - <<'JSON'
[
  {"site":"A","at":100,"actor":"OWNER","action":"PREAUTHORIZE"},
  {"site":"A","at":101,"actor":"OWNER","action":"APPLY"},
  {"site":"A","at":102,"actor":"PROBE_A","action":"OBSERVE","reference":"monitor/a/1",
   "reading":{"target_uri":"sid:device:a-primary","revision":"rev-19.n","observed_at":102,"signal":"FAILED"}}
]
JSON
```

The supplier acknowledged the change. A's first attempt records `ACKNOWLEDGED`, but `site_a.recovery` is `INVESTIGATE_UNHEALTHY`. A has one call, B has zero and `can_continue` is false. Append `{"site":"B","at":103,"actor":"REVIEWER","action":"APPROVE"}` to check the refusal.

Now remove the observation and add `"drop_reply":true` to `APPLY`. The controller applies the transition but the report shows `LOST` and `RECONCILE_EFFECT`, no confirmation and no B calls. Do not repeat or reverse. Append `{"site":"A","at":102,"actor":"REVIEWER","action":"RECONCILE","reference":"log/a/2"}`. The reviewer checks the simulated supplier record against the approved transition. The lost reply stays visible. `VERIFY_SERVICE` still needs a separate probe observation; reconciliation cannot restart the rollout.

## Decide whether to reverse or continue

For the confirmed unhealthy change, append these two steps instead of requesting B:

```json
[
  {"site":"A","at":103,"actor":"REVIEWER","action":"APPROVE_REVERSAL","reference":"controller/a/3"},
  {"site":"A","at":104,"actor":"OWNER","action":"REVERSE"}
]
```

The reviewer checks the current profile and revision against the original confirmation. The inverse has a new 30-second window. Each attempt points back to its numbered approval. A's second call restores `standard` at `rev-19.n.n`; the original failure remains in `attempts[0].observations`. The new reply is not proof of recovery. Use a new `PROBE_A` observation for that revision. The stop remains in force even after successful restoration.

If readiness has expired or bookings have changed, supply a full `scope` on `APPROVE_REVERSAL`. Keep the binding and deliveries, set `change` to the preview's `reversal`, use the confirmed revision and set the window to start at the review second and end 30 seconds later. Include current reservations. To renew readiness, supply a fresh `evidence_reference`, an `observed_at` after the original dispatch and a new `valid_until`. The reviewer's readback and each probe reading need separate references unused at either site; invisible characters do not make a reference new.

For the positive control, start again with `HEALTHY` instead of `FAILED`. Only the site's own probe (`PROBE_A` or `PROBE_B`) can verify a confirmed revision, using a new reference and a sample after dispatch, no more than 14 seconds old. `can_continue` means the owner can consider B, not that B has been approved. Append B's review at 103 and an owner `APPLY` for B at 104. Expect one call per site. Instead, move A's observation to 159 and B's review to 160: the window has closed and B still has zero calls.

[Run the native checks](verification/actions.md#reach-a-worker-or-supplier) with `blood test tests/suppliers/rollout.blood tests/state/suppliers/rollout.blood --engine native`. This drill grants no authority to [managed changes](managed-changes.md), closes no customer case and does not settle a charge.
