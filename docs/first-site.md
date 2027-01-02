# Hand over a first site

Start with an empty synthetic company in a [private local store](workspace.md#use-a-private-local-store). Use a new store and key for the exercise. Unlike `demo`, a private store keeps its records across a server restart. Never initialize an existing store.

## Choose a template and resume

1. **Provider owner or company administrator:** open **Sites**, then **Managed network**. Enter the site name, permanent code and time zone. In **Access**, [designate the onboarding lead](sites.md#designate-an-onboarding-lead). Give a separate customer signatory `VIEW` and `SIGN_OFF` and a requester `VIEW` and `SUPPORT`. Use different synthetic accounts for the three people.
2. **Lead:** open the location under **Sites**, then **Setup** and select **Managed network**. Bookmark the page. After any interruption, sign back into the same company and reopen the bookmark. Without it, find the site by code and choose the template again. Check **Assets** by serial and purchase reference before repeating any work.
3. Return to **Setup** after each change. **Next** names the responsible person or role. If it shows only a role, confirm the person with the administrator. Only site administrators and the appointed lead see suggested customer contacts. A suggestion does not confer access.

The bookmark selects a template and optionally a delivery. The guide reads the current records and suggests contact instructions for a blank proposal. Switching templates does not create records, replace the saved scope, publish terms or carry an approval forward.

## Verify two devices and one delivery

| Who | Action | Check before continuing |
| --- | --- | --- |
| Lead | [Preview and import one purchase](assets.md#in-the-workspace) with three distinct serials. Install `N-101` at `west` and `N-102` at `east` and put both in service. Keep `N-103` in stock. | **Setup** shows two installed units out of three. |
| Administrator, lead and source worker | [Enroll a source and map both positions](inventory-workspace.md). Send a fresh declared report including a third position, `annex`. | **Unexpected device at annex** links to the open review. Inspect the positions, correct the report and send a later reading. The lead must [resolve the review](inventory-workspace.md#resolve-discrepancies) against that reading with a reason and evidence. |
| Lead | Map a healthy [monitor](monitoring.md) to the east resource and the resource to an [Internet delivery](service-map.md). Select that delivery in **Setup**. | **Missing repair duty** is not an invitation to sign. A site can have a working signal but no support promise. |
| Provider owner | [Publish the agreed customer terms](agreement-workspace.md#prepare-a-provider-agreement) covering this delivery, with `repair` allowed. For this trial set first response to 30 minutes and resolution to two hours. | **Repair covered** and **Support coverage** show the selected delivery and its targets. Do not override a real exclusion. |
| Lead | In **Prepare**, select a staffed response team, internal runbook and the critical monitor. Include both unit references and contact instructions. Check readiness, correct any blockers, request lead approval, inspect **Lead review**, record the decision and submit for sign-off. | The customer can open the two-device summary in **Handover**. Leave that review open without signing. |

## Replace the east unit before sign-off

1. Have the source report `N-103` at `east` in place of `N-102`. Stop the private server, restart it with the same store and key, then reopen **Setup**. The changed identity supersedes the earlier review. The customer's old approval must fail. Check there is still one site and three units.
2. The customer withdraws the pending handover. A direct swap cannot change equipment under that review. The lead can now [swap the units](assets.md#replace-an-installed-unit), map `east` to the replacement and bind the service resource to it. Send a matching [fresh report](inventory.md#record-evidence) after the manifest change and resolve the open discrepancy.
3. Update the summary to identify `N-103`, check readiness again and repeat the [lead review and submission](handover-workspace.md#prepare-support). The old approval still fails. The preparer, lead and submitter cannot sign as the customer, even under another role.
4. The independent signatory reviews the new terms in **Handover** and accepts. Confirm **Ready for support**. If this delivery has a purchase link, also check [activation](service-activation.md). The guide checks the delivery's signed inputs and purchase status separately from the repair terms.
5. **Requester:** in [Cases and notices](support.md#use-the-workspace), report the east replacement problem against **Internet** under `repair`. Check the delivery on the new case and both customer deadlines. An earlier request before sign-off must not create a case.

## Repeat for cold storage

Choose **Cold storage** for another synthetic location. Use a declared temperature reading and a [monitored cold-room delivery](service-map.md#try-a-monitored-cold-room). No interface name, network counters or router purchase is needed. With no installed assets, include a fresh healthy critical signal in the scope. Confirm the contact instructions refer to cooling alarms, then repeat coverage, independent acceptance and a repair request.

## Time the first company

The proposed target is **less than one business day** from starting company registration to independent acceptance. Agree the working hours and time zone before the trial. Include waits and rework in elapsed time. Time active work separately by role; pause that timer while waiting. Record the first successful requester case as a separate confirmation. On an empty **Sites** page, **Next** names the administrator or owner who can register the first location.

The checked-in [timing record](../evidence/first-site/timing.json) keeps every human-trial field `null` until someone observes a real trial. It stores the automated exercise separately so machine timings cannot be mistaken for hands-on time, waits or interventions.

| Observation | Human trial |
| --- | --- |
| Working hours, zone and date | Not recorded |
| Start, acceptance, first successful case | Not observed |
| Active minutes by role and total | Not observed |
| Wall time and elapsed business minutes to acceptance | Not observed |
| Waits, start/end and cause (reports, restart, decisions) | Not observed |
| Corrections, prompts or takeovers: count, who intervened and why | Not observed |
| Result against target and whether unassisted | Not established |

An automated local exercise using synthetic roles and 78 RPC calls took 5.851 seconds to acceptance and 5.920 seconds through case and count checks. Five deliberate waits for fresh readings took 5.101 seconds, the process restart took 0.037 seconds and the remaining machine work took 0.782 seconds. Three scripted corrections covered the extra position, missing duty and replacement review. These are not human hands-on times, customer testimony or a pass against the business-day target.

## Repeat the automated checks

From the [development checkout](development.md#build-and-test):

```sh
blood test tests/readiness/first_site.blood tests/workspace/handover/setup.blood tests/state/readiness/setup.blood --engine native
```

The [two-device test](../tests/readiness/first_site.blood) reopens an encrypted disposable store with a simulated clock. It checks unchanged state on retries and refusals, then verifies the case and deadlines, and checks that the [timing record](../evidence/first-site/timing.json) leaves human observations unrecorded while keeping the automated exercise arithmetic separate. It does not time a server restart. The [workspace tests](../tests/workspace/handover/setup.blood) cover form corrections, template selection, customer isolation and a cold-room report. The [finite model](verification/equipment.md#approve-replacements-and-hand-over-support) checks 56 states and 672 generated edges, not all possible site histories.
