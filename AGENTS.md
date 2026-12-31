# Working on OpenMSP

## Before any work or review, understand Blood thoroughly

Every agent must thoroughly understand Blood **before working on this repository or reviewing any change**, including automated PR reviews and security reviews. Start here even if the change looks familiar. Blood is pre-alpha. Verify language and library behavior against the pinned release, especially when reasoning from experience with other languages.

1. Select [the toolchain for your host](docs/development.md). For shared Linux machines and CI, follow the [private installation procedure](docs/toolchain.md). Check [package.blood](package.blood), [package.lock](package.lock) and `blood --version`. Read the [Blood skill for v0.0.23](https://github.com/anomalyco/blood/blob/v0.0.23/skills/blood/SKILL.md) and its language, traps and errors references. The installed toolchain also ships them under `share/skill/`.
2. Study `blood guide language`, `ownership`, `effects`, `traps` and `testing` with `blood guide <topic>`. Read the relevant package source at the locked commit. For changes involving tasks, host access or binary data, also study `concurrency`, `packages`, `ffi` or `bytes` as appropriate.
3. Before proposing a change or finding, be able to explain which values are owned, borrowed, moved or cloned, which capabilities are provided, and what each failure path drops, rolls back or propagates. Resolve uncertainty with `blood show`, a focused test or a small isolated Blood program. If the compiler is unavailable, use the pinned sources and clearly identify unverified claims.

## Greenfield design

Build a modern alternative to ServiceNow for MSP and enterprise teams. This is a [greenfield rewrite](docs/adr/0002-greenfield.md). Start from what the requester or operator needs to accomplish. Do not copy a product feature or workflow solely for parity. Preserve user outcomes and intent. You may break or replace any API, format, module or deployment choice to improve the project. Do not add backward compatibility, legacy aliases or migration shims. Reviewers should flag lost outcomes, unexplained trade-offs and unsafe handling of data. An intentional break alone is acceptable.

Keep the [service platform](docs/service-platform.md) useful across industries. Managed networks are the first use case. Express commercial terms, metrics and approval limits in typed policies. Isolate supplier formats and effects behind adapters. Check a second business before making an industry-specific field mandatory. Read the [service boundaries decision](docs/adr/0003-service-boundaries.md) before changing relationships across domains.

Use only quantum-resistant encryption. Require authenticated AES-256 for stored content and verified post-quantum key exchange and authentication for remote traffic. Keep unsupported paths closed. Use established cryptographic libraries and the [security policy](SECURITY.md).

## Agent skills

Every agent, including a reviewer, must follow the applicable project workflows. After the Blood prerequisite, choose by the requested outcome. Use the [workflow index](.agents/skills/find-skill/WORKFLOWS.md) to resolve overlaps. Leave workflows marked manual unopened until the user explicitly selects them.

Each name below refers to `.agents/skills/<name>/SKILL.md`. Read that file directly before the work. No installation, command prefix or automatic discovery is required. Use available, authorized tools for the operations described. Plain text works for questions, diagrams and suggested replies unless the user requires another format. If no reply is possible, report the pending decision and continue independent work. Carry decisions, baselines and evidence across phases. Skills do not expand the user's authorization.

| When | Use |
| --- | --- |
| Choosing a workflow or configuring this collection | `find-skill` for routing advice, `configure-project-skills` for project conventions |
| Defining the problem | `reframe-problem` for terminology, `research-topic` for primary evidence, `model-domain` for a glossary or decision record |
| A discussion is requested | `interview` for open choices, `grill-me` to challenge an answer, `draft-questionnaire` for asynchronous questions |
| Planning a feature | `map-decisions` for unresolved dependencies, `draft-spec` for acceptance criteria, `draft-tickets` for verifiable slices, `triage-issues` for intake |
| Comparing designs | `build-prototype` for an experiment, `design-module` for an interface, `review-architecture` for structural alternatives |
| Implementing | `implement-spec` for end-to-end delivery, `implement-change` for each bounded change, `develop-test-first` for behavior and regressions |
| Investigating | `verify-claim` to measure a result, `diagnose-bug` to isolate a cause or fix it |
| Refactoring | `reduce-coupling` for dependencies, `simplify-code` for implementation, `audit-code-comments` for comments and suppressions, `prune-tests` for test quality |
| Reviewing and delivering | `review-code` for every diff and review, `prepare-pr` for every PR. Use `rewrite-commits` for history planning or an explicitly requested rewrite |
| Documentation and onboarding | `improve-library-docs` for API documentation, `edit-prose` for drafts, `guide-setup` for manual setup, `teach-topic` for lessons, `explain-again` for a simpler explanation |
| Continuity | `prepare-handoff` for the next contributor, `manage-admin-tasks` for index or coordination work, `review-session` for retrospectives |
| Improving instructions | `refine-prompt` for one prompt, `write-project-instructions` for durable instructions |
| Only on explicit selection | `audit-instructions` for rule audits, `refine-skills` for lessons from a session, `recap-recent-work` for reconstructing recent work |

Use GitHub Issues for this project. Consult the [domain vocabulary](docs/agents/domain.md) for terminology, [tracker conventions](docs/agents/issue-tracker.md) for GitHub work and [label mapping](docs/agents/triage-labels.md) during triage. Resolve routine choices from project evidence. A missing integration blocks only the affected operation.

## Mandatory Blood verification

**All code must use Blood's native typing, tests and state checking.** Use typed records, enums, exhaustive matches, ownership and explicit effects. Parse untrusted data at the boundary. Validate transitions with typed inputs and results. An open JSON record alone cannot establish a domain invariant.

- Exercise production behavior with Blood `test` blocks. Use `std.Tape` for generated cases and retain replay information for failures. Include rejection and unchanged-state assertions.
- Cover each change with Blood's [verify](https://github.com/anomalyco/blood/tree/v0.0.23/pkg/verify) library. Model reachable states and legal actions, including rejection, retry and recovery. Check pure functions over a finite input model. For effects, check the typed protocol and exercise the real adapter in native tests. Bind models to production transitions or check implementation conformance.
- Require a nonempty exhaustive `Proved` result for the declared finite scope. Record the bounds, invariant and exclusions in the [verification guide](docs/verification.md#adding-a-state-check). `Bounded`, `Sampled` and `Unknown` do not establish that proof. A model covers only its declared state space. Shell, browser and external tests can add evidence but cannot replace the Blood gates.

## Find the behavior

Read [the local execution model](docs/architecture.md) and [security guidance](SECURITY.md). Start with a user-visible command. Use the [command reference](docs/reference.md), [extension guide](docs/commands.md) and `./openmsp methods --json` (`.\openmsp.exe methods --json` in PowerShell) to find its route and access requirements. When a command changes, update its reference entry and verify the behavior against the handler. The [registry check](tests/state/reference.blood) enforces the names and route metadata.

| Question | Start here |
| --- | --- |
| How does the request arrive? | [CLI](main.blood), [listener startup](gateway/start.blood), [HTTP routes](gateway/http.blood) and [gateway policy](docs/transport.md) |
| Who can do this and in which tenant? | [Typed commands](kernel/operation.blood), [routes](kernel/routes.blood), [role checks](kernel/access.blood) and [current authorization](application/authorization.blood) |
| What commits or replays? | [Command boundary](application/command.blood), [replay checks](application/receipts.blood), [transaction](adapters/database/transactions.blood) and [state](kernel/state.blood) |
| Which fields and state transitions matter? | [Domain handlers](domains/) and [JSON records](kernel/document.blood) |
| What demonstrates the behavior? | [Scenario tests](tests/) and colocated Blood tests |

Run `blood run .agents/skills/review-architecture/layers.blood` after changing module dependencies. Follow the [layer rules](docs/architecture.md#module-boundaries) when placing new behavior. The check covers calls visible in the compiler map. Review ownership of shared types, effects and data separately.

Use `blood map --outline --sig domains/work.blood` and `blood show --callers openmsp.execute`. Compare intent with [OpenMSP at the reference revision](https://github.com/martinthommesen/openmsp/tree/6ae071742e450edbc4f7f8386f6f697ba4cee4edbad3143cc81dd0b9f74d57ba). Distinguish upstream behavior, local behavior and planned integrations.

## Review guidelines

- Review the diff against its base, including callers and tests. Report concrete regressions introduced by the change. Name the affected actor, triggering input, failing invariant and observable result. Anchor the comment to the smallest relevant changed lines. Separate verified defects from open questions.
- Check reachability through the public route. A passing helper test can miss a misspelled method, wrong domain, wrong access class or unsafe retry policy. A `no_receipt` command still writes. Check `write` and `retry` in `methods --json`.
- Follow every write, including secondary effects. Check stale versions, conflicting retries, partial failure, repeated delivery and restart. An error after a secondary write must leave the persisted state unchanged. Verify the tenant that owns each event, timer, receipt and outbox record.
- Check boundary instants, expiry, calendar changes, repeated and skipped local times, empty collections, missing fields and the largest accepted values. Verify visibility on lists, detail views, snapshots, deltas and downloads.
- Apply [SECURITY.md](SECURITY.md) to authorization, data flow, configuration, storage and dependency changes. Prioritize tenant separation, data loss, irreversible external effects and incorrect operational decisions over cosmetics.
- Verify failure semantics in Blood. `?` propagates, `??` may substitute a value, and unchecked indexing can trap. Flag a fallback that turns invalid evidence into authorization or a successful result. Check UTF-8 boundaries and arithmetic before slicing or narrowing.
- Prefer one reproducible finding per root cause. Include a minimal regression test or exact verification procedure. Avoid unrelated rewrites and speculative style objections.

## Change and verify

Keep policy in Blood domain code, effects at adapters and shared invariants in the kernel. Coordinate domain calls in the [application layer](docs/adr/0004-command-orchestration.md). When adding a domain, decide how both new commands and saved replies reach it. Give each rule one owner. Make real variation points extensible through typed interfaces and validated configuration with documented defaults. Keep tenant separation and verification mandatory. Narrow `needs` and `fails` to the effects actually used. Keep contract, callers, tests and operational documentation in the same change. Explain how to select a fresh store after incompatible persistence changes. Never silently reset a store.

Use the [contributor guide](docs/development.md) for Linux, macOS and Windows prerequisites, shell syntax and output paths. Keep LF line endings. Check all three native CI jobs for platform changes. Run the affected tests first. From the checkout root, use the [Blood check runner](.agents/skills/check.blood) to verify both packages in Bash, Zsh or PowerShell.

```sh
blood run .agents/skills/check.blood
```

The runner checks types, lints, tests and builds both the application and [skill tools](.agents/skills/package.blood). It runs `tests/state` with the native engine and lets Blood select the engine for the full suite. Use the [shorter selections](docs/development.md#build-and-test) to isolate a failure. Keep every executable skill resource in Blood. Test with synthetic input and offline providers.

For every PR to `main`, [update the changelog](CONTRIBUTING.md#update-the-changelog) under `Unreleased` and check the entry against the PR base. After editing Markdown, [verify local links and JSON examples](docs/development.md#verify-a-guide). Check that a reader can reach the new or revised task from the README.

A focused test can leave uncalled code unchecked. Inspect the counts for refused or skipped tests. Report commands, environment, observed results and untested boundaries. Use disposable stores and synthetic principals. For behavior changes, reproduce the failure on the base and demonstrate it passing on the proposed revision.

Use a dedicated, descriptive worktree and branch such as `feat/on-call-rotation`. Use semantic commits and PR titles such as `fix(paging): stop escalation when the incident closes`. Target `main`. Follow the [PR skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md) with a small diagram, before-and-after evidence, reversibility and blast radius. Address the initial review, verify fixes and merge when authorized and ready. Do not request a repeat automated review.
