# Contribute to OpenMSP

Start with a user action you can repeat on a disposable store. For example, if you [cancel a service order](docs/orders.md) halfway through, which changes should the provider reverse? Describe what the requester sees and which records should stay unchanged.

Search [GitHub Issues](https://github.com/martinthommesen/Bloody-OpenMSP/issues) for the same behavior. Follow [private reporting](SECURITY.md#reporting) for sensitive issues.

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
| A guide or contributor tool | [Guide checks](docs/development.md#verify-a-guide) and [the contributor package](.agents/skills/package.blood) | Run the edited example from the specified directory |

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
