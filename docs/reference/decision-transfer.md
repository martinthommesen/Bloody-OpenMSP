# Service changes and exit exercises

[Command reference](../reference.md) · [Activation](service-activation.md) · [Signed handover](readiness.md) · [Verification](../verification/decision-transfer.md)

These commands record decisions on existing services. They never migrate credentials, change an assignment or contract, send a page, create a live case, alter an invoice or move money. Use synthetic data and opaque evidence references. Dates are whole-second RFC 3339 timestamps.

Use 1–64 lowercase ASCII letters, digits or internal hyphens for each reference. Both the workspace and the command reject surrounding spaces in an approval, sign-off, review or correction reference (400). The workspace checks references before **Confirm review**. Correct the field and choose **Review details** again. Leave an optional reference empty to omit it.

For `reason` and `corrective_action`, supply visible text on one line. The service strips surrounding ASCII spaces and saves up to 128 Unicode scalar values. Longer text is rejected. When retrying a saved command, preserve the original input. Changing even the spaces around a reason conflicts with the saved key (409).

Use the [shared request fields and tenant selector](decision-core.md#submit-a-decision). A proposal or exit plan starts a decision with a `scope_token`. Each requires a signed handover, an accepted purchase and an active customer duty on the same delivery. Call `GetServiceDecision` for the current status and a fresh `review_token` before each later action. A retry of the same request returns the original acknowledgement with current access.

## ProposeServiceChange

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Provider staff compare one purchased item with an incoming record. Reuse the `batch` across the other items in a takeover. Set `purpose` to `TAKEOVER` or `ROUTINE`. Use the latest accepted incoming alias as `historical_ref` on the next change and choose a later effective date. A repeated batch for the same purchased item fails. Within one site's batch, each open or accepted line reserves both its previous and incoming references. Another line cannot reuse either reference in either field.

The following synthetic `input` compares the same monthly subscription in both records. The amount uses the signed currency and includes the quantity once. With a signed price of GBP 2,000.00, the incoming bill needs investigation.

```json
{
  "purpose": "TAKEOVER",
  "batch": "branch-move",
  "historical_ref": "line-17",
  "incoming_ref": "new-17",
  "supplier_ref": "carrier-17",
  "evidence_for": "line-17",
  "effective_at": "2028-04-01T09:00:00Z",
  "previous_until": "2028-04-01T09:00:00Z",
  "incoming_from": "2028-04-01T09:00:00Z",
  "incoming_duty": "repair",
  "incoming_owner": "pager-1",
  "escalation_role": "branch-desk",
  "incoming_cases": 0,
  "case_ids": [],
  "previous_bill": "bill-17",
  "incoming_bill": "bill-18",
  "previous_minor": 200000,
  "incoming_minor": 205000
}
```

Use a time inside the approved service term. `previous_until` is exclusive and `incoming_from` inclusive. Both must meet at `effective_at` for acceptance. `evidence_for` identifies the previous delivery in the incoming evidence. Missing evidence links, wrong duties, missing responders, gaps, overlaps or discrepancies in the count or exact set of carried open `case_ids` require review. Use `ListServiceCases` for the case IDs at the selected site and delivery. The server retains their private work links, revisions, assigned teams and outstanding customer deadlines. Changed cases or rosters require a fresh proposal.

## AuthorizeServiceChange

Write · Access `any` · Scope `tenant` · Retry `require_key`

A customer with `VIEW` and `SIGN_OFF` supplies `decision` (`AUTHORIZE` or `DECLINE`), `reason` and `evidence_reference`. The proposer and incoming responder cannot authorize their own line, even under another role. Authorization permits a support exercise and leaves final acceptance open. A declined line is closed.

## ExerciseServiceChange

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The named incoming responder supplies `service_id`, `duty` and a fresh `evidence_reference`. The server checks membership and availability on the signed team, verifies the current buyer authorization and projects the earliest customer deadline using the actual clause and calendar. The temporary support duty is discarded. No supplier clock is copied.

## DecideServiceChange

Write · Access `any` · Scope `tenant` · Retry `require_key`

An independent customer signatory supplies `decision` (`ACCEPT` or `CONTINGENCY`), `reason` and a separate `evidence_reference`. Acceptance requires the effective instant to have arrived, the responder to have exercised the route and every operational finding to be clear. For contingency, include an available `contingency_owner` on the signed team and a future `review_at`. This allows a buyer to keep one line in contingency while accepting another.

For a current accepted line, `details.portable` contains the sign-off version, delivery and duty, dependency revisions, numbered open obligations, exercise reference and escalation role. It excludes operator names, private supplier IDs, case IDs, correspondence, prices and credentials. Customer users with `SIGN_OFF` can review the mapping. Only additional `BILLING` access reveals charge comparisons. A later accepted change supersedes the earlier portable record and preserves the earlier decision in history.

## ReviewServiceChangeBill

Write · Access `owner` · Scope `tenant` · Retry `require_key`

A separate finance owner supplies `decision` (`CONFIRM` or `INVESTIGATE`), `reason` and `evidence_reference`. The proposer, incoming responder, contingency owner and customer signatories cannot perform the financial review. A charge mismatch requires investigation. Each accepted or contingency line supports one financial review. The review compares the imported records against the signed monthly amount and preserves the original sign-off version.

## PlanServiceExit

Write · Access `operations` · Scope `tenant` · Retry `require_key`

Provider staff supply `plan_ref`, `change_id`, the buyer's `signed_version`, `alternate`, `reviewer`, `objective_secs` and `permission_until`. Select the same service, purchased item and customer duty as the current accepted line. Use the sign-off version even after a later bill review. The portable record and dependencies come from the signed change.

Choose three different people as planner, alternate and reviewer. Exclude the incoming responder and the buyer who signed the accepted line from both the alternate and reviewer roles. The alternate must be available on the signed team. The reviewer must also be available.

Set `permission_until` in the future, no later than the end of the service term. At planning time, `objective_secs` must be positive and strictly less than the seconds remaining until permission expires.

## AuthorizeServiceExit

Write · Access `any` · Scope `tenant` · Retry `require_key`

A customer with `VIEW` and `SIGN_OFF` supplies `decision` (`AUTHORIZE` or `DECLINE`), `reason` and `evidence_reference`. Check the proposed portable fields and the site-specific responder and reviewer references against the retained plan. The planner, reviewer and alternate cannot sign. Authorization permits use of the portable record until the exclusive permission deadline while the source and grants remain current. A replacement grant does not revive consent.

## StartServiceExit

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The authorized alternate supplies `plan_ref` to start an initial exercise or a retest. The server records the start time and increments the attempt number. The alternate can read and download the exercise packet only while that attempt is running. The customer can preview the packet before approval. Downloads require current permission.

Use only the approved portable record for reconstruction. The exercise measures elapsed time from the start command through submission. An operator may already know the underlying service through the signed change. Record any steps prepared in advance as rehearsed.

If permission expires, use a fresh plan reference and obtain new authorization. If a case or team revision changes, first reconcile a new change under a fresh batch and obtain a new sign-off. The old exercise stays in history. Its packet and risk download become unavailable.

## ReconstructServiceExit

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The same alternate supplies a fresh `test_reference` and the following answers as text. Use exact decimal strings for counts and seconds, including `"0"` when there is no open work. Missing answers count as untested. The server compares answers to the pinned record and measures elapsed time from the start command. A result exactly at the objective is on time.

In the workspace, enter one open duty per line without spaces around the name. Copy each answer exactly. The confirmation page shows quotation marks around a single-line answer with surrounding spaces so you can spot them before submitting. The original support evidence is an answer. Extra spaces can make that answer incorrect even when the fresh test reference is valid.

| Step | Answer fields |
| --- | --- |
| `SERVICE` | `service_id` |
| `DEPENDENCIES` | `dependency_count` |
| `DUTY` | `duty` and `target_secs` |
| `OUTSTANDING` | `open_count`, the `open_duties` list of duty names in numbered case order, and `next_due_at` in UTC as shown. Use `none` only when no running or breached deadline remains. Omit `open_duties` when there are no open cases. |
| `EVIDENCE` | `evidence_reference` from the portable record |
| `ESCALATION` | `escalation_role` |

An ordinary pause suspends the deadline. A breach remains outstanding through a later pause. If a running clock lacks an available forecast, `next_due_at` is `unknown`. The outstanding step stays untested even if the alternate correctly reports that uncertainty.

Include any tabletop steps in the optional `rehearsed` array using the step names above. Correct tabletop answers count as rehearsed. Incorrect, rehearsed or untested steps cannot establish a demonstration.

## ReviewServiceExit

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The named independent reviewer checks the submitted packet and `details.test_reference`, then supplies `decision` (`ACCEPT` or `RETEST`), `reason` and `evidence_reference`. Use a fresh reference distinct from the original support exercise and earlier evidence in this plan. A late or incomplete result requires `RETEST`, a `corrective_action`, an available team `owner` and a future `due_at` within the permission window. The reviewer cannot own the correction. A current reviewed exercise exposes `details.risk_record` with the timing, attempt, scope, result of each step and review decision. Use it as a record of the exercise. It conveys no certification or switchover authority.

## RetestServiceExit

Write · Access `operations` · Scope `tenant` · Retry `require_key`

The assigned responder supplies `reason` and a fresh `evidence_reference` for completed corrective work. This returns the plan to `READY`. The alternate must start another timed attempt and the reviewer must decide again. `ListServiceDecisionHistory` preserves the previous timing and outcomes.
