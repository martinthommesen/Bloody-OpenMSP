# Render a ticket from one read snapshot

An operator changes a ticket’s status and adds a file while a requester opens it. If each section opens the store separately, the requester can see the old status beside the activity that changed it. Each read passed its access checks, but the page shows a combination that never existed.

## Decision

Read the ticket, visible activity and files from one snapshot at one observation time. After a stale edit, take a fresh snapshot for the conflict page. Keep permitted draft values in the form without overwriting the newer work.

The [storage adapter](../../adapters/database/ticket_snapshot.blood) reads the clock after acquiring a read-only SQLite transaction, checks that the company is active, loads the provider directory and selected company together, and closes the database before rendering. It carries any [company sign-in](0008-company-sign-in.md) evidence from the session into the snapshot’s command checks. [TicketQueries](../../workspace/commands.blood) shares those records for one render. It accepts only the detail page’s reads for that company. Each command still follows [Decision 0004](0004-command-orchestration.md): the application checks authority, scope and current company sign-in evidence, and the domain decides which records are visible.

Keeping the records in memory avoids holding a database transaction open while building the page. A permission change after the snapshot cannot alter that render. [Refreshing, paging, downloading and submitting](../workspace.md#work-an-incident-from-both-sides) all check current access again. An edit also checks the submitted revision in the writer transaction. Invalid or missing ticket identifiers keep their input error before the access desk redirect, while company checks still come first.
