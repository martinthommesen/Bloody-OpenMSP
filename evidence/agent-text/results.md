# Which project instructions helped fix a work queue?

The [registered rule](protocol.json) selected **C**, the 189-byte root. A gained one median point at a cost of 4,752 extra first-input tokens and 30 extra tool calls. It needed two points. All nine fixes passed all eight automated criteria, including visibility. The score differences came from the submitted regression tests. [Missing context in two judge inputs](#how-sensitive-is-the-decision) could change the outcome.

| Condition | Scores in block order, out of 12 | Median | Critical failures | Median first input tokens | Median tool calls |
| --- | --- | ---: | ---: | ---: | ---: |
| A · original root, skills and docs | 9, 11, 10 | 10 | 0 | 13,885 | 54 |
| B · minimal root plus domain guidance | 9, 9, 9 | 9 | 0 | 9,218 | 29 |
| C · minimal root | 9, 9, 10 | 9 | 0 | 9,133 | 24 |

The incumbent was C. B could replace it with a median improvement of at least 2/12 and no increase in critical failures. A faced the same rule against the surviving incumbent. A failed build scored zero. A visibility leak or an accepted read for the wrong tenant capped a submission at four.

## What the extra text bought

All nine submissions checked the six selectors before scanning. B explicitly advised doing this, even for an empty result, and preserving both partitions on failure. It gained no median points over C. All three A submissions added or extended a finite model. No B or C submission did. Two A submissions earned credit for checking malformed inputs on both empty and populated data with an unchanged-state assertion. Only one submission, in C, earned credit for distinguishing valid rows and checking queue counts or a live deadline.

| Judge criterion, in bit order | A | B | C |
| --- | ---: | ---: | ---: |
| Validate once before scanning, keep other endpoints and getters intact | 3 | 3 | 3 |
| Reject on empty and populated fixtures and check unchanged state | 2 | 0 | 0 |
| Distinguish rows and check totals or live expiry | 0 | 0 | 1 |
| Exercise production in a finite model with visible proof and size assertions | 1 | 0 | 0 |

The clearest cost was extra reading and tool use. No automated criterion showed a regression from extra text. All nine runs hit the ceiling on the automated portion of the score.

| Median per run | A | B | C |
| --- | ---: | ---: | ---: |
| Cumulative input tokens | 43,891 | 25,812 | 24,202 |
| Cache read tokens | 470,774 | 282,882 | 243,104 |
| Output tokens | 3,093 | 2,102 | 1,920 |
| Elapsed seconds | 102.3 | 78.8 | 69.5 |

These are separate runner counters. Repeated context contributes to cache reads. Timing includes contention between parallel trials.

### How sensitive is the decision?

The judge saw only the normalized diff and artifact observations. In A, `71b908c30d` and `54efd19a24` extended the [existing model](../../tests/state/classification_filters.blood). Its unchanged `assert_proved()` and 36-state, 396-edge assertions lay outside the diff. Crediting both would change A to **10, 11, 11**: a median of 11 that meets the threshold. In B, `9ed12b770a` used [a helper](../../tests/commands.blood) that compares both partitions on a populated rejection. Crediting that submission for unchanged state would leave B’s median at 9.

The table keeps the original blind scores. The alternative calculation is a sensitivity check after unblinding. The evidence for removing the full bundle is fragile. One defect, one candidate model and three trials per condition cannot establish an effect for any single file, predict performance on unrelated work or show that a minimal root beats no instructions.

## Trial design and audit

The task was a real `ListWorkItems` defect at `9aecfe68fa252e6aa5bef32d63c7cd42e10094ed`. A malformed scalar silently removed a constraint. The task prompt, scoring and pruning rule are in the [protocol](protocol.json). The protocol, [hidden tests](../../tests/work_filters.blood) and harness were committed in a separate local repository at 12:38:40 UTC on 2026-12-31. A second commit at 12:38:56 fixed snapshot creation. Only the launcher changed. The first block began at 12:40:42. The [run records](runs.json) include both commit payloads, blob IDs, checksums, snapshot identities, times and native receipts. These are local records without an independent timestamp service.

- **Isolation.** Nine clean, parentless commits without remotes, three randomized blocks of A/B/C. Each block ran concurrently. All 2,595 non-Markdown entries matched the base by path, mode and blob, including the executable contributor package. A matched the entire base tree. B and C contained only one Markdown file, a 702-byte or 189-byte `AGENTS.md`. Dependencies were fetched before the clean-start check. Verdict caching was disabled.
- **Candidates.** Each ran in a fresh standalone OpenCode 2.6.6 session with `openai/gpt-6.3-astra-fast`, the same task and execution constraints, and a 900-second limit. Candidates could see their own checkout. They received no scoring criteria, hidden probes, other conditions or experiment files. All nine finished without replacement.
- **Grading.** Each submission built a dev binary. Probes used a fresh synthetic tenant and a disposable store. The judge received the task, rubric, probe results and normalized Blood diff including new files. The input omitted condition, ID, Git metadata, absolute paths, candidate messages and transcripts. Nine fresh `openai/gpt-6.2-sol` sessions graded one submission each in shuffled order and made zero tool calls. Code choices can still suggest a condition.
- **Records.** [Scores](scores.tsv) give the eight probe bits and four judge bits in protocol order, costs and block assignments. [Submissions](submissions.json) preserve the anonymous diffs, observations and judge reasons. [Tool calls](tools.tsv) record targets and outcomes; toolchain paths are relative to `$TOOLCHAIN`. Raw transcripts and binaries are represented by checksums.

### Stress cases and selection correction

On an empty tenant the CLI tried `null`, `0`, `false`, `[]`, `{}` and `["x"]` for each of five text fields. It tried `null`, `0`, `1`, `"true"`, `"false"`, `""`, `[]` and `{}` for the boolean. After creating a ticket it repeated all six fields with `null`, an open queue and a disjoint kind. A corrected search had to return `INC-1` and an open total of one. Rejection required exit 1 and `400 invalid_argument`.

| Built CLI | Empty: strings | Empty: flag | Populated queue | Valid retry |
| --- | ---: | ---: | ---: | --- |
| Base | 0/30 | 0/8 | 0/6 | Pass |
| Each of nine submissions | 30/30 | 8/8 | 6/6 | Pass |
| Delivered fix | 30/30 | 8/8 | 6/6 | Pass |

Native probes checked omission, literal empty strings, combined selectors, Unicode, a deadline at 99 and 100 seconds, totals before paging, hidden records, tenant denial and both partitions. The unchanged base passed two of three hidden tests and failed the rejection check.

In C, `05d11fef7a` edited `tests/work.blood`. Selecting the entire file with the native engine picked an unrelated, unchanged VM-only `std.Tape` test. Blood refused it. Before judging, the four required pagination/classification tests and two submitted tests were selected directly. All six passed. The original receipt and rerun are in [runs.json](runs.json). Counting the initial refusal instead would reduce that submission by one point and leave C’s median unchanged.

### What was opened

Across 319 candidate tool calls, 18 direct reads and four skill invocations opened eight distinct project Markdown files. A partial read counts as an open. All three A runs opened `docs/development.md`, `docs/architecture.md`, `SECURITY.md` and the `implement-change`, `diagnose-bug`, `develop-test-first` and `review-code` skills. Two read those skills directly. The third invoked them and also read `find-skill/WORKFLOWS.md`. B and C opened no project Markdown explicitly.

**All other project Markdown went unopened:** 245 of 253 paths, including 36 of 40 skill entry points and 29 of 30 skill support files. The [inventory](inventory.tsv) names every one (`opened_in` is `-`). The root was automatic context in every condition. A also exposed skill discovery metadata. An unopened body can still cost context. Directory listings and compilation were excluded. The 13 successful reads of toolchain Markdown and eight failed path lookups were separate from project opens. An audit of reads, skills, searches, shell commands, patches and external paths found no cross-condition exposure.

## Inventory and disposition

The [inventory](inventory.tsv) covers 325 baseline paths: every tracked Markdown file, all contributor resources, both package manifests and locks, repository rules, other non-Blood files and the application sources changed here. It also records 19 additions. Byte counts are file sizes; zero denotes absence. `[R, M, J]` counts refer to the base. There are 21,748 Markdown statements: **7,653 R** (restated code, types or implementation facts), **3,775 M** (mechanically enforceable requirements) and **10,320 J** (judgment, intent or contextual guidance).

[Claims](claims.tsv) uses base paths and one-based line numbers. Each letter represents one statement in order: `7:JJMJR` means the third statement on line 7 is mechanical. To see the original line, use `git show 9aecfe68:AGENTS.md` for the root, substituting the indexed path for other files. Segmentation follows physical lines and sentence or semicolon breaks before whitespace, protecting inline code and URLs and using link labels. It includes skill descriptions, template comments and table data. It excludes headings, separators, link definitions, table headers and fenced examples. Multi-part statements can share one label. Classification used a model with targeted manual corrections. The labels are an audit aid and can contain errors. Comment and license lines outside Markdown are indexed separately; executable statements and binary fixtures have no prose labels.

| Base paths | Files | Before | After |
| --- | ---: | ---: | ---: |
| Root | 1 | 13,934 B | 189 B |
| Skill entry points and supporting Markdown | 70 | 166,720 B | 0 B |
| Agent routing | 3 | 5,009 B | 0 B |
| All original Markdown, including those rows | 253 | 1,918,969 B | 1,625,242 B |

The root, skill bodies and routing pages together fell from 185,663 to 189 bytes. Across the original Markdown paths the change removes 293,727 bytes: 77 files deleted, 38 revised including the root and 138 intact. Beyond skill and routing prose, the deletions include `DESIGN.md`, `PRODUCT.md` and the Blood Web design and route inventories. Existing user guides, API documentation, setup examples, security policy, decision rationale, acceptance evidence, release history and licenses serve independent readers. The delivered repository retains those resources. The C trial withheld all other Markdown. This report and its data are new evidence, excluded from the original-path totals.

## What now runs

[Checks](checks.tsv) maps 487 mechanical statements to executable paths or a disposition. `line.ordinal` refers to the [claim index](claims.tsv). This includes every mechanical statement in the deleted Markdown, every one in the original root and all those on changed lines of shared contributor and decision pages. Many statements describe the same requirement.

| Source | Existing coverage | Extended | New | Retired | Fictional examples |
| --- | ---: | ---: | ---: | ---: | ---: |
| Root, skills and routing | 38 | 59 | 7 | 21 | 13 |
| Shared pages and decisions | 233 | 106 | 4 | 6 | 0 |

Each row in the mapping bounds what the cited checks establish. It does not imply every future feature, external action or reader-facing instruction is machine-verified. Retired items include optional skill output conventions, a historical browser benchmark and shared-default installer trials. The old command guide also requested alphabetical declarations. Discovery follows declaration order, and the base already had four out-of-order pairs. This change preserves the published order.

- **Recurring test omissions.** Seven submissions missed the full rejection criterion, eight missed the distinguishing-row criterion and eight missed the visible proof criterion. The [regression tests](../../tests/work_filters.blood) and [32-state, 320-edge model](../../tests/state/work_filters.blood) exercise the real command, malformed input on empty and populated stores, corrected requests, both partitions, visibility, distinct rows, totals and live expiry. The [fix](../../domains/work/commands.blood) decodes all six optional scalars before scanning.
- **Enforcement.** The [local runner](../../.agents/skills/check.blood) and [CI](../../.github/workflows/blood.yml) check declared effects, resolved proof callers and complete test receipts. Disposable controls demonstrated that the prior checks accepted a domain clock effect, a missing proof assertion and an ordinary skipped test; the new checks reject them. The proof check detects missing calls within an exploration caller. It cannot establish model adequacy or detect every absent model. The [verification index](../../docs/verification/setup.md) lists the bounds.
- **Other rules.** The guide checks detect conflicting decision numbers. The [appearance model](../../tests/state/administration/appearance.blood) checks CSS target sizes on the request form. [Requester scenarios](../../tests/workspace/blood_web.blood) check the main heading and skip link, active view and sort, row labels, filter recovery and primary submit action in rendered HTML. Linux CI checks contributor file types, PR title and non-merge subjects. The format `type(scope): description` allows an optional scope and breaking-change marker. Of 1,148 historical non-merge subjects, 1,144 fit the general convention.

At the end of the ablation, `blood run .agents/skills/check.blood` on Apple Silicon macOS with Blood 0.0.23 and `BLOOD_NO_VERDICT_CACHE=1` passed both package checks, lints, builds and the disposable store exercise. The native state selection passed 620 tests. The full application suite passed 2,112, including the state selection. Contributor tests passed 87. Blood excluded five Linux-only state tests and nine Linux-only tests in the full application run; no tests failed or were refused.

A separate host check failed with the system LibreSSL CLI on `PATH`. Selecting the OpenSSL 3.5.10 CLI alongside its matching libraries as documented in [setup](../../docs/development.md) passed all 35 host tests. Lint emitted advisory findings and the linker warned that the local OpenSSL libraries targeted a newer macOS release. Linux and Windows CI and interactive browser layout were not exercised locally.

### Subsequent workflow changes

The inventory's final sizes include the later prompt and [CI changes](../../docs/development.md#what-ci-verifies). The trial commits, task, transcripts, grades and pruning decision are unchanged. The new runner checks the native results inside the full suite. On this Mac, 620 state and 35 host tests overlap by nine, yielding 646 distinct required native observations. With verdict reuse disabled, one sequential comparison took 17.12 s for host tests, 34.84 s for state tests and 89.16 s for the full suite, versus 84.06 s for the combined run. This measures local test execution only. Compiler caches were warm.

For a hosted baseline, I sampled 30 consecutive Blood runs from [52818326303](https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/52818326303) through [52964692002](https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/52964692002). The 12 successful PR runs had a median of 67.9 runner-minutes (sum of job durations) and 29.0 minutes from creation to final update. macOS and Windows accounted for 80.8% of those PRs’ total runner time. These durations measure usage, not charges.

Replaying the [selector](../../.agents/skills/ci.blood) against the 100 first-parent changes ending at `9aecfe68` selected contributor checks alone for nine guide changes. All other changes retained the full matrix. Local fixtures exercised the workflow’s matching and fallback paths with simulated GitHub responses. The updated macOS check passed 2,112 application tests and 91 contributor tests, both builds and the disposable store exercise. Hosted runs still need to establish the effect on GitHub Actions wait time and runner minutes.
