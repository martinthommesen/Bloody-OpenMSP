# Hand a site to support

A matching report from a cold room controller is provisional. The designated onboarding lead must approve the installed equipment, signals and response plan. An independent customer signatory then accepts the handover before the site becomes ready for support.

For an existing v25 installation, [check the original store](store-formats.md#check-an-existing-installation) and skip `init-store`. A fresh store has no companies or sites. Keep v24 and earlier databases with their matching builds and protect each key separately. To try v25, use a separate store and a new key. There is no migration.

Use the [handover workspace](handover-workspace.md) to complete these steps in the browser.

## Prepare the handover

1. Create a [team](reference/organization.md#upsertteam) and add the people who will respond. Set `config.minimum_responders` to 1 to 256 available members or omit it for a minimum of 1. A member whose directory account is disabled, removed or shredded does not count. This check verifies roster capacity. Use [on-call scheduling](on-call.md) for shift coverage.
2. Publish a company-local [runbook](knowledge.md) with `MSP_INTERNAL` visibility. Keep internal recovery steps in the runbook. Write a short customer-facing summary with contact instructions.
3. Reconcile the equipment at the site. Every installed unit must be in service and mapped. Check each enabled source against fresh observations. Resolve discrepancies or obtain [explicit approval for an eligible temporary exception](exceptions.md). Changing the submitted list cannot exclude equipment at the site.
4. Select critical [monitors](monitoring.md) and accepted [shared resources](sharing.md) at this site. You can choose up to 128 of each. A site with no installed assets needs at least one of these signals. Each one needs a fresh, healthy observation at submission and sign-off. A chart-only reading cannot establish that service works.
5. As an operator, provider owner or company administrator, run [CheckSiteReadiness](reference/readiness.md#checksitereadiness). Replace each identifier below with the one returned by its command. For a revision use the current `readiness.version` from `GetSiteReadiness`. Use 0 before the first submission.

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "expected_version": 0,
  "support_summary": "Contact the operations desk to report an alarm at the receiving dock.",
  "config": {
    "team_id": "dispatch-team-id",
    "runbook_id": "local-runbook-id",
    "minimum_responders": 2,
    "monitor_ids": ["cooler-signal-id"]
  }
}
```

For an externally supplied service, pass the local resource IDs in `config.shared_resource_ids`. Use [ListServiceResources](reference/service-map.md#listserviceresources) with the receiving `site_id` and select rows marked `shared_inlet`. The provider can include a shared line without adding a copy of the carrier equipment. The customer sees the count in `shared_resources`.

Check the returned `blockers`. A preview writes nothing. Resolve each blocker, then repeat the check. A pending or accepted handover needs withdrawal before a new draft can replace it.

## Obtain lead approval

1. As an owner or company administrator, [designate an operator](sites.md#designate-an-onboarding-lead) for this site. Staff can prepare evidence before the appointment.
2. As staff, send the checked input to [PrepareSiteOnboarding](reference/readiness.md#preparesiteonboarding). Add the preview's `onboarding_version` and a new `idempotency_key`. The private draft includes all installed units and enabled sources at this site. A new draft supersedes an earlier decision, even if only the customer summary changes.
3. As the designated lead, read [GetSiteOnboarding](reference/readiness.md#getsiteonboarding). Check the equipment, source and manifest revisions, observations, team, runbook, selected signals, exceptions and customer instructions. Send [DecideSiteOnboarding](reference/readiness.md#decidesiteonboarding) with your own token and the draft version. Reopen the review if another report arrives. Reject incorrect terms and ask staff to prepare a corrected scope.

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "expected_version": 1,
  "review_token": "copy-from-the-lead-review",
  "decision": "APPROVE",
  "reason": "Inspected both controllers and checked the response plan",
  "evidence_reference": "installation/47",
  "idempotency_key": "dock-lead-47"
}
```

Approval verifies fresh matches. An accepted [temporary exception](exceptions.md) still shows the underlying discrepancy. Neither action starts support.

As staff, send [SubmitSiteReadiness](reference/readiness.md#submitsitereadiness). Copy the approved draft's `onboarding.version` into `onboarding_version` and `onboarding.handover_version` into `expected_version`. In this first submission the draft has reached revision 2 but the customer has no prior handover, so the two numbers differ. The server takes the exact terms from the lead-approved revision. It rechecks the evidence and the lead's authority.

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "onboarding_version": 2,
  "expected_version": 0,
  "idempotency_key": "dock-submit-47"
}
```

## Review as the customer

A different person must sign off. Use a company administrator or a client or requester with active `VIEW` and `SIGN_OFF` [rights at the site](sites.md). An owner or operator acting for the provider cannot accept on the customer's behalf. The preparer, lead and submitter cannot sign for the customer, even under a different role.

1. Read [GetSiteReadiness](reference/readiness.md#getsitereadiness). Check the support summary, installed asset count, service signals and any listed exceptions with their safeguards and deadlines. Inspect the site inventory through [ListAssets](reference/assets.md#listassets) and health through [GetSiteHealth](reference/performance.md#getsitehealth). The customer view omits raw source reports, staff identities and internal procedures.
2. Send [DecideSiteReadiness](reference/readiness.md#decidesitereadiness) with the version and review token. Give a [visible reason and an opaque evidence reference](operational-reviews.md#choose-a-field). The server rechecks access, the proposal and its current evidence in one transaction. Rejection preserves the evidence and requires a new submission.
3. Confirm that the latest `GetSiteReadiness` returns `ready` as true. A retry receipt describes a prior action. It cannot establish current readiness.

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "expected_version": 1,
  "review_token": "copy-from-the-proposal",
  "decision": "APPROVE",
  "reason": "Checked equipment, monitoring and contact procedures",
  "evidence_reference": "site-acceptance/47",
  "idempotency_key": "dock-approval-47"
}
```

A new approval creates a distinct internal acceptance ID. This lets staff follow an approved scope across inventory events. The signed-off record identifies an authenticated business decision. It does not supply a legally certified digital signature. Keep the referenced document in the approved record system.

Once the handover is ready, use [service activation](service-activation.md) to review how purchased items map to actual deliveries. Each activation has its own customer decision.

## Maintain support

- `UNPREPARED` means no submission exists or this is a preview. `AWAITING_SIGN_OFF` requires an independent customer decision. Only `READY` permits use as a current handover.
- `BLOCKED` means that evidence or a binding changed. Restore fresh observations or minimum staffing and check again. A new site address or time zone, site reactivation, changed installation or source, revised runbook or selected monitor revision requires a fresh lead decision and handover. Restoring a previous address or time zone still requires a new decision. Changing a department or rotating staff while retaining sufficient coverage leaves the decision intact.
- `REJECTED` and `WITHDRAWN` stop the handover. Use [WithdrawSiteReadiness](reference/readiness.md#withdrawsitereadiness) to withdraw a pending or signed-off handover with its current version and a reason. This retains the original decision, history and evidence.
- After sign-off a failure in a selected monitor calls for support. The failure does not invalidate the agreement to provide it. Evaluate health, impact and entitlements independently. A technical readiness result alone grants no new customer entitlement and sends no notification.

The lead appointment must remain valid through customer acceptance. If it ends or changes before then, prepare a new scope for the current lead. A later shift change does not withdraw a signed handover. Identical equipment polls extend freshness. Changes to normalized evidence advance the [installation evidence revision](inventory.md#read-the-result), even if a later report restores the original values.

Routine maintenance leaves a signed handover in force when the unit stays in place. A fresh matching report keeps the same installation approval. A new handover must wait for the unit to return to service. Moving a unit during maintenance requires fresh approval, even if it moves back.

An [approved exact substitution](replacements.md) can revise the accepted equipment manifest when a fresh report confirms it. All other manifest changes require a new decision. Replacement plans still require the exact asset versions the customer approved.

`MISSING_SHARED_RESOURCE` means a selected connection is unavailable at this site. Check that both companies are active and the offer is still accepted. `SHARED_RESOURCE_UNVERIFIED` means a selected connection lacks a fresh healthy reading for a new handover. After sign-off a failed or late reading still needs the support team. Revocation, expiry or a replacement offer invalidate the old signature, even if a new connection uses the same resource. Staff can check `evidence.supplies` for the local resource, signal and observation times.

Use [ListOnboardingHistory](reference/readiness.md#listonboardinghistory) to compare the original vote with its current status. Staff can use [ListReadinessHistory](reference/readiness.md#listreadinesshistory) to inspect the actors, revisions and evidence references recorded at each decision. Check `evidence.signals` for the health, observation times, units, readings and threshold states evaluated at submission and decision. The snapshots survive rotation of monitor history. New samples change the live assessment without rewriting the signed record.

Run `blood test tests/readiness tests/state/readiness` to check the scenarios and [handover models](verification/equipment.md#approve-replacements-and-hand-over-support). Let Blood choose the engine so it can run the [generated installation comparisons](../tests/readiness/installation_comparison/generated.blood) in the VM.
