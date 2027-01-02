# Contribute to OpenMSP

Start with a user action you can repeat on a disposable store. For example, if you [cancel a service order](docs/orders.md) halfway through, which changes should the provider reverse? Describe what the requester sees and which records should stay unchanged.

Follow [private reporting](SECURITY.md#reporting) for sensitive issues. Otherwise [propose a change](#propose-a-change-without-repository-access) or, as a collaborator, [start a branch](#start-a-change).

## Propose a change without repository access

Rechecked on 2 January 2027: [GitHub repository metadata](https://api.github.com/repos/martinthommesen/Bloody-OpenMSP) reported `pull_request_creation_policy: collaborators_only` and `has_issues: true`. A fork lets you develop a change, not open a pull request here. You don't need a fork to propose work. This route does not grant repository access or change repository settings.

1. **Choose the channel.** Use [private reporting](SECURITY.md#reporting) for sensitive behavior, even if a similar public issue exists. Otherwise [search open and closed issues](https://github.com/martinthommesen/Bloody-OpenMSP/issues?q=is%3Aissue). Use synthetic data only; keep customer data, keys and private contacts out of reports. If you can't participate or posting is restricted, keep your draft and follow public updates. Don't create alternate accounts, ask someone else to post for you or work around a restriction.
2. **Ask for maintainer review** on the relevant issue, or open one if none matches. Give the revision, platform, synthetic inputs, steps, expected outcome and observed result. Include a small redacted diff or a link to a specific commit if helpful. Ask a maintainer to assess the proposal and record the scope they are willing to take forward.
3. **Follow the decision.** Subscribe to the issue. A maintainer assesses scope, asks for missing evidence and can sponsor a change on a repository branch, linking the proposal, crediting the author and explaining any adaptations. The sponsor carries the change through review and checks on that branch; the author does not need repository access. Follow the linked PR for revisions, checks and the decision, including the merge commit if accepted. If the proposal is declined, a maintainer records the reason on the issue; keep the reproducer and follow updates. Repeated accepted collaboration may lead to a separate collaborator invitation at the owner's discretion. Sponsorship doesn't require one, and a proposal never grants access automatically.

For the [controlled synthetic exercise](docs/verification/contributor-route.md#controlled-synthetic-exercise), start at the [README](README.md) and **stop before posting**. Suppose a cancelled synthetic order still shows a pending task. Draft the expected and observed outcomes, identify who could carry the change and find where to follow the decision. Never post a test issue, PR or comment to the public tracker. A collaborator can instead [start a change](#start-a-change) and link the issue from the PR.

## Review external changes safely

Treat every external branch, patch, example and proposed check as untrusted content, including work sponsored on a repository branch. Inspect the exact base and head as text in a trusted viewer **before running any command**. Review setup, dependencies, hooks, editor tasks, workflows, example inputs and indirect commands. Never use the proposed revision's own instructions to establish trust.

| Route | Who controls execution inputs | Reviewer action |
| --- | --- | --- |
| Setup, package fetch, host check and first model below | The branch author can change setup, manifests, the runner and tests | Inspect first. Use the isolation rules below from the first setup step. |
| Baseline, focused rerun, editor tasks, changelog and full checks | The branch author can change even a familiar command's inputs | Apply the same rules on every run, including a comparison against a trusted base. |
| Guide checks, documentation builds and edited examples | The author can change the checker, fenced text, fixtures and linked commands | Inspect as text. Require explicit approval from a reviewing maintainer for the exact revision, commands, inputs and purpose before executing any of them. Record the approval in the review. A change requires renewed approval. |

Run reviewed checks only in a fresh, disposable sandbox with a separate unprivileged account, synthetic data and trusted tools. Provide no credentials, host home, user files, shared writable caches, agent or container sockets, or host mounts. Disable networking; stage verified dependencies separately. Bound time, memory, storage and processes. Use a fresh sandbox for the rerun. A worktree, a temporary directory or a clean shell alone gives no isolation.

When isolation is unavailable, use static review only. Report **checks not run** and **examples unverified** with the reason, base and head. Without approval, leave documentation commands unexecuted and record **examples unverified** even with isolation. For executed checks, report the exact selection, sandbox, result and omissions.

**Regression exercise:** in a disposable synthetic proposal, put a harmless marker write in setup, a test and a guide fence. Reading the diff and inspecting links must leave all markers absent. Repeat the baseline and rerun without isolation: expect “checks not run”. With isolation and no guide approval, only the setup and test markers may appear inside the sandbox. With approval, verify the example marker there too. Confirm the host stayed unchanged after each run and discard the sandbox.

## Start a change

These steps assume your own trusted checkout. For contributed code or documentation, apply [the review rules](#review-external-changes-safely) first.

1. Follow the [setup for your computer](docs/development.md). Use the same shell for Git and Blood. On Windows, use x64 Developer PowerShell 7.4 or later. On macOS or Linux, use Zsh or Bash.
2. From your checkout, create a branch and a neighboring worktree. The example assumes `origin` points to this repository. For a fork, use the remote that tracks this repository in both commands. Choose names that describe your own change.

```sh
git fetch origin
git worktree add --no-track -b fix/order-cancellation ../openmsp-order-cancellation origin/main
cd ../openmsp-order-cancellation
```

3. Run a [host check](docs/development.md#build-and-test) and one small model. The host check fetches the locked application packages. Allow time and [disk space](docs/development.md#manage-the-build-cache) for the first build. The [order decision model](tests/state/orders/decision.blood) checks which operation can run next, including reversals.

```sh
blood run .agents/skills/check.blood -- host
blood test tests/state/orders/decision.blood --engine native
```

The second command should run and pass one test. If it fails, save the command and first failure before you [choose another test](docs/development.md#choose-tests-while-editing).

## Find the rule and its tests

| If the change affects | Start here | Check |
| --- | --- | --- |
| A command, its permissions or a retry | [Trace a request](docs/commands.md#trace-a-request), [extend a reviewed command](docs/commands.md#extend-a-reviewed-command) and [follow the transaction](docs/architecture.md#from-caller-to-commit) | The original caller, another company, an exact retry and a conflicting edit |
| A form or screen | [Workspace components](workspace/components/README.md) | Which controls appear and what the server permits on submit |
| A guide or contributor tool | [Guide checks](docs/development.md#verify-a-guide) and [the contributor package](.agents/skills/package.blood) | For external content, [obtain approval and isolate execution](#review-external-changes-safely) before testing the example from the specified directory |

The [proof index](docs/verification.md#what-the-proofs-cover) lists each model’s scope and what remains untested.

## Update the changelog

Every pull request to `main` needs a new or revised entry in [CHANGELOG.md](CHANGELOG.md), including changes to guides, tests and CI. Add one `- ` bullet per outcome on a single line under the matching heading in `## [Unreleased]`: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` or `Security`. Name who is affected and what changes. For example: “Cancelling an order now stops queued work before the next supplier call.” Explain any action needed for a breaking change, link a public issue or PR when available, keep the `## [Unreleased]` heading undated and keep sensitive details private.

CI runs [the changelog check](.agents/skills/changelog.blood) against the PR base resolved from the checked-out merge commit; reviewers still check accuracy and preservation of earlier entries. Verify your entry locally from the repository root in Bash or Zsh against a freshly fetched `origin/main` (or replace `origin/main` with the PR base commit):

```sh
(set -o pipefail; git show origin/main:CHANGELOG.md | blood run .agents/skills/changelog.blood)
```

## Prepare a pull request

Only collaborators can open a PR here. If you don't have that access, [ask for sponsorship on an issue](#propose-a-change-without-repository-access) instead. Sponsorship does not replace [safe review](#review-external-changes-safely) or independent approval.

Run the [full checks](docs/development.md#build-and-test) from the new worktree. This command checks both packages and exercises a temporary database. The [editor tasks](docs/editors.md) use the same runner.

```sh
blood run .agents/skills/check.blood
```

Open a pull request against `main` with the [PR template](.github/pull_request_template.md). A title such as `fix(orders): reverse only changed services on cancellation` tells reviewers who is affected.

## Review a release candidate

`main` is the integration branch and the only branch authorized to build a supported release candidate once the owner configures protection. There is no supported release yet. Split changes by independently testable outcome. For routine edits, record a focused check and the selected CI jobs. If one contract must change atomically, explain why, test each outcome separately and identify the common rollback point.

For storage or recovery, customer visibility, money, timers, irreversible external effects or release tooling, require all three before approving a release:

| Evidence for the exact candidate commit | What to record |
| --- | --- |
| Passing checks | Link the run and record the tested tree and [CI scope](docs/development.md#what-ci-verifies). Distinguish reruns from reused results. Automated review can flag defects, not give human approval. |
| Independent approval | A non-author familiar with the affected workflow records the steps and observed result of reproducing a failure, refusal or rollback, then their decision. A solo maintainer must arrange qualified outside review or defer the release. |
| Operator acceptance | The operator records the changed critical task, what they observed and whether they accept it. A test result is not their decision. |

Read the full [release review policy](docs/release-review.md) for the consequential categories, evidence record template, [owner steps for repository settings](docs/release-review.md#owner-steps-for-repository-settings) and [current enforcement status](docs/release-review.md#current-enforcement-status). The repository has no branch rules (observed 2 January 2027 UTC), and no independent human approval or operator acceptance has been recorded; do not fabricate either.

On a [disposable PR under the same rules](docs/verification/review-rehearsal.md), record the commit and GitHub's merge decision at each step. Passing checks alone should leave the PR blocked. With qualified approval, check that the same revision can pass. Change the behavior, wait for checks again and see whether the old approval still counts. Repeat the checks, review and affected operator exercise for the new candidate even if GitHub allows the merge. Validate a release evidence or rehearsal record with the [review evidence check](docs/release-review.md#check-a-record).
