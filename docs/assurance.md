# Respond to a confirmed impact

A failed carrier takes a payment terminal offline. Another site still has a working path. The terminal may need a case, a customer notice or both. The second site needs a review of its remaining protection. Decide separately for each delivery, even when the two sites share a supplier and a technician.

Before changing a rule, [compare responses to a past outage](response-comparison.md). The comparison is read-only. It cannot replace a configuration preview or authorize a change.

## Choose what can happen

1. Review the [service map](service-map.md), complete [site sign-off](readiness.md) and [enroll the delivery](impacts.md#enroll-a-delivery). Check that every local signal belongs to the signed handover. A dependency at another company site needs a current handover there too.
2. Identify the duty in the [agreements](agreements.md). Confirm which party owns it, whether automatic cases or notifications are permitted and which customer and supplier clocks apply. Include a service-level clause for a direct alarm where applicable.
3. As a provider owner call [PreviewServiceActionPolicy](reference/assurance.md#previewserviceactionpolicy). Use the current response and handover versions. For the first configuration set `expected_version` to zero. The example below is the `policy` field for a service where only outages trigger actions.

```json
{
  "duty": "repair",
  "create_cases": true,
  "publish_notices": true,
  "include_impairment": false,
  "require_subscription": true,
  "outage_priority": 2,
  "impairment_priority": 3
}
```

Choose priorities from 1 to 5. At least one action must be enabled. Both optional flags default to false. Enable `include_impairment` to act on confirmed performance faults too. Enable `require_subscription` for purchased services. Once a delivery has an approved purchase link, losing its last active assignment holds automation even when the policy permits direct support. A new assignment must still match the signed handover.

Check the proposed actions against the delivery, accepted dependencies and current permissions. Call [SetServiceActionPolicy](reference/assurance.md#setserviceactionpolicy) with the same proposal, the returned `review_token` and a fresh idempotency key. Use this sequence for disabling too. Review again on a conflict.

In the workspace, open **Services**, then **Response settings** on a delivery as owner. Choose the duty, actions, priorities and subscription rule. Select **Review policy**. The preview shows direct permissions separately from actions predicted for an actual interruption. A missing permission can prevent one action while allowing the other. Confirm the settings before saving.

Call `AssessServiceImpacts` after changing the policy to evaluate the latest evidence. The worker repeats this check on each tick. To pause new actions, disable the policy. Existing cases, clocks and notices remain in place.

## Check the decision

Look up the impact in [ListServiceActions](reference/assurance.md#listserviceactions). Inspect `gate`, `case_allowed` and `notice_allowed` separately. An authorization flag describes permission at that assessment. A committed action has a case or notice ID. Use `GetServiceAction` to compare the latest decision with the historical agreement evidence and affected paths.

| Observation | Operator response |
| --- | --- |
| `IMPACT_REVIEW`, `UNDER_REVIEW` or `VERIFYING` | Check the interruption, dispute or recovery evidence. No new case or notice can start here. |
| `MONITORING_CHANGED` or `SIGN_OFF_CHANGED` | Check the service revision, monitors, supplies, equipment positions and site approvals. Rebind and review the policy before resuming. |
| `SUBSCRIPTION_REQUIRED` | Check the purchased items, the effective term and the approved assignment. |
| `AGREEMENT_REVIEW` or `NO_SUPPORT` | Compare the duty and coverage on every affected path. Resolve conflicts with the parties involved. |
| `DISABLED` or `OUTSIDE_POLICY` | The owner paused action or excluded this kind of impact. |
| `REVIEW_REQUIRED` | Inspect the case and supporting records. A failed transaction keeps the observation and discards partial effects. The next assessment retries eligible actions on a live episode. |
| `SETTLED_BY_STAFF` | Staff resolved an outstanding hold. Confirm the incident and deadlines. No late notice is sent. |
| `ASSESSED`, `RESTORED` or `POLICY_CHANGED` | Check the recorded effects. A changed policy holds the recovery notice. |

A direct alarm can occur at the same time as a component failure. The deepest fault is useful for diagnosis. Permission checks also include the direct alarm and every limiting resource observation. An unrelated failure behind a sufficient backup cannot supply permission for a different fault.

## Follow the case and recovery

An interruption can open one internal trouble ticket and one corresponding customer case. The ticket routes to the signed support team. Staff work on that ticket, including paging and independent supplier commitments. Customers with site view and support can open [their case](reference/assurance.md#getservicecase) and check customer deadlines using a separate reference.

The case heading follows the latest assessed impact. **Opened for** preserves the original reason. The observation time is the oldest reading supporting that assessment. An uncertain case shows the assessment time instead. **Verifying recovery** means the readings still need to meet the recovery rule.

If an impairment becomes an outage, staff see the outage on the same ticket. Review its priority and check current permission for any customer update. Monitoring keeps manual edits, deadlines and the opening severity. Only a staff edit changes priority. The inbox preserves the notice as issued; use **Check current cases** to see changes. A change in severity never resends an interruption notice.

Only the monitoring case follows the verified recovery. A [private report](support.md) about the same service stays open for a separate answer.

A permitted notice appears once in the [site inbox](reference/assurance.md#listservicenotices). Acknowledging it changes only the reader's receipt. To deliver new notices to an external customer system, configure a [service notice route](notice-delivery.md). Inbox access and receiver approval are independent. OpenMSP sends no email, text messages or supplier instructions from the inbox.

If `closure_pending` is set, a work transition failed after recovery. Check the private incident, correct the blocking condition and use `TransitionWorkItem` to resolve that incident at its current version. Recheck the action for `SETTLED_BY_STAFF`. This preserves the actual time and identity of the staff decision.

[Verified recovery](impacts.md#prove-recovery) resolves the incident and settles customer resolution clocks even if the right to send notices has expired. Supplier commitments remain independent. A recovery notice requires an earlier interruption notice, the same policy revision and current authority on the original paths. A new interruption receives its own reference.

Use the [synthetic scenarios](../tests/assurance/) to verify a policy change before enabling it. Check customer permissions again after revocation, show that an unsigned input holds action and confirm that repeated observations leave one case per interruption.
