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
| [Demo renderer selection](../../tests/state/blood_web.blood) | 3,828 states and 19,140 edges cross 11 roles, 29 screens, private or demo settings, GET or POST and three selector choices. Eight tabs per state check opt-in, rejection, repeat and removal. Only a demo requester can select the ordinary queue or new request. Links carry the selector only between those views. [HTTP tests](../../tests/workspace/blood_web.blood) check the session, scope, store and retry. [Generated checks](../../tests/workspace/blood_web_generated.blood) cover escaped fields and scoped links. | Arbitrary tabs, actual browser behavior, transport, concurrency, authorization changes and persisted effects are outside the finite model. |
| [Portal service labels](../../tests/state/service_listing.blood) | 16 states and 96 edges cross managed and discovered services, a rename and four subscription states. [Reopened command and HTTP reads](../../tests/orders/projection.blood) check eligibility, uniqueness, limited fields and the original order line. | Multiple SIDs and concurrent changes |
| [Portal authority](../../tests/state/administration/authority.blood) | 112 states and 1,456 edges cover provider and tenant edits, all recovery modes, scoped reads, stale revisions, suspension and replay under four identities. | Concurrent clients and live identity changes |
| [First organization](../../tests/state/company_start.blood) | Seven views and 24 edges cover an empty installation, creation, search hits and misses, an outdated page, duplicate rejection and a corrected submission with replay. Each view uses the owner’s HTTP forms. [Directory tests](../../tests/workspace/company_start.blood) also check group picker context and denied access. | Concurrent submissions, arbitrary names, browser validation and focus |
| [Appearance](../../tests/state/administration/appearance.blood) | 24 states and 216 edges check preference cookies, the stylesheet digest and focus space in both menu scroll areas across themes, densities and accents. The [HTTP test](../../tests/workspace/decisions.blood) opens a queue and ticket on disk. Only the exact current stylesheet URL may be cached, with or without a session. | Browser color, contrast, focus position and layout |
| [Session capacity](../../tests/state/session_capacity.blood) | 56 states and 560 edges cover both admission orders, one or two slots, actor names shared between companies or roles, replayed handles, replacement, sign-out, expiry and retry. [Native requests](../../tests/workspace/device_limits.blood) also compete for the same user allowance. | Browser storage and cross-process coordination |
| [Server startup](../../tests/state/server_options.blood) | 16 states and 144 transitions cover two ports and eight environment configurations. Check session defaults, custom limits, a single device, malformed values, overcommit and an unknown login field. | Operating system environment encoding and live listener behavior |
| [Sign-in retries](../../tests/state/login_budget.blood) | 160 states and 2,560 edges check that retry handles share a budget, refusals during a wait or at capacity skip verification and preserve both counters, and success releases only the caller’s slot. [HTTP checks](../../tests/workspace/login_wait.blood) cover unused prompts, capacity, simultaneous failures, origin, active sessions and exact deadlines. | Browser storage, network source identity, arbitrary interleavings and cross-process coordination |
| [Browser session](../../tests/state/session.blood) | Login, replacement, sign-out, expiry, machine accounts and rejected form submissions in three states and 21 edges. | Browser cookie implementations |

The sign-in model runs ten histories with two issued handles, a missing handle or an unissued handle, two verification outcomes and waits of one or seven seconds. It allows two slots, three failures and three idle seconds. Each state offers 16 actions. Checks include the instant before a deadline, recovery at equality, restart and a browser count that outlives a shorter shared wait.

## Send files and browse records

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [File access](../../tests/state/attachments.blood) | 105 states and 1,575 edges cover three audiences, seven callers and five conditions. Checks listing, receipt replay, download grants, expiry, hidden work and deletion. | Concurrent changes and unmodeled identities |
| [File transfers](../../tests/state/attachment_upload.blood) | 165 states and 4,290 edges compare atomic and staged uploads across eleven formats and fifteen framing, metadata, content and expiry cases. Cases include plain controller logs, bitmaps, binary controls, invalid UTF-8, embedded NULs and active markup. [HTTP tests](../../tests/workspace/attachments.blood) exercise the same commands through browser and bearer routes. | Arbitrary multipart grammar, file safety and external storage |
| [Browser upload limits](../../tests/state/upload_profiles.blood) | 60 states and 960 edges cross six workflows with 10 inputs. Check binary and UTF-8 handling, missing and extra controls, repeated files, and byte limits for data and form fields. | Parsing the contents of an attachment, CSV file or JSON manifest |
| [Local browser origins](../../tests/state/browser_origin.blood) | 108 states and 1,404 edges cover both launch modes, three ports, six origin choices and three token states. [Request fixtures](../../tests/workspace.blood) sign in, reject mismatched submissions, create a ticket and sign out using the same origin. | Privileged listener and browser engine |
| [Workspace reads](../../tests/state/workspace.blood) | 107 states and 1,578 edges. Eleven clock cases across two viewers, 22 filters across two tabs, ten linked article edits across two roles and seven activity sizes across three audiences. [HTTP scenarios](../../tests/workspace.blood) follow actual form redirects, pagination links and saved records. | Concurrent posts between page reads, arbitrary service calendars and browser rendering |
| [Queue search](../../tests/state/workspace_search.blood) | 96 states and 576 edges. Six roles, open or closed work, a priority filter, a search and two page positions. Submitting, clearing, changing view, filtering, paging and resetting retain only the intended fields and offer setup only to administrators and owners. [HTTP checks](../../tests/workspace/wayfinding.blood) reject a foreign company and [generated cases](../../tests/workspace/wayfinding_generated.blood) check combinations of five fields. | Search ranking, changing grants, browser layout and focus |

## Guide a request through the workspace

Guided results and operational forms each build their own demo once. They copy
the closed database to a fresh simulated disk for each scenario and restore
the clock. Operational forms also restore the random tape from just before
sign-in. These checks cover the submitted requests and the resulting pages.
They exclude crash recovery and host file metadata.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Guided review](../../tests/state/guided/review.blood) | 80 states and 1,760 edges. Twenty review attempts across two audiences and replay. Checks read-only guidance, visible citations, selection pins, partial inputs, blocked fields, UTF-8 limits, session and tenant checks. | Catalog changes outside the tested revisions and browser rendering |
| [Demo sign-in](../../tests/state/demo_personas.blood) | 40 states and 320 edges. Four accounts and one unknown persona, both sample companies, demo mode and configured credentials. Only demo pages offer role buttons and help returning to the demo. [Native scenarios](../../tests/demo/company.blood) check the signed-out page, service health, role visibility, access expiry, automation and both journals. | Browser acceptance of secure cookies on loopback |
| [Guided results](../../tests/state/guided/outcome.blood) | 24 states and 192 edges. Six demo paths across two roles and replay. Checks ticket and order submission, no-field services, stale or withdrawn offerings and retry after withdrawal. | Fulfillment by a real provider |
| [Form decoding](../../tests/state/guided/form.blood) | 50 states and 750 edges. Five routes and ten field sets check encoded duplicate keys, malformed input, Unicode and ordinary, catalog and scheduling limits. | All encodings and arbitrary form bodies |
| [Workspace](../../tests/state/workspace.blood) | Each screen contributes 33 role and scope states with 22 edges. The model checks the named workspace menu, its opener and its native close action on permitted pages. [HTTP checks](../../tests/administration/appearance.blood) verify one menu and its stylesheet. Four queue states and 19 transitions cover creation, stale edits, assignment, resolution and replay through HTTP and simulated SQLite. | Browser focus, touch and layout, arbitrary interleavings across processes or new record types |
| [Status codes and descriptions](../../tests/state/enum_codes.blood) | 756 states and 2,268 transitions cover 252 values in 42 enums. Each uppercase code, lowercase label and human description must agree with the JSON spelling, including underscores and word boundaries. | Page layout, translations and vendor-specific names |
| [Duration inputs](../../tests/state/form_values/duration.blood) | 72 states and 1,008 transitions cover four units, nine edits and two limits. Reject invalid amounts before multiplication. Display and reopen each accepted value at the same precision. | Fractional durations and locale-specific units |
| [Pasted lists](../../tests/state/form_values/lines.blood) | 36 states and 216 transitions check every pair of six line shapes with both LF and CRLF. Preserve duplicates, order and internal spaces. | Tabular imports and quoted CSV |
| [Form choices](../../tests/state/choice_names.blood) | 192 states and 1,536 transitions cover 24 groups of choices and eight input forms. Every name must agree with its JSON spelling and parse back to the same variant. Missing, malformed and unrecognized values must produce a field error. | Which controls a particular user can submit |
| [Review protocols](../../tests/state/review_protocol.blood) | 169 states and 2,197 transitions pair each of 13 features with every possible recipient. With the same reviewer, purpose and payload, only the originating feature accepts a review. | Individual form layouts and live role changes |
| [Workspace commands](../../tests/state/workspace_commands.blood) | 7,680 states and 46,080 transitions combine all 480 operations with the selected company, optional input target, reads and three forms of the submitted key. Rejects writes from pages and reads from submissions. Adapter tests exercise two companies, two roles, replay and a conflicting edit. | Complete command payloads and role changes during a session |
| [Screen responses](../../tests/state/screen_policy.blood) | 290 states and 1,740 transitions check five endpoints and an optional download selector across 29 screens. Only reads can export reports. File actions require the item screen. Verify form sizes and multipart profiles. | Browser rendering and live authorization changes |
| [Workspace return links](../../tests/state/navigation_context.blood) | 94 states and 65 transitions exercise paging and appearance changes on 29 screens, three target pickers and an audit proof link. Check form and redirect agreement, nested offsets, escaping, tenant selection and excluded fields. | Every combination of filters or browser history |
| [Operational forms](../../tests/state/demo.blood) | 10 states and 17 edges cover five demo screens before and after submission. Each transition starts with a fresh simulated disk and a fixed clock. Check success, replay, stale copies and incomplete forms on Approvals and Alerts. | Host storage, external effects and browser layout |
