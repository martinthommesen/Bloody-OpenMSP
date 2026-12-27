# Observed replacements

[Command reference](../reference.md) · [Access and retries](../commands.md)

Follow the [replacement guide](../replacements.md) for evidence requirements. Each write needs an `idempotency_key`. Use RFC 3339 dates in whole seconds. The first instant of the window is included and the last is excluded.

## PreviewAssetReplacement

Read · Access `staff` · Scope `tenant` · Retry `read_only`

Supply `site_id`, `old_asset_id` and `new_asset_id`. Select an installed unit and a spare in local stock. The preview includes the units and an `outcome`. For `ELIGIBLE`, `proposal` pins the installation, spare, source, position, manifest and handover for a new plan. `UNVERIFIED` requires reconciliation, `PENDING` requires reviewing the open plan and `UNMANAGED` allows consideration of a direct swap. Every write checks again.

## PlanAssetReplacement

Write · Access `staff` · Scope `tenant` · Retry `require_key`

Send `site_id`, `old_asset_id`, its `expected_version`, `new_asset_id` and `expected_new_version`. Bind one `source_id` and `source_key` with `expected_source_version`, `expected_manifest_version` and `expected_readiness_version`. Give `starts_at`, `ends_at`, a customer-facing `notice`, internal `reason`, `evidence_reference` and optional `rma_reference`. Returns a pending `replacement`.

## ListAssetReplacements

Read · Access `any` · Scope `tenant` · Retry `read_only`

Supply `site_id` with active `VIEW`, optional `replacement_id` and optional `page`. Returns `replacements` with windows, customer notices, unit references and current status. Each eligible signer sees a `review_token` bound to their identity, role and the pending plan. The proposer cannot review their own plan. Only staff see stock, observation and actor references.

## DecideAssetReplacement

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `site_id`, `replacement_id`, `expected_version`, `review_token`, `decision` (`APPROVE` or `REJECT`), `reason` and `evidence_reference`. A different customer reviewer needs both `APPROVE` and `SIGN_OFF` at this site. Returns `replacement`. Approval leaves both units where they are until discovery confirms [only the approved change](../replacements.md#confirm-what-happened).

## CancelAssetReplacement

Write · Access `any` · Scope `tenant` · Retry `require_key`

Send `site_id`, `replacement_id`, `expected_version` and `reason` for a pending or approved plan before the window closes. Staff or a customer with `APPROVE` can cancel. Returns the cancelled `replacement`. Inspect applied equipment before planning any further movement.
