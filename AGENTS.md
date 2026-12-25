# Working on OpenMSP

## Before any work or review, understand Blood thoroughly

Every agent must thoroughly understand Blood **before working on this repository or reviewing any change**, including automated PR reviews and security reviews. Start here even if the change looks familiar. Blood is pre-alpha. Verify language and library behavior against the pinned release, especially when reasoning from experience with other languages.

1. Check [package.blood](package.blood), [package.lock](package.lock) and `blood --version`. Read the [Blood skill for v0.0.23](https://github.com/anomalyco/blood/blob/v0.0.23/skills/blood/SKILL.md) and its language, traps and errors references. The installed toolchain also ships them under `share/skill/`.
2. Study `blood guide language`, `ownership`, `effects`, `traps` and `testing` with `blood guide <topic>`. Read the relevant package source at the locked commit. For changes involving tasks, host access or binary data, also study `concurrency`, `packages`, `ffi` or `bytes` as appropriate.
3. Before proposing a change or finding, be able to explain which values are owned, borrowed, moved or cloned, which capabilities are provided, and what each failure path drops, rolls back or propagates. Resolve uncertainty with `blood show`, a focused test or a small isolated Blood program. If the compiler is unavailable, use the pinned sources and clearly identify unverified claims.

## Find the behavior

Read [the local execution model](docs/architecture.md) and [security guidance](SECURITY.md). Start with a user-visible command, then follow its name through the code.

| Question | Start here |
| --- | --- |
| How does the request arrive? | [CLI](main.blood) and [HTTP](adapters/http.blood) |
| Who can do this and in which tenant? | [Route metadata](kernel/routes.blood) and [authorization](kernel/access.blood) |
| What commits or replays? | [Command boundary](kernel/command.blood), [transaction](adapters/database.blood) and [state](kernel/state.blood) |
| Which fields and state transitions matter? | [Domain handlers](domains/) and [JSON records](kernel/document.blood) |
| What demonstrates the behavior? | [Scenario tests](tests/) and colocated Blood tests |

Use `blood map --outline --all domains/work.blood` and `blood show --callers openmsp.execute`. Compare intent with [OpenMSP at the reference revision](https://github.com/martinthommesen/openmsp/tree/6ae071742e450edbc4f7f8386f6f697ba4cee4edbad3143cc81dd0b9f74d57ba). Distinguish upstream behavior, local behavior and planned integrations.

## Review guidelines

- Review the diff against its base, including callers and tests. Report concrete regressions introduced by the change. Name the affected actor, triggering input, failing invariant and observable result. Anchor the comment to the smallest relevant changed lines. Separate verified defects from open questions.
- Check reachability through the public route. A passing helper test can miss a misspelled method, wrong domain, wrong access class or missing write flag.
- Follow every write, including secondary effects. Check stale versions, conflicting retries, partial failure, repeated delivery and restart. An error after a secondary write must leave the persisted state unchanged. Verify the tenant that owns each event, timer, receipt and outbox record.
- Check boundary instants, expiry, calendar changes, repeated and skipped local times, empty collections, missing fields and the largest accepted values. Verify visibility on lists, detail views, snapshots, deltas and downloads.
- Apply [SECURITY.md](SECURITY.md) to authorization, data flow, configuration, storage and dependency changes. Prioritize tenant separation, data loss, irreversible external effects and incorrect operational decisions over cosmetics.
- Verify failure semantics in Blood. `?` propagates, `??` may substitute a value, and unchecked indexing can trap. Flag a fallback that turns invalid evidence into authorization or a successful result. Check UTF-8 boundaries and arithmetic before slicing or narrowing.
- Prefer one reproducible finding per root cause. Include a minimal regression test or exact verification procedure. Avoid unrelated rewrites and speculative style objections.

## Change and verify

Keep policy in Blood domain code, effects at adapters and shared invariants in the kernel. Narrow `needs` and `fails` to the effects actually used. Keep contract, callers, tests and operational documentation in the same change. Explain data migration and recovery for incompatible persistence changes. Never silently reset a store.

Run the affected tests first, then the complete gates from the package root.

```sh
blood test tests/kernel.blood
blood test
blood check
blood lint
blood build --dev -o /tmp/openmsp-check
```

A focused test can leave uncalled code unchecked. Inspect the counts for refused or skipped tests. Report commands, environment, observed results and untested boundaries. Use disposable stores and synthetic principals. For behavior changes, reproduce the failure on the base and demonstrate it passing on the proposed revision.

Use a dedicated, descriptive worktree and branch such as `feat/on-call-rotation`. Use semantic commits and PR titles such as `fix(paging): stop escalation when the incident closes`. Target `main`. Follow the [PR skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md) with a small diagram, before-and-after evidence, reversibility and blast radius. Address the initial review, verify fixes and merge when authorized and ready. Do not request a repeat Codex review.
