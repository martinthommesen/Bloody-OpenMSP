# Architecture decision records

For a requested record, follow the repository's decision policy, location and numbering scheme. Without an established convention, use `docs/adr/` in the owning context, or the repository root's `docs/adr/` for a system-wide decision. Create the directory only when writing a record.

If no numbering convention exists, choose the next available number after the highest existing one, for example `0002-order-ownership.md` after `0001-event-sourced-orders.md`. Check the number and filename are still unused before writing.

## Template

```md
# {Short title of the decision}

{What prompted the choice, what was decided and why.}
```

Write for someone reconsidering the decision later. One short paragraph often suffices. Add considered options or consequences when a rejected alternative or downstream effect is worth remembering.

## When a decision changes

A mismatch between code and a record may indicate drift. Verify the intended decision before recording a replacement. Link the new record to its predecessor, explain what changed and retain the earlier file. For example, use `Supersedes [ADR 0001](0001-event-sourced-orders.md)` when that target exists. Follow the project's convention for status annotations when within scope. Historical deletion or renumbering requires a separate cleanup request.

## Examples of decisions worth recording

- **Architectural shape.** The write model is event-sourced and the read model is projected into Postgres. Explain which historical queries justify that cost.
- **Integration.** Ordering and Billing communicate via domain events to tolerate independent outages. Record the consistency trade-off.
- **Ownership.** Only the Customer context stores customer details. Other contexts reference them by ID. Explain why callers accept a lookup.
- **External constraints.** A partner requires responses within 200 ms. Document why the team chose a specific query strategy to meet that requirement.
