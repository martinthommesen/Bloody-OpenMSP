# OpenMSP workspace

Use the [product decisions](PRODUCT.md) and [Blood component guide](workspace/components/README.md) together. This workspace helps someone find a record, understand the evidence and act for the right company.

## Put the decision first

Keep the current company, page title and most frequent action close together. Use one clear primary action. Put infrequent, consequential steps behind a named disclosure that explains the effect and keeps the confirmation in context. Label repeated actions with the record name and a distinguishing ID for assistive technology.

Use the system sans family for work and tabular figures for counts and time. Reserve monospace for identifiers. Use [theme tokens](workspace/components/styles/token.blood) for type, spacing, surfaces and controls. Quiet separators keep adjacent records easy to scan. The company accent marks selection and action. Pair each health color with a word or count.

## Keep the scope visible

| Situation | What the reader needs |
| --- | --- |
| A new company | What the record represents, which identifier is permanent and where saving will take them. |
| A focused list | The selected work view, applied filters, order and a way to clear each selection. A changed search starts on page one. |
| A summary above filtered rows | Which records the counts include and the time of the read. Distinguish missing evidence, no access and a known zero. |
| No matches or an outdated page | Offer the relevant reset. Keep the filters when returning from an empty later page. |
| A failed save | Identify the field or conflicting record, preserve safe entries and explain how to recover. Recheck current authority and version on submission. |

Use a single navigation tree and real links. Keep native forms, labels and disclosures in reading order. A disclosure must leave the next focused item visible. Use one copy of a record at every width. Let long names wrap and preserve headings, status, assignee and deadline when a table stacks.

Give standalone links at least 24 CSS pixels in each direction. Aim for 44 on touch screens, including landscape tablets. Keep the visual size of an icon independent of the size of its button. Test a short site name as well as a long one.

## Check a change

Start with the [synthetic journeys](docs/workspace.md#compare-two-companies). Compare a full queue, a scoped customer view and a new company. Try keyboard navigation in both directions, narrow and wide windows, enlarged text, dark mode and compact density. Read the accessibility tree. Include a stale submission and a permission change. Verify the [Blood checks](docs/development.md#build-and-test) before handoff.
