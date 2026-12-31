# Check calendar and schedule dependencies

A missing time zone can block an alarm acknowledgement, including an exact retry. Run the offline tests from the checkout root with the [pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/zones.blood --engine native
blood test tests/state/record_zones.blood --engine native
```

## What the record store must preserve

When opening an authenticated checkpoint, bound the original list to 128 distinct entries of at most 255 bytes each. Reject exact duplicates, empty names and whitespace-only names. Trim and combine padded spellings in first-seen order before comparing the checkpoint with the restored rows. This changes the in-memory projection only. A later write carries the canonical list forward.

The [record projection](../../adapters/database/postgres/zones.blood) keeps the distinct canonical names from current calendars followed by current schedules, in the order first encountered. Canonical names trim surrounding ASCII whitespace without resolving IANA aliases or rewriting saved rows; UTC stays `UTC` and needs no zone file. During import, reject blank or missing names, more than 128 distinct canonical names or a canonical name over 255 bytes. Normal v25 reads still fail at `load_zones` on missing or whitespace-only names. Verify the ordered list again during [offline readback](record-order.md). [Native checks](../../tests/postgres/zones.blood) cover authenticated checkpoints, padded rows, long padding, regional aliases, distinct ordering, trimmed duplicates, blank and missing names, the 255-byte bound and unchanged stored rows.

After authorization and before replay, the [clock adapter](../../adapters/clock/inputs.blood) canonicalizes requested, required, current (including peer calendar), and historical agreement lookup names before deduplication, then checks them against the current installation. Invalid and blank names still fail, and saved rows are not rewritten. This keeps a missing zone visible even when the command loads no calendar rows. Historical agreement zones are optional and these commands do not consult agreement clocks.

## What the model proves

The [model](../../tests/state/record_zones.blood) requires `Proved` across 80 states and 1,200 edges. It combines ten stored arrangements, four request shapes and two installation states. The rows cover an empty owner, UTC, a calendar, a schedule, both, padded UTC, long padded regional Europe/Oslo, a shared name with a padded duplicate, a historical revision and a padded historical revision. Requests omit the zone or supply a named, blank or invalid zone. Actions change the rows or request, or remove and restore the simulated files.

The projected and complete transactions must agree on success or on the exact error. The model explicitly checks both zone maps, their lengths and names: historical agreement zones can be present in the complete transaction while absent from the projected transaction until requested, and error paths leave both maps empty. It checks canonical name order, the required Oslo zone on success and unchanged logical data. It uses the [bundled zone data](../../resources/zoneinfo.zip) on an isolated simulated filesystem. It excludes PostgreSQL, authorization, live changes during a command, IANA alias resolution and time zone data outside the fixture.

## Check the private database

The [offline test](../../tests/postgres/zones.blood) creates a v25 store on a simulated disk, saves an acknowledgement reply and adds a calendar in `Europe/Oslo`. It checks that the original request still returns the saved reply, then removes the simulated zone file. On Windows it removes the simulated copy of the bundled archive. The host’s zone files stay untouched.

The [private database exercise](record-linux.md#exercise-the-private-database) checks the real PostgreSQL socket on the host and stages the same synthetic source in a disposable transaction. Both stores must report the same zone error for a fresh acknowledgement, the saved retry, alarm detail, alarm list, delivery claim and delivery completion. An unauthorized requester must receive a permission error first. Check that the stored evidence is unchanged, then close the PostgreSQL transaction without committing.

The qualified commands leave calendars and schedules unchanged. Any future writer that changes them must also maintain the zone list in the same transaction.
