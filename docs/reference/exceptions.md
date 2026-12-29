# Inventory exceptions

[Command reference](../reference.md) · [Access and retries](../commands.md)

See [accepting a risk](../exceptions.md) and [site handover](../readiness.md). Use a fresh `idempotency_key` for each write. Supply the deadline as an RFC 3339 instant in whole seconds.

## RequestInventoryException

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `review_id`, `expected_version` of that open review, `owner_team_id`, `owner_id` of an available member, `due_at`, `risk`, `safeguard`, `reason` and `evidence_reference`. The first two descriptions are visible to customers. Returns a pending `exception`. Check the [eligibility rules](../exceptions.md#check-the-discrepancy) before requesting a variance.

## ListInventoryExceptions

Read · Access `any` · Scope `tenant` · Retry `read_only`

Provide `site_id` with active `VIEW` and optional `page`. Returns `exceptions` with the customer-facing terms, status and `active` flag. An independent customer reviewer with `APPROVE` receives a `review_token` bound to their account and role plus a `can_approve` flag on a pending proposal. The issuer and risk owner cannot vote. If the evidence or owner is unavailable the reviewer may still reject the proposal. Closing the underlying discrepancy prevents either decision or a revocation from changing its outcome. Staff can also see the named owner and supporting evidence.

Only staff receive `risk_review` on the most recently approved exception for an open review, provided that approval has not been revoked. Pending and rejected proposals never replace it. The list computes these fields at read time.

| Field in `risk_review` | Meaning |
| --- | --- |
| `overdue` | True from the approval's `due_at` instant. The expired exception remains inactive. |
| `owner_available` | Whether the recorded `owner_id` is available and still belongs to the assigned team. |
| `observation` | `SAME_DISCREPANCY`, `CHANGED_DISCREPANCY` or `NO_DIFFERENCE` for a fresh comparison. Otherwise `STALE`, `UNOBSERVED`, `UNMAPPED` or `PAUSED`. |
| `sequence` | The observation checked, including a stale one. Omitted when there is no applicable observation. Compare it with the exception's original `accepted_sequence`. |

## DecideInventoryException

Write · Access `any` · Scope `tenant` · Retry `require_key`

Supply `site_id`, `exception_id`, `expected_version` of this exception, `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. Requires an independent customer reviewer with `APPROVE`. Returns the decided `exception`. An approved variance does not supply sign-off.

## RevokeInventoryException

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `site_id`, `exception_id`, `expected_version` of the proposal or approval and `reason`. Requires `APPROVE`. Returns the revoked `exception`. This removes its effect immediately and preserves both decisions.
