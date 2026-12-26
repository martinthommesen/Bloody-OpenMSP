# Evaluate obligations and support entitlements

Two companies can depend on the same equipment and have different support rights. A refrigerated warehouse may be entitled to a repair within one business hour. Its maintenance contractor may separately owe a response within fifteen minutes. Preserve both promises, their responsible parties and their clocks. A supplier obligation by itself gives no authority to open a customer case or send a notification.

Use [the agreement commands](agreements.md) to publish, withdraw or look up a company's obligations.

The pure Blood module `openmsp.terms` evaluates one duty on one verified path. Follow the [service boundaries decision](adr/0003-service-boundaries.md) to keep purchases, agreements, delivery, observations and cases distinct. These rules have no storage, network or clock effects. Authorization, publication, historical records, impact confirmation and external actions belong to the caller.

## Bind an agreement

1. Select the authorized company. Verify each referenced site, service, resource, asset, party and calendar in its governing scope. Only the storage binder supplies the same optional `withdrawn_at` cutoff to every revision of a withdrawn agreement. Keep shared supplier or provider evidence out of customer responses.
2. Parse a [Revision](../domains/terms/contract.blood) with Blood's strict JSON decoder. Unknown fields fail. Supply a stable `agreement_id`, positive `version`, `company_id`, `starts_at`, optional `ends_at` and at least one clause. Use nonnegative whole Unix seconds through 9,223,372,036. The start is inclusive, the end exclusive. A zero or omitted end is open.
3. Use `openmsp.terms.validate(revision)?` to check one record. Before publishing, call `validate_history(revisions)?` with the proposed revision and the existing history in the same transaction. A duplicate version or a higher version starting earlier fails. Preserve previous revisions unchanged. The caller owns write authorization, optimistic concurrency and idempotency.
4. Build a [Subject](../domains/terms/contract.blood) from authoritative service relationships and event time. Supply `company_id`, the exact `duty`, `at` and every established `site_id`, `service_id`, `resource_id` and `asset_id` on the path. Never let an incoming report choose the tenant or omit known links to avoid a restriction.
5. Evaluate `openmsp.terms.resolve(revisions,subject)?`. On [Invalid](../domains/terms/invalid.blood), stop every automatic effect. Use `error.message()` to explain the validation problem. Use the two final permission flags described below only after independently checking service readiness and confirming actual impact.

A sample customer-facing revision covers restoration at a depot, excluding one standby asset.

```json
{
  "company_id": "north",
  "agreement_id": "operations",
  "version": 1,
  "starts_at": 100,
  "ends_at": 150,
  "clauses": [
    {
      "id": "recovery",
      "scope": { "kind": "SITE", "id": "depot" },
      "exclusions": [{ "kind": "ASSET", "id": "standby" }],
      "duty": "restore",
      "party_id": "provider",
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
          "calendar_id": "local",
          "calendar_version": 1,
          "pause_on_states": ["WAITING_CUSTOMER"]
        }
      ]
    }
  ]
}
```

At second 110, this subject has permission to open a case and no permission to notify.

```json
{
  "company_id": "north",
  "site_id": "depot",
  "service_id": "storage",
  "resource_id": "control",
  "asset_id": "pump",
  "at": 110,
  "duty": "restore"
}
```

Changing `asset_id` to `standby` triggers the exclusion. Omitting that ID leaves the exclusion unresolved. Both stop automatic action. At second 150 the promise has expired.

## Understand overlaps

[Revision selection](../domains/terms/history.blood) works independently for each company and agreement. Input order has no effect. The highest version that has started replaces the complete previous revision. Two versions may start at the same instant. A future version does not affect an earlier decision. An expired replacement, narrower scope or removed duty cannot revive the previous grant.

A duty is a stable identifier chosen by the service owner, for example `restore` or `replace`. Use separate duties to evaluate separate support entitlements. A scope selects a `COMPANY`, `SITE`, delivered `SERVICE`, logical `RESOURCE` or individual `ASSET`. The company scope ID must match the revision owner. Identifiers are exact and case-sensitive. Blank values, outer whitespace and ASCII control characters are invalid in references. Exclusions use distinct scopes on other dimensions of the same path. Any matching exclusion removes its clause from active entitlements.

Separate agreements may overlap at several scopes. A more specific agreement does not silently override another one. The customer may have purchased two applicable commitments. The resolver keeps their individual intervals, duties, parties and deadlines. If two distinct parties claim `ACCOUNTABLE` for the same customer duty, the decision requires review. A supplier's separate responsibility never displaces the customer's provider.

| Field | Interpretation |
| --- | --- |
| `promise` | `CUSTOMER` describes the customer-facing agreement. `SUPPLIER` records an independent supplier commitment. |
| `party_role` | `PROVIDER`, `CUSTOMER` or `SUPPLIER`. A customer cannot be the supplier party in a supplier commitment. A supplier cannot be the named party in a customer commitment. |
| `responsibility` | `ACCOUNTABLE`, `RESPONSIBLE`, `CONSULTED` or `INFORMED`. Only an accountable or responsible provider on a customer promise can set customer permissions. |
| `support`, `automatic_case`, `notification` | Choose `ALLOW` or `DENY` independently. An omitted permission defaults to `UNSPECIFIED`. A clause with only an action grant cannot borrow support from another clause. |

## Multiple affected paths

To discover support labels, leave the duty blank. Use [`support_duties`](../domains/terms/discovery.blood) for one authorized path or `shared_support_duties` for all confirmed paths on the affected delivery. History is selected once at the shared instant. A common label requires an eligible grant on every route and a coherent combined decision. Two independently covered routes can have different accountable providers. In that case the common picker omits the duty.

Use [`resolve_paths`](../domains/terms/paths.blood) on verified subjects for the same company, delivery, site, duty and second. Supply each affected resource once. A clause covering the entire site can match several resources. The resulting decision keeps that clause once, preserves its exclusion evidence and lists the individual subjects in resource order.

Every path must have its own support and action permissions. If the primary line permits notifications and the standby link does not, losing both links cannot authorize contact. Check `UNCOVERED_PATH`, `PARTIAL_CASE_COVERAGE` and `PARTIAL_NOTIFICATION_COVERAGE` when the combined terms appear to permit more than an individual path does. Resolve conflicting responsibility even when each path has one clear owner on its own.

## Use the decision safely

The [decision](../domains/terms/decision.blood) preserves the assessed subject. `customer` and `supplier` contain applicable evidence. `inactive` explains future, expired, withdrawn and superseded matches. At or after a terminal withdrawal, `withdrawn_at` explains why no revision applies, including any that had been scheduled. The `superseded_by` value identifies the governing version even if its new scope omits that duty. `excluded` identifies each matched or unresolved exception. Each entry includes the source agreement, version, effective interval and complete governing clause. Other companies, unrelated duties and unrelated primary scopes supply no evidence.

The [permission rules](../domains/terms/policy.blood) report each raw outcome as `ALLOWED`, `DENIED`, `MISSING` or `AMBIGUOUS`. `support_eligible` requires unambiguous support, no competing accountability and no matching or unresolved customer exception. Use **`automatic_case_allowed`** to gate automatic case creation and **`notification_allowed`** to gate customer notification. Each requires an active customer promise explicitly granting both support and that effect. A conflict about one effect blocks that effect alone. A support conflict, competing accountable parties or a matching or unresolved customer exclusion blocks both. Supplier clauses never contribute customer permissions.

Inspect `requires_review` and `concerns` alongside the evidence. A false review flag cannot grant missing permission. Recompute against the current authorized path before an effect or retry. Do not trust a decision supplied by a client. The raw record includes provider and supplier detail. Project only the evidence the recipient may see.

## Start clocks separately

For each applicable clause, preserve the agreement, version and clause ID with every clock. Use [the service timer types](../domains/sla/clock.blood) and [calendar calculations](../domains/calendar.blood). The pure assessment does not start timers, infer time zones or project deadlines. Its caller binds a verified business calendar for each clock and owns all accrual, pauses and durable cursor changes.

A clause can have one `first_response` and one `resolution` clock. Targets range from 1 to 31,536,000 seconds. A business clock requires `calendar_id` and a positive `calendar_version`. Omit both for continuous time. The decoded defaults are an empty ID and version zero. The default `pause_on_states` is empty. Explicit pause states must be distinct, valid and nonterminal. For identical calendars and pause sets the response target cannot exceed the resolution target. Durations across different business schedules require calendar evaluation.

## Verify changes

Run `blood test tests/terms/binding.blood tests/terms/paths.blood tests/terms/promises.blood tests/terms/validation.blood tests/state/terms --engine native`. The [examples](../tests/terms/) cover refrigeration and voice service. Run `blood test tests/terms/generated.blood` for generated history permutations and serialization checks.

| Native proof | Finite coverage |
| --- | --- |
| [Multiple paths](../tests/state/terms/paths.blood) | 68 states and 1,292 edges cover independent action grants, accountable parties, missing coverage, duplicate terms and path ordering. |
| [Scopes](../tests/state/terms/scopes.blood) | 70 states and 910 edges cover five path dimensions, seven evidence cases and both promise directions. |
| [Revision windows](../tests/state/terms/history.blood) | 120 states and 1,560 edges cover six instants, five changes including withdrawal and inconsistent history, both input orders and a same-second correction. |
| [Effects](../tests/state/terms/permissions.blood) | 216 states and 3,672 edges cover all 27 permission triples across eight overlapping agreements. |
| [Clocks](../tests/state/terms/clocks.blood) | 56 states and 896 edges cover fourteen clock settings, both party directions and both metric orders. |
| [Validation](../tests/state/terms/validation.blood) | 36 states and 684 edges cover 18 configuration and history cases across two duty codes. |

The proofs cover these finite decision inputs. They do not establish the accuracy of an incoming signal, underlying dependency links, caller authorization, calendar data or external delivery.
