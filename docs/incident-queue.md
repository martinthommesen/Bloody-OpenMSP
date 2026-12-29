# Rehearse one incident queue

Can you account for every incident before switching tools? Try the [synthetic export](../tests/incidents/queue.json) for company `north` and queue `desk`. It maps group `front` to Acme’s Help desk team. The first run should preview two incidents. The second deliberately drops a row.

This is a local, read-only exercise. Use generated identifiers only. Keep real exports, personal details, messages, file contents and credentials out of the request. OpenMSP contacts no source system. A clean report cannot activate a queue, import work or upgrade a store.

## Try it in a disposable store

[Build the CLI](../README.md#build) and run this block from the checkout root in Bash with `jq`. Local `call` runs as the owner. Only the setup commands create records, one company and one team. The subshell keeps your existing database settings separate and removes the temporary store on exit.

```bash
(
  set -euo pipefail
  umask 077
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
| `manifest` | Use format `synthetic-incident-queue-v1`. Name one source, company and queue. Set `expected_count` from a separate inventory of 1–128 incidents. List each `source_id` once in `records`. Supply `history_ids` and `attachment_ids` for each, even when empty (`[]`). Each list can contain up to 32 IDs. Each ID must be unique within its evidence type across the inventory. |
| `mapping` | Repeat that company and queue and set `tenant_id` to the selected organization. Map each `group_id` to one current `team_slug` there, at most 128 mappings. The command checks them again on every run. |
| `control_totals` | Provide independent numeric counts for `incidents`, `history` and `attachments`. Use a separate tally prepared before making the CSV. Counting lines in the delivered file would hide a partial export. |
| `csv` | Supply UTF-8 text with the exact header below and up to 128 data rows. The maximum is 64 KiB, 1,024 bytes per field and 256 KiB for the normalized request. A header alone reports the whole inventory missing. |

```csv
company,queue,source_id,number,state,opened_at,updated_at,priority,group_id,history_ids,attachment_ids
north,desk,r1,INC0001,waiting,2021-06-01T09:00:00+02:00,2021-06-01T08:30:00Z,1,front,h1|h2,f1
north,desk,r2,INC0002,closed,2020-12-31T23:00:00Z,2021-01-01T00:00:00Z,3,front,,
```

Use 1–64 lowercase ASCII letters, digits or internal hyphens for codes and IDs. Incident numbers also allow uppercase ASCII letters. The preview preserves their spelling and treats `INC0001` and `inc0001` as duplicates. Use `open`, `waiting`, `resolved` or `closed`, priority 1–5 and whole-second RFC 3339 timestamps from 1970 onward. The update cannot precede opening. Separate evidence IDs with `|` and leave a cell empty for none. Only IDs are compared. The report cannot verify the original messages, file bytes or the accuracy of the source inventory.

In a copy of the fixture, change the priority of `r2` from `3` to `9`. Preview it and look for `source_id` `r2` and `reason` `priority` in `preview.held`. Move that record immediately below the header and repeat. Its row changes from 2 to 1. Its ID and remedy stay the same.

Restore the fixture and replace `r2` with `r1` **only in the CSV**. Both holds identify `r1`. Use the row numbers to find both copies. No copy of a repeated ID or incident number wins, and `r2` is still missing. Restore the original CSV and retry to recover the two mappings.

For more examples, run `blood test tests/incidents/held_sources.blood tests/state/incidents/held_sources.blood tests/incidents/queue.blood tests/state/incident_queue.blood --engine native` and see the [verification limits](verification/service-desk.md#investigate-incidents-and-page-responders).
