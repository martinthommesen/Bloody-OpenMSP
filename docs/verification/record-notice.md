# Compare a service notice acknowledgement

Use the private [record command comparison](record-commands.md) to check
[`AcknowledgeServiceNotice`](../reference/assurance.md#acknowledgeservicenotice).
The public command continues to use the local store. The comparison accepts
owners, administrators, clients and requesters. Operators can depend on
onboarding appointments that this selection does not load.

## Check the decision and its effects

Run the offline checks from the checkout root with the
[pinned toolchain](../toolchain.md).

```sh
blood test tests/postgres/notice_receipt.blood tests/postgres/notice_limits.blood tests/postgres/bill_detail.blood --engine native
blood test tests/state/record_notice.blood tests/state/record_commands.blood tests/state/record_bill_detail.blood --engine native
```

The [adapter](../../adapters/database/postgres/notice_receipt.blood) holds
the company checkpoint lock. A reused key with different input must fail
before a lookup of the new target. For a matching key, check the active
site, current view rights and the notice's site again before releasing
the reply. A person needs only view rights to acknowledge a notice.

The [domain](../../domains/assurance/customer.blood) identifies the
acknowledgement by company, actor, role and notice. A command key identifies
an individual request. Check both identities against the full handler.

| Request | Durable changes | Expected reply |
| --- | --- | --- |
| First acknowledgement | One acknowledgement, one journal entry and one saved reply. Advance the generation once. | The acknowledgement time and audit seal. |
| Same key and input | None. | Replay the original reply, including its seal, only while access holds. |
| Another key | Save one reply and advance the generation once. Keep the journal and acknowledgement unchanged. | The original acknowledgement time and current consistency position, without a new seal. |
| Lost access, invalid input or missing notice | None. | The same status, code and message as the full handler. |

Require an exhaustive `Proved` result for
[RecordNotice](../../tests/state/record_notice.blood) with 120 states and
2,040 transitions. Cross four roles with three request histories and ten
conditions. Try view only, a delegated grant, a revoked parent, expiry at
the current second, a grant for another role, suspension, a missing
notice, a notice at another site, an extra field and an omitted key.
Change one dimension per action, including repeats. The two histories
with an earlier acknowledgement reload the partition before trying again.

Compare the full result or fault, selected replies and journal position.
Reject reads of a notice after site access fails and reads of its
acknowledgement during replay. Check that a refusal preserves the full
partition and adds no receipt or journal entry. The model uses one
synthetic company, fixed times and in-memory selections. It excludes
login, SQL, encryption, concurrent requests and failures during commit.

The [limit tests](../../tests/postgres/notice_limits.blood) try the last
available row, sequence, reply and generation, then exhaust each counter
separately. A repeat under another key must still fit when rows or journal
slots run out. A mismatched checkpoint must fail before the first change.

## Check the staged database

Use the [temporary command controls](postgres-runner.md#check-the-temporary-comparisons)
on a disposable empty target. An offline pass alone cannot confirm this
comparison. The [trial](../../tests/postgres/notice_receipt.blood) creates
an outage through a monitoring sample and loads the provider and company
from the inspected v25 store.

Compare nine calls with v25. A requester acknowledges the outage and
retries just before grant expiry. Change the notice under the original
key, try a missing notice with another key, omit the key, change role and
change company. A new key for the same notice should succeed before
expiry. The original key must fail at expiry.

Expect the generation to advance from 1 to 2 and then to 3 only on the
two successful new keys. Compare the rebuilt company, including receipt
order, with the decoded source and its two accepted commands. Check that
the provider and transfer progress stay unchanged. Close without committing
and verify the empty target from a new connection. This trial cannot
establish crash recovery or the outcome of an uncertain commit.
