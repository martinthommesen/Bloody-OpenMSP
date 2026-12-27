---
name: improve-library-docs
description: "Write or reorganize technical documentation, runnable examples and API references."
---

# Improve library documentation

Verify commands in a fresh Blood worktree. Follow [the guide checks](../../../docs/development.md#verify-a-guide) for local links, examples and model references. Describe the caller-visible contract, effects, errors, state invariants and limits of the local implementation. Use synthetic examples.

Help readers get to working code, understand the concepts, perform tasks and look up contracts. Scope the work to the requested library, version, audience and pages. Preserve the site's established structure when it serves these purposes. For an audit, present findings in Codex chat. Modify documentation, automation or publishing settings only within the user's requested scope.

## Establish the baseline

Identify supported modes such as the CLI and SDK, public entry points, configuration, existing navigation, generator, examples and docs checks. Distinguish released behavior from the current checkout. Check relevant glossary terms. Trace important claims to source, tests or authoritative versioned material.

Give each fact one maintained home with stable links. A short local explanation can help readers stay oriented. Use the repository's equivalent section names.

| Reader need | Home and checks |
| --- | --- |
| Run something immediately | A [quick start](guides.md) for each supported mode with a checked result |
| Understand an idea | [Learn](learn.md) in prerequisite order with an example and a stable heading |
| Complete a specific task | [Guides](guides.md) linked to concepts and contracts |
| Look up behavior | [Reference](reference.md) covering public exports and non-code options |
| Trust and navigate the site | [Examples](examples.md), [links and redirects](links.md) and [style review](style.md) |

## Verify and deliver

Run the [local guide checks](../../../docs/development.md#verify-a-guide) after editing Markdown. Follow a changed link from the README and verify that its target still answers the reader's question. Test command examples with synthetic data.

Compare the available docs checks with the desired coverage. For a full audit, account for supported modes, concepts, exported names, examples, links, anchors and removed URLs. For focused changes, check touched pages and affected consumers. Run the existing docs build, example and link checks when possible. If a checker is unavailable, inspect source or a representative sample and report exactly what it covers. Continue other checks.

For requested automated checks, use the project's toolchain. Test a known valid case and a deliberately broken example in isolation. Avoid silently extending CI scope. For a visual change, inspect the rendered result in the Codex preview when available.

Lead with the most consequential reader impact. Link the specific page, heading or code, explain the discrepancy and give a correction. For edits, verify the final diff and report changes, checks, unverified areas and any unresolved version differences. Never claim full coverage from a sample.
