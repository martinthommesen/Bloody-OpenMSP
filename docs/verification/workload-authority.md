# Prepare company access for a paired workload

Use the [authority helpers](../../adapters/qualification/authority.blood) inside a private Blood harness with an initialized disposable store. Keep the same synthetic companies, actors and shift times in both [placements](workloads.md#compare-placement). These helpers construct trusted principals for local tests. Keep them out of request handling and never use customer data or real credentials.

## Set up one company at a time

1. Choose one UTC start in whole Unix seconds for the run. Allow time to finish setup before the first offer. The shift covers the plan's 1 to 24 hours. Its end must be in the future and no later than Unix second 9,223,372,036.
2. For each zero-based customer index below `plan.shape.customers`, call `install_workload_company(path,secret,plan,index,start)?`. Index 0 maps to `tenant-000`. Reference ends at `tenant-299` and Stress at `tenant-999`.
3. Keep setup outside the timed run. Each [command](../../adapters/database/transactions.blood) commits separately. The owner creates the company and [proposes a shift](../reference/organization.md#proposeoperatorassignment). An independent company administrator reviews the exact proposal and approves it. If setup stops between commands, repeat the same inputs. The helper reuses the original keys and checks the current assignment. A rejected or revoked shift needs a new decision on a new proposal.

The first second of the shift grants access. The end second does not. An adjacent approved shift can start at that instant. Overlap for the same operator and company fails. Count a late refusal against the original offer and retain its actor when retrying.

## Dispatch a provider read

`workload_principal(plan,index,role)?` binds administrators, operators, requesters, auditors and workers to their company. Each company has a different provider operator in `_provider`. The shared owner uses `*`. The [observer](../../adapters/qualification/authority.blood) checks the complete scheduled slot before returning a command from `workload_observer(plan,slot,master)?`.

| Scheduled operation | Required principal and input |
| --- | --- |
| `GetTenant`, `GetSupportAccess` | The assigned provider operator requests the selected company. Omit `master`. |
| `ListAuthorizedTenants` | The assigned operator reads an unfiltered directory page. Only the current assignment should appear. Omit `master`. |
| `ListSwarmChildren` | The owner supplies an existing master incident in the selected company to see [cross-company members](../reference/incidents.md#listswarmchildren). |

## Verify the boundary

Run the [behavior tests](../../tests/qualification/authority.blood) and [model](../../tests/state/qualification/authority.blood) from the checkout root.

```sh
blood test tests/qualification/authority.blood
blood test tests/state/qualification/authority.blood --engine native
```

The model requires an exhaustive `Proved` verdict over 32 states and 192 generated edges. It combines pending, approved, rejected and revoked proposals with two actors and four instants for a one-hour shift. It checks the second before the start, the start, the last eligible second and expiry. Only the approved operator during the shift can read the company and support access. A stale vote must leave both partitions unchanged. Repeating a valid vote must return the same reply without new writes.

The behavior tests exercise two companies through the local command path on a simulated disk and clock. Medium seed 953 supplies the four provider reads. A separate generated check samples 48 Stress offers with seed 20261229. Identity checks cover every customer index at all four sizes. These checks exclude remote authentication, concurrent installation, storage performance and sustained progress under concentrated demand.
