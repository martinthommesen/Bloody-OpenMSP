# Rehearse independent review on a disposable change

**Not yet executed.** On 2 January 2027 UTC, `main` was unprotected, no rulesets existed and `martinthommesen` was the only collaborator. See the [current enforcement status](../release-review.md#current-enforcement-status). This procedure needs the repository owner to configure rules and a qualified second human to review and accept; neither has happened. Do not record a synthetic run as an observed GitHub decision. The local checker fixtures below exercise only record validation.

## Before starting

Read the [release review policy](../release-review.md). For the rules to mean anything, the repository owner must apply the [owner steps for repository settings](../release-review.md#owner-steps-for-repository-settings) to `main` or to a disposable protected test branch with identical rules. Record the branch, its effective rules and the API response used to check them.

Use synthetic data and a disposable store. Never merge the rehearsal pull request, publish a release artifact or use a live customer integration. For an external contributor, follow the [isolation rules](../../CONTRIBUTING.md#review-external-changes-safely) before running any proposed command.

The rehearsal needs at least three distinct roles: the author who prepares the disposable change, a qualified reviewer other than the author who reproduces one result and decides, and an accountable operator for the changed critical workflow. If the reviewer or operator is unavailable, stop and record the gap. Do not fabricate a review, approval or acceptance.

## Rehearse one customer-visible rule

1. **Prepare the disposable change.** Create a throwaway branch from `main` with one commit that changes one customer-visible rule and its focused test. For example, change one workspace form's refusal message or accepted length and update its focused test. Record the base commit, head revision, tree, changed rule and rollback point (the base commit). Open a pull request against `main` under the configured rules. Keep the pull request unmerged.
2. **Observe checks alone.** Push the commit and wait for the required checks to finish. Record the run link, revision, tree, job names, results and UTC time. Read GitHub's merge decision from the merge box or API, including the exact rule it reports. Expected: the merge is blocked because review is required. If GitHub allows the merge, record that as an observed gap and exception; the rule is not enforced until the owner fixes it. Do not merge.
3. **Observe independent approval.** Ask the qualified non-author reviewer to inspect the exact revision, reproduce one meaningful failure, refusal or rollback from the supplied evidence on a disposable store, and record the steps, inputs, observed result, UTC date and decision. Then have them submit an approving review for that exact head revision. Wait for checks again and record the merge decision and observed rule. Expected: the approved revision can pass once required checks and approval are satisfied. If GitHub blocks it for another reason, record the reason. If the reviewer cannot reproduce the result, record a blocked decision; a diff-only skim is not approval.
4. **Observe a change after approval.** Push a new commit that changes the reviewed customer-visible behavior while keeping checks green. Record the new revision and tree, whether the earlier approval was dismissed or remains, the merge decision and the observed rule. Expected: the old approval does not cover the final revision and the merge is blocked until fresh review. If GitHub still allows the merge, record that exception; never merge under the old approval. Repeat the checks, independent review and affected operator exercise for the new revision even if GitHub allows it.
5. **Record operator acceptance separately.** Have the accountable operator exercise the changed critical workflow on disposable data. Record the operator, exact final revision, task, observed result, accepted or rejected decision, UTC date and exclusions. Keep this distinct from the reviewer's reproduction and the automated checks; a test result is not operator acceptance.
6. **Finish without merging.** Close the pull request without merging, delete the disposable branch and discard the disposable store and sandbox. Record remaining exceptions and owner fixes, redact personal data and keep the record with the exact revisions.

## Record and check

Record the observed decisions in JSON. This template matches the checker; replace the placeholder values with the actual revisions, decisions and observations from the rehearsal.

```json
{
  "record": "review-rehearsal",
  "branch": "rehearsal/customer-visible-rule",
  "base": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "author": "author-login",
  "reviewer": "qualified-reviewer",
  "reviewer_kind": "human",
  "rule": "One workspace form refusal message and its focused test.",
  "observations": {
    "checks_alone": {
      "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "checks": "success",
      "merge_decision": "blocked",
      "observed_rule": "Review required: one approving review is required.",
      "recorded_at_utc": "2027-01-02T11:00:00Z"
    },
    "independent_approval": {
      "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "reviewer": "qualified-reviewer",
      "reviewer_kind": "human",
      "reproduced": {
        "kind": "refusal",
        "steps": "Steps and synthetic inputs used to reproduce the result.",
        "observed": "Observed result on the approved revision.",
        "date_utc": "2027-01-02T11:10:00Z"
      },
      "decision": "approved",
      "checks": "success",
      "merge_decision": "allowed",
      "observed_rule": "Required checks and independent approval satisfied.",
      "recorded_at_utc": "2027-01-02T11:15:00Z"
    },
    "changed_after_approval": {
      "previous_approval_revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "revision": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "checks": "success",
      "merge_decision": "blocked",
      "approval_covers_final_revision": false,
      "observed_rule": "Review required: approval dismissed after a new commit.",
      "recorded_at_utc": "2027-01-02T11:25:00Z"
    }
  },
  "operator_acceptance": {
    "operator": "accountable-operator",
    "revision": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "task": "Exercise the changed customer-visible rule on disposable data.",
    "observed": "Observed operator result.",
    "decision": "accepted",
    "date_utc": "2027-01-02T11:30:00Z"
  },
  "remaining_exceptions": []
}
```

Validate a record with the [review evidence helper](../../.github/scripts/review-evidence.sh):

```sh
bash .github/scripts/review-evidence.sh rehearsal rehearsal.json
```

The helper exits zero only when the record shows checks alone blocked, independent approval allowing the same revision, a changed revision blocked with the old approval not covering it, and operator acceptance for the final revision. It validates the recorded structure and revision binding only; it cannot verify identity, execute the reproduction or prove GitHub's rules. The [synthetic fixtures](../../.github/scripts/test-review-evidence.sh) test the helper itself:

```sh
bash .github/scripts/test-review-evidence.sh
```

## Current observed rule and remaining exceptions

As of 2 January 2027 UTC, no disposable rehearsal has run. The observed repository state is:

- `main` is unprotected, branch protection returned `404 Branch not protected` and there are no rulesets.
- Only `martinthommesen` is a direct collaborator, so a qualified non-author reviewer is not available yet.
- No operator acceptance or rehearsal revision is recorded, and no supported release exists.

Remaining exceptions to fix before relying on this procedure: configure and verify the [owner rules](../release-review.md#owner-steps-for-repository-settings), invite or arrange a qualified non-author reviewer, name an accountable operator for the changed critical workflow, run the three observations above, and record the actual decisions and any remaining gaps. The local checker fixtures passing is not evidence that any of those steps occurred.
