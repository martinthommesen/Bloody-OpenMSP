# Check a ticket note after restart and restore

Run the [note comparison](../../tests/postgres/note_recovery.blood) and [recovery model](../../tests/state/record_note_recovery.blood) from the checkout root with the [pinned compiler](../toolchain.md). These checks use a simulated clock and disk. They require no PostgreSQL server.

```sh
blood test tests/postgres/note_recovery.blood tests/state/record_note_recovery.blood --engine native
```

## Check who can see the note

Acme approves a provider operator for one hour. The operator calls [AppendTimelineEntry](../reference/workspace.md#appendtimelineentry) with a ticket ID, an idempotency key and a tenant-internal note. The author must come from the approved account even when the input names someone else. A mixed-case email address must resolve to the registered subject's pseudonym. The second address must become `[redacted]`. Check that the accented text, tab and line break survive.

In v25 the operator can [list the note](../reference/workspace.md#listtimelineentries). The ticket requester sees zero entries. The original key returns the same reply. Changing only the unknown address must return 409 even though both messages render identically. At the end of the shift the same request must return 403. The saved snapshot must stay unchanged.

## Follow the durable write

Use the [private PostgreSQL runner](postgres-runner.md#exercise-the-private-database) on a fresh disposable cluster. The [command controls](../../tests/postgres/command_controls.blood) add a public status change before copying a separate Acme fixture. They compare Acme’s append and replay against v25 and check [pages for three readers](record-timeline.md#check-recovery-and-refusals). Closing that connection rolls back the profile, assignment, transfer and notes together.

The [durable fixture](../../tests/postgres/live.blood) has two Acme tickets and one West ticket. Both companies have an `INC-1`. The West operator has a 300-second grant tied to West's ticket.

1. Two seconds after the grant, [force a partial write](record-timeline.md#check-recovery-and-refusals) and check rollback. Then post the note by display key in both stores. Both addresses are unknown at West. Expect two redactions, the exact operator name including its trailing space, West's ticket ID and one new timeline row. West advances to generation 2 with two receipts and one new journal entry.
2. After a clean restart and again after logical restore, rebuild the append only on a fresh v25 copy. Before retrying on PostgreSQL, [read back West](../../adapters/database/postgres/readback.blood). Check the deterministic entry ID, time, row and receipt positions, request fingerprint, response, audit seal and previous link.
3. Require the original reply for an exact retry, 409 for changed text and 403 for a client attempting a provider-only note. List by display key and require the original entry. At the West grant’s exact expiry, replay and list must both return 403. Check the v25 snapshot and the ciphertext visible in the West session. The PostgreSQL retry transaction closes without committing.

## Finite evidence

Require a nonempty `Proved` result with **2 states and 12 edges**. Starting with one West note and tape seed `120`, inspect the exact copy or change one of seven details. The controls move a row, edit the body, break the previous link, move a receipt, remove it, alter its fingerprint or change its reply. Only the exact copy reaches the checked state. From there, close, replay or change the request one second before expiry, or retry at expiry. All four paths preserve the saved partition.

The model exercises the production command and the comparison of decoded records. PostgreSQL persistence, concurrent writers, process crashes, other profiles and arbitrary note contents remain outside the proof. See the [verification guide](../verification.md) for the broader checks.
