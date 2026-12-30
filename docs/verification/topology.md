# Service maps and shared infrastructure

Check service membership, dependency forecasts, shared evidence and reliability.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check when a dependency edit can commit or replay. Run this command from the checkout root.

```sh
blood test tests/state/service_map/definition.blood --engine native
```

## Model shared infrastructure

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service dependencies](../topology.md#bounds-and-verification) | Six [topology models](../../tests/state/topology/) cover 1,150 states and 16,772 transitions, including cycle detection, shared dependencies, quorum, stale observations and recovery. | Physical connectivity outside the declared graph |
| [Large service maps](../topology.md#bounds-and-verification) | The [editor](../../tests/state/service_workspace/selection.blood) checks 48 states and 432 edges for searches, retained selections and changed revisions. The service dependency total above includes [96 states and 960 edges](../../tests/state/topology/words.blood) for direct and indirect routes across bit-set boundaries. | Databases and graphs beyond the stated limits |
| [Shared supply workspace](../../tests/state/sharing_ui/) | 48 states and 576 edges check listing and direct resource selection across three roles. Another 42 states and 294 edges exercise [two-company forms](../../tests/workspace/sharing/) for invitation, decision, withdrawal and both parties disconnecting, including stale inputs and retries. | External agreements, human interpretation of a label and real-world customer impact |
| [Shared resource signals](../../tests/state/shared/) | 236 states and 3,244 edges check reviewer identity, offer projections, sign-off before and after an outage, reuse of a connection, consent, source and recipient revisions, maintenance, expiry, reactivation and outage recovery. Another 16 states and 96 edges check [public labels](../../tests/state/shared/labels.blood) across four label cases, known or unknown contacts and recipient rejection or revocation. Both companies see redacted contacts. Private reasons retain local links. After reload, recipient retries and historical supplier retries return the full redacted reply without changing either partition. Removing the supplier’s resource or the recipient’s offer blocks the corresponding retry. [Command scenarios](../../tests/shared/) exercise three companies, paging, independent revocations and [historical labels and receipts](../../tests/shared/labels.blood). | Arbitrary free text, prior disclosures, supplier truth, physically independent routes and actual customer impact |
| [Active paths](../../tests/state/service_map/forecast_paths.blood) | 24 states and 240 edges combine six selections with bridge and outlet suspension. The forecast and reverse filters count a delivery once when a detour remains active. | Live connectivity, unrecorded routes or guarantees of response time |
| [Supply identity](../../tests/state/service_map/forecast_aliases.blood) | 80 states and 880 edges combine five selectors, four alias histories, site suspension and storage reload. [Command checks](../../tests/service_map/forecast_aliases.blood) compare explicit nodes with physical loss, duplicate aliases, exact unmapped input and the UTF-8 byte limit. | Missing physical dependencies or inaccurate aliases |

## Change a service map

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Loss forecasting](../service-map.md#forecast-a-loss) | [Selection checks](../../tests/state/service_map/forecast_controls.blood) cover 20 states and 140 edges. [128 states and 1,152 edges](../../tests/state/service_map/forecast.blood) check path redundancy, a required pair, healthy, impaired, failed or unknown backup evidence, restart and targeting by URI or ID. [Scenarios](../../tests/service_map/forecast.blood) check shared inputs, scope and unchanged storage. | Physical dependencies missing from the company graph and future traffic patterns |
| [Service map edits](../../tests/state/service_map/definition.blood) | 52 states and 780 edges cover 13 direct dependency edits to both node kinds before and after a target revision. [Binding admission](../../tests/state/service_map/binding.blood) checks 36 states and 396 edges across nine asset and monitor conditions for both kinds. | Concurrent writers and arbitrary graph size |
| [Service visibility](../../tests/state/service_map/authority.blood) | 60 states and 720 edges cover six reader contexts, five grant conditions and site suspension. [Receipt replay](../../tests/state/service_map/replay.blood) checks 28 states and 308 edges across the four writes and seven authority changes after retargeting and restart. [HTTP checks](../../tests/service_map/http.blood) exercise paging and revoked site access. | External identity providers and concurrent revocation |
| [Service previews](../../tests/state/service_map/designer.blood) | 32 states and 320 edges cover actor, version, time, changed inputs and unrelated writes. [Editor forms](../../tests/state/service_map/editor.blood) check 28 states and 252 edges across new and existing services, two audiences, invalid requirements and confirmation. | Browser presentation and real signal accuracy |
| [Requirement revisions](../../tests/state/service_workspace/revisions.blood) | 40 states and 320 edges combine five revision pairs (equal, changed, missing, zero expected or zero current), visibility, healthy or unknown status and edit or review mode. Only visible direct inputs show differences. Incomplete revisions stay unavailable. [HTTP tests](../../tests/workspace/services/revisions.blood) exercise mixed availability, rejected changes, draft recovery, requester scope and replay. | Authorization decisions, live signals and simultaneous writes between reads |
| [Service map imports](../service-map-import.md) | [Manifest](../../tests/state/service_map/manifest.blood) checks cover 48 states and 672 edges. [Review and commit](../../tests/state/service_map/import.blood) checks cover 64 states and 1,152 edges for authority, freshness, existing equipment, restart and atomic writes. | Installer accuracy and physical connections |
| [Map uploads](../../tests/state/service_workspace/map_upload.blood) | 36 states and 396 edges check totals, signed preview, staff scope, confirmation and stale reviews. | Browser rendering and the source file contents before upload |
| [Service directory](../../tests/state/service_map/directory.blood) | 32 states and 320 edges check scoped totals and status, text and resource filters. [Site workspace](../../tests/state/service_map/workspace.blood) checks 20 states and 220 edges across ten routes and two audiences. Only operators see cross-site inputs and links to forecasts and monitoring. Requesters can view their deliveries and receive 403 on both staff pages. The [forecast scenario](../../tests/workspace/services/forecast.blood) follows removal links and reopens the picker after rejected selections. | Browser layout and large deployments |

## Calculate service health

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Service membership](../../tests/state/service_map/membership.blood) | 64 states and 384 edges toggle two carrier links and suspend or resume each of four sites. Forward and reverse filters include the same active paths and count a shared dependency once. | Cross-company sharing and external location data |
| [Multiple signals](../../tests/state/service_map/mixed.blood) | 24 states and 144 edges check metric order, three companion signals, performance degradation and expiry without premature recovery. | Concurrent ingestion and source clock error |
| [Reliability reports](../reliability.md#in-the-workspace) | [48 states and 432 edges](../../tests/state/reliability/workspace.blood) check objective forms and decisions. [24 states and 144 edges](../../tests/state/reliability/download.blood) exercise HTML and CSV through the workspace router, varying roles, grants, revocation and cross-service periods. [Form and CSV tests](../../tests/workspace/reliability/) include exact percentage conversion and loss of access. | Source accuracy and behavior of external spreadsheet applications |
| [Service reliability](../reliability.md) | [Two models](../../tests/state/reliability/) cover 192 states and 1,824 transitions for site access, retries and interval scoring. [Command tests](../../tests/reliability/) check UTC boundaries, incomplete periods, rebinding and coverage bounds. | Availability between assessments and negotiated exclusions |
