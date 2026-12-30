# Compare command discovery and a SCIM group

Use this [private comparison](record-commands.md) to check what a caller can discover in an active company. The public commands and SCIM HTTP routes still use v25. A command listed in the catalog can require more access than the caller has.

## Check access before selecting data

The [transaction](../../adapters/database/postgres/transactions.blood) checks the requested company, transfer completion, current authority and consistency. The owner must name one company. The normal checks for an assigned shift and temporary support access still apply. Each read runs its original handler and returns the company's consistency position. Reusing an idempotency key must neither store a receipt nor bypass a fresh check.

| Command | Admitted caller | Additional document lookups |
| --- | --- | --- |
| [Schema](../reference/evidence.md#schema) | Owner, administrator, operator, assigned provider operator, client or requester | None. Return the full command catalog. |
| [GetScimServiceProviderConfig](../reference/directory.md#getscimserviceproviderconfig) | Owner or company administrator | None. Return the service capabilities. |
| [GetGroup](../reference/directory.md#getgroup) | Owner or company administrator | At most one group in the selected company, including a miss. |

These bounds exclude the shared completion check, company selection, two checkpoints and company settings. A provider operator also needs the directory schedule and the company's assignment. Temporary elevation can require both a lease and a ticket. None of the three reads needs a membership or count query.

For a group, validate [attribute selection](../../domains/directory/read.blood) before requiring a nonblank text `id`. Trim surrounding space. A valid lookup can return 404 for a missing group. Project fields from the public group representation. Member references come from the stored group. No user profile is needed.

An issued SCIM token requires [a current credential lookup](../../application/authorization.blood) by digest. The private comparison cannot perform it. Expect 400 for a SCIM principal on either SCIM read in its own company. A wrong company or a role without route access still gives 403. User details, list operations and provisioning remain outside this comparison.

## Check the offline cases

From the checkout root with live settings unset, run the [fixture](../../tests/postgres/descriptors.blood), [selection model](../../tests/state/record_descriptors.blood) and [route model](record-commands.md#check-route-coverage).

```sh
blood test tests/postgres/descriptors.blood tests/state/record_descriptors.blood tests/state/record_commands.blood --engine native
```

Require a nonempty exhaustive `Proved` result for `RecordDescriptors` with 216 states and 2,808 transitions. Start with each command and vary one dimension per step, including repeats.

- Choose an owner, administrator or operator.
- Use an active company, a suspended company, conflicting company fields or a sequence ahead of the store.
- Supply the current ID, an absent ID, padding, a number, selected member and location fields or conflicting attribute controls.

For each case the model starts from one fixture with two groups and one user. Compare the selected records with the full handler for each input. Require the same complete reply or fault and the exact sequence of document lookups, including misses. Keep the input, directory, selected rows, journal and receipts unchanged. The model substitutes a frozen source for SQL. It excludes login, credential lookup, clock changes, storage faults and concurrent writes.

The separate examples exercise all roles at admission and build a v25 fixture with simulated time and random seed 7831. Check that its issued token works on v25 while valid and that a group read fails after expiry. The token remains outside the private path even when valid.

## Compare on the staged database

Run the [private database trial](postgres-runner.md#exercise-the-private-database) with timing and streaming off. Use the ordinary [temporary read comparisons](postgres-runner.md#check-the-temporary-comparisons). Timing runs skip this fixture.

Compare 22 requests on v25 and the staged database, then repeat the provider operator's `Schema` request at the end of the shift. Require 403 on both stores. Check the selected member fields, exclusion of members, complete catalog, capabilities and full faults. Both owners' stored contents and the three transfer marks must remain unchanged.

In the same disposable transaction the fixture adds a group whose sealed revision disagrees with its version. Repeat five calls targeting that ID. Conflicting attribute controls, a sequence ahead of the store and a forbidden requester must still give 400, 409 and 403 respectively. The two discovery commands must still succeed. A valid administrator lookup must now return 409 `record does not match its address`. Check both owners against the snapshot taken after inserting the bad row. Verify the original transfer marks again. Close without committing, check that the target is empty and verify the pinned v25 source again.
