# Hand over a shared incident

An incident lead can coordinate a disruption without merging customers' cases. The board is private to provider owners with current access to **every** participating company. Use separate credentials with exact actor IDs. Naming someone as a lead does not give them access.

## Open the board

1. Start with an open coordinating incident, not a customer case. [Link](work.md#coordinate-a-major-incident) one to sixteen monitored service incidents using `AttachToMajorIncidentSwarm`. Use each case's `work_item_id` in its own company. Set `propagate_sanitized_updates` only where allowed. A service can have one active update schedule.
2. In **Work queue**, open the coordinating ticket and select **Incident command**. The person starting coordination takes command. Enter the technical lead, communications lead and first internal decision. Set each service's first UTC deadline and minutes between updates. A recorded duty comes from the service case, not the broadcast text.
3. Run the [timer worker](worker.md) in each affected company. Use **Refresh** for the current snapshot. A deadline is due at the displayed second, overdue strictly afterwards. The first poll after a miss creates a private escalation assigned to the incident lead. It does not page a real person. A restart cannot create a second assignment for that round.
4. Use **Log a decision** to record the next action. **Request handover** names another owner. Until that person signs in, opens this incident and selects **Accept command**, the original lead retains command and may withdraw the request. Acceptance settles overdue rounds before changing ownership, even if a timer worker was offline. A transfer at the exact due second is on time.

The company that owns each case holds its own timer alongside the delivery receipt. This lets a tenant-bound worker settle its update without access to other companies. The existing swarm transaction changes ownership across participants together. During coordination, membership changes and the master's free-text broadcast are unavailable.

## Send an update

The incident or communications lead expands **Preview** on one customer, checks the service, current status and destination, then confirms and queues the update. The [notice route](notice-delivery.md) requires independent company approval and the worker must pin that route. Membership alone is insufficient. A service with no eligible destination remains on the board with its own deadline.

The message repeats the currently authorized service notice with a fresh ID and publication time. Only site, service, name and status accompany these fields. No operator prose is sent. This is a new inbox notice and **one** external copy, not a broadcast to all destinations. It replaces unsent copies at the selected destination. Initial impact and verified recovery notices from normal service automation remain separate; they are not receipts for a scheduled update.

A pending or failed attempt does not meet the deadline. Follow **Review notice destinations** to inspect attempts, retry an eligible dead letter or stop the destination. Revocation cancels pending sends; it cannot recall a request in flight or erase inbox history. A successful worker report sets the next deadline to its receipt time plus the interval. Late delivery keeps the prior escalation. A delivered restoration ends that schedule. Review deadlines and outstanding work before closing.

## Close coordination

After the handover and pending sends are settled, check every service's recovery. The command checks each original monitoring episode, its recorded recovery observations and the current map; clearing an alarm or closing a ticket is insufficient. Supply a remaining-work summary, a prevention action and its owner. The [command API](reference/incidents.md#updateincidentcommand) accepts up to sixteen actions.

Closure freezes case states, outstanding supplier duties, update results and proof references. It retires the coordination timers and ends further retries of outstanding failed updates. It does not settle cases, supplier obligations or credits. The company's normal monitoring and notice automation continue.

## Verify offline

Run `blood test tests/incidents/command.blood tests/incidents/command_worker.blood tests/state/incidents/command.blood tests/workspace/incident_command.blood --engine native`.

The [worker scenario](../tests/incidents/command_worker.blood) uses synthetic Acme and West companies on a disposable encrypted store. Jules requests transfer at 09:59. A fresh worker finds Acme due at 10:00 and overdue at 10:00:01. Dara accepts at 10:02. Reopening the store shows one escalation to Jules and West still scheduled for 10:15. The delivery fixture uses an in-process receiver returning 503 then 202. These are new worker instances and reopened transactions on a simulated clock and filesystem, not a host reboot or proof of receipt by a human.

The [finite model](../tests/state/incidents/command.blood) exercises 24 combinations and 144 transitions around one deadline. It varies acknowledgement timing, actor, timer order and partition reload. It does not prove arbitrary histories, simultaneous writers, clock rollback or network delivery. [Command tests](../tests/incidents/command.blood) cover refusal without changes, revocation, audience isolation and independent recovery; [workspace tests](../tests/workspace/incident_command.blood) exercise signed submissions and private access.
