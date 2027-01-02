# Check blast radius targets

Use the [GetBlastRadius reference](../reference/context.md#getblastradius) for the request and response. From the checkout root, run the [command tests](../../tests/blast_targets.blood) and [input model](../../tests/state/blast_targets.blood) together.

```sh
blood test tests/blast_targets.blood tests/state/blast_targets.blood --engine native
```

Require five passing tests, no skips or refusals and an exhaustive `Proved` result with 26 states and 676 transitions.

The model compares the [string reader](../../kernel/document.blood) and the [topology command](../../domains/topology/commands.blood) on an empty tenant graph. Every state can switch to any input, including itself.

- Modeled inputs cover a missing field, `null`, a string, an object, a string followed by `null` in an array and an empty array.
- Modeled arrays combine 1, 2, 127, 128 or 129 entries with a final string of 0, 511, 512 or 513 bytes. Earlier entries repeat one padded URI.

The reader must return the original strings in order, including duplicates and whitespace. The command must count distinct unresolved targets. Invalid shapes and lists exceeding either limit must return 400 `invalid_argument`.

The command tests add a dependency, an alias, multibyte characters and a successful retry with a shorter URI. They check unchanged tenant and directory data and require access and consistency failures to take precedence over the count limit. Another test exercises duplicate and unresolved targets, an alias, two connector sources for the same link, source-specific retirement and a serialized restart through `GetBlastRadius`, `GetServiceSubgraph`, `GetNode` and `ListNodes`, then rechecks both request bounds with unchanged state. These checks exclude transport parsing, storage recovery, arbitrary graphs and performance under load.
