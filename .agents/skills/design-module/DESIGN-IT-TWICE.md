# Design it twice

Explore genuinely different interfaces for the same problem. Use the [shared vocabulary](SKILL.md) and the project's domain terms. Keep the current design as a baseline.

## Set one comparison

Choose a real caller, a common operation and a meaningful failure case. Identify invariants, compatibility constraints and [dependencies](DEEPENING.md). Use the same examples and criteria throughout. If a missing decision would materially change the designs, use the Codex question tool or include it in the current interview.

## Explore alternatives

Work through different constraints in separate passes. For example, minimize caller obligations in one design and optimize the most common workflow in another. Consider a port and adapters when dependencies actually vary.

Use independent Codex subagents only when authorized, available and useful. Provide each the same facts, caller and failure case with a distinct design goal. Otherwise compare the alternatives directly. Discard artificial variants.

## Present the trade-off

In Codex chat, show each interface with a usage example, assumptions about ordering and errors, the rules it hides and the dependencies it exposes. Trace the same failure through each design. Use a compact comparison or an inline diagram if this helps show the differences.

Compare depth, locality, seam placement and migration cost. Recommend the strongest option, including the current design when warranted. State what evidence would change that choice. Keep this a design exercise unless implementation is requested.
