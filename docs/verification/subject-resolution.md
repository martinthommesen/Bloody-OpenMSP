# Verify subject resolution

Use [BatchResolveSubjects](../reference/organization.md#batchresolvesubjects) to look up specific people in one active company. Staff can supply exact pseudonym IDs, a primary email address or both. Protect results as personal data.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

## Check a lookup

From the checkout root, run the [native cases](../../tests/privacy/resolve.blood) and [state model](../../tests/state/privacy/resolve.blood) with synthetic profiles.

```sh
blood test tests/privacy/resolve.blood --engine native
blood test tests/state/privacy/resolve.blood --engine native
```

The [resolver](../../domains/privacy/resolve.blood) accepts up to 128 entries in `subject_pseudonym_ids`. Each ID must be an exact single line of 1–512 UTF-8 bytes with no surrounding whitespace or control characters. Repeats count toward the input limit. A malformed or oversized list returns 400 even when `lookup_by_email` could resolve a contact. Split a larger selection into separate requests.

A supplied email must be a string with at least one character left after trimming ASCII whitespace. Like [profile registration](../../domains/privacy.blood), the lookup converts the trimmed address to lowercase. Nonbreaking spaces remain part of the address. Secondary SCIM addresses stay private. Unknown IDs add no results. An omitted or empty list with no email returns an empty page.

Each person appears once in directory order. A unique primary email can add one match beyond the 128 IDs. Check `page.total_count` and repeat the same selection with `page.next_page_token` copied to `page.page_token` until the token disappears. The [standard page controls](../reference.md#common-fields) apply with a default and maximum of 100. Records can shift between requests.

## Interpret the evidence

Expect four native cases. They include a 50,000-entry refusal, a synthetic directory with 129 matches split into pages of 100 and 29, and an unreadable profile that fails only on its own page. Erasure markers disclose only the ID, version and erasure flag. The HTTP case checks operator access, requester and cross-company denial, and an unchanged simulated store.

Require `SubjectResolution` to return `Proved` over 51 states and 153 transitions. The model combines 17 selector shapes with the first page, an offset past the last match and an invalid token. It exercises the authorized command against one registered profile, including 128 and 129 entries, 512 and 513 UTF-8 bytes, malformed types and overlapping selectors. It checks the exact projection or empty result, totals, unchanged tenant and directory state and successful correction after every rejection.

The model excludes larger directories, concurrent edits, transport and storage failures. The implementation validates IDs before scanning the loaded partition, uses a set for membership and opens only profiles on the requested page. The row limit does not bound request parsing, partition loading, scan time or the byte size of an individual contact.
