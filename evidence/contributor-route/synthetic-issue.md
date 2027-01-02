# Synthetic draft: cancelled order still shows a pending task

**Private draft for the controlled synthetic exercise. Do not post this to the public tracker.** Use synthetic data only. This draft does not grant repository access or change repository settings.

| Reproducer field | Synthetic draft |
| --- | --- |
| Revision | `<commit>` on `main` |
| Platform | `<OS>`, Blood `<version>` |
| Synthetic inputs | Disposable Acme store; one synthetic order cancelled halfway through; one pending task remains |
| Steps | 1. Create the synthetic order and pending task. 2. Cancel halfway through. 3. Read the order and task views. |
| Expected outcome | Cancellation reverses only changed services and the pending task is removed or marked cancelled. |
| Observed result | The cancelled synthetic order still shows a pending task. |
| Redacted diff or commit link | None; keep any patch small and redacted. |

| Route field | Draft |
| --- | --- |
| Channel | Search open and closed issues; open a non-sensitive issue if none matches. Use [private reporting](../../SECURITY.md#reporting) if behavior is sensitive. |
| Maintainer assessment | Pending. A maintainer assesses scope, asks for missing evidence and decides whether to sponsor. |
| Credit and adaptations | Sponsor links this proposal, credits the author and notes any adaptations in the [PR template](../../.github/pull_request_template.md). |
| Decision follow | Subscribe to the issue; follow the linked PR, revisions, checks and merge commit, or the recorded decline reason. |
| Restricted participation | If posting is unavailable, keep this draft and follow public updates. Do not work around the restriction. |
| Stop check | Stop before posting. Confirm no test issue, PR or comment was sent and no access or repository settings changed. |
