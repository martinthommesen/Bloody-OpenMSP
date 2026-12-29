# Review an accepted service

A service delivery lead and a customer can disagree about a missing measure, who should answer the next call or when a fee was earned. Start with the same delivery and keep each party’s evidence and decisions separate. The [design decision](adr/0005-service-decisions.md) explains what the application pins and why.

## Run the review

For a quick replay, run the following from the checkout root with [Blood 0.0.23](development.md). The first command uses a fresh encrypted store, a clock set by the test and separate customer sessions. It submits a signed challenge, runs the timer worker twice, checks a download and reopens the store. The second compares the three sites. Both discard the synthetic data.

```sh
blood test tests/decisions/integrated --engine native
blood test tests/decisions/carrier --engine native
```

For an interactive review, use a **fresh v25** [private local store](workspace.md#use-a-private-local-store). Preserve earlier databases separately. Keep provider, customer and finance identities in separate browser profiles. Use a different key per person and dummy references throughout. The sample fields below assume an active delivery for 100 seats at £20 per seat per month.

1. Complete a [site order](site-orders.md), obtain the designated lead’s approval and independent customer [support handover](readiness.md), then have the customer approve the [delivery assignment](service-activation.md). Publish a [customer agreement](agreements.md) with an eligible duty for this service. Add a separate supplier clause for the upstream examples.
2. If you start in **Organizations**, choose **Open queue** for the company. Open **Site services → Services** and select the delivery. Follow **Service decisions**, or open **Site services → Service decisions** and select the site. Provider staff can choose **Start a review**. If no line appears, check the activation, signed handover, subscription dates and agreement duty.
3. Choose the review and purchased item. Confirm the delivery, duty and clause revision. Complete the form, select **Review details**, check the summary and choose **Confirm and save**. Return as the named customer or reviewer for their step. **Review history** preserves each earlier version under the reader’s current permissions.

Two purchases can cover the same service for the same month. For a period review, match the **Activation** ID in the queue to the entry under **Service orders → Activations**. Open **View current activation** to check the signed items. The decision, confirmation and review history show the activation version used when the period was proposed. The current assignment may have changed since then.

The [command reference](reference/decision-core.md) lists rights and request fields for each role. To check the selection from a local owner shell, replace the sample selectors with your company and site. Use an [authenticated client](transport.md#call-from-a-client) for the other identities. Keep tokens out of shared logs.

```sh
./openmsp call ListSites '{"tenant_id":"acme"}'
./openmsp call ListServiceDecisionScopes '{"tenant_id":"acme","site_id":"SITE"}'
./openmsp call ListServiceDecisions '{"tenant_id":"acme","site_id":"SITE"}'
./openmsp call GetServiceDecision '{"tenant_id":"acme","site_id":"SITE","decision_id":"DECISION"}'
./openmsp call VerifyAuditChain '{"tenant_id":"acme"}'
./openmsp verify-store
```

## What each person checks

- For a **period review**, use the [schedule and reports](reference/decision-period.md) for the next full month. Obtain customer approval before measurement starts. At period end, have separate people report observations from the two agreed sources. The buyer can challenge the maintenance notice. The named support reviewer chooses a calculation or requests corrective work. See the [three-site replay](verification/decision-carrier.md) to exercise the dates without waiting a month.
- For a **service change**, use one [takeover batch](reference/decision-transfer.md) for two purchased lines. Authorize each scope as the buyer. Have the incoming responder exercise support and the buyer accept the covered line. Give the line with overlapping dates a contingency owner and a review date. Ask a separate finance reviewer to investigate the difference between £2,000 and £2,050. For a routine change, reference the last accepted alias.
- For a **supplier renewal**, offer [80 seats](reference/decision-renewals.md) to the buyer. In the provider view, reserve five seats and keep five spares. After the buyer approves, [review supplier eligibility](reference/decision-renewals.md#reviewsupplierrenewal) for `REDUCE`. Check that the 70-seat floor permits 90 seats. Plan that quantity and record an uncertain supplier receipt before the approval deadline. At or after the effective date, have another operator verify the actual quantity and first charge. Compare a fixed 41-minute response against a signed hour and a proposed 30 minutes. The replay changes no promises.
- For an **exit exercise**, select the accepted line from the takeover for a [timed exercise](reference/decision-transfer.md#planserviceexit). Authorize the packet as the buyer. Have the named alternate start the clock and reconstruct the six facts from the permitted records. Mark escalation as rehearsed. An independent reviewer assigns a correction. Retest before downloading the risk record.
- For a **service outcome**, choose a [synthetic departure](verification/decision-outcome.md#replay-the-synthetic-departure). Authorize the effects, finality interval and £45 fee. Record a handoff, a failed check and manual rework on the same incident. After new independent proof and the waiting interval, the customer can accept the result. A provider then proposes the fee once. The private local draft has no decision authority.

For [financial review](reference/decision-finance.md), sign in as an independent owner. Check one proposal, party, amount, currency and destination at a time. A service credit also requires the original bill line and its remaining balance. Record uncertainty, acknowledgement and settlement as separate observations. To reduce an acknowledged amount, request new customer consent and separate export authority. The application never transmits the packet or transfers money.

## Acceptance scenarios

Use synthetic parties and a fresh local store. These are acceptance criteria for local evaluation. No exercise authorizes a production change, supplies a compliance verdict or establishes demand.

| Journey | Required observation | Hold or reject |
| --- | --- | --- |
| Review a period | A customer approves an exact-minute schedule for one accepted service. Enumerate every due measure, including a quiet month. Compare the provider and permitted witness, challenge an exclusion and retain both calculations. A separate reviewer can require corrective work or close with a reason. | Keep an absent, late, contradictory or inadequately covered reading visible. Never convert samples to exact downtime. No automatic approval at the deadline. Preserve prior terms and decisions after correction. |
| Change operator | Reconcile incumbent and incoming identifiers, coverage, duties, open cases and charges by purchased line. Exercise actual support routing. Let a buyer sign the supported line and name a contingency on the other. Repeat for a routine change. | Detect missing support, orphaned evidence, conflicting ownership and overlapping charges. Preserve the original duty, service ID and frozen bills. Finance reviews the comparison separately. |
| Renew a commitment | Show the buyer an exact offer for 80 of 100 seats. Check current usage, reserves, dependencies, floor, supplier term and cutoff privately. Record the reviewed plan, supplier response and independently observed result. Replay a fixed 41-minute response against 60 and 30 minutes. | Hold an ambiguous match, stale feed, expired approval or uncertain execution. No repeated supplier action. An unknown response stays unknown. A proposed target cannot change the signed promise or supplier clock. |
| Exercise continuity | Give the named alternate a buyer-authorized minimal record. Time reconstruction of service, next duty, outstanding obligations, evidence and escalation owner. An independent reviewer records gaps, assigns corrections and retests. | Distinguish demonstrated, rehearsed and untested steps in the scoped risk record. Exclude credentials, private costs and other tenants. No switchover. |
| Price an outcome | Follow one approved departure through a handoff, retry, independent proof, reopening and finality. A reviewer accepts it before a single charge is proposed. Track authorized export, receipt and a later correction separately. | An assertion or attempt cannot prove completion. Keep costs private and retain one unit through rework. Invalidate stale proof. A manual path must work without AI. |

## Shared carrier example

Check the warehouse’s backup, a confirmed interruption at the store and missing evidence at the clinic separately. For the store, 60 unavailable minutes in 43,200 gives 99.8611% availability. An illustrative 99.9% rule with a 5% remedy on £2,000 yields a **£100 proposal**. If an authorized reviewer substantiates 20 exempt minutes, the same facts give 40 unavailable minutes in 43,180, or 99.9074%. The new computation has no credit. Preserve the dispute and both versions. A supplier claim needs its own clause, standing, time limit and unique event.

## Verification gates

Follow the [verification guide and acceptance matrix](verification/decision-core.md) and compare the [recorded local results](verification/decision-run.md). Repeat the actions through the command registry and the workspace under separate principals. Confirm tenant, site and party boundaries on list, detail, history, export and replay. Exercise duplicate and stale requests, suspended access, grant revocation, a failed secondary write and restart. Check the audit chain and the original invoice. Run the [Blood package checks](development.md#build-and-test) including exhaustive finite models before relying on the local result.
