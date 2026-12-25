# GitHub triage labels

Use the [repository labels](https://github.com/martinthommesen/Bloody-OpenMSP/labels). Ordinary intake uses one category and one state. Preserve unrelated labels. Before a change, read current labels and check that any mutually exclusive state is still current.

| Role | GitHub label | Use when |
| --- | --- | --- |
| Category | `bug` | Current behavior violates the documented contract |
| Category | `enhancement` | The request adds or extends a capability |
| State | `needs-triage` | Maintainers still need to assess the request |
| State | `needs-info` | The next useful step requires evidence from the reporter |
| State | `ready-for-agent` | The change has an observable outcome and independent verification |
| State | `ready-for-human` | A decision or action belongs to a person |
| State | `wontfix` | Maintainers decided against the change |

Read unclassified reports, then `needs-triage`, then `needs-info` with a new reporter response. Keep dependency readiness separate. For example, a well-specified catalog change can still depend on an unfinished schema change. Preserve GitHub's `question`, `documentation`, `accessibility`, `duplicate`, `invalid`, `help wanted` and `good first issue` where relevant.

Use the [decision map labels](issue-tracker.md#decision-maps) only for planning. A category or state change never implies permission to send a comment, close an issue or edit a milestone.
