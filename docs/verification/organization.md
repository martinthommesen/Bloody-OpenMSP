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
| [Provider operations](../provider-operations.md#verify) | [Access](../../tests/state/provider/operations.blood), [directory](../../tests/state/provider/filter.blood) and [backlog](../../tests/state/provider/backlog.blood) models cover role, suspension, elevation, company selection, group filters, page boundaries, [queue timing](../operations-metrics.md#verify) and restart. | Simultaneous reads across independent companies and large portfolios |
| [Operations page coverage](../../tests/state/provider/coverage.blood) | `OperationsCoverage` explores 17 states and 289 edges: zero, one, eight, nine, 64 or 65 matches; fresh, stale, unavailable and unchecked totals; changed priority, stale links, role-specific filters and query counts. At 64 matches it requires 64 company reads plus two directory reads. At 65 it requires only one directory read. Busy storage, inconsistent counts and changed access during collection withhold the list. | The model substitutes workspace reads. The [nine-company HTTP test](../../tests/provider/ranking.blood) checks the actual selection, ordered pages, group filter, shift expiry and unchanged stored partitions. Neither establishes latency or atomic reads across companies. |
| [Company overview](../overview.md#verify-the-report) | [Proofs](../../tests/state/overview/) cover access, handover freshness and work filters. The filter proof checks the scope note and site counts across activities. [HTTP tests](../../tests/workspace/overview.blood) distinguish an empty search, an empty activity and a page past the end. | Large company latency and live paging through concurrent changes |
| [Access request text](../../tests/state/access_text.blood) | Check both issuance paths, UTF-8, reference sizes, identical redaction with and without a matching profile and retries after reopening. [Workspace requests](../../tests/actions/access_limits.blood) also reopen a sealed store. | Identity provider behavior and browser editing |
| [Ticket access](../../tests/state/ticket_access.blood) | Check review and withdrawal tokens across role changes, suspension, replacement, expiry, policy edits and reopen. [Workspace checks](../../tests/workspace/ticket_access.blood) include the protected queue and a policy changed then restored. | Real dispatch and identity provider |
| [Temporary access](../../tests/state/elevation.blood) | Check policy changes, cancellation, expiry, approval and work closure across the three support modes. | Real identity providers |
| [Site spaces](../spaces.md) | [Site layout model](../../tests/state/spaces/layout.blood) combines eight edits with occupancy, an outdated parent and a reload. [Installation tests](../../tests/spaces/) check depth, path evidence, explicit removal and swap history. | Physical custody and floor plans |
| [Shift decisions in the workspace](../../tests/state/operator_assignments/workspace.blood) | Check both decisions, session and company bindings, changed fields, mandatory confirmation and withdrawal during review. [The HTTP journey](../../tests/workspace/operator_assignments/shifts.blood) checks a switch between authorized and revoked access in one signed-in session. | Browser rendering and real identity verification |
| [Provider operator assignments](../../tests/state/operator_assignments/authority.blood) | `AssignedSupport` checks 24 states and 312 edges covering shift boundaries, missing or changed decisions, suspension, adjacent shifts, actor and company mismatches, saved replies and summary reads without backlog, with and without an encrypted reopen. [Ticket checks](../../tests/operator_assignments/elevation.blood) bind elevation to the same assignment. | External identity lifecycle and wall-clock accuracy |

## Manage people and sites

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Directory identifiers](../../tests/state/administration/identifiers.blood) | Cover stable team IDs, revision conflicts, typed membership flags and subject lookups after role assignment. | External role synchronization |
| [Team and department targets](../../tests/state/administration/unit_identity.blood) | Check six ways to select a record with creation, revision and unit type. An edit preserves unrelated rows. A rejection leaves the whole partition unchanged. | Remote directory synchronization and concurrent database writers |
| [Responder management](../../tests/state/administration/responders.blood) | Cover role, team revision, managed groups, unavailable responders, duplicate joins and exact retries. | External directories and simultaneous writes |
| [Company-wide confirmation](../../tests/state/site_confirmation.blood) | Check exact, absent, padded and foreign company IDs through the form, including replay. | Account identity outside the application |
| [Site search](../../tests/state/site_search.blood) | Check name, code, address and hidden records across two pages for staff and customers. | Full-text ranking |
| [Site registration](../../tests/state/site_start.blood) | Check the new site form for owners and administrators. Invalid codes and time zones save nothing. Correcting the time zone saves one site. Repeating the same request preserves it and changing a used request conflicts. [HTTP checks](../../tests/administration/site_workspace.blood) cover selected departments and tenant scope. | Browser validation and the host's time zone database |
| [Site time-zone edits](../../tests/state/site_zone_edit.blood) | 21 states and 210 edges check the edit form for administrators, owners and unauthorized staff: invalid and unavailable zones, correction and replay, stale revision, unrelated rejection, preserved submitted fields and unchanged site, company and directory on refusal. [HTTP checks](../../tests/administration/site_workspace.blood) exercise the real EditSite route, Owner editing, unauthorized refusal and propagated redisplay conflicts; [structure checks](../../tests/administration/structure.blood) cover 256 checked departments with search headers inside the 267-field bound. | Browser validation, concurrent changes during redisplay and the host's time zone database |
| [Site forms](../../tests/state/site_forms.blood) | Check grants, delegation, withdrawal and end times through the browser. Submit customer access and lead designation or two delegated grants from one page in either order. Unchanged retries preserve each grant. Changed input with a used key conflicts. | External account provisioning |
| [Site authority](../../tests/state/site_access.blood) | Check the principal and direct, company-wide or delegated grants. The grants in this model allow support and exclude approval. Expiry, revocation of the source grant and site suspension each hide the site. Access from another tenant returns 403. | Sign-in and account provisioning |
| [Department presence](../../tests/state/site_departments.blood) | Check site identity, access and removal of departments during a reorganization. | Department imports |

## Change the reporting structure

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Company groups](../../tests/state/company_groups.blood) | Check reporting, cycles, authorization and isolation of sibling companies. | Corporate registry changes |
| [Department structure](../../tests/state/department_structure.blood) | Cover edits, roles and current or stale revisions. An administrator with the current revision can move a team or remove a reporting line. Each accepted change adds one journal entry. Reject stale or unauthorized edits, cycles, missing targets and deletion of a referenced department without changing assignments or advancing the journal. | Concurrent edits |
| [Structure workspace](../../tests/state/administration/structure_workspace.blood) | Check provider and company authorization, subtree scope, edit forms and site presence. [Additional scenarios](../../tests/administration/structure.blood) cover paging and all 256 department checkboxes. | Browser layout and external directories |
| [Organization forms](../../tests/state/organization_forms.blood) | Cover role checks and retries of group, company, department and team edits. | External directory updates |
| [Company structure view](../../tests/state/administration/company_structure.blood) and [provider structure view](../../tests/state/administration/provider_structure.blood) | Cover authorized roots and subtrees, moves, search, exclusions and independent site presence. [Query cases](../../tests/organization/structure.blood) include a 1,024-level chain. | Changes between pages |
| [Department identity](../../tests/state/unit_identity.blood) | Cover ID selection, a stale revision, free and occupied slugs and deletion. | Directory imports and concurrent writers |
