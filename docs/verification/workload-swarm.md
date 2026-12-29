# Check a scheduled incident broadcast

Use this check to compare the same provider work in the [distributed and concentrated schedules](workloads.md#compare-placement). A customer has one master incident, one participating child and one child whose requester must receive no update.

## Prepare the incidents

Use a disposable store and [set up the companies](workloads.md#execute-with-the-scheduled-authority) with `install_workload_company` before preparing any swarms. Inside the private Blood harness, call `install_workload_swarm(path,secret,plan,customer)?` for each customer index. Retain the returned `WorkloadSwarm` by index.

The [fixture](../../adapters/qualification/swarm.blood) creates three dedicated tickets per master outside the history used for ticket reads and edits. The participating ticket belongs to the next customer, wrapping to index zero. The nonparticipating ticket belongs to the master company. Small has only one company, so all three tickets are local. Setup reuses the original keys on retry and checks a fresh membership list before returning.

## Send and check one offer

1. Look up the fixture for `slot.customer`. Pass it to `workload_swarm_call(plan,slot,swarm)?`. Use the returned owner, operation and input unchanged through the [command adapter](../../adapters/database/transactions.blood). Reuse that exact request after an uncertain result.
2. Call `verify_workload_swarm(call,swarm,reply)?`. A [list](../reference/incidents.md#listswarmchildren) must identify both children and their consent. A [broadcast](../reference/incidents.md#broadcastswarmupdate) must report exactly one update. Check each child's company, incident ID, display key, membership ID and open state. The participating child must report `UPDATED` and the other `SKIPPED`.
3. Verify delivery independently. Only the participating requester's timeline should contain the new public comment. Check the exact message once. The master and opted-out child must have no new entries. The message uses the scheduled index and fixed public text. It contains no ticket or requester details.

Stop the comparison if the roster changes. The fixture records expectations. The command applies current permissions and participation. For example, if the participating child opts out, the next valid broadcast skips both children. That result no longer matches the planned workload.

## Evidence and limits

Run both checks from the package root.

```sh
blood test tests/qualification/swarm.blood --engine native
blood test tests/state/qualification/swarm.blood --engine native
```

The [scenario](../../tests/qualification/swarm.blood) uses seed 1735 with a simulated clock and disk. Small and Medium select company zero at interactive indices 172 and 467. The test checks owner and staff visibility, malformed public text, exact replay, conflicting retries, suspension and recovery. In Medium a database trigger interrupts the master write after staging the other company's change. The original snapshot and timelines must survive. Index 4909 checks delivery after withdrawal.

The [model](../../tests/state/qualification/swarm.blood) requires an exhaustive `Proved` result across 52 states and 676 generated edges. It combines local and cross-company children, list and broadcast commands, and 13 reply variants. It accepts the original and reordered recipients. It rejects missing, duplicate, misidentified or altered results and unexpected private fields. It also checks repeat reads, replay and refusal of changed input without further local or peer writes.

The model excludes persistence and concurrent changes. The scenario covers one participating child per master. It leaves large multi-company broadcasts, simultaneous membership edits, remote delivery and performance under load unmeasured.
