# Service maps and shared infrastructure

Check service membership, dependency forecasts, shared evidence and reliability.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check when a dependency edit can commit or replay. Run this command from the checkout root.

```sh
blood test tests/state/service_map/definition.blood --engine native
```

## Model shared infrastructure

The [public label model](../../tests/state/shared/labels.blood) checks 20 states and 140 transitions, including pasted subject markers, directory matches, unknown contacts and revocation. Both parties see the masked label. An authorized operator retains the local link in the private reason.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service dependencies](../topology.md#bounds-and-verification) | [Topology models](../../tests/state/topology/) cover cycle detection, shared dependencies, quorum, stale observations and recovery. | Physical connectivity outside the declared graph |
| [Large service maps](../topology.md#bounds-and-verification) | The [editor](../../tests/state/service_workspace/selection.blood) checks searches, retained selections and changed revisions. The topology models above include [word route checks](../../tests/state/topology/words.blood) for direct and indirect routes across bit-set boundaries. | Databases and graphs beyond the stated limits |
| [Shared supply workspace](../../tests/state/sharing_ui/) | The model checks listing and direct resource selection across roles. The [two-company forms](../../tests/workspace/sharing/) exercise invitation, decision, withdrawal and both parties disconnecting, including stale inputs and retries. | External agreements, human interpretation of a label and real-world customer impact |
| [Shared resource signals](../../tests/state/shared/) | Models cover reviewer identity, projections, outages, reuse, consent, revisions, maintenance, expiry, reactivation and recovery. A separate [public labels](../../tests/state/shared/labels.blood) model checks known/unknown contacts and rejection/revocation: both companies see redacted contacts; private reasons retain local links. After reload, recipient and historical supplier retries return the full redacted reply unchanged; removing the supplier resource or recipient offer blocks retry. [Command scenarios](../../tests/shared/) cover paging, independent revocations and [historical labels and receipts](../../tests/shared/labels.blood). | Arbitrary free text, prior disclosures, supplier truth, physically independent routes and actual customer impact |
| [Active paths](../../tests/state/service_map/forecast_paths.blood) | The model covers selections with bridge and outlet suspension. The forecast and reverse filters count a delivery once when a detour remains active. | Live connectivity, unrecorded routes or guarantees of response time |
| [Supply identity](../../tests/state/service_map/forecast_aliases.blood) | The model covers selectors, alias histories, site suspension and storage reload. [Command checks](../../tests/service_map/forecast_aliases.blood) compare explicit nodes with physical loss, duplicate aliases, exact unmapped input and the UTF-8 byte limit. | Missing physical dependencies or inaccurate aliases |

## Change a service map

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Loss forecasting](../service-map.md#forecast-a-loss) | The [selection checks](../../tests/state/service_map/forecast_controls.blood) cover retained target identities and rejection of duplicate, padded, empty and over-limit inputs. The [forecast model](../../tests/state/service_map/forecast.blood) checks path redundancy, a required pair, backup evidence states, restart and targeting by URI or ID. [Scenarios](../../tests/service_map/forecast.blood) check shared inputs, scope and unchanged storage. | Physical dependencies missing from the company graph and future traffic patterns |
| [Service map edits](../../tests/state/service_map/definition.blood) | The model covers direct dependency edits to both node kinds before and after a target revision. [Binding admission](../../tests/state/service_map/binding.blood) checks asset and monitor conditions for both kinds. | Concurrent writers and arbitrary graph size |
| [Incident map history](../service-map.md#compare-an-incident-with-the-live-map) | The [IncidentMap model](../../tests/state/service_map/history.blood) requires `Proved`, 32 states and 288 edges: four readers, four evidence states (on time, late, expired, evicted), with or without a later edit. It checks both cutoffs, current rights, stale edit refusal, redaction and unchanged storage. [Scenarios](../../tests/service_map/history.blood) cover nested shared paths, one working backup, confirmed loss, missing data, the 09:59/10:05/10:10 exercise, alias and asset changes, maintenance and withdrawn supply. [Two SQLite writers](../../tests/service_map/history_store.blood) race to edit the same revision. [Workspace and RPC checks](../../tests/workspace/services/history.blood) reopen a link after revocation. | The model does not explore arbitrary graphs, concurrent schedules, distributed clocks, browser rendering or external evidence quality. The SQLite race is a separate scenario, not a proof of all interleavings. |
| [Service visibility](../../tests/state/service_map/authority.blood) | The model covers reader contexts, grant conditions and site suspension. [Receipt replay](../../tests/state/service_map/replay.blood) checks writes and authority changes after retargeting and restart. [HTTP checks](../../tests/service_map/http.blood) exercise paging and revoked site access. | External identity providers and concurrent revocation |
| [Service previews](../../tests/state/service_map/designer.blood) | The model covers actor, version, time, changed inputs and unrelated writes. [Editor forms](../../tests/state/service_map/editor.blood) check new and existing services, audiences, invalid requirements and confirmation. | Browser presentation and real signal accuracy |
| [Requirement revisions](../../tests/state/service_workspace/revisions.blood) | The model covers revision pairs (equal, changed, missing, zero expected or zero current), visibility, healthy or unknown status and edit or review mode. Only visible direct inputs show differences; incomplete revisions stay unavailable. [HTTP tests](../../tests/workspace/services/revisions.blood) exercise mixed availability, rejected changes, draft recovery, requester scope and replay. | Authorization decisions, live signals and simultaneous writes between reads |
| [Service map imports](../service-map-import.md) | [Manifest](../../tests/state/service_map/manifest.blood) checks cover layout input validation. [Review and commit](../../tests/state/service_map/import.blood) checks cover authority, freshness, existing equipment, restart and atomic writes. | Installer accuracy and physical connections |
| [Map uploads](../../tests/state/service_workspace/map_upload.blood) | The model checks totals, signed preview, staff scope, confirmation and stale reviews. | Browser rendering and the source file contents before upload |
| [Service directory](../../tests/state/service_map/directory.blood) | The model checks scoped totals and status, text and resource filters. [Site workspace](../../tests/state/service_map/workspace.blood) checks service links, audiences and cross-site inputs. | Browser layout and large deployments |

## Calculate service health

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service membership](../../tests/state/service_map/membership.blood) | The model toggles carrier links and suspends or resumes sites. Forward and reverse filters include the same active paths and count a shared dependency once. | Cross-company sharing and external location data |
| [Multiple signals](../../tests/state/service_map/mixed.blood) | The model checks metric order, companion signals, performance degradation and expiry without premature recovery. | Concurrent ingestion and source clock error |
| [Reliability reports](../reliability.md#in-the-workspace) | [Workspace report checks](../../tests/state/reliability/workspace.blood) cover objective forms and decisions. [Download report checks](../../tests/state/reliability/download.blood) exercise HTML and CSV through the workspace router, varying roles, grants, revocation and cross-service periods. [Form and CSV tests](../../tests/workspace/reliability/) include exact percentage conversion and loss of access. | Source accuracy and behavior of external spreadsheet applications |
| [Service reliability](../reliability.md) | [Models](../../tests/state/reliability/) cover site access, retries and interval scoring. [Command tests](../../tests/reliability/) check UTC boundaries, incomplete periods, rebinding and coverage bounds. | Availability between assessments and negotiated exclusions |
