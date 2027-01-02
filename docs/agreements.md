# Publish agreements and check support

A company can operate a cold room and buy separate maintenance from an equipment supplier. The provider owes the warehouse a resolution within an hour of business time. The contractor owes the provider a response in fifteen minutes. Both obligations may apply to the same incident. Keep their responsible parties, calendars and targets separate.

[Agreements](reference/agreements.md) capture the published terms for one company. They do not prove that an outside party signed a document. Retain the signed instrument in the authorized records system. Use a short, non-sensitive record reference in the reason. Never put credentials or personal contact data in these records. For local evaluation, use only synthetic data and the [private local setup](runtime.md).

A [subscription](subscriptions.md) records a purchase. Activating it grants no automatic case or notification rights. Use the [service map](service-map.md) to identify the actual delivery and dependencies, then check the current agreement for that company, site, service and duty.

Use the [agreement workspace](agreement-workspace.md) to look up coverage and author terms by name. The command workflow below supports the same operations for integrations.

## Publish a promise

1. As the provider owner, select a company with `tenant_id`. If the company requires temporary access, obtain valid elevation. A tenant administrator can maintain sites and calendars. Only the owner can manage parties and publish, inspect or withdraw the underlying terms.
2. Call `RegisterAgreementParty` with a unique `code`, a display `name` and a `role`. A party is an immutable obligation holder, independent from user roles, groups and grants. For a different contracting identity or role register a new party and publish a replacement. Use `ListAgreementParties` for current IDs.
3. Choose an active site. Collect exact service, resource, equipment, party and calendar IDs in this company. Choose a stable duty name such as `restore` or `inspect`: use 1 to 64 lowercase ASCII letters, digits or interior hyphens. New previews, publications, offered duty labels, customer coverage lookups, support submissions and service action policies require this contract. Provider-only resolution and work binding still accept exact reference-valid historical labels so existing promises remain inspectable. Never transform or reinterpret a stored duty label. Review every included and excluded scope.
4. Check `PreviewAgreement` with the complete proposed terms. Its response confirms the selected schedule and clauses as of that read. A preview does not reserve a code, version or calendar.
5. Call `PublishAgreement` with the full agreement. Give each write a fresh `idempotency_key`. Use the same key and body only to recover the original result after a lost reply. Authorization and elevation apply again on a retry. A receipt does not renew the agreement.

Example request body for `PublishAgreement`, after replacing the two placeholder IDs with real IDs in the company.

```json
{
  "tenant_id": "acme",
  "idempotency_key": "warehouse-004",
  "code": "cold-room",
  "name": "Cold room restoration",
  "reason": "Contract 004",
  "clauses": [
    {
      "id": "recovery",
      "scope": { "kind": "SITE", "id": "site-id" },
      "duty": "restore",
      "party_id": "provider-party-id",
      "party_role": "PROVIDER",
      "responsibility": "ACCOUNTABLE",
      "promise": "CUSTOMER",
      "support": "ALLOW",
      "automatic_case": "ALLOW",
      "notification": "DENY",
      "clocks": [
        {
          "metric_kind": "resolution",
          "target_duration_secs": 3600,
          "pause_on_states": ["WAITING_CUSTOMER"]
        }
      ]
    }
  ]
}
```

This example counts continuous time. For business hours, include the owning company's `calendar_id` and its reviewed `calendar_version` on the clock. A version change before publication requires a fresh review. Publication validates and copies the calendar's version, zone, schedule and holidays. A subsequent calendar change or deletion cannot edit this obligation. Publishing a new version selects the calendar again.

Each publication accepts up to 256 clauses and 256 exclusions per clause. The canonical request body and the serialized map of selected calendars each have a 256 KiB limit. The map counts a shared calendar once, including its key. Each obligation keeps its own target. Codes use up to 64 lowercase ASCII letters, digits and interior hyphens. Use a single line of up to 150 characters for display names or reasons. Calendar snapshots pin the schedule and zone name. UTC needs no zone file. For other zones, Linux and macOS use system time-zone data. On [Windows](development.md#windows-storage-and-clocks), OpenMSP reads the pinned `resources/zoneinfo.zip` relative to its working directory. An unavailable zone stops the affected clock.

A supplier clause sets `promise` and `party_role` to `SUPPLIER` and references the supplier party's ID. Omit the three permission fields. Configure `first_response` with `target_duration_secs` of 900 for the example contractor. The [terms guide](terms.md) explains scope, responsibility, conflicts and exclusions.

## Change control

`ListAgreements` shows the latest record versions, including withdrawn agreements. Filter by `site_id` to review the latest company and site scopes, including local services, resources and assets. A match in this directory is insufficient evidence for support. `GetAgreement` accepts `agreement_id` and returns the latest publication plus revision summaries. Specify a published `version` to review an earlier publication. The agreement's current version supplies `expected_version` for edits.

For a replacement send `agreement_id` and `expected_version` instead of `code`. Always provide the full name, reason and clause array. Use RFC 3339 whole seconds for optional `starts_at` and `ends_at`. The start defaults to the transaction's current second and cannot precede publication or the previous revision's start. The end is exclusive. A missing end is open. A scheduled replacement takes effect at its start. A higher version with the same start is a correction. An expired replacement never revives another revision.

`WithdrawAgreement` requires the agreement ID, expected version and reason. It ends the entire agreement at the current second, including future scheduled terms. It does not rewrite prior publications or depend on a site, supplier, asset or calendar staying available. Withdrawing a restriction today cannot retrospectively authorize yesterday's effect. For a subsequent agreement publish under a fresh code.

### Historical duty labels

A store may contain publications created before the lowercase duty contract. A reference-valid historical label such as `Repair` remains stored unchanged and still participates in revision selection, `GetAgreement`, provider-only resolution and withdrawal or replacement history. Generic integrity still rejects blank, padded or control-character clause evidence. An out-of-contract historical label is not offered by `ListSupportDuties` or `ListBindingDuties`, and customer `GetSupportCoverage` and `RequestServiceSupport` reject it with the duty contract error. To recover, publish a replacement with a contract-valid duty or withdraw the agreement; the old revision stays immutable and becomes superseded or withdrawn. Never rewrite the label, silently drop the old revision or reset the store.

## Check coverage

A user with current `VIEW` access can discover explicit, eligible grants with `ListSupportDuties`. Duty labels are customer-facing, so keep sensitive information out of them. Only contract-valid labels are offered; historical out-of-contract labels remain private in agreement history. Use `GetSupportCoverage` for a `site_id` and `duty`. For one delivered service include `service_id`. The result shows current support, targets, pause states and whether review is needed. It hides parties, supplier commitments, operational evidence, automation policy and calendar contents. A service lookup describes that service at the selected site. It never selects an individual dependency for the customer or authorizes an action.

For private evidence the provider owner calls `ResolveAgreement` with the same fields and any applicable `resource_id`, `asset_id` and RFC 3339 `at`. Resolve one duty at a time. A resource on another active site in the company must be a direct or transitive dependency of this delivered service. An asset on that path must match the resource's equipment. Omitting the asset uses the linked one. An asset outside a delivered service must belong to the selected site. Site ownership and dependencies come from the current inventory. Earlier terms can be evaluated on a verified path. This lookup does not reconstruct historical topology.

When both primary and backup circuits fail, supply `site_id`, `service_id`, `resource_ids` and `duty`. The provider must establish the affected set from trusted observations. The command checks each ID against the current service dependencies and retrieves its linked equipment. An unrelated component, duplicate ID or mixed single and multiple selection fails the entire request. The decision preserves every verified path. [Overlapping terms](terms.md#multiple-affected-paths) can give different answers for permission to open a case and permission to contact a customer.

Use [work deadlines](work-deadlines.md) to bind an open incident, follow its customer clocks and record a supplier's independent progress.

## Use a result in Blood

Call [`agreement_coverage(t,path,duty,at)`](../domains/agreements/coverage.blood) with an authorized transaction, trusted `AgreementPath` and whole Unix seconds. The facade reads the current partition without side effects. Pass all affected resource IDs to [`service_coverage(t,path,resources,duty,at)`](../domains/agreements/paths.blood) for a combined assessment. A failed binding stops processing. Do not accept paths or permission flags from reports or callers as proof of affected services. Independently verify actual impact and a complete path before any effect. Re-evaluate when responsibility, links or time change.

- Use `decision.automatic_case_allowed` and `decision.notification_allowed` separately. A support grant, customer projection or supplier duty alone authorizes neither effect.
- `customer_clocks` contains active accountable or responsible provider promises with explicit, unambiguous support. An exclusion, unresolved exception or disputed accountability blocks eligibility. A disagreement about one automatic action alone leaves the support clock intact.
- `supplier_clocks` contains independent accountable or responsible supplier promises. Each clock identifies its agreement, version, clause, party, terms and pinned schedule. Feed its calendar through the [business clock](../domains/shared/calendar.blood) before charging time. Starting, accruing and settling timers belong to the work lifecycle.
- Preserve the raw decision and publication references inside the provider boundary. The [typed decision](../domains/terms/decision.blood) distinguishes applicable, excluded, expired, future, superseded and withdrawn evidence.

## Verify the boundary

Run `blood test tests/agreements tests/state/agreements tests/state/terms tests/state/reference.blood --engine native`. The [command tests](../tests/agreements/) exercise temporary provider authority, encrypted store reopen, keyed retries, site grants, privacy, cross-site dependencies, calendar changes and terminal withdrawal.

The [agreement proof synopsis](verification/agreements.md#publish-terms-and-bind-duties) and [state checks](../tests/state/agreements/) cover the finite model scope.

The models establish these finite scenarios only. They cannot establish that a reported outage represents a real customer impact or that an external system honored the agreement.
