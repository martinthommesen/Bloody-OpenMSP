# Review changes that can affect customer outcomes

This policy governs the routine change and release decision. [Release artifacts and independent assurance](https://github.com/martinthommesen/Bloody-OpenMSP/issues/555) are separate. There is no supported release yet. Passing checks, automated review and AI findings can find defects; none of them is independent human approval or operator acceptance. Never fabricate either.

## Release branch and candidate

`main` is the integration branch and the only branch authorized to build a supported release candidate once the repository owner configures protection. There is no separate release branch today; do not build a supported release from a feature branch, fork or tag. A candidate is one exact commit on `main`: record its full 40-character revision, tree and base commit, plus the built executable or bundle SHA-256 when a build is staged. A package version, a branch name or a green check does not identify a candidate. Any new commit, dependency, workflow or build-input change creates a new candidate and invalidates earlier approval for release. The [current enforcement status](#current-enforcement-status) records what GitHub does today; the [owner steps](#owner-steps-for-repository-settings) describe the rules still to configure.

## Identify a consequential change

Treat a change as consequential when it can affect any of these customer outcomes:

| Category | Includes | Examples in this repository |
| --- | --- | --- |
| Storage and recovery | Store format, keys, journal and audit, backup, restore, migration, return to an earlier build, database adapters | `kernel/encryption.blood`, `adapters/database/`, `docs/store-formats.md`, `docs/store-recovery.md` |
| Customer visibility | Tenant isolation, roles and access, projections, workspace pages, notices and inboxes, disclosure | `kernel/access.blood`, `application/authorization.blood`, `workspace/`, `domains/notice_delivery/` |
| Money | Rates, bills, invoices, credits, payments, usage measurement and statements | `domains/finance/`, `domains/billing/`, `docs/finance.md`, `docs/usage.md` |
| Timers | Clocks, deadlines, SLA clocks, leases, retries, worker schedules | `kernel/time.blood`, `adapters/clock/`, `domains/duties/`, `domains/oncall/`, `domains/deliveries/`, `worker/` |
| Irreversible external effects | Customer notices, supplier dispatch, publication, connector or webhook calls, external delivery | `domains/deliveries/`, `domains/actions/`, `domains/notice_delivery/`, `adapters/remote.blood`, `transport/`, `worker/` |
| Release tooling | CI workflow, check selection, contributor checks, build, stage and verify scripts, package manifests and locks, release and review rules | `.github/workflows/`, `.github/scripts/`, `.agents/skills/`, `package.blood`, `package.lock`, `docs/release-review.md`, `docs/verification/review-rehearsal.md` |

The examples are a guide, not an allowlist. If you cannot name the customer-visible behavior and its focused check, or you are unsure whether an outcome is affected, treat the change as consequential. Splitting a consequential behavior out of a larger pull request does not make it routine.

Routine edits include comments, typos, formatting, tests that do not change a product rule and internal refactors that preserve behavior. Record the focused check and selected CI jobs in the pull request. Independent approval and operator acceptance are not required to merge a routine edit, and routine edits never authorize a release. A mixed pull request takes the strictest classification.

## Required evidence for a release candidate

For a consequential change, passing checks and independent human approval are required before it merges to `main`. Operator acceptance is required for the changed critical workflow before a supported release that includes it. Record all three items for the exact candidate revision, and for the build digest when a build is staged. Missing or pending evidence blocks merge or release as applicable; mark it pending rather than filling it in.

| Evidence | What to record | Not sufficient |
| --- | --- | --- |
| Passing checks | Run link, workflow, tested revision and tree, [CI scope](development.md#what-ci-verifies) and job names and results, whether results were rerun or reused, and the UTC date. | A local partial check, a stale run, a run for another tree, or a green check without its scope. |
| Independent human approval | Reviewer identity and qualification, confirmation that they are not the author or a co-author, the exact revision, one reproduced failure, refusal or rollback with the supplied steps, inputs, observed result and UTC date, then the decision and any conditions. | Automated review, a bot or AI comment, self-approval, a diff-only skim, a second account controlled by the author, or approval of a different revision. |
| Operator acceptance | Accountable operator, exact revision, changed critical workflow, task exercised on disposable or synthetic data, observed result, accepted or rejected, UTC date and exclusions. | A test result, a reviewer's approval, or an operator who did not exercise the workflow. |

Also record the rollback boundary and steps. Name the base commit or build and digest to return to. For storage, recovery or irreversible external effects, name the recovery point and explain how later work or external effects are reconciled.

A solo maintainer cannot approve their own change. Arrange a qualified outside reviewer who is not the author and is not controlled by the author. For example, invite a collaborator or another engineer who can reproduce from the supplied evidence. Record their identity and reproduction. If that reviewer or the affected operator is unavailable, defer the release; do not merge a consequential change as a supported release and do not fabricate approval. Routine edits can still land with passing checks. Automated review remains useful input, but it is not human approval.

## Split changes by outcome

Keep one pull request per independently testable business outcome. Give each outcome its own row in the [pull request template](../.github/pull_request_template.md) with a separate verification step and observed result. Keep automated review in place; address or explain its findings rather than treating them as approval.

Where one contract must change atomically, explain why the outcomes cannot merge separately, such as a shared format, schema, invariant or consumer. Give each outcome a separate verification step, identify the common rollback boundary and state that approval and operator acceptance cover the whole set. Do not hide a second outcome in one row.

## Rehearse the rule

Use a disposable pull request affecting one customer-visible rule to observe GitHub's actual merge decision with passing checks alone, with independent approval and after changing the reviewed behavior. Follow [Rehearse independent review on a disposable change](verification/review-rehearsal.md). Keep the reviewer's reproduced result, the operator's acceptance and the automated checks as separate records.

## Check a record

The [review evidence helper](../.github/scripts/review-evidence.sh) validates a JSON record against this policy:

```sh
bash .github/scripts/review-evidence.sh evidence release-evidence.json
bash .github/scripts/review-evidence.sh rehearsal rehearsal.json
```

It checks required fields, exact revision and tree matching, and that the reviewer is not the author and is recorded as human. It also checks that approval and operator acceptance name the candidate revision, and that a rehearsal does not claim old approval covers changed behavior. It cannot verify a person's identity, run a reproduction, inspect GitHub rules or prove that a human approved. Those remain human and owner checks. The [synthetic fixtures](../.github/scripts/test-review-evidence.sh) test the checker logic only; passing them is not a completed review or rehearsal.

A consequential release evidence record uses this shape:

```json
{
  "record": "release-evidence",
  "classification": "consequential",
  "categories": ["storage-recovery"],
  "candidate": {
    "branch": "main",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tree": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "base": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "build_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  },
  "checks": {
    "run_url": "https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/1",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tree": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "conclusion": "success",
    "scope": "full",
    "jobs": ["plan", "verify", "Native on macos-15", "Native on windows-2025", "PostgreSQL 18.7 source qualification", "PostgreSQL 17.12 to 18.7 recovery qualification", "PostgreSQL 18.7 to 18.7 recovery qualification"],
    "reused": false,
    "automated_review": "optional findings, never approval"
  },
  "independent_approval": {
    "reviewer": "qualified-reviewer",
    "author": "author-login",
    "reviewer_kind": "human",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "reproduced": {
      "kind": "rollback",
      "steps": "Commands, synthetic inputs and disposable store.",
      "observed": "Observed result on the candidate revision.",
      "date_utc": "2027-01-02T10:00:00Z"
    },
    "decision": "approved",
    "recorded_at_utc": "2027-01-02T10:05:00Z"
  },
  "operator_acceptance": {
    "operator": "accountable-operator",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "task": "Changed critical workflow exercised on disposable data.",
    "observed": "Observed operator result.",
    "decision": "accepted",
    "date_utc": "2027-01-02T10:10:00Z"
  },
  "rollback": {
    "boundary": "Base commit aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa or earlier build digest.",
    "steps": "How to return and reconcile later work or external effects."
  }
}
```

A routine record sets `classification` to `routine`, leaves `categories` empty and records only the candidate and passing checks; the helper accepts it as focused-check evidence, not a release authorization. Any change that affects a consequential category must use the consequential shape.

## Owner steps for repository settings

Repository settings are a maintainer action. This guide does not configure GitHub. Before relying on enforcement, the owner should:

1. Protect `main` with a ruleset or branch protection rule. Require a pull request before merging and require the status checks from [the workflow](../.github/workflows/blood.yml). Block force pushes and deletion, require conversation resolution and record any bypass actors. Required checks must match the jobs the workflow reports, including the native and PostgreSQL jobs; record their exact names with the effective rules.
2. Require review by someone other than the author for consequential changes. Prefer path-scoped review using a `CODEOWNERS` file naming qualified reviewers for the consequential paths and a rule requiring Code Owner review. If path-scoped review is unavailable, require at least one approving review on all pull requests and keep routine edits lightweight by limiting their evidence to the focused check and selected jobs. Dismiss stale approvals when new commits are pushed, require approval of the latest commit, restrict who can dismiss reviews and do not allow administrators to bypass the rules.
3. Verify the effective rules with GitHub or the API (`GET /repos/martinthommesen/Bloody-OpenMSP/branches/main/protection` and `GET /repos/martinthommesen/Bloody-OpenMSP/rulesets`). Record the rule names, required checks, required approval count, whose review counts and bypass list. A solo maintainer must invite a qualified reviewer or leave consequential changes pending.
4. Run the [disposable rehearsal](verification/review-rehearsal.md) under those rules, record the observed decisions and remaining exceptions, and repeat it when rules or reviewers change.

## Current enforcement status

Observed through the GitHub API on 2 January 2027 UTC:

- `main` reported `protected: false`; branch protection returned `404 Branch not protected` and the repository had no rulesets (`[]`).
- `martinthommesen` was the only direct collaborator, `pull_request_creation_policy` was `collaborators_only`, and there were no tags or releases.
- No supported release exists. No independent human approval, operator acceptance or disposable GitHub rehearsal has been recorded for this policy. The local synthetic fixtures only exercise the record checker.

By this policy, passing checks alone cannot authorize a consequential release, but GitHub does not enforce that yet: a passing pull request can still be merged by someone with write access. Remaining owner and human steps are to configure the rules above, arrange a qualified non-author reviewer and operator, and run and record the rehearsal. No approval or acceptance was fabricated for this document.
