# Check scheduled provider reads

Use the [observer checker](../../adapters/qualification/observer_result.blood) in a private Blood workload harness to decide which replies count toward [successful offers](outcomes.md). Use a disposable store and synthetic principals. Keep the original slot, request, reply and fixture private.

## Confirm a reply

1. [Prepare the companies](workload-authority.md) before the shift. Keep the same start in whole Unix seconds and the same plan for setup and verification. Retain the [swarm fixture](workload-swarm.md) for each master company.
2. Build the assigned operator's read with `workload_observer(plan,slot)?`. For the owner's membership list use `workload_swarm_call(plan,slot,swarm)?`. Dispatch the returned principal, operation and input unchanged through [`run_command`](../../adapters/database/transactions.blood).
3. For a terminal reply, call `confirm_workload_observer(path,secret,plan,slot,start,call,reply)?`. For the membership list pass `.Some(swarm)` as the final argument. Charge each confirmation read separately from measured offers. Keep the original launch time and attempts when retrying.
4. Pass the proof to [`record_trial`](../../adapters/qualification/outcomes.blood). Only `.Verified(0)` earns credit. A different epoch, a future sequence, an incorrect projection or a changed request fails verification. A later journal position cannot confirm the earlier snapshot and yields `.Unresolved`.

| Scheduled read | Required result | Fresh reads |
| --- | --- | --- |
| [ListAuthorizedTenants](../reference/organization.md#listauthorizedtenants) | The complete unfiltered page has exactly the assigned company and both scheduled dates. The public summary matches the original active company at revision one. | Repeat the list. |
| [GetTenant](../reference/organization.md#gettenant) | The same public summary without assignment dates and the default provider name. The detail and directory positions must agree. | Repeat the detail and list eligible companies. |
| [GetSupportAccess](../reference/organization.md#getsupportaccess) | Standard access with read permission, no ticket requirement, customer lockbox review, a 3,600-second limit, the exact current policy token and shift end. | Repeat the support read and list eligible companies. |
| [ListSwarmChildren](../reference/incidents.md#listswarmchildren) | Exactly the two open children, their company, ticket, display and membership identifiers and their opposite consent choices. Order may vary. No delivery status or private notes. | Repeat the owner's membership list. |

The same principal performs each check. A provider detail alone cannot show a second eligible company. The extra directory read also checks the start of the shift. The support command has its own tenant position. These separate transactions do not establish an atomic snapshot across commands.

## When the shift ends

The [assigned operator's access](../../domains/operator_assignments/access.blood) ends exactly at `assignment_ends_at`. If the shift has already ended, check the captured reply for visible errors and leave a plausible reply `.Unresolved`. Do the same if a detail read loses access at the boundary or the repeat directory read returns an empty page as the shift ends. A complete comparison taken before expiry still counts. Keep other authorization and storage errors as failed checks.

An empty or overbroad page in the **original reply**, hidden fields, an unexpected company or a changed request remain incorrect. Expiry alone cannot confirm a policy token or a journal position. Never switch principals or turn back the clock to certify a provider reply.

The [swarm membership read](../../domains/relations.blood) uses the owner. Repeat it under the owner's current authority even after the operator's shift. The roster, membership choices and journal checks still apply.

## Verify the checker

Run both checks from the package root.

```sh
blood test tests/qualification/observer_result.blood tests/state/qualification/observer_result.blood --engine native
```

The [scenarios](../../tests/qualification/observer_result.blood) use a one-hour distributed Medium plan with seed 953, two companies, a simulated clock and a simulated disk. Interactive indices 1649, 1526, 672 and 92 select the four reads for company zero. The tests check retry, unchanged storage, incorrect and unresolved results in the trial totals, a substituted write and a changed policy token. A second company grants the same operator access 30 seconds into the run. Even valid detail replies then fail the one-company requirement. The clock also crosses the shift end before confirmation, before the first transaction and between the detail and directory reads.

Require a nonempty exhaustive `Proved` verdict from the [model](../../tests/state/qualification/observer_result.blood) over 64 states and 1,024 generated edges. Each of the four captured reads faces 16 cases covering the exact result, actor, slot, input, missing or private fields, identity, terms, shift or roster, incomplete pages, journal evidence and expiry. Some cases corrupt both observations equally to check the expected public fields independently. The expiry case checks the actual confirmation results for the original reply and three altered replies per read. This finite scope excludes simultaneous updates, different policy configurations, remote credentials, broadcast delivery and sustained throughput.
