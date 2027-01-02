# Hold an order history and a pending notification

Can a disposable database preserve evidence that the writable [business drill](record-business.md) must refuse? This comparison checks a completed two-line order in Acme and an enrolled responder's ticket in West. **A pending notification must remain pending.** Nothing contacts a receiver, claims work from the target or activates the database.

## Run on an empty private database

Follow the [private runner build](record-linux.md#exercise-the-private-database) with both locked package fetches, an exported private `BLOOD_PKG_CACHE` and the repository compiler. On Linux x86-64 as an unprivileged user, run serially from the checkout root. Substitute sealed local PostgreSQL 17.12 and 18.7 binary directories.

```sh
for bin in /opt/pgsql17/bin /opt/pgsql18/bin; do
  env -i PATH="$(dirname "$(command -v blood)"):/usr/bin:/bin" HOME="$HOME" \
    TMPDIR="${TMPDIR:-/tmp}" LC_ALL=C TZ=UTC BLOOD_TOOLCHAIN_AUTO=0 \
    BLOOD_NO_VERDICT_CACHE=1 BLOOD_PKG_CACHE="$BLOOD_PKG_CACHE" \
    timeout --kill-after=15s 1350s .agents/skills/bin/pgcheck "$bin" "$(id -un)" held || exit 1
done
```

Do not supply a database, store, credentials, socket or measurement flag. Apply the [interruption rules](postgres-runner.md#if-the-runner-is-interrupted). Check exit 0, removal of both announced paths, `HELD_FRESH`, `HELD_REOPEN` and exactly one final line:

```text
PostgreSQL held evidence trial passed. Fresh and reopened native runs each executed=1 passed=1 failed=0 skipped=0 refused=0 cached=0
```

## Compare the histories

The [source fixture](../../tests/postgres/held_fixture.blood) runs real v25 transitions against disposable stores. The [PostgreSQL trial](../../tests/postgres/held_live.blood) imports and reconciles one held source. It compares all three stored owners before and after restart, including row order, every journal entry, rebuilt lookups, all receipt pages and their original keys. North exists only in the provider directory. The trial verifies an explicit fourth, empty checkpoint for North rather than assuming a missing checkpoint means no data. The [owner check](../../.agents/skills/guide-setup/postgres_held.blood) compares the sealed header and row digest across restart.

| Source transition | Held evidence and refusal |
| --- | --- |
| Request and independently approve a two-line local service order. Claim the first step. | Both targets remain reserved. Refuse an import while either lock is live. |
| Claim the second step. | Preserve both published steps, one commercial subscription and both `ClaimOrderStep` deletions. Match each deleted target and payload hash to its reservation. No current lock remains. Compare the order journal with v25. |
| Enroll the West responder with a security-key requirement and create a ticket with current evidence. | Preserve the policy, keyed response, TMF621 route, full payload and pending slot. Match the payload to the original ticket and journal event. Re-evaluate the response on restored records: bare and expired authority must fail; the current session must return the saved reply without a new change. |
| Claim a notification on a separate v25 fixture. | Refuse an in-flight lease. The target cannot decide whether an external effect occurred. |
| Revoke the grant, reject a different worker's report, then record a synthetic 204 from the original worker. | In a rollback-only copy, retain the access review and completed delivery with **no** active slot. Deny the original session even on retry. |
| Add an alarm route and raise a critical alarm. | Check both additional pending jobs, for the alarm (TMF642) and its correlated ticket (TMF621). Refuse the mixed queue, without omitting or converting either job. |

For each rejected or rollback-only transfer the runner checks unchanged source bytes and an empty target. The committed copy is the distinct **pending** fixture. It remains at generation one. An alarm worker's claim is refused and the application role's attempted delivery update affects zero rows.

The [held selection](../../adapters/database/postgres/held.blood) admits only the tested family shapes, at most 64 current records, 256 journal entries and 64 receipts per owner. This is a full read, not a latency or scale result. An absent update policy is not a writer fence: the loader can insert rows. This does not qualify provider edits, arbitrary queues, pending agent work, leased effects, live rollback or a [complete installation transfer](https://github.com/martinthommesen/Bloody-OpenMSP/issues/648). Keep [v25 selected](../adr/0006-record-storage.md#conditions-for-cutover).

Offline checks test the synthetic transitions, tampering refusals and runner controls, not a live database:

```sh
blood test tests/postgres/held_fixture.blood tests/postgres/held_live.blood --engine native
(cd .agents/skills && blood test guide-setup/postgres_model.blood --engine native)
```
