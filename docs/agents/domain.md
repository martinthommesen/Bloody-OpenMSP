# Domain documents

Use the shared [OpenMSP glossary](../../GLOSSARY.md) for this repository. The provider, tenant, inventory, work and order contexts currently share these terms. Reference definitions from tickets and tests. Keep wire spellings exact.

Read the relevant [architecture decisions](../adr/) before modifying an established boundary. Start with [module boundaries](../adr/0001-blood-module-boundaries.md), [command orchestration](../adr/0004-command-orchestration.md), the [execution model](../architecture.md) and the [command boundary](../../application/command.blood) when introducing a connector or storage alternative.

When a decision changes, use the next free four-digit number in `docs/adr/`, link the earlier record and preserve its history. Describe the user-visible consequence and a verification procedure. Distinguish intended behavior from implementation gaps.

Check intended terminology against the [upstream contracts](https://github.com/martinthommesen/openmsp/tree/6ae071742e450edbc4f7f8386f6f697ba4cee4edbad3143cc81dd0b9f74d57ba/proto/openmsp/v1). State which guarantees are provided locally.
