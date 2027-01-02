# Map a service to its dependencies

Start with a delivery that matters to a customer. A cold store needs a room below a temperature limit. A branch needs power and one of two access routes. Register each shared dependency once as a resource. Use its ID wherever that dependency can affect a delivery.

For a purchased service, [assign the delivered service to the order](service-activation.md) after verifying the supporting resources and obtaining site acceptance.

Use the [service commands](reference/service-map.md) through the [local or authenticated remote client](runtime.md). Owners, administrators and operators manage a single company's service inventory. Resources and deliveries belong to one site. A dependency can cross sites in that company. Keep provider-owned equipment in the provider's inventory. Use a [shared signal](sharing.md) to connect it to another company by consent. A link cannot grant site access.

For a complete installation, [import a reviewed layout](service-map-import.md) with site, asset and monitor bindings.

## Follow a service in the workspace

Open **Services**, then the site and delivery. Use [Monitoring evidence](shadow-workspace.md#check-a-delivery) to find missing sign-off, untested alarms and paths that need a new parallel run. **Requirements** shows how many members each group needs. Follow an input to its site or inspect **Services using this input** to see which deliveries depend on it. A listed dependency does not establish a service interruption. A backup might still carry the full load.

Open **Signals and history** for a direct monitor, or **View unit** for linked equipment. **Possible causes** identifies the inputs contributing to the current assessment. **Shared dependencies** identifies common points across paths, including dependencies used by healthy branches. A suspended site has no link. **Unknown** calls for evidence. Check the source and freshness before treating a signal as failed or recovered.

**Input changed** means a direct requirement expects a different revision of the linked resource or delivery. Compare **Expected revision** with **Current revision** and follow the link to review the current input. Health reflects current evidence, so even a healthy service can need review. If the revision or site is unavailable, check the input and your site access before editing.

## Compare an incident with the live map

Open **Services**, then **site**, then **delivery**, then **Map history**. Enter the incident time in UTC and choose **Compare**. Staff can start at a resource too. [ReconstructServiceMap](reference/service-map.md#reconstructservicemap) reads one delivery or resource and its dependencies from a single company snapshot. It does not write a snapshot, start a case or send a notice.

| View | Which map and readings count? |
| --- | --- |
| Known then | Definitions in force at the selected second. Both observation and receipt must be no later than that second. |
| With later evidence | The same definitions and observation cutoff. A reading first received afterwards can change the assessment. Look for **Late reading** and compare its two timestamps. |
| Live now | Current bindings, paths, maintenance and readings at the server clock. |

For example, a reading observed at 09:59 but received at 10:05 is absent from **Known then** at 10:00. In the second view it is 60 seconds old. Replacing the unit at 10:10 changes only the live map. Age is relative to the view, not the receipt. At the expiry second a reading no longer establishes health. A failure may still be conclusive if another reading is missing, and a working backup can keep a service available with reduced redundancy.

**Try the demo:** Sign in as Alex Kim and select **Bergen terminal**, then **Resilient internet** in **Services**. Open **Map history**. Find North Coast fibre's observation time under **Live now** and enter that time as the incident time. The failure arrived 30 seconds later. **Known then** shows healthy service. With the late reading, Metro Wireless keeps the branch online with less backup. A requester with site access sees only the delivery summaries, never the resources, collector or other companies.

**Limits.** One comparison covers one root and at most 255 distinct upstream inputs. Whole seconds include the last committed revision in that second visible to the read. The two historical views use retained service and monitor revisions, alias destinations and equipment movements. A missing definition, missing alias history or a site changed since the incident without a prior snapshot leaves a gap. The assessment checks suppression intervals and requires a new sample after maintenance, rebinding or an equipment change. Live grants and supplier consent are rechecked on each read, not rewound to the incident.

Each metric retains its configured number of readings (up to 256). A shared source retains up to 64 changed publications while available, not the supplier's topology or raw readings. Its receipt time is the directory publication time. A revoked, superseded or no longer verifiable connection cannot supply earlier evidence. Prior alias values and shared publications are retained as changes occur; the feature cannot recover discarded records. The read loads the company journal, including archived segments, to distinguish a missing historical alias from a resource that had no alias. A missing segment stops the read. Look for **Outside retained history** rather than assuming the nearest current reading held in the past. A missing reading has no measured age. See the [finite checks and exclusions](verification/topology.md#change-a-service-map).

## Follow an outage

In **Map history**, enter the UTC time of the failure, choose **Compare**, then **Outage timeline**. Provider staff can start at the carrier resource to see which deliveries depended on it then. Use each delivery's map link to check the paths and readings. Exposure is not the same as service lost. A working second path can preserve service; a missing standby reading can leave the result unknown.

Under **Recorded updates**, follow the dated assessments, case and notice permissions, and actual inbox notices separately. The assessment numbers distinguish changes in the same second and link each investigation to the finding that prompted it. Open the case to read updates and expand each duty to check its clock. A recovered monitoring case does not resolve a customer's private report, a supplier deadline or an outstanding investigation. If monitoring was not enrolled or no assessment covers that time, the map alone cannot tell you what response took place.

Open **Period review** for the evidence, buyer response, resolution and revisions. A provider owner can follow a credit to the frozen statement line, see later reductions separately and check the supplier event against its own filing deadline. The amounts are never netted. An accepted accounting entry is not a settlement. [Follow the three-site exercise](verification/decision-carrier.md#follow-the-money) for a worked example.

Customers start at their own delivery. **Download timeline (JSON)** reruns the [same read](reference/service-map.md#getoutagetimeline) with current rights. It is not a pinned copy of the open page. No timeline view or download sends a notice, changes an invoice or moves money.

## Forecast a loss

Open **Services** and choose **Loss forecast**. Alternatively, choose **Forecast loss** on a resource or delivery. Add inputs one by one across sites, then compare live and projected outcomes. Use **Remove** to test an alternative plan. The selection is in the page link. **Recalculate** reloads the inputs using current signals and permissions.

Before taking equipment out of service, call [ForecastServiceImpact](reference/service-map.md#forecastserviceimpact) as an operator, administrator or owner. Select all the inputs that may go offline together. For example, compare the result for one carrier with the result for both paths.

```json
{"node_ids":["primary-resource-id","backup-resource-id"]}
```

For a physical outage, pass `resource_uris` with up to 32 distinct exact identifiers. At the current company snapshot, the forecast resolves each input and each enrolled monitor through the [alias directory](reference/context.md#upsertentityaliases). If the primary and standby circuits share one power supply under different names, selecting either name withdraws both mapped paths. Passing both names together fails as a duplicate. Select just one graph node by ID to simulate a local loss.

Only active mappings at authorized sites enter the simulation. A site without an active mapping may still depend on the equipment. Investigate each spelling returned in `unmapped` before scheduling work. Recalculate after editing aliases or dependencies. An earlier forecast does not reserve the graph or prevent later changes.

The forecast uses one snapshot of the company's active services. It treats the chosen nodes as failed, then recalculates every requirement. Each delivery appears once, including services that would continue on backup capacity. Compare the observed `before.status` with `after.status`. If `best` and `worst` differ, a missing or uncertain signal could change the outcome. A live outage can leave a service in the same failed state under both conditions.

With two working links and a minimum of one, losing a single link leaves the service operating with less redundancy. Losing both interrupts it. The same calculation applies to power supplies for a cold store. If both supplies use the same switchboard, withdrawing that one shared input can also interrupt service.

The [forecast](../domains/topology/forecast.blood) produces no live evidence. It cannot send notices, open a case, confirm recovery or reserve a maintenance window. It only covers the active paths represented in the selected company. It cannot infer traffic, physical capacity or a downstream customer's impact from a shared supply agreement. Check the actual signals again when the work starts.

### Check suspended paths

A suspended intermediate site breaks a path. A delivery that also uses a selected input through an active detour still appears once. The [reverse lookup](../domains/service_map/queries.blood) collects distinct consumers of all selected inputs from the same evaluation. It checks active dependencies at most once per candidate when a site is unavailable. The [path model](../tests/state/service_map/forecast_paths.blood) covers explicit selections and suspended endpoints.

The [large shared-input forecast test](../tests/service_map/forecast.blood) covers 60 direct deliveries across 32 inputs, a bridge at another site, the suspended-site and single-input counts, and an unchanged audit sequence.

## Review a definition before applying it

1. Open **Services**, choose a site and select **New service**. For a supporting component, choose **Resources** and **New resource**. To revise an existing definition, open it and choose **Edit definition**. Change a shared inlet through the [sharing agreement](sharing.md).
2. Give it a recognizable name, a stable code and a category. Search for an available local monitoring signal or installed unit. A service can have a direct signal. Only a resource can bind an installed unit.
3. Add a requirement for each condition the service needs. Use **Find a dependency** to search by site, name, code or ID. The editor shows up to 50 new matches plus earlier selections. Check any changed inputs before adding the group. For example, select two carrier links and set **Minimum available** to 1. Add a separate group for power. Every group must meet its minimum.
4. Choose **Preview change**. Compare current and projected health, check affected deliveries and identify any active monitoring settings. **Continue editing** keeps the draft in the form. Previewing writes nothing.
5. Choose **Apply definition**. Reread the service and collect fresh evidence. Review [impact tracking](impacts.md) and signed support arrangements after changing a dependency.

If **Add requirement** or **Preview change** reports a conflict while a visible requirement input has changed, your draft stays in the form. If the definition itself changed, reopen it before editing.

Choose **Review changed inputs**. Check that all members are available and note the names, members and minimums of every group using the changed input. Choose **Remove** for each of those groups before adding any back. Recreate them with the current input and choose **Preview change** again. All groups in a definition use the same revision of an input. The editor never accepts a new revision on your behalf.

The workspace uses [PreviewServiceChange](reference/service-map.md#previewservicechange) before every write. The actor, definition, affected deliveries, monitoring settings and projected health must still match at commit. The preview lasts 15 minutes. An unrelated record update need not interrupt a valid review. For scripted changes you can commit a versioned definition directly or include both review fields to require the same check.

## Try a monitored cold room

Start from [a disposable local store](../README.md#try-a-private-local-database) through `CreateTenant`. Continue in the same Bash shell with `jq` and `curl`. Use a trusted machine with loopback port 39391 free. The owner registers the room and links it to a storage service. Only its registered worker can submit the temperature. This example starts a temporary server for that one reading and stops it before the next local query. The one-second pause puts the reading after both definitions.

```sh
site=$(./openmsp call RegisterSite '{
  "tenant_id":"acme","idempotency_key":"cold-site","code":"bay","name":"Loading bay"
}' | jq -er '.site.id')

monitor=$(jq -cn --arg site "$site" '{
  tenant_id:"acme",site_id:$site,idempotency_key:"cold-monitor",
  code:"temperature",name:"Temperature",source_actor:"cold-probe",resource_uri:"sid:probe:bay",
  profile:{format:"DECLARED",channel:"PUSH",interval_secs:5,measures:[
    {key:"degrees",impact:"AVAILABILITY",policy:{
      kind:"GAUGE",unit:"celsius",stale_after_secs:120,
      threshold:{direction:"HIGH",trigger:8,clear:5}
    }}
  ]}
}' | ./openmsp call RegisterMonitor - | jq -ce '.monitor')

resource=$(printf '%s\n' "$monitor" | jq -c '{
  tenant_id,site_id,idempotency_key:"cold-room",code:"room",name:"Cold room",
  category:"refrigeration",monitor_id:.id,monitor_profile_version:.version
}' | ./openmsp call RegisterServiceResource - | jq -ce '.resource')

delivery=$(printf '%s\n' "$resource" | jq -c '{
  tenant_id,site_id,idempotency_key:"cold-delivery",code:"cold-chain",
  name:"Chilled storage",category:"storage",
  requirements:[{name:"Chilled rooms",minimum:1,members:[.id]}],
  dependency_versions:{(.id):.version}
}' | ./openmsp call RegisterServiceDelivery - | jq -ce '.delivery')

query=$(printf '%s\n' "$delivery" | jq -c '{tenant_id,node_id:.id,recovery_after:.bound_since}')
printf '%s\n' "$query" | ./openmsp call EvaluateServiceMap - |
  jq -e '.nodes[0] | .status == "UNKNOWN" and (.recovery_ready | not)'

sleep 1
sample=$(printf '%s\n' "$monitor" | jq -c --argjson now "$(date +%s)" '{
  tenant_id,monitor_id:.id,expected_version:.version,observed_at:$now,
  values:{degrees:{value:4}}
}')

(
  set -eu
  token=$(./openmsp generate-key)
  keys="{\"$token\":{\"actor\":\"cold-probe\",\"role\":\"worker\",\"tenant\":\"acme\"}}"
  OPENMSP_KEYS="$keys" ./openmsp serve 39391 </dev/null &
  server=$!
  trap 'kill "$server" 2>/dev/null || true; wait "$server" || true' EXIT
  url=http://127.0.0.1:39391
  ready=no
  for attempt in 1 2 3 4 5; do
    if curl -q --noproxy '*' -fs --max-time 2 "$url/readyz" >/dev/null; then
      ready=yes
      break
    fi
    sleep 1
  done
  test "$ready" = yes
  kill -0 "$server"
  printf 'Authorization: Bearer %s\n' "$token" |
    curl -q --noproxy '*' -fsS --max-time 10 -H @- -H 'Content-Type: application/json' \
      --data-binary "$sample" "$url/rpc/RecordMonitorSnapshot" |
    jq -e '.samples == 1'
)

printf '%s\n' "$query" | ./openmsp call EvaluateServiceMap - |
  jq -e '.nodes[0] | .status == "UNAFFECTED" and .recovery_ready'
```

Expect three `true` results. The first confirms the delivery lacks evidence. The second verifies that one measurement arrived. The last confirms fresh healthy evidence. The sample expires 120 seconds after `observed_at`. Once it expires, repeat the final `EvaluateServiceMap` pipeline with `jq -e '.nodes[0]'` as the last line. With no newer reading, expect `status` to be `UNKNOWN` and `recovery_ready` to be `false`.

## Change a definition

1. Read the resource or delivery. Its `id`, `site_id` and `code` stay fixed. Use an active site. Codes must be unique across both kinds in the company. Use lowercase letters, digits and interior hyphens for `code` and `category`, up to 64 bytes. Choose a category that describes your service. Keep delivery names, codes and categories suitable for customers.
2. For edits, send `resource_id` or `service_id`, `site_id`, `expected_version`, a one-line `reason` and the fields to change. Each write needs a distinct `idempotency_key`. Resend an identical body and key if a reply is lost. The saved definition has no live health claim. Replay checks both the original and current sites and their direct links.
3. Replace `requirements` as a whole. Each group names a `minimum` of distinct `members` by node ID. All groups apply. Supply `dependency_versions` with exactly one current revision per direct member across the groups. An empty array clears the dependencies. Send only the new version map to acknowledge changed direct members without replacing the groups. The server rechecks retained links and rejects cycles, missing members and stale revisions. Live assessment always follows current definitions.
4. A resource can bind an installed [asset](assets.md) at its site by `asset_id` and `asset_version`. Either kind can bind an enabled [monitor](reference/performance.md) at the same site by `monitor_id` and `monitor_profile_version`. Each direct binding belongs to one node. Model shared use with dependencies. Refresh a changed binding explicitly. A sensor cannot certify another site.
5. Remove a binding with `detach_asset: true` or `detach_monitor: true`. If removing monitored equipment, detach both in that edit. Return the equipment to stock or swap it, then attach the replacement and its monitor at current revisions. A new binding needs a later reading. An installed or maintained unit must enter service before it can certify health.

A delivery summarizes an operating service. It does not create an entitlement, open a case, approve a replacement or contact a supplier. Clients and requesters with a live `VIEW` grant can read summaries for one explicit active site. They cannot read internal resource IDs, measurement sources, dependency paths or operator notes. Staff inventory filters follow direct and transitive paths through active sites only. The full assessment retains the declared links so staff can trace a gap through a suspended site.

## Interpret the evidence

Use `EvaluateServiceMap` with a node ID for one result. The evaluation includes all dependencies, even at other sites. Staff see results for active sites only. The [dependency evaluator](topology.md) explains capacity, failed requirements, shared paths, candidate causes and reverse impact. Check the returned service's own `status` before declaring an outage. A failed link can leave the service functioning with `REDUNDANCY_LOST`.

| `basis` | What to check |
| --- | --- |
| `DEPENDENCIES` | Follow member IDs. The node has no direct sensor. |
| `SNAPSHOT` | Inspect the monitor ID, profile revision and timestamp in `observation.evidence_id`. Confirmed availability faults fail the node. Performance faults impair it. |
| `UNMEASURED` | Attach a monitor to the leaf or equipment. A physical asset needs direct evidence even with dependencies. |
| `SITE_UNAVAILABLE`, `ASSET_UNAVAILABLE`, `MONITOR_UNAVAILABLE` | Restore the active site, in-service installation or enabled monitor. |
| `PROFILE_CHANGED` | Review and explicitly bind the new monitor revision. |
| `NO_SAMPLE`, `STALE`, `UNCONFIRMED` | Collect a current sample and allow the configured threshold sequence to complete. |
| `BEFORE_BINDING` | Collect a fresh reading after the binding starts. |
| `BEFORE_ASSET_CHANGE` | Collect after the latest equipment change, including a return to service. |
| `SUPPRESSED`, `BEFORE_MAINTENANCE_END` | Wait for the repair window to close. Collect a new reading strictly after the closing time. |

The server matches targeted `SUPPRESS_ALARMS` windows to the monitor's canonical resource URI. Use the same `sid:` target on both. A change freeze alone does not suppress readings.

A `gap/` observation names the node, version and time when assessment found missing evidence. It can only report `UNKNOWN`. A `monitor/` observation identifies an actual snapshot. One current availability failure is decisive even if another metric expired. A current performance fault still establishes impairment when another performance metric expires. If an availability signal has expired, the service might instead be unavailable. In that case the status stays `UNKNOWN` until more evidence arrives. A healthy verdict requires every relevant metric to be current.

To assess recovery, supply `recovery_after` as unsigned Unix seconds. The effective cutoff is the later of that instant and the newest revision anywhere on that path. Every contributing observation, including each backup, must be healthy, current and strictly newer. The flag advises the operator at `as_of`. For a decision, authorize the target and recompute [evaluate_service_map](../domains/service_map/assessment.blood) inside the committing transaction. Pass the effective cutoff to `openmsp.topology.can_recover` on its typed report. [Track interruptions](impacts.md) for an operator review queue and configurable recovery interval. Apply entitlement and sign-off checks separately.

## Limits and checks

A company graph admits up to 4,096 nodes. A single node can depend directly or indirectly on up to 255 other nodes. Check the [group, membership and total dependency limits](topology.md#bounds-and-verification) when planning large imports. Each normalized write request can occupy at most 256 KiB. Each assessment loads the company graph and reads the current sensor histories. Filtering narrows the response. It does not reduce evaluation work.

Run `blood test tests/service_map tests/state/service_map tests/topology tests/state/topology --engine native`. See the [proof bounds](verification.md) and [graph limits](topology.md#bounds-and-verification). These checks use synthetic inputs. They cannot establish physical independence, source accuracy or production readiness.
