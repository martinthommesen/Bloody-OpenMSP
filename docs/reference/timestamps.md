# Timestamp inputs

[Command reference](../reference.md) · [Common fields](../reference.md#common-fields)

Omit an optional timestamp to use the command's default. [ResolveCurrentOnCall](coverage.md#resolvecurrentoncall) uses the current time when you omit `at_time`. An assertion sent to [IngestAssertions](context.md#ingestassertions) without `valid_to` has no scheduled end. [CreateOnCallOverride](coverage.md#createoncalloverride) requires both `starts_at` and `ends_at`.

For fields read by [Doc.time](../../kernel/state.blood), supply either of these forms.

- **Unix seconds** from `1` through `9223372036`, inclusive. Quoted decimal digits can include leading zeros and an optional leading `+`. For example, `"+1"` and `"01"` both mean one second after the epoch. The upper bound is the largest whole second that fits the signed nanosecond clock. Zero, negative numbers, fractions, exponent notation and larger numbers fail with `400 invalid_argument`. The same error applies to `null` and `"0"`.
- **RFC 3339 text** such as `"1970-01-01T00:00:01.999Z"`. The reader applies the offset and rounds down to the whole second, giving `1` in this example. Dates before the Unix epoch fail. The epoch itself, `"1970-01-01T00:00:00Z"`, yields `0`. An absent key also yields `0`, so handlers use `Doc.has` when presence matters.

For [assertions](../protocols.md#interpret-assertion-history), `valid_from` can be the RFC 3339 epoch. A supplied `valid_to` must fall in a later whole second. An end anywhere in the first second of 1970 UTC rejects a new batch with `400 invalid_argument`, even if you omit the start. Previously accepted assertions with an end in that second still have no scheduled end.

Check the command's own requirements. For example, [ProposeOperatorAssignment](organization.md#proposeoperatorassignment) requires RFC 3339 text at exact whole seconds.
