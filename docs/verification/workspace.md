# Workspace and self-service

Verify forms, account changes, attachments, navigation and customer access.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check which sessions can submit a browser form. Run this command from the checkout root.

```sh
blood test tests/state/session.blood --engine native
```

## Brand the portal and manage sessions

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Demo renderer selection](../../tests/state/blood_web.blood) | Cross roles, screens, private or demo settings, GET or POST and selector choices. Only a demo requester can select the ordinary queue or new request; links carry the selector only between those views. [HTTP tests](../../tests/workspace/blood_web.blood) check session, scope, store and retry. [Generated checks](../../tests/workspace/blood_web_generated.blood) cover escaped fields and scoped links. | Arbitrary tabs, actual browser behavior, transport, concurrency, authorization changes and persisted effects are outside the finite model. |
| [Portal service labels](../../tests/state/service_listing.blood) | Cross managed and discovered services, a rename and subscription states. [Reopened command and HTTP reads](../../tests/orders/projection.blood) check eligibility, uniqueness, limited fields and the original order line. | Multiple SIDs and concurrent changes |
| [Portal authority](../../tests/state/administration/authority.blood) | Cover provider and tenant edits, recovery modes, scoped reads, stale revisions, suspension and replay across identities. | Concurrent clients and live identity changes |
| [First organization](../../tests/state/company_start.blood) | Cover empty installation, creation, search, outdated page, duplicate rejection and corrected submission with replay. Each view uses the owner’s HTTP forms. [Directory tests](../../tests/workspace/company_start.blood) also check group picker context and denied access. | Concurrent submissions, arbitrary names, browser validation and focus |
| [Appearance](../../tests/state/administration/appearance.blood) | Check preference cookies, the stylesheet digest, menu focus space and the request editor’s link size declarations (24 px, 44 px for coarse pointers). The [HTTP test](../../tests/workspace/decisions.blood) opens a queue and ticket on disk. Only the exact current stylesheet URL may be cached, with or without a session. | Browser color, contrast, focus position, computed sizes and layout |
| [Session capacity](../../tests/state/session_capacity.blood) | Cover admission orders, one or two slots, shared actor names, replayed handles, replacement, sign-out, expiry and retry. [Native requests](../../tests/workspace/device_limits.blood) also compete for the same user allowance. | Browser storage and cross-process coordination |
| [Server startup](../../tests/state/server_options.blood) | Cover ports and environment configurations. Check session defaults, custom limits, single device, malformed values, overcommit and unknown login field. | Operating system environment encoding and live listener behavior |
| [Sign-in retries](../../tests/state/login_budget.blood) | Retry handles share a budget: wait/capacity refusals skip verification and preserve both counters; success releases only the caller’s live slot. The [ordered retry index](../../tests/state/login_index.blood) checks membership, pauses, reuse/expiry waits, fixed clock-regression history and per-slot retry guard; other focused tests in that file cover non-model cases. Production uses the monotonic standard clock, so regression cases cover injected/nonstandard clocks only and do not prove arbitrary regressions. Inline-ID full-room queries require zero allocation/copies; production 64-byte IDs allow at most one allocation and no buffer copies per query. [HTTP checks](../../tests/workspace/login_wait.blood) cover prompts, capacity, failures, origin, sessions and deadlines. | Browser storage, network source identity, arbitrary clock regressions, arbitrary interleavings and cross-process coordination |
| [Browser session](../../tests/state/session.blood) | Login, replacement, sign-out, expiry, machine accounts and rejected form submissions. | Browser cookie implementations |

The sign-in budget model allows two slots, three failures, three idle seconds and one- or seven-second waits. Checks include the instant before a deadline, recovery at equality, restart and a browser count that outlives a shorter process-wide wait.

## Company sign-in and recurring reviews

Run `blood test tests/company_sign_in tests/state/company_sign_in.blood --engine native`. The [finite model](../../tests/state/company_sign_in.blood) crosses ten evidence cases (verified security key, OTP, absent MFA, future, expired, excessive lifetime, wrong issuer, subject, company or audience) with seven grant states (absent, active, retained, revoked, due, suspended or restored) and two MFA requirements. Its exhaustive assertions require `Proved`, 140 states and 2,520 generated edges. Each case calls the [identity decision](../../domains/directory/identity.blood) on a real directory snapshot and checks that it did not change. Successful cases exercise same-company, other-company and no-proof directory commands.

The [policy tests](../../tests/company_sign_in/policy.blood) check recurring deadlines, replacement, independent reviewers, role and version refusals, receipts and unchanged data. The [provider tests](../../tests/company_sign_in/provider.blood) exercise loopback-only setup, invalid evidence, mixed login attempts, origin, expiry, simultaneous code redemption, the shared retry budget and device limits. The [workspace exercise](../../tests/company_sign_in/workspace.blood) provisions two companies with the same email, binds only one, posts and retries a case update, then revokes access and compares the reopened SQLite partitions. It also checks `no-store`, a conditional read, a stale session, an attachment download, a direct retry with the original authority and fresh sign-in refusals. See the [tested combinations and recovery instructions](../company-sign-in.md).

The finite proof does not cover the HTTP parser, provider code lookup, physical storage, browser history, concurrent clocks, cryptography, real MFA or external providers. The workspace exercise uses a native HTTP test client, not an independent live peer.

## Send files and browse records

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Attachment principals](../../tests/state/attachment_principal.blood) | 216 states and 3,240 transitions cover six principals, three audiences, pending and verified uploads, expiry and work access. [Command scenarios](../../tests/attachments_principal.blood) exercise grants, confirmation, removal and the workspace. [Response checks](../../tests/attachment_projection.blood) cover saved replies and public metadata. | Concurrent writers, external object stores and capacity limits |
| [File access](../../tests/state/attachments.blood) | Cover audiences, callers and conditions. Checks listing, receipt replay, download grants, expiry, hidden work and deletion. | Concurrent changes and unmodeled identities |
| [File transfers](../../tests/state/attachment_upload.blood) | Compare atomic and staged uploads across formats and framing, metadata, content and expiry cases, including binary controls, invalid UTF-8, embedded NULs and active markup. [HTTP tests](../../tests/workspace/attachments.blood) exercise the same commands through browser and bearer routes. | Arbitrary multipart grammar, file safety and external storage |
| [Browser upload limits](../../tests/state/upload_profiles.blood) | Check binary and UTF-8 handling, missing and extra controls, repeated files, and byte limits for data and form fields across workflows. | Parsing the contents of an attachment, CSV file or JSON manifest |
| [Local browser origins](../../tests/state/browser_origin.blood) | Cover launch modes, ports, origin choices and token states. [Request fixtures](../../tests/workspace.blood) sign in, reject mismatched submissions, create a ticket and sign out using the same origin. | Privileged listener and browser engine |
| [Workspace reads](../../tests/state/workspace.blood) | Cover clocks across viewers, filters across tabs, linked article edits across roles and activity sizes across audiences. [HTTP scenarios](../../tests/workspace.blood) follow actual form redirects, pagination links and saved records. | Concurrent posts between page reads, arbitrary service calendars and browser rendering |
| [Queue search](../../tests/state/workspace_search.blood) | Cover roles, open or closed work, priority, search and paging. Submitting, clearing, changing view, filtering, paging and resetting retain only the intended fields and offer setup only to administrators and owners. [HTTP checks](../../tests/workspace/wayfinding.blood) reject a foreign company and [generated cases](../../tests/workspace/wayfinding_generated.blood) check field combinations. | Search ranking, changing grants, browser layout and focus |
| [Knowledge filters](../../tests/state/knowledge/filter.blood) | Missing, empty, valid and unknown types cross the list, stale page, search and denied list. Check the command, selected option, recovery link, appearance change and refusal. [Workspace requests](../../tests/workspace/knowledge_filter.blood) check visibility, recovery and the [cited revision](../analysis.md#verify-the-behavior) after saving preferences. | The model substitutes a query reader and excludes ranking, access decisions, storage and browser interaction. |

## Guide a request through the workspace

Guided results and operational forms each build their own demo once. They copy
the closed database to a fresh simulated disk for each scenario and restore
the clock. Operational forms also restore the random tape from just before
sign-in. These checks cover the submitted requests and the resulting pages.
They exclude crash recovery and host file metadata.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Guided review](../../tests/state/guided/review.blood) | Cover review attempts across audiences and replay. Check read-only guidance, visible citations, selection pins, partial inputs, blocked fields, UTF-8 limits, session and tenant checks. | Catalog changes outside the tested revisions and browser rendering |
| [Demo sign-in](../../tests/state/demo_personas.blood) | Cover accounts, unknown persona, both sample companies, demo mode and configured credentials. Only demo pages offer role buttons and help returning to the demo. [Native scenarios](../../tests/demo/company.blood) check the signed-out page, service health, role visibility, access expiry, automation and both journals. | Browser acceptance of secure cookies on loopback |
| [Guided results](../../tests/state/guided/outcome.blood) | Cover demo paths across roles and replay. Check ticket and order submission, no-field services, stale or withdrawn offerings and retry after withdrawal. | Fulfillment by a real provider |
| [Form decoding](../../tests/state/guided/form.blood) | Check encoded duplicate keys, malformed input, Unicode, ordinary, catalog and scheduling limits across routes and field sets. | All encodings and arbitrary form bodies |
| [Workspace](../../tests/state/workspace.blood) | Each screen has its own role and scope states. The model checks the named workspace menu, opener and native close action on permitted pages. [HTTP checks](../../tests/administration/appearance.blood) verify one menu and its stylesheet. Cover creation, stale edits, assignment, resolution and replay through HTTP and simulated SQLite. | Browser focus, touch and layout, arbitrary interleavings across processes or new record types |
| [Status codes and descriptions](../../tests/state/enum_codes.blood) | Each uppercase code, lowercase label and human description must agree with the JSON spelling, including underscores and word boundaries. | Page layout, translations and vendor-specific names |
| [Duration inputs](../../tests/state/form_values/duration.blood) | Reject invalid amounts before multiplication. Display and reopen each accepted value at the same precision across units and limits. | Fractional durations and locale-specific units |
| [Pasted lists](../../tests/state/form_values/lines.blood) | Check LF and CRLF pasted lines. Preserve duplicates, order and internal spaces. | Tabular imports and quoted CSV |
| [Form choices](../../tests/state/choice_names.blood) | Every choice name must agree with its JSON spelling and parse back to the same variant. Missing, malformed and unrecognized values must produce a field error. | Which controls a particular user can submit |
| [Review protocols](../../tests/state/review_protocol.blood) | With the same reviewer, purpose and payload, only the originating feature accepts a review across features and recipients. | Individual form layouts and live role changes |
| [Workspace commands](../../tests/state/workspace_commands.blood) | Combine operations with selected company, optional input target, reads and submitted key forms. Rejects writes from pages and reads from submissions. Adapter tests exercise multiple companies, roles, replay and conflicting edit. | Complete command payloads and role changes during a session |
| [Screen responses](../../tests/state/screen_policy.blood) | Check endpoints and optional download selector across screens. Only reads can export reports. File actions require the item screen. Verify form sizes and multipart profiles. | Browser rendering and live authorization changes |
| [Workspace return links](../../tests/state/navigation_context.blood) | Exercise paging and appearance changes across screens, target pickers and an audit proof link. Check form and redirect agreement, nested offsets, escaping, tenant selection and excluded fields. | Every combination of filters or browser history |
| [Operational forms](../../tests/state/demo.blood) | Cover demo screens before and after submission. Each transition starts with a fresh simulated disk and a fixed clock. Check success, replay, stale copies and incomplete forms on Approvals and Alerts. | Host storage, external effects and browser layout |
