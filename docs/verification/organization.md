# Companies, delegated access and sites

Check company boundaries, temporary access, staffing and site visibility.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check that a department or team edit changes one stable record and leaves the directory intact on rejection. Run this command from the checkout root.

```sh
blood test tests/state/administration/unit_identity.blood --engine native
```

## Delegate support

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Provider operations](../provider-operations.md#verify) | [Access](../../tests/state/provider/operations.blood), [directory](../../tests/state/provider/filter.blood) and [backlog](../../tests/state/provider/backlog.blood) models cover 104 states and 1,136 transitions over role, suspension, elevation, company selection, group filters, page boundaries, [queue timing](../operations-metrics.md#verify) and restart. | Simultaneous reads across independent companies and large portfolios |
| [Operations page coverage](../../tests/state/provider/coverage.blood) | Nine visits and 81 transitions exercise the renderer with zero, one, eight or nine matches. Checked reports, unavailable reports and matches outside the page partition the total. An out-of-range offset offers a return to the first page. A busy store or inconsistent total fails the page. | Simulated reads exclude access decisions and concurrent changes. The [workspace test](../../tests/provider/operations.blood) covers actual authorization. |
| [Company overview](../overview.md#verify-the-report) | Three [proofs](../../tests/state/overview/) cover 70 states and 728 edges across access, handover freshness and work filters. The filter proof checks the scope note and site counts across all seven activities. [HTTP tests](../../tests/workspace/overview.blood) distinguish an empty search, an empty activity and a page past the end. | Large company latency and live paging through concurrent changes |
| [Access request text](../../tests/state/access_text.blood) | 56 states and 560 edges check both issuance paths, UTF-8, reference sizes, identical redaction with and without a matching profile and retries after reopening. Each state tests the limit and both adjacent sizes. [Workspace requests](../../tests/actions/access_limits.blood) also reopen a sealed store. | Identity provider behavior and browser editing |
| [Ticket access](../../tests/state/ticket_access.blood) | 24 states and 192 edges check review and withdrawal tokens across role changes, suspension, replacement, expiry, policy edits and reopen. [Workspace checks](../../tests/workspace/ticket_access.blood) include the protected queue and a policy changed then restored. | Real dispatch and identity provider |
| [Temporary access](../../tests/state/elevation.blood) | 40 states and 480 edges check policy changes, cancellation, expiry, approval and work closure across the three support modes. | Real identity providers |
| [Site spaces](../spaces.md) | [64 states and 704 edges](../../tests/state/spaces/layout.blood) combine eight edits with occupancy, an outdated parent and a reload. Successful edits preserve direct child counts, installed asset totals and newest-first history. [Installation tests](../../tests/spaces/) check depth, path evidence, explicit removal and swap history. | Physical custody and floor plans |
| [Shift decisions in the workspace](../../tests/state/operator_assignments/workspace.blood) | 16 states and 144 edges check both decisions, session and company bindings, changed fields, mandatory confirmation and withdrawal during review. [The HTTP journey](../../tests/workspace/operator_assignments/shifts.blood) checks a switch between authorized and revoked access in one signed-in session. | Browser rendering and real identity verification |
| [Provider operator assignments](../../tests/state/operator_assignments/authority.blood) | 24 states and 312 edges cover shift boundaries, missing or changed decisions, suspension, adjacent shifts, actor and company mismatches and saved replies, with and without an encrypted reopen. [Ticket checks](../../tests/operator_assignments/elevation.blood) bind elevation to the same assignment. | External identity lifecycle and wall-clock accuracy |

## Manage people and sites

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Tenant offboarding](../../tests/state/offboarding.blood) | 6 states and 66 edges cover active and suspended companies, two roles, stale versions and one retry key. Only an owner who omits the shredding choice or sends `false` can start offboarding. Rejections and exact retries preserve the directory. [HTTP checks](../../tests/offboarding.blood) correct a rejected request and verify that tenant access and settings changes stay blocked after reopening. | External key managers, concurrent writers and new requests after offboarding |
| [Directory identifiers](../../tests/state/administration/identifiers.blood) | 52 states and 780 edges cover stable team IDs, revision conflicts, typed membership flags and subject lookups after role assignment. | External role synchronization |
| [Membership flags](../../tests/state/administration/booleans.blood) | 125 states and 1,875 edges combine omission, both booleans, null and text for each of `remove`, `is_lead` and `create_only`. An edit to an existing lead reports the first invalid field, rejects conflicting changes or saves the requested membership. Rejections preserve the partition. | New members and concurrent edits. [Creation tests](../../tests/administration/booleans.blood) check correction and replay for teams, departments and party roles. |
| [Team and department targets](../../tests/state/administration/unit_identity.blood) | 48 states and 432 transitions cross six ways to select a record with creation, revision and unit type. An edit preserves unrelated rows. A rejection leaves the whole partition unchanged. | Remote directory synchronization and concurrent database writers |
| [Responder management](../../tests/state/administration/responders.blood) | 100 states and 1,200 edges cover role, team revision, managed groups, unavailable responders, duplicate joins and exact retries. | External directories and simultaneous writes |
| [Company-wide confirmation](../../tests/state/site_confirmation.blood) | 8 states and 40 edges check exact, absent, padded and foreign company IDs through the form, including replay. | Account identity outside the application |
| [Site search](../../tests/state/site_search.blood) | 24 states and 192 edges check name, code, address and hidden records across two pages for staff and customers. | Full-text ranking |
| [Site registration](../../tests/state/site_start.blood) | 10 states and 60 edges check the new site form for owners and administrators. Invalid codes and time zones save nothing. Correcting the time zone saves one site. Repeating the same request preserves it and changing a used request conflicts. [HTTP checks](../../tests/administration/site_workspace.blood) cover selected departments and tenant scope. | Browser validation and the host's time zone database |
| [Site forms](../../tests/state/site_forms.blood) | 32 states and 320 edges check grants, delegation, withdrawal and end times through the browser. Submit customer access and lead designation or two delegated grants from one page in either order. Unchanged retries preserve each grant. Changed input with a used key conflicts. | External account provisioning |
| [Site authority](../../tests/state/site_access.blood) | 48 states and 432 transitions check the principal and direct, company-wide or delegated grants. The grants in this model allow support and exclude approval. Expiry, revocation of the source grant and site suspension each hide the site. Access from another tenant returns 403. | Sign-in and account provisioning |
| [Department presence](../../tests/state/site_departments.blood) | 20 states and 140 transitions check site identity, access and removal of departments during a reorganization. | Department imports |

## Change the reporting structure

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Company groups](../../tests/state/company_groups.blood) | 28 states and 252 transitions check reporting, cycles, authorization and isolation of sibling companies. | Corporate registry changes |
| [Department structure](../../tests/state/department_structure.blood) | 28 states and 252 transitions cover seven edits, two roles and current or stale revisions. An administrator with the current revision can move a team or remove a reporting line. Each accepted change adds one journal entry. Reject stale or unauthorized edits, cycles, missing targets and deletion of a referenced department without changing assignments or advancing the journal. | Concurrent edits |
| [Structure workspace](../../tests/state/administration/structure_workspace.blood) | 40 states and 480 transitions check provider and company authorization, subtree scope, edit forms and site presence. [Additional scenarios](../../tests/administration/structure.blood) cover paging and all 256 department checkboxes. | Browser layout and external directories |
| [Organization forms](../../tests/state/organization_forms.blood) | 16 states and 96 transitions cover role checks and retries of group, company, department and team edits. | External directory updates |
| [Company structure view](../../tests/state/administration/company_structure.blood) and [provider structure view](../../tests/state/administration/provider_structure.blood) | 120 states and 1,264 transitions cover authorized roots and subtrees, moves, search, exclusions and independent site presence. [Query cases](../../tests/organization/structure.blood) include a 1,024-level chain. | Changes between pages |
| [Department identity](../../tests/state/unit_identity.blood) | Twenty states and 140 edges cover ID selection, a stale revision, free and occupied slugs and deletion. | Directory imports and concurrent writers |
