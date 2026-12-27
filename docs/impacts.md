# Investigate a service interruption

A warehouse uses two carriers. One circuit supports the trading floor on its own. Either circuit can keep the loading bay online. A lost carrier puts the trading floor out of service. The loading bay still works with less protection. Record the shared cause once on the [service map](service-map.md) and track each delivery independently.

## Enroll a delivery

In **Services**, select the delivery and open **Response settings**. Choose a recovery hold and explain the change. Select **Review monitoring** and check the current evidence before saving. Changing monitoring can suspend automatic actions until an owner reviews the policy. To complete the same task through the API, follow the steps below.

1. As a company administrator or provider owner, check the enrolled monitors, active company sites, installed equipment and required capacity. Verify the current delivery and its dependency versions. Inspect `EvaluateServiceMap` and confirm that each expected path has evidence.
2. Call [PreviewServiceResponse](reference/impacts.md#previewserviceresponse) with the current site and delivery IDs, `service_version`, `enabled: true`, a reason and the required recovery interval. Use `expected_version: 0` for a first enrollment. Use the response version from `ListServiceResponses` for a change. Inspect the projected impact and any required policy review. Call [ConfigureServiceResponse](reference/impacts.md#configureserviceresponse) with the same fields, the returned `review_token` and a new idempotency key.
3. Call `AssessServiceImpacts` to assess current evidence. Use a new idempotency key for each distinct write. Reuse the original key and input to recover the response after a lost reply.
4. Keep [worker timers](worker.md) running. The worker assesses every enrolled delivery on `Tick`, even if a missing or expired feed sends nothing. An accepted, nonduplicate local monitor snapshot immediately evaluates affected deliveries in the same transaction. This captures short failures between worker cycles. An external supply is assessed on the next customer cycle.

An enrolled delivery keeps one active impact. A service revision change moves it to review until an administrator explicitly binds the new revision. An open impact prevents disabling tracking. An interval change takes effect on the next interruption. To stop tracking, wait for proof of recovery and submit a revision with `enabled: false`.

To report a service level, [start a reliability objective](reliability.md) on this delivery. Its history includes assessments where no incident was necessary.

## Check for a short supplier interruption

A carrier can report a failure and recovery before the next customer cycle. The current service map then shows a healthy signal. The receiving company's next assessment still records `UNCERTAIN` if the delivery otherwise looks healthy. Check `proof.interruptions` for the receiving resource, connection version, last interrupted signal, observation time and report time. Each affected delivery records its own assessment, even when several depend indirectly on the same inlet.

The mark establishes a break in continuity. It cannot establish the number of incidents, their duration or actual customer impact. For example, the provider might have switched traffic to a working backup. Review the evidence and collect newer healthy observations before counting recovery time again. An already assessed supplier failure follows the usual recovery rule. The worker will not reopen it on every cycle.

## Use the review queue

Open **Operations → Service impacts**. Search by site, delivery or service code. From a service detail, **Service impacts** opens its own history. The counts reflect your filters before pagination. [ListImpactQueue](reference/impacts.md#listimpactqueue) provides the same view.

Compare **Current health** with **Recorded finding**. The first uses the service map at the displayed check time. The second shows the latest assessment of that impact or the evidence that opened an investigation. If a failed reading expires while timers are stopped, the queue can show **Unknown** beside **Outage**. Reading the queue does not reassess the impact.

If current evidence no longer supports the recorded finding, reviewing it returns a conflict. Resume the timer worker or choose **Reassess company**, then open the latest revision. A missing reading can change the finding to **Uncertain** and open an investigation. Repeating the assessment with the same evidence leaves that investigation open without duplicating it. Fresh healthy readings can restore the service while the investigation remains open.

1. Open an active impact. Inspect the recorded time, service revision and measurements. **Related impacts** finds any recorded impact revision that named the same input at the same version. **Earlier match** tells you the input is absent from the latest assessment. Investigations keep their opening evidence. A possible cause shared by two services can leave one unavailable and the other operating with less backup.
2. Choose **Record operator review** to document what happened. Check **Review decisions and permissions** to see the cases and notices actually created and the terms used at the time. A **Check response** entry may need new sign-off, a subscription review or resolution of a blocked ticket.
3. Open **Unclaimed** to claim an investigation or **My reviews** to finish one. Check the original evidence against the current impact. An administrator can take over an assigned review with a reason. Record a conclusion and its supporting reference even after recovery.
4. For a manual check choose **Reassess company**. This evaluates every enabled service in the company, including those outside the current filter. It can open or resolve cases and publish notices.

Operators and administrators can list impacts by site, service or status and use `GetServiceImpact` to page through the evidence behind each transition. Customers see current service health with their site grant. Private causes, operator decisions and evidence stay in the company.

| Recorded status | Meaning and next action |
| --- | --- |
| `UNCERTAIN` | Check missing or old readings, maintenance, site availability and the response binding. Inspect `proof.requires_rebind` before deciding that a new reading alone will help. |
| `REDUNDANCY_LOST` | Capacity still meets the requirement. Restore the affected backup or confirm the planned reduction. |
| `IMPAIRED` | A confirmed performance fault affects the delivery. Inspect the relevant measures. |
| `OUTAGE` | The observed failure prevents required service. Follow the response procedure for this service. |
| `VERIFYING` | Health looks normal. Check the observation times, the route revision and the remaining recovery interval. |
| `RECOVERED` | The recovery policy passed. A later interruption gets its own ID. |

Review an active finding with [ReviewServiceImpact](reference/impacts.md#reviewserviceimpact). Record the current impact version, disposition, reason and reference to the supporting record. A disposition such as `REPORTED_TO_SUPPLIER` records what the operator did. It sends no message and cannot turn uncertain evidence into a confirmed failure. A changed cause or status clears the active disposition and keeps the original in history. Reassessing identical evidence adds no duplicate event.

**Reduced backup** means the service still runs with less redundancy than planned. **Uncertain** means the evidence cannot establish the service state. Both can show **Impact review required** under **Customer response**. Open **Review decisions and permissions** to see the service state and permissions recorded at each assessment. Neither finding authorizes a new case or notice.

The `review` count includes unreviewed uncertain and reduced-redundancy impacts. `investigations` counts only newly opened investigations on that pass. Use `EvaluateServiceMap` for the current observation times. An impact by itself grants no right to contact a customer, open a case or run a change.

## Follow an investigation to a conclusion

Each new `UNCERTAIN` or `REDUNDANCY_LOST` finding opens a private investigation. The active review count above measures immediate triage. Use [ListImpactInvestigations](reference/impacts.md#listimpactinvestigations) with `state` set to `OPEN` or `IN_REVIEW` for outstanding work across shifts. The oldest arrival comes first. A change in cause starts a separate investigation. A repeat assessment of the same finding does not duplicate it.

1. Inspect the original finding and its observations with `GetImpactInvestigation`, even after recovery.
2. Use `ClaimImpactInvestigation` and record a reason. Another operator cannot silently take the assignment. An administrator or provider owner can take over with a new reason and the current revision.
3. As the assigned responder, use `ConcludeImpactInvestigation` with evidence and a reason. Choose `CONFIRMED` for verified customer impact, `NO_IMPACT` when service was unaffected, or `INCONCLUSIVE` when evidence is insufficient.

The live episode follows its monitoring evidence independently. A conclusion never creates a case, issues a notice, changes a service reading or rewrites an earlier decision.

For confirmed outages, [set an action policy](assurance.md) and check the contractual decision before expecting a case or notice.

## Prove recovery

Every relevant input, including backups, must be current, healthy and strictly newer than both the affected state and the last edit anywhere on the path. A new binding, equipment change or completed suppression window moves this cutoff forward. Each verification and recovery record preserves the individual observations and evidence IDs, even when the monitor history rotates. `proof.path_updated_at` and `watch.after` are Unix seconds. A spare's old healthy sample cannot close a failure after a reroute.

With `recovery_hold_secs` set to zero, a single qualifying set of observations can restore service. A positive interval of up to one day requires at least one additional fresh observation from every input after verification started. Time alone cannot restore service. If the supporting evidence expires or a maintenance window interrupts coverage between checks, the interval starts over with the next complete set. An intervening failure keeps the original interruption open. Reassess any recurring fault after recovery as a new interruption.

The [native models](verification.md) cover finite storage, authorization and recovery examples. Set the poll interval and freshness allowance to match realistic sampling delays. A failure entirely between observations cannot be inferred from two healthy readings.
