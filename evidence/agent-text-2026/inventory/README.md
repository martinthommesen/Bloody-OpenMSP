# OpenMSP documentation and rule inventory

## What this package is

Baseline commit `67b9fd46e713d77bdf59c3c88d0d28a78ed294a8`. Baseline body map: 177 tracked Markdown paths, 5223 eligible lines, **18,399 body statements** — **R 9,303** (restates code/types or recorded facts), **M 4,776** (mechanizable requirement), **J 4,320** (judgment, context, history, operator/reader guidance). Supplemental `excluded-headings.tsv` adds **10 tracked-Markdown headings** — R 4 / M 2 / J 4 — counted separately; headings may restate body guidance. Non-Markdown baseline: **214** units (R 158 / M 47 / J 9); added non-Markdown: **39** units (R 12 / M 27) across 9 paths; added files: **5** files / 63,713 B, separate from baseline. Private rows `GOAL.md`/`.blob` show basename/bytes/role only.

## Where to find claims and files

- `inventory.tsv` — baseline files: path, scope, role, audience, bytes, status, R/M/J counts.
- `data/statement-map.tsv.gz` — baseline body line classes; `data/m-ledger.tsv.gz` — 4,776 M keys with status, ref, note and text relation/disposition; `data/removed-mechanical.tsv.gz` — 605 disposition rows.
- `data/nonmd-baseline.tsv.gz` / `data/nonmd-added.tsv.gz` — non-Markdown units; `data/added-files.tsv.gz` — added files; `data/change-comparison.tsv.gz` — per-path retained/different R/M/J counts.
- `excluded-headings.tsv` — 10 supplemental headings with guard/status/disposition; retrieve with `lookup.py --headings`. Both M headings are `partial`: ADR0004 layer check enforces call direction/effects but not intent; decision-run is historical and requires fresh v25/matching build (current kernel FORMAT remains `openmsp/v25`; format gate rejects unsupported format; tests cover v24 rejection).
- `manifest.json` — detail for `sources`, `scope_bytes`, `file_accounting`, `change_comparison`, `text_join`, `audience_accounting`, `role_accounting`, `baseline_root_prompt`, `claim_coverage`, `sealed_refs`, `substantive_judgments`, `split_rules_limits`, `supplemental_headings`.

## Totals and status

| Scope | Files | Baseline B | Current B |
| --- | ---: | ---: | ---: |
| code | 2581 | 10111789 | 10186625 |
| config | 16 | 87922 | 101328 |
| evidence_archive | 8 | 224696 | 224696 |
| fixture | 2 | 409069 | 409069 |
| illustration | 4 | 612828 | 612828 |
| legal | 2 | 2146 | 2146 |
| markdown | 177 | 1641681 | 1567240 |

- M statuses: enforced 3166; external 1131; partial 471; retired 8; gap 0.
- Text relation: retained verbatim R 7801 / M 4475 / J 4248; different R 1502 / M 301 / J 72; normalized-only 0; current unmatched 1093.
- Text dispositions: retained 4286; rephrased 211; moved 214; removed 65. Changed M keys covered: 497/497.

## What is checked and scope caveats

`lookup.py --verify` checks data hashes/sizes, baseline tree and map integrity, re-segmentation through frozen `split_rules.py`, eligibility/line/statement counts, M coverage/statuses/refs, text dispositions, non-Markdown counts/ranges, supplemental heading rows/pinned lines/refs, audience/role accounting, and comparable paths. This verifies map integrity and segmentation; it does not re-review or reclassify R/M/J semantics. `different` means changed or removed, not deletion; no heuristic assigns deleted vs rephrased.
Repository-provided baseline root `AGENTS.md` is 189 B / 5 J at baseline; current snapshot is 189 B (matches baseline; see `manifest.baseline_root_prompt`). This is only that baseline root file; it does not count platform/global agent context, observed study injection, opened files, or current root contents after later edits; other docs and scripts have independent readers and machine inputs. All 52 baseline `.agents/skills/` paths are 51 executable Blood scripts + 1 config/lock; 0 discoverable SKILL.md/prompt files; embedded follow-up prompt strings exist in `review-architecture/actions.blood` baseline lines 32-33, 40-41, 46 (nonmd review). Exclusions: private local files, generated research artifacts, Python cache, and the publication bundle when inside the checkout are excluded from comparable/scope/added accounting; no self-counting. Baseline hashes are fixed; path/line refs are live-checked against the checkout and may drift. Limitations and remaining judgments: manifest `claim_coverage`, `sealed_refs`, `substantive_judgments`, `split_rules_limits`.

## How to verify

From repository root (package at `evidence/agent-text-2026/inventory`):

```sh
python3 -B evidence/agent-text-2026/inventory/lookup.py --verify --repo .
python3 -B evidence/agent-text-2026/inventory/lookup.py --path docs/architecture.md --line 15 --repo .
python3 -B evidence/agent-text-2026/inventory/lookup.py --headings --path docs/workspace.md --line 27
gzip -dc evidence/agent-text-2026/inventory/data/statement-map.tsv.gz | head
```

`python3 -B` avoids bytecode; normal Python also works. No third-party dependencies; fresh checkout needs no private local files.
