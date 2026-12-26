# Review audit history and monthly usage

Choose **Audit** in the organization you intend to review. Auditors have read access. Administrators and owners can also seal entries and issue statements. Each submission checks the current tenant, role and access requirements again.

## Verify a change

1. Open **Audit history**. The service checks the entire hash chain and all saved batch signatures and roots on every visit. The range filter narrows the displayed entries only. Both endpoints are inclusive.
2. Open an entry to see the SHA-256 hash. The workspace identifies the operation, collection, time and tenant sequence. It omits the actor, record ID and contents.
3. For a sealed entry, select **Verify inclusion**. The service checks the batch root and signature, then verifies the leaf at the selected position. Read the sibling hashes from leaf to root. A one-entry batch needs no siblings.
4. Open **Sealed batches** for each range and its authenticated root. **View entries** filters history to that range. A failed journal check hides the history and sealing controls. Investigate the trusted store before using any figures from it.

**Seal entries** starts at the oldest pending sequence. Review the displayed range and set a batch limit from 1 to 100,000. The form defaults to 512. A submission covers at most the displayed upper bound, even when new activity arrives before the commit. If a different seal moved the starting sequence, reopen the page and review the new range. Trailing seal records wait for the next activity, so repeated checks on a quiet tenant stop.

The server uses the tenant's local signing context. A successful check authenticates the recorded evidence with that key. It cannot detect a complete database rollback without an independent checkpoint. See [storage protection](architecture.md#storage-protection).

## Reconcile a month

1. Select **Monthly usage**. Enter a UTC month to narrow the list of saved revisions. **All months** clears the filter.
2. Expand **Issue a statement**, choose the current month or any supported earlier month and select **Open or issue**. This opens the latest revision for that month or signs its first snapshot. The open month can still change.
3. Choose **Verify** to check the digest and signature of any saved revision. A failure hides the counters and revision action. Read the issue time to distinguish a partial snapshot from a statement issued after the month closed.
4. To pick up changes recorded since issuance, open the latest revision, expand **Recalculate** and choose **Create new revision**. This signs a permanent copy. Older snapshots and their digests remain available. If another administrator already advanced the month, reload the latest revision before deciding again.
5. Choose **Download revision CSV** to keep one verified snapshot. After filtering by month, choose **Download month CSV** to compare all saved revisions. Each row covers the same period. Use [the export guide](usage.md#export-verified-usage) to check the file and preserve exact counts.

Retry the same submitted form when a response is lost. The saved receipt returns the original result. Loading another form starts a different request. The counts describe usage, without prices. See [monthly measurement rules](usage.md) for seat eligibility, SLA minutes, delayed observations and token attribution.

## Change and verify the implementation

The [workspace handlers](../workspace/evidence/) translate form fields into typed commands. The [journal](../domains/audit.blood) checks `expected_from_seq` inside the write. The [statement handler](../domains/usage.blood) checks `expected_revision` there and applies `billing_period` before list pagination. The general command and receipt boundary owns authorization and exact replay.

```sh
blood check --all-errors
blood lint
BLOOD_NO_VERDICT_CACHE=1 blood test tests/workspace/evidence.blood tests/state/evidence.blood tests/state/evidence_usage.blood tests/state/audit.blood tests/usage --engine native
```

The [proof index](verification.md#what-the-proofs-cover) gives the input bounds and exclusions.
