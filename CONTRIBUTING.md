# Contribute to OpenMSP

Start with a user action you can repeat on a disposable store. For example, if you [cancel a service order](docs/orders.md) halfway through, which changes should the provider reverse? Describe what the requester sees and which records should stay unchanged.

Search [GitHub Issues](https://github.com/martinthommesen/Bloody-OpenMSP/issues) for the same behavior. Keep sensitive reports private and follow [SECURITY.md](SECURITY.md#reporting). Read [AGENTS.md](AGENTS.md) before work or review. It covers Blood, verification and the workflows for coding agents.

## Start a change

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
| A command, its permissions or a retry | [Trace a request](docs/commands.md#trace-a-request) and [follow the transaction](docs/architecture.md#from-caller-to-commit) | The original caller, another company, an exact retry and a conflicting edit |
| A form or screen | [Workspace components](workspace/components/README.md) | Which controls appear and what the server permits on submit |
| A guide or contributor tool | [Guide checks](docs/development.md#verify-a-guide) and [the skills package](.agents/skills/package.blood) | Run the edited example from the specified directory |

Use [the proof guide](docs/verification.md#what-the-proofs-cover) to pick a model for your change. For a bug, show the failure on the base revision. Add a Blood test at the user-visible boundary and cover the decision with an exhaustive, nonempty state check. Include rejection and recovery. Use synthetic data and isolated peers. Keep secrets out of fixtures, output and screenshots.

## Update the changelog

Every pull request to `main` needs a new or revised entry in [CHANGELOG.md](CHANGELOG.md), including changes to guides, tests and CI. Under `## [Unreleased]`, use the appropriate `###` heading: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` or `Security`. Add a heading only when needed.

Write one `- ` bullet per outcome on a single line. Name who is affected and what changes. For example: “Cancelling an order now stops queued work before the next supplier call.” Explain any action needed for a breaking change. Link a public issue or PR when available. Leave dates to releases; the dates on the initial entries record repository history. Keep sensitive details private.

The Linux `verify` job compares the proposed merge with the PR base. Moving or copying a bullet, changing only whitespace or editing only an older release fails the check. Reviewers check accuracy and preservation of earlier entries. To compare a checkout with an up-to-date `origin/main` in Bash or Zsh, run from the repository root:

```sh
(set -o pipefail; git show origin/main:CHANGELOG.md | blood run .agents/skills/changelog.blood)
```

## Prepare a pull request

Run the [full checks](docs/development.md#build-and-test) from the new worktree. This command checks both packages and exercises a temporary database. The [editor tasks](docs/editors.md) use the same runner.

```sh
blood run .agents/skills/check.blood
```

- Review the diff, new files, both lockfiles and test counts. Investigate skipped or refused tests. Update the guide a reader would use for this change.
- Use semantic commits and a title such as `fix(orders): reverse only changed services on cancellation`. Target `main`. Link the issue and use a closing keyword only when the change resolves it fully.
- Fill in [the PR template](.github/pull_request_template.md). Include a small diagram, comparable results before and after, the limits of verification, who is affected and how to recover. Use the [domain vocabulary](GLOSSARY.md).
- Check [CI on all three hosts](docs/development.md#what-ci-verifies) and the initial reviews. Address findings, rerun the affected checks and resolve the covered threads. Do not request another automated review. Merge only with authorization.
