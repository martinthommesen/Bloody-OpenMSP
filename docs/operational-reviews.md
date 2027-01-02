# Record an operational decision

Explain what you checked and how it supports the decision. Include a reference someone else can use to verify the evidence. Use the scope shown on the form. A public reason may be visible to everyone who can read its record. Keep personal contact details, credentials and private investigation notes out of it.

For example, a signatory could enter "Checked cold-room telemetry against the site manifest" with the identifier `凍結庫/2026-12-26/17`. A second reviewer can find the exact observation in the approved system. The platform never follows an evidence reference as a link.

## Choose a field

| Workflow | Required text |
| --- | --- |
| Equipment intake and movement, inventory reviews, exception requests and decisions, replacement plans and decisions, site onboarding, sign-off and service activation | Use one line of up to 128 Unicode characters for each requested reason or evidence reference. |
| Accepting or rejecting [shared supply](sharing.md#connect-the-customers-resource), [coordinating a shared outage](sharing.md#reconstruct-the-supplier-response), [reviewing an impact](impacts.md#use-the-review-queue), [closing an investigation](impacts.md#follow-an-investigation-to-a-conclusion) or [resolving a case](support.md#respond-as-the-provider) | Give **both** a reason and an evidence reference. Each must fit on one line of up to 128 Unicode characters. |
| Operator assignments, site access revocation, site acceptance withdrawal, exception revocation and cancellation of replacement plans or maintenance | Give a one-line reason of up to 150 Unicode characters. |
| Support terms, work coverage, company notice routes and retries, objective changes, billing adjustments and rejected bill delivery | Give a one-line reason of up to 150 Unicode characters. Work settlement evidence has the same limit. |
| Monitor and enrollment changes, shared supply offers and revocation, investigation assignment and incident response policy | Give a one-line reason of up to 150 Unicode characters. |
| Inventory source and manifest changes, site status and space changes, service map and link reviews | Give a one-line reason of up to 150 Unicode characters. Link evidence references allow up to 128. |
| Parallel monitoring review or cancellation | Give a one-line reason of up to 150 Unicode characters. A report review still requires its [restricted evidence ID](../domains/shadow/workflow/decisions.blood). |
| [Reopen a ticket](work.md#complete-and-reopen-an-incident) or [withdraw a runbook](knowledge.md#withdraw-a-shared-runbook) | Explanations may span lines. Runbook withdrawal allows up to 512 UTF-8 bytes and still checks for private details. |

The character limits count Unicode scalar values. For [one-line reasons](../domains/shared/review_text.blood) and [equipment evidence](../domains/assets/identity.blood), ordinary spaces at either end are removed before counting. Tabs, line breaks and other leading or trailing whitespace are rejected. Keep each required field visible on its own. Spaces, soft hyphens, empty Braille or Hangul cells and zero-width marks cannot satisfy the check alone. Multilingual phrases, punctuation and combining marks within words are supported. The text check cannot establish whether a claim is true.

[Tool approvals and independent supplier checks](actions.md#reasons-and-independent-evidence), [service orders](orders.md#cancel-and-reconcile) and [site orders](site-orders.md#place-and-review-a-purchase) have their own byte limits and evidence formats. Identifiers, optional correspondence and attachments retain their existing rules.

## Recover from a rejected request

- Correct invalid text before resubmitting. A failed decision leaves the underlying record, access rights and journal unchanged.
- If the revision, authority or evidence changed, reopen the record and check it again. Obtain a fresh review token when required. A new explanation cannot revive a withdrawn request.
- If the reply was lost, first look up the current record. Use the original idempotency key only for the exact request where the command supports replay.

The [decision model](../tests/state/operational_decisions.blood) checks 16 paths through 14 commands. These include both shared supply decisions, outage claim and update, impact review, investigation conclusion and case resolution. It checks one-line text and Unicode limits, exact replay and refusal of a stale submission under a fresh key. [Native cases](../tests/reviews/decisions.blood) exercise both reason and reference through the shared equipment note reader; that does not exercise every command using it. The [public ticket scenario](../tests/lifecycle_review.blood) checks that rejection preserves the prior HTTP validator.
