# Check calendar and schedule dependencies

A missing time zone can block an alarm acknowledgement, including an exact retry. Run the offline tests from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/zones.blood --engine native
blood test tests/state/record_zones.blood --engine native
```

## What the record store must preserve

The [record projection](../../adapters/database/postgres/zones.blood) keeps the distinct names from current calendars followed by current schedules, in the order first encountered. Preserve the raw spelling. The qualification limit is 128 distinct stored names of up to 255 bytes each. Reject larger inputs during import and reject duplicate or oversized checkpoint entries. Verify the ordered list again during [offline readback](record-order.md).

After authorization and before replay, the [clock adapter](../../adapters/clock/inputs.blood) checks any requested zone first and resolves the stored names against the current installation. Both the full transaction and the projection now trim surrounding ASCII whitespace for lookup. A stored `" UTC "` therefore resolves to built-in `UTC` without a file or a change to the checkpoint. Blank, invalid and unavailable current names still fail even when the command loads no calendar rows. Historical agreement zones are optional and these commands do not consult agreement clocks.

## What the model proves

The [model](../../tests/state/record_zones.blood) requires `Proved` across 64 states and 832 edges. It combines eight stored arrangements, four request shapes and two installation states. The rows cover an empty owner, UTC, a calendar, a schedule, both, a padded name, a shared name and a historical revision. Requests omit the zone or supply a named, blank or invalid zone. Actions change the rows or request, or remove and restore the simulated files.

The projected and complete transactions must agree on success or on the exact error. The model checks raw name order and unchanged logical data. The projection loads Oslo only for a current or requested name. The complete transaction also loads an installed Oslo zone for a historical agreement. Missing historical data alone cannot block a read. Neither map may contain UTC under either spelling. The model uses the [bundled zone data](../../resources/zoneinfo.zip) on an isolated simulated filesystem. It excludes PostgreSQL, authorization, live changes during a command and time zone data outside the fixture.

## Check the private database

The [offline test](../../tests/postgres/zones.blood) creates a v25 store on a simulated disk, saves an acknowledgement reply and adds a calendar in `Europe/Oslo`. It checks that the original request still returns the saved reply, then removes the simulated zone file. On Windows it removes the simulated copy of the bundled archive. The host’s zone files stay untouched.

The [private database exercise](postgres-runner.md#exercise-the-private-database) checks the real PostgreSQL socket on the host and stages the same synthetic source in a disposable transaction. Both stores must report the same zone error for a fresh acknowledgement, the saved retry, alarm detail, alarm list, delivery claim and delivery completion. An unauthorized requester must receive a permission error first. Check that the stored evidence is unchanged, then close the PostgreSQL transaction without committing.

The qualified commands leave calendars and schedules unchanged. Any future writer that changes them must also maintain the zone list in the same transaction.
