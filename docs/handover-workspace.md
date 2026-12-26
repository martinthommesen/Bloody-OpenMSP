# Review a site handover

Open **Handover** and choose a site. The same page opens from the site overview. Each link stays in the selected company. The server checks the signed-in account and its current site rights on every read, decision and retry.

## Who can act

| Person | Rights and controls |
| --- | --- |
| Provider owner or operator, company administrator | Prepare and submit a scope of support. Request a temporary exception from an eligible inventory review. Inspect technical evidence and history. |
| Client or requester with `VIEW` | Read the customer summary, current blockers, coverage counts and exception terms at that site. |
| Company administrator or customer with `VIEW` and `SIGN_OFF` | Independently approve or reject the proposed scope. Withdraw a pending or accepted handover. |
| Company administrator or customer with `VIEW` and `APPROVE` | Independently approve or reject a proposed exception. Revoke a pending or approved exception. |

Owners retain authority to withdraw or revoke. A provider cannot accept on the customer's behalf. The proposer cannot decide their own proposal. The person accountable for an exception cannot decide it either. A second role on the same account does not make a decision independent.

## Prepare support

1. Choose **Prepare**. Select the responding team and a company-local internal runbook. Set the minimum number of available responders and write the short contact instructions the customer will see. The roster establishes capacity. Use [On call](on-call.md) to organize shifts.
2. Select critical monitors and shared resources for this site. Each category allows up to 128 selections. Only the receiving company's local connection appears for a shared service. The check always includes the site's deployed equipment and enabled inventory sources. A purely shared service can qualify without any local equipment.
3. Choose **Check readiness**. The preview writes nothing. Correct any named blockers. Review the resulting counts, support summary and any time-limited exceptions. **Submit for sign-off** sends the reviewed selection and current version. The server checks the evidence again.
4. A separate customer signatory opens the site and inspects the scope. Choose a decision, give a reason and supply a reference to evidence such as an inspection number. Keep credentials, personal data and private links out of these fields. Approval requires current evidence. Rejection permits a new proposal. When a decision conflicts, reopen the site and review the latest terms before acting.

A pending or accepted handover requires withdrawal before a new submission. A stale observation can leave a previously accepted site **Blocked**. Fresh equivalent evidence can restore readiness. A changed definition may require a new proposal. An outage after admission belongs to live monitoring and does not by itself cancel the support agreement. See [readiness checks](readiness.md) for the exact conditions.

## Handle an inventory exception

From [Inventory checks](inventory-workspace.md), open the discrepancy. **Request exception** appears only for an eligible single discrepancy within the original 30-day window. Select the responsible person and team. Describe the risk and safeguard for the customer. Set a future UTC deadline within the displayed limit. Add the internal reason and evidence reference. The server checks the owner and discrepancy before recording the request.

On the **Exceptions** tab, an independent customer reviewer can consider the terms. A reviewer can still reject an open proposal if the owner or evidence no longer supports approval. **In effect** means the approved terms still apply to the current discrepancy. Revocation or expiry can block readiness immediately. Resolving the discrepancy closes an outstanding request and prevents an old form from changing that outcome. Reapplication cannot extend the original deadline. See [risk controls](exceptions.md).

## Trace a decision

**Evidence history** lists each saved handover event, newest first. Open the corresponding replacement when previously approved equipment was exchanged and transferred into the accepted scope. A later withdrawal is its own event. History preserves the evidence at decision time. Use the summary to check readiness now.

Customer pages omit internal runbooks, staff identities, source reports, replacement IDs and internal references. A confirmation is specific to the account, role, company and reviewed terms. It conveys no authority. Current access, independent review, record revisions and the applicable evidence are checked again when writing.

## Code and verification

Start in `workspace/handover.blood` for routing and `workspace/handover/` for control parsing, status presentation and decision forms. The [readiness](reference/readiness.md) and [exception](reference/exceptions.md) commands enforce the same rules for other clients.

Run `blood test tests/handover tests/workspace/handover tests/state/handover_ui tests/state/exceptions tests/state/readiness --engine native`. The workspace tests send real forms through an encrypted synthetic store. The bounded checks exercise review identity, exact retries, stale decisions and both full 128-item selections. They do not certify any customer's installation.
