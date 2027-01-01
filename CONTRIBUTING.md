# Contribute to OpenMSP

Start with a user action you can repeat on a disposable store. For example, if you [cancel a service order](docs/orders.md) halfway through, which changes should the provider reverse? Describe what the requester sees and which records should stay unchanged.

Search [GitHub Issues](https://github.com/martinthommesen/Bloody-OpenMSP/issues) for the same behavior. Follow [private reporting](SECURITY.md#reporting) for sensitive issues.

## Propose a change without repository access

On 31 December 2026, [GitHub repository metadata](https://api.github.com/repos/martinthommesen/Bloody-OpenMSP) showed `pull_request_creation_policy: collaborators_only`. Issues were enabled. A fork is useful for development; it gives no permission to open a pull request here.

1. Find the relevant issue or start one. Give the revision, platform, synthetic inputs, steps, expected outcome and observed result. Include a small redacted diff or a link to a specific commit if helpful. Ask for a maintainer to assess it. Use the [private reporting route](SECURITY.md#reporting) for sensitive behavior, even if a similar public issue exists.
2. A maintainer checks scope and asks for missing evidence on the issue. They can sponsor the change on a repository branch, preserving the author's attribution, linking the proposal and identifying any adaptations. Repeated collaboration may lead to a separate invitation at the owner's discretion. An invitation is unnecessary for sponsorship.
3. Subscribe to the issue and follow the linked review for revisions, disposition and the merge commit. If participation is restricted, retain the reproducer and follow public updates until the maintainer reopens the channel. Respect the restriction.

For a practice run, stop before posting. Example: a cancelled synthetic order still shows a pending task. Locate the issue search, draft the two observations and identify where to follow the decision. A collaborator can instead [start a change](#start-a-change) and link the issue from the PR.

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

CI runs [the changelog check](.agents/skills/changelog.blood) against the PR base; reviewers still check accuracy and preservation of earlier entries. Verify your entry locally from the repository root in Bash or Zsh against a freshly fetched `origin/main` (or replace `origin/main` with the PR base commit):

```sh
(set -o pipefail; git show origin/main:CHANGELOG.md | blood run .agents/skills/changelog.blood)
```

## Prepare a pull request

Run the [full checks](docs/development.md#build-and-test) from the new worktree. This command checks both packages and exercises a temporary database. The [editor tasks](docs/editors.md) use the same runner.

```sh
blood run .agents/skills/check.blood
```

Open a pull request against `main` with the [PR template](.github/pull_request_template.md). A title such as `fix(orders): reverse only changed services on cancellation` tells reviewers who is affected.

## Review a release candidate

`main` is the integration branch. There is no supported release yet. Keep changes independently testable. Routine edits need a focused check and the selected CI jobs. For storage or recovery, customer visibility, money, timers, irreversible external effects or release tooling, require passing checks, independent human review and operator acceptance before approving a release. A solo maintainer must arrange an outside qualified review or defer the release. Automated review can supply findings; it cannot give human approval.

Record the exact candidate commit, reviewer, independently reproduced refusal or rollback, and operator's workflow result. If outcomes must change together, explain why, test each separately and identify the common rollback point. A changed revision needs fresh checks and approval. Verify branch protections and any bypass permissions before relying on enforcement. This checklist describes the release decision; it does not configure GitHub.
