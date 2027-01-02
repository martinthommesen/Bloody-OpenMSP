# Rehearse one incident queue

Can you account for every incident before switching tools? Try the [synthetic export](../tests/incidents/queue.json) for company `north` and queue `desk`. It maps group `front` to Acme's Help desk team. The first run should preview two incidents. The second deliberately drops a row.

The preview is read-only. Use generated identifiers only. Keep real exports, personal details, messages, file contents and credentials out of the request. OpenMSP contacts no source system. A clean preview cannot activate a queue, import work or upgrade a store. To transfer synthetic content, use the [separate import commands](#transfer-a-synthetic-queue).

## Try it in a disposable store

[Build the CLI](../README.md#build) and run this block from the checkout root in Bash with `jq`. Local `call` runs as the owner. Only the setup commands create records, one company and one team. The subshell keeps your existing database settings separate and removes the temporary store on exit.

```bash
(
  set -euo pipefail
  umask 077
  unset OPENMSP_SECRET_FILE
  store=$(mktemp -d)
  [[ $store == /* ]] || store="$PWD/$store"
  export OPENMSP_DB="$store/queue.db"
  trap 'rm -f "$OPENMSP_DB" && rmdir "$store"' EXIT
  OPENMSP_SECRET=$(./openmsp generate-key)
  export OPENMSP_SECRET
  ./openmsp init-store >/dev/null
  ./openmsp call CreateTenant '{"slug":"acme","display_name":"Acme"}' >/dev/null
  ./openmsp call UpsertTeam '{"tenant_id":"acme","slug":"helpdesk","display_name":"Help desk"}' >/dev/null

  fixture=tests/incidents/queue.json
  ./openmsp call PreviewIncidentQueue - < "$fixture" | jq '.preview'
  jq '.csv |= (split("\n")[:2] | join("\n"))' "$fixture" |
    ./openmsp call PreviewIncidentQueue - | jq '.preview'
  ./openmsp call ListWorkItems '{"tenant_id":"acme"}' | jq '.work_items'
)
```

Look for `reconciled: true` first, then `false` with `r2` in `reconciliation.missing_source_ids`. The last command prints `[]`. **Activation stays blocked on both runs.** Neither run starts an SLA timer, queues a notification or runs a workflow.

## Read the report

- **Accepted** lists provisional mappings in source ID order. For example, `preview/acme/lab/north/desk/r1` identifies the same source record even if you reorder the CSV. Check its original number, dates, state, priority and proposed team. A preview ID is never a ticket key. Source dates do not set native creation times or deadlines.
- **Held** gives the first problem (`reason`) and the fix (`action`). Match each hold to the inventory by `source_id`, even after the rows move. If the ID is blank, malformed or absent from the manifest, the report omits it. Use `row` to locate the record in this CSV, counting from 1 after the header. A `missing_id` hold with a known ID means the incident number needs attention.
- **Excluded** counts rows from other companies or queues. Their details stay out of the report. They cannot supply missing IDs or cause duplicate matches.
- **Reconciliation** compares the manifest inventory, the separate control totals and the distinct nonempty IDs observed in scope. Each counts incidents, history entries and attachments separately. The blockers name each count that differs. Compare `rows_read` with accepted plus held plus excluded. Count missing IDs separately because those records are absent from the export. A held ID can be present even though it has no accepted mapping.

If the independent count exceeds the manifest, `unlisted_incidents` gives the additional number to investigate. The summary includes those and the known IDs missing from the export. Matching totals alone cannot detect swapped or repeated evidence. Review each hold and the blockers even if the CLI exits successfully.

Bad CSV structure or an invalid manifest stops the whole request. For a message about CSV data row 2, check the second incident after the header. For a manifest error, compare the listed fields with the fixture. A record with no history still needs `"history_ids": []`.

## Prepare another synthetic case

Keep the [fixture](../tests/incidents/queue.json) as the template. The [command](reference/workspace.md#previewincidentqueue) requires the owner or a company administrator, the explicit `tenant_id` and four inputs.

| Input | What to supply |
| --- | --- |
| `manifest` | Use format `synthetic-incident-queue-v1`. Name one source, company and queue. Set `expected_count` from a separate inventory of 1 to 128 incidents. List each `source_id` once in `records`. Supply `history_ids` and `attachment_ids` for each, even when empty (`[]`). Each list can contain up to 32 IDs. Each ID must be unique within its evidence type across the inventory. |
| `mapping` | Repeat that company and queue and set `tenant_id` to the selected organization. Map each `group_id` to one current `team_slug` there, at most 128 mappings. The command checks them again on every run. |
| `control_totals` | Provide independent numeric counts for `incidents`, `history` and `attachments`. Use a separate tally prepared before making the CSV. Counting lines in the delivered file would hide a partial export. |
| `csv` | Supply UTF-8 text with the exact header below and up to 128 data rows. The maximum is 64 KiB, 1,024 bytes per field and 256 KiB for the normalized request. A header alone reports the whole inventory missing. |

```csv
company,queue,source_id,number,state,opened_at,updated_at,priority,group_id,history_ids,attachment_ids
north,desk,r1,INC0001,waiting,2021-06-01T09:00:00+02:00,2021-06-01T08:30:00Z,1,front,h1|h2,f1
north,desk,r2,INC0002,closed,2020-12-31T23:00:00Z,2021-01-01T00:00:00Z,3,front,,
```

Use 1 to 64 lowercase ASCII letters, digits or internal hyphens for codes and IDs. Incident numbers also allow uppercase ASCII letters. The preview preserves their spelling and treats `INC0001` and `inc0001` as duplicates. Use `open`, `waiting`, `resolved` or `closed`, priority 1 to 5 and whole-second RFC 3339 timestamps from 1970 onward. The update cannot precede opening. Separate evidence IDs with `|` and leave a cell empty for none. Only IDs are compared. The report cannot verify the original messages, file bytes or the accuracy of the source inventory.

In a copy of the fixture, change the priority of `r2` from `3` to `9`. Preview it and look for `source_id` `r2` and `reason` `priority` in `preview.held`. Move that record immediately below the header and repeat. Its row changes from 2 to 1. Its ID and remedy stay the same.

Restore the fixture and replace `r2` with `r1` **only in the CSV**. Both holds identify `r1`. Use the row numbers to find both copies. No copy of a repeated ID or incident number wins, and `r2` is still missing. Restore the original CSV and retry to recover the two mappings.

For more examples, run `blood test tests/incidents/held_sources.blood tests/state/incidents/held_sources.blood tests/incidents/queue.blood tests/state/incident_queue.blood --engine native` and see the [verification limits](verification/service-desk.md#investigate-incidents-and-page-responders).

## Transfer a synthetic queue

Use a new disposable v25 store with no workers or outbound integrations. The [ServiceNow exercise](../tests/incidents/import.json) uses the same inventory as the preview, plus `f2` for `r2`. The original desk remains authoritative until a separate confirmation. Keep the original files and inventory outside OpenMSP. Use the owner or company administrator, specify `tenant_id` on every call, and never use live data.

Supply the preview fields and `content` (up to 256 KiB total after JSON normalization). Each incident needs one `source_id`, a positive integer `revision` from the source and two arrays, even if empty:

- `history`: each `id`, whole-second `occurred_at` within the incident dates, synthetic `body` (1 to 4,096 UTF-8 bytes, no private references) and original `sha256_digest`. Keep entries in source order.
- `files`: each `id`, `filename`, `content_type`, `byte_size`, original `sha256_digest` and standard base64 `data`. Match the original incident's inventory. Use [supported file types](attachments.md) and lowercase hexadecimal SHA-256 values from the original content, not a tally recomputed from the delivered copy.

Review `accepted`, `held`, `excluded`, `reconciliation.missing_source_ids`, `unmatched_content` and `unresolved_groups`. A missing file body, unsupported format, changed digest or missing history holds the incident. Resolve all discrepancies, including control totals, before staging. `archived` counts accepted closed incidents, not additional rows. `waiting` maps to `PENDING` without guessing who owes a reply. Open, resolved and closed map to their corresponding ticket states. Original dates remain in the source record; they never backdate a local clock.

For a repeatable CLI drill, insert the following **inside the disposable subshell above, after the preview checks**. It stages just one row, reads the checkpoint in a fresh process, finishes staging and confirms the complete selection. Stop before confirmation if the original inventory, bytes or frozen source disagree.

```bash
input=tests/incidents/import.json
review=$(./openmsp call ReviewIncidentQueueImport - < "$input" |
  jq -ce '.review | select(.reconciled) | {queue_id,selection_digest}')
select_queue=$(jq -cn --argjson r "$review" '{tenant_id:"acme",queue_id:$r.queue_id}')
submit() {
  jq --argjson review "$review" --argjson controls "$2" \
    '. + $review + $controls' "$input" | ./openmsp call "$1" -
}
submit StageIncidentQueueImport '{"expected_version":0,"idempotency_key":"part-1","batch_size":1}' |
  jq -e '.queue.stage.staged == 1 and (.queue.stage.ready | not)'
./openmsp call GetIncidentQueueImport "$select_queue" | jq '.queue'
submit StageIncidentQueueImport '{"expected_version":1,"idempotency_key":"part-2"}' |
  jq -e '.queue.stage.ready and .queue.stage.staged == 2'
submit ConfirmIncidentQueueImport '{"expected_version":2,"idempotency_key":"freeze-1","source_frozen":true}' |
  jq -e '.queue.active.transferred == {incidents:2,history:2,attachments:2}'
./openmsp call GetIncidentQueueImport "$select_queue" | jq '.queue'
jq -n --argjson r "$review" '$r + {tenant_id:"acme",expected_version:3,
  idempotency_key:"return-1",source_ready:true}' |
  ./openmsp call RollbackIncidentQueueImport - | jq -e '.queue.writer == "source"'
./openmsp call ListWorkItems '{"tenant_id":"acme"}' | jq -e '.work_items == []'
```

Each call uses a new key. Retry a lost reply with the same key and identical input. A receipt describes the original operation, not the current writer. Read [GetIncidentQueueImport](reference/workspace.md#getincidentqueueimport) for the latest version. A new export, even a reordered CSV, requires a fresh review. To discard a partial stage, resubmit the new selection with `restart: true` and the current version.

Staging stores verified content privately in the encrypted company partition. It creates no tickets, timers, notifications or workflows. Confirmation compares the entire staged selection, current team IDs and versions, then publishes all tickets and files in one writer transaction. A [file capacity](attachments.md#space-for-uploads) failure, including on the last file, publishes nothing. Clean up expired upload reservations separately before importing.

## Apply a later export or return the queue

For a later **full** export, repeat review, stage and confirmation using the current version. Use the original source, company, queue and source IDs. Keep each number and opening date fixed, advance the source revision for changes, never move the update time backward and append rather than rewrite prior history or file declarations. An identical incident retains its work version. An updated incident keeps its work ID and previous file IDs. A previously imported incident cannot silently disappear.

Compare `active.transferred` with the three independent control totals. For each `bindings` entry compare `source` (including source ID, revision, history and file declarations) against the original and `work_item_id` against the local ticket. The administrator's source history is **read-only**, not new timeline replies. Tickets and files start as `MSP_INTERNAL`; use [authorized file pages](reference/workspace.md#listattachments) and match each `source.files` entry to the same position in `attachment_ids`. Verify downloaded bytes against the original. For the next exercise retain the queue ID, version, actor, `active.cutover_seq`, selection digest, bindings and original copy.

Before local edits, confirm the original service has the last reconciled copy and use the active digest to return the queue. Rollback deletes only the imported work and file rows, not the database. It keeps the last source archive and audit history. The local safety check is conservative: **any intervening company journal write** outside this import, even unrelated work, blocks further replacement or rollback. Keep the current writer and reconcile separately; never restore over later edits. Read-only checks and exact retries do not advance this boundary.

`source_frozen` and `source_ready` are operator attestations in this offline rehearsal. They cannot disable a remote writer or certify an independent source. To keep the imported tickets and run a synthetic peer alongside them, [start a parallel run](incident-parallel.md) **after confirmation, before rollback or local edits**.
