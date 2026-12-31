# Agent guidance and verification

## Inventory

Baseline `67b9fd46` tracked Markdown is 1,641,681→1,567,240 B (−74,441, excluding generated evidence). The [inventory README](inventory/README.md) and [inventory table](inventory/inventory.tsv) scope 252 files including two private, with 18,399 body statements (R 9,303 / M 4,776 / J 4,320), 10 headings and 214 non-Markdown units counted separately. Mechanizable claims are enforced 3,166, external 1,131, partial 471, retired 8; added code/config cost is explicitly tracked. Baseline `.agents/skills` has 51 executable Blood scripts plus one lock and 0 discoverable `SKILL.md`; root `AGENTS.md` is unchanged at 189 B. Human operator/API/security, release and history material is intentionally retained. Verify with `python3 -B evidence/agent-text-2026/inventory/lookup.py --verify --repo .`.

## Evaluation

The evaluation is inconclusive. The [stopped-study receipt](stopped-study-receipt.json) and [first-public frozen record](first-public-frozen-record.tar.gz) record it; no accepted-usage, never-opened, exposure, recurring-failure, guidance-winner or empirical-pruning inference is available.

| Arm | Result |
| --- | --- |
| A original | No valid score |
| B domain-only | No valid score |
| C minimal | No valid score |

T1 audit-selector validation was real; T2 opt-in changelog preservation was hypothetical contributor work. The planned arms were A original, B domain-only, C minimal: 3/task/arm, 9 automated plus 3 blinded, mean of two task medians, starting with C and replacing by B then A only for gain ≥2. The original 18 workers made 807 tool calls. Three cross-workspace exposures exceeded the limit of two. All submissions were excluded before scoring or judging; no reserves were used. The replacement stopped before registration or any worker launch.

Preflight fixed initial pagination and tool visibility, then a fresh smoke rejected tool `output` without a schema. The sole permitted fixed retest driver returned 0 with all 19 expected calls, including 4 containment denials, but nested `blood check` exited 2 with `source was superseded by a newer owner` instead of `ok: check`; prelaunch failed and work stopped.

Limitations: the x86-64 emulated PostgreSQL build hit 900s before reaching the peer, no Windows-native or OCI deployment was exercised, and no new hosted measurements were added.

## Changes and checks

Outcome-first prompts and fast verification remain useful; local tasks stay operator-triggered. The [PR template](../../.github/pull_request_template.md) asks for outcome, deliverables, evidence, and risks. [Generated prompts](../../.agents/skills/review-architecture/actions.blood) and the [interaction model](../../.agents/skills/interaction_model.blood) require rerun/evidence wording; agent compliance stays outside that check. The [active-file runner](../../docs/editors.md) fails when all selected tests skip, and the [verification loop](../../docs/development.md) covers failure reruns and replay tokens. [Typed audit](../../tests/audit_inputs.blood) and [edge regressions](../../tests/state/assertion_validity.blood) cover input validation.

Release packaging adds the Blood Web license notice `BLOOD-WEB-NOTICE.txt` via the [native stager](../../.agents/skills/guide-setup/stage_native.blood) and [OCI Dockerfile](../../deploy/oci/Dockerfile). Separately, the [notice-proof archive](notice-proof.tar.gz) is only a synthetic PostgreSQL libpq startup/query NOTICE suppression check; the [real Linux arm64 PostgreSQL 18.7 peer](postgres-peer.json) record covers separate peer behavior and limits. The [greenfield ADR](../../docs/adr/0002-greenfield.md) remains available.

## CI costs

[CI evidence](ci.json) labels measurements. Historical public measurements (baseline): full PR 3289 runner-s; merge 168 runner-s including 159s verify. Local: 347 replayed transitions moved full scope 332→330; selection passed 86/86 on macOS/Linux; added query 14.76→27.65s warm WIP with load. Projected: an exact verified merge replaces the old repeated check with acknowledgement, and a guarded macOS cache may avoid setup; no hosted delta is claimed. Linux offline pre-study: 2141/2141 application and 99/99 contributor checks, both locks unchanged.

The direction parallels [Vincent's account](https://vincent.build/openclaw-ci-cost-reduction/) without borrowing its claims; see [Codez](https://x.com/0xCodez/status/2131667061084446925?s=20), [Holmes](https://www.warp.dev/blog/fix-your-agent-verification-loop).
