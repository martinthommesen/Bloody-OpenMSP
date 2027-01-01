# Run a queue beside the original desk

This is an **offline** exercise for one company administrator, one exact site and a fixed list of synthetic incidents. The source writer and its disconnected delivery queue live in the same encrypted disposable store as the imported tickets. No process contacts ServiceNow, signs in to another system, disables a remote writer or sends a notification. Keep the incumbent in charge outside this exercise.

## Find the current writer

Open **Work queue → Imported incidents** in the company that received the import. Enter `lab/north/desk/r1` in **Source reference** and choose **Find incident**. Use the source, company, queue and incident ID from the original import. A ticket number alone can refer to different incidents.

| Result | Next step |
| --- | --- |
| Edit at the original desk | Use the reference there. Keep the local copy read-only. |
| Edits paused | Wait for the transfer or cancellation. Look up the reference again before editing. |
| Open ticket | Check the incident number and follow the link. Returning to the lookup checks the writer again. |

An administrator can follow **Queue reconciliation** from a matching incident or enter `lab/north/desk` under **Queue reference** and choose **Check queue**. A queue can have a new batch staged while the previous confirmed transfer still determines who can write. After a rollback the old local link stops working. Confirm the return on the queue page.

The last reconciliation records the most recent source copy applied locally. A later cutover can change the writer without changing this time. During a parallel run, compare the delivered and recorded update numbers, local edits awaiting reconciliation and unresolved items. A competing export or a changed site or team can require review even with zero lag. These pages only read the local store.

The local database owner can also check a reference with [the local owner command](runtime.md). Operators should use their own workspace sessions.

```sh
./openmsp call ResolveIncidentLink '{"tenant_id":"acme","source_link":"lab/north/desk/r1"}'
```

Read `incident.writer` and `write_at`. `source` points to the old desk. `openmsp` gives the canonical local work ID for [GetWorkItem](reference/workspace.md#getworkitem). `frozen` means **stop editing**; there is no write target. Never decide from a saved command reply, display number or clock.

## Checkpoint and transfer

1. [Confirm the import](incident-queue.md#transfer-a-synthetic-queue) but **do not roll it back**. Confirmation made OpenMSP the writer. Compare [GetIncidentQueueImport](reference/workspace.md#getincidentqueueimport) with the original copies: source IDs and revisions, history, file bytes and local IDs. An incomplete restage is not a new cutover. Finish reconciliation before pairing.
2. Use [ResumeIncidentQueueSource](reference/workspace.md#resumeincidentqueuesource) to hand the unchanged queue back to the source, keeping local tickets read-only. The import has no site assertion. Declare the active site ID, current version and the exact ordered list of source IDs separately. Even suspending and reactivating the same site in one second invalidates its old revision. [Review a changed site or team](#return-after-a-site-or-team-revision) before handing back an unchanged transfer. Do not substitute another site, team or incident membership or reimport over the run.
3. With delivery offline, [record](reference/workspace.md#recordincidentqueueupdate) one complete reviewed export per source position. Retain the independent original for each. Positions start at 1 and are consecutive across the queue. Advance one incident revision by one per position; keep the number and opening date fixed, and only append evidence. Equal update times are fine. Each export is limited to 256 KiB. Drain before exceeding eight pending exports or 1 MiB combined. Recording reserves the additional files against the [company limits](attachments.md#space-for-uploads). If other work or pending exports leave too little space, a refusal consumes no position. Keep the source writable, check the export, free space where authorized and retry the same position. A single queue with more than 512 files cannot fit. Delivery still needs room in the encrypted store. Run [upload cleanup](reference/workspace.md#tick) if expired declarations block a reservation or delivery. The ledger holds at most 128 updates; finish the exercise within that bound.
4. [Deliver](reference/workspace.md#deliverincidentqueueupdate) `run.confirmed + 1` with its recorded digest. The work change, archived history and file bindings commit with the confirmation. A gap leaves later exports pending. After interruption reread the queue. Compare `run.last_reconciled`, `bindings`, `run.source_position` and `run.lag` (undelivered positions). Replaying confirmed positions never appends timeline replies, restarts SLA clocks or queues callbacks.
5. If `run.conflict` appears, compare the proposed IDs, revisions, fields and digest with the accepted export. Leave the queue on hold if unsure. [Reject the competing edit](reference/workspace.md#resolveincidentqueueconflict) only with a reason and its exact position and digest. That does not apply it. Record a correction at the **next** position if needed.
6. [Freeze](reference/workspace.md#freezeincidentqueue) the last source position, drain through it, then [transfer](reference/workspace.md#transferincidentqueue) with the full final export. Verify `run.unresolved` and `lag` are zero. Compare `active.transferred` with the source totals, the original `run.origin.cutover_seq` with the new `active.cutover_seq`, and `run.frozen` and `run.transferred` for actors, journal boundaries and dates. Read `writer` to see current authority.
7. To return, use **ResumeIncidentQueueSource** again with the **new** cutover and verified copy. Local changes (including a reply or file removal without a ticket version change) hold the transfer. `run.local_edits` shows the last actor, operation and journal position per affected ticket. `lag` now counts local ticket changes, one per affected ticket per command. `unresolved` counts affected tickets, any competing export, a stale site and a changed team mapping. Keep OpenMSP authoritative and preserve the store and originals. This drill does not export subsequent edits back to a real desk. Never restore a stale copy to clear the hold.

The source position orders edits, the per-incident revision detects a competing change, and the site revision scopes the whole run. None can be replaced by a timestamp. Work and child writes are checked before notification fan-out in the same transaction, including writes through an alternate command. Changes in another queue neither freeze this one nor authorize a return. The [tenant cache cursor](sync.md) is a different protocol.

## Recover a frozen or stalled source

While the source owns the queue or is frozen, each mapped team must keep its slug and identity. This includes standby groups without an assigned ticket. A display name or membership change requires a fresh review. Removing a directory group still removes its memberships and grants. The empty team remains available for reconciliation.

If the source cannot finish a freeze, keep the local tickets read-only. An administrator can cancel the freeze even with pending deliveries. An administrator can also recheck a queue still owned by the source after the site or a mapped team changes revision.

1. Read the queue again. Retain the **last recorded** full source export, including any undelivered changes. Check the desk can resume at `run.source_position`. Do not use an earlier confirmed copy when `lag` is positive.
2. Check the same site is active. Compare its current version and the group and team identities with the earlier review. Run [ReviewIncidentQueueImport](reference/workspace.md#reviewincidentqueueimport) on that exact export. If the desk, membership, original team IDs or contents differ, stop. Never clear the backlog to make the figures agree.
3. Call [ResumeIncidentQueueSource](reference/workspace.md#resumeincidentqueuesource) with the usual controls, the current site version and new reviewed `selection_digest`. Also supply `position` from `run.source_position`, `prior_digest` from `run.head_digest`, and a one-line `reason`. Use a new key. Reuse it only for an exact retry.
4. Verify `writer` is `source`. Check `run.recovered` for the actor, time, journal boundary, prior versions and decision. The recovery itself does not deliver a change or dismiss a conflict. Resolve any conflict before continuing. Drain from `confirmed + 1` with each original delivery digest. A later freeze uses the **current** `run.head_digest`, which can change after team review.

Once OpenMSP owns the queue, cancellation is unavailable. For an unchanged site and team mapping, use the ordinary return in step 7.

## Return after a site or team revision

A team’s display name can change between import confirmation and first pairing. An enrolled site might also be suspended and reactivated while OpenMSP owns the queue. In either case, an old review cannot authorize the return.

1. Read **GetIncidentQueueImport**. Check that OpenMSP is the writer, the original desk has the exact export from the active cutover and every source position is confirmed. For an enrolled queue, check `run.local_edits` and any `run.conflict`. Before first pairing, compare each bound ticket, its timeline and its files with the confirmed import. A team edit alone makes `unchanged_since_import` false. Stop on any ticket change, missing file or conflict. Keep both copies until reconciled.
2. Check the current active site and incident list. Review the identical original export with **ReviewIncidentQueueImport**. Compare every source group and team ID, including standby groups, with the cutover. Keep every team slug in the original mapping. Recreating a team with the same name or changing the export to match a new slug cannot restore the original binding.
3. Use the [ordinary return fields](reference/workspace.md#resumeincidentqueuesource) with the current site version and the new review’s `selection_digest`. Add `handback_digest` from `active.selection_digest` and a short `reason`. A site-only change can leave both digests equal. Use a new key and omit `prior_digest` and `position`. A first pairing can review a team change only, since the initial import recorded no site.
4. Read the queue again. Verify `writer` is `source`, the same IDs remain bound and `run.lag` and `run.unresolved` are zero. Inspect `run.handback` for the actor, cutover, confirmed position, previous versions and reason. A later freeze uses the refreshed `run.head_digest`.

A refusal leaves the writer unchanged. Reread the writer and current revisions before deciding whether to retry. Neither a new review nor a reason can waive a local reply or an attachment change.

## Rehearse a restart

Build `./openmsp`, then run this Bash block with `jq` at the checkout root. Each CLI call reopens the disposable v25 store. No worker runs. The registered `.test` destination makes pending effects countable without sending anything. The two source updates share a second; the first is confirmed before the process exits. Redelivering 2 then 1 must leave revisions 3 and 1, no pending callbacks and the same local IDs. A new local edit must leave one pending callback and prevent return.

```bash
(
  set -euo pipefail
  umask 077
  tmp=$(mktemp -d)
  trap 'rm -rf -- "$tmp"' EXIT
  export OPENMSP_DB="$tmp/run.db"
  OPENMSP_SECRET=$(./openmsp generate-key)
  export OPENMSP_SECRET
  ./openmsp init-store >/dev/null
  call() { ./openmsp call "$1" - <<< "$2"; }
  call CreateTenant '{"slug":"acme","display_name":"Acme"}' >/dev/null
  call UpsertTeam '{"tenant_id":"acme","slug":"helpdesk","display_name":"Help desk"}' >/dev/null
  site=$(call RegisterSite '{"tenant_id":"acme","code":"north","name":"North","idempotency_key":"site"}' | jq -c .site)
  call RegisterHubSubscription '{"tenant_id":"acme","tmf_api_code":"TMF621","callback_url":"https://receiver.example.test/receive"}' >/dev/null
  input=$(jq -c . tests/incidents/import.json)
  read_queue() { call GetIncidentQueueImport '{"tenant_id":"acme","queue_id":"lab/north/desk"}' | jq -ce .queue; }
  review() { call ReviewIncidentQueueImport "$1" | jq -ce '.review | select(.reconciled) | {queue_id,selection_digest}'; }
  original=$(review "$input")
  call StageIncidentQueueImport "$(jq -c --argjson r "$original" '.+$r+{expected_version:0,idempotency_key:"stage"}' <<< "$input")" >/dev/null
  call ConfirmIncidentQueueImport "$(jq -c --argjson r "$original" '.+$r+{expected_version:1,idempotency_key:"confirm",source_frozen:true}' <<< "$input")" >/dev/null
  status() {
    read_queue | jq -c '{writer,confirmed:.run.confirmed,lag:.run.lag,unresolved:.run.unresolved,
      bindings:[.bindings[]|[.source.source_id,.source.revision,.work_item_id]]}'
    call ListWebhookDeliveries '{"tenant_id":"acme"}' | jq -c '[.deliveries[].status]'
  }
  change_queue() {
    local control
    control=$(read_queue | jq -c --arg key "$2" --argjson site "$site" \
      '{tenant_id,queue_id:.id,expected_version:.version,cutover_seq:.active.cutover_seq,
        site_id:$site.id,site_version:$site.version,idempotency_key:$key}')
    call "$1" "$(jq -c --argjson c "$control" '.+$c' <<< "$3")" >/dev/null || return 1
    status
  }
  resume() {
    change_queue ResumeIncidentQueueSource "$1" "$(jq -c --argjson r "$(review "$2")" \
      '.+$r+{source_ready:true,source_ids:["r1","r2"]}' <<< "$2")"
  }
  resume begin "$input"
  for n in 1 2; do
    latest=$(jq -c --argjson r "$((n+1))" '.content[0].revision=$r |
      .csv |= sub("08:30:00Z,1";"08:31:00Z,\($r)")' <<< "$input")
    change_queue RecordIncidentQueueUpdate "record-$n" "$(jq -c --argjson r "$(review "$latest")" \
      --argjson n "$n" '.+$r+{position:$n}' <<< "$latest")"
  done
  position() { read_queue | jq -ce --argjson n "$1" '.run.updates[$n-1] | {position,selection_digest}'; }
  change_queue DeliverIncidentQueueUpdate first "$(position 1)"
  change_queue FreezeIncidentQueue stop "$(position 2)"
  change_queue DeliverIncidentQueueUpdate second "$(position 2)"
  change_queue DeliverIncidentQueueUpdate duplicate "$(position 1)"
  change_queue TransferIncidentQueue transfer "$(jq -c --argjson p "$(position 2)" '.+$p' <<< "$latest")"
  call ResolveIncidentLink '{"tenant_id":"acme","source_link":"lab/north/desk/r1"}' | jq -e '.incident.writer=="openmsp"'
  read_queue | jq -e '[.bindings[].source.revision]==[3,1] and .run.lag==0 and .run.unresolved==0'
  call ListWebhookDeliveries '{"tenant_id":"acme"}' | jq -e '.deliveries==[]'
  edit=$(read_queue | jq -c '.bindings[0] | {tenant_id:"acme",work_item_id,expected_version:.work_version,title:"Local diagnosis"}')
  call UpdateWorkItem "$edit" >/dev/null
  status
  if resume return "$latest" 2>"$tmp/hold"; then exit 1; fi
  grep -q 'Keep OpenMSP authoritative' "$tmp/hold"
  read_queue | jq -e '.writer=="openmsp" and .run.lag==1 and .run.unresolved==1'
  call ListWebhookDeliveries '{"tenant_id":"acme"}' | jq -e '(.deliveries|length)==1'
)
```

For the two-ID case, unchanged database bytes, a genuine gap, a competing edit and a neighboring queue that keeps taking updates, see the [native checks and bounds](verification/service-desk.md#investigate-incidents-and-page-responders).
