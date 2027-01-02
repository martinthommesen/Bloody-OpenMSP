# Replay a repair during a shared outage

[Compare service workflows](../service-comparison.md) · [Report a problem](../support.md) · [Shared outage checks](agreements.md#assess-shared-outages)

Can the desk handle a rattling air handler, intermittent warehouse access and a flickering cold-room display with the same request? Each reporter supplies a site, delivery ID and version, `repair` duty, subject and message. The [training driver](../../workspace/demo/identities.blood) supplies the company and required retry keys. No room, router, temperature, budget or employee field is required.

## What each person can verify

| Role | What to check or do | Observed with synthetic data |
| --- | --- | --- |
| Site lead and customer signatory | Review the support plan and accept the office power input separately. Try a second delivery at that site without a monitor or dependencies. | The first was ready. The second returned `409` (`review service readiness`), leaving no case. A generic ticket did not create a service case either. |
| Reporter at each site | Submit the same request twice to simulate a lost response. Check deadlines and try to open the internal ticket. | One receipt per request, one private case and two customer deadlines. The reporter could neither read the ticket nor resolve the case. |
| Desk operator | Reply to each reporter, assign the work and check it again after recovery. | All three tickets were internal, priority 3, `MAJOR`. All three reports still needed an answer. |
| Carrier coordinator | Inspect and escalate the shared interruption in the [paired journey](../../tests/journeys/outage.blood). | One event showed two recipients without their private work or inlet IDs. The coordinator claimed it and moved it to escalation. |
| Warehouse requester | Look for an outage when fibre fails. | Radio kept the service available. No outage notice or automatic case. The [capacity model](../../tests/state/journeys/shared.blood) also found that losing both paths opened a case, while stale radio evidence left impact uncertain. |
| Cold-store manager | Check the monitored case when fibre returns but power is down. | Fibre alone did not restore service. Fresh healthy readings after the hold resolved the monitored case. One outage and one restoration notice remained. Supplier clocks stayed open and private. |
| Office technician and reviewer | Retest the reported symptom, record an internal finding and send a customer answer. | Power did not establish that the noise stopped. A stale work version returned `409`, a blank evidence reference `400`. Retrying the note and resolution returned the original receipts. |
| Reporter at each site | Read the result. | Each conversation contained report, reply and resolution, without the work ID, internal finding or evidence reference. Each customer company's audit chain verified. |

The office has a [support agreement](../agreements.md#check-coverage) and no purchase history. Its signatory reports the noise. The power monitor is a declared input, independent of the carrier. `AHU-3` is a label, not a scanned asset. An operator stands in for the technician. An administrator reviews the office note **by choice**; the same operator records and resolves the other two reports. [Resolution](../../domains/assurance_support_conversation.blood) checks authority, revisions, reason and reference, not the physical repair or an independent inspection.

This covers the second-context comparison in [#650](https://github.com/martinthommesen/Bloody-OpenMSP/issues/650) through local commands. It does not measure human effort, keyboard or assistive technology use, inventory paging limits or live service quality. [Partial receipts](../../tests/assets/purchase.blood) and [directory group removal](../../tests/scim/group_removal.blood) are component checks, not end-to-end purchasing or hiring trials.

## Reproduce the run

On 1 January 2027, `blood check` and **37 selected native tests** passed on Linux x86-64 with Blood 0.0.23 (`304e45c1`), verdict caching disabled, no skips or refusals. The run used [92caceef](https://github.com/martinthommesen/Bloody-OpenMSP/commit/92caceef1554881af69c3c8b5cac5904c10b29e4) plus the one example below. That revision includes the test-only [impact fixture fix](https://github.com/martinthommesen/Bloody-OpenMSP/pull/693). On [40ef52d6](https://github.com/martinthommesen/Bloody-OpenMSP/commit/40ef52d6a03d0da6950cb057069edb8d4e5b64c8) without the fix, `blood check` stopped at the missing `Partition.lookups` field before the replay. This is not a full-suite result.

From the root of a trusted checkout containing this guide, use Bash, Python 3 and the [matching Linux setup](https://github.com/martinthommesen/Bloody-OpenMSP/blob/92caceef1554881af69c3c8b5cac5904c10b29e4/docs/toolchain.md). If the pinned commit is missing and `origin` is the project repository, run `git fetch origin refs/pull/693/head` first. Inspect the example before running it. The commands copy the pinned source to a new private directory and add the test only there. Use disposable stores and synthetic data only.

```bash
(
  set -euo pipefail
  umask 077
  trial=$(mktemp -d)
  printf 'Disposable copy: %s\n' "$trial"
  git archive 92caceef1554881af69c3c8b5cac5904c10b29e4 | tar -xf - -C "$trial"
  python3 - "$trial" <<'PY'
from pathlib import Path
import sys
guide = Path("docs/verification/repair-replay.md").read_text(encoding="utf-8")
_, example = guide.split("\n```blood\n")
code, _ = example.split("\n```", 1)
with (Path(sys.argv[1]) / "tests/journeys/three_services.blood").open("x", encoding="utf-8") as out:
    out.write(code + "\n")
PY
  cd "$trial"
  blood pkg fetch
  blood check
  BLOOD_NO_VERDICT_CACHE=1 blood test \
    tests/journeys/outage.blood tests/state/journeys/shared.blood \
    tests/support/customer.blood tests/replacements/authorized.blood \
    tests/replacements/reviewer.blood tests/assets/delivery.blood \
    tests/state/support/authority.blood tests/state/support/privacy.blood \
    tests/state/support/response.blood tests/state/activation/enrollment.blood \
    tests/activation/http.blood tests/assurance/severity.blood \
    tests/support/eligibility.blood tests/assets/purchase.blood \
    tests/site_orders/controls.blood tests/scim/group_removal.blood \
    tests/catalog/grant_observation.blood tests/workspace/inventory/installation.blood \
    tests/state/inventory_ui/draft.blood tests/journeys/three_services.blood \
    --engine native --frozen
)
```

## Three private reports

The example uses the [carrier lab](../../tests/journeys/carrier.blood), [handover](../../workspace/demo/handover.blood) and [customer conversation](../../tests/support/customer.blood) fixtures. A passing result includes the test named below.

```blood
namespace openmsp

priv fn repair_input(site: str,service: Doc,subject: str,symptom: str) -> Doc fails { Fault } {
    let q = field("site_id",site)
    q.set("service_id",service.require("id")?)
    q.number("service_version",service.read<u64>("version")?)
    q.set("duty","repair")
    q.set("subject",subject)
    q.set("message",symptom)
    q
}

priv fn technician(s: TrainingSession) -> Principal {
    Principal { actor:"Jamie Lee",tenant:s.tenant.clone(),role:.Operator }
}

priv fn start_repair(s: TrainingSession,customer: Principal,request: Doc) -> Doc
    needs { std.sys.Fs,std.sys.Clock,std.sys.Random,std.test.Asserts } fails { Fault } {
    let site = request.require("site_id")?
    let staff = technician(s)
    let receipt = train_as(s,customer,.RequestServiceSupport,request)?
    assert train_as(s,customer,.RequestServiceSupport,request)?.ordered() == receipt.ordered()
    let id = receipt.child("case").require("id")?
    let key = conversation(site,id)
    let first = train_as(s,customer,.GetServiceCase,key)?
    assert first.child("case").text("origin") == "CUSTOMER" && first.items("deadlines").len() == 2
    assert train_as(s,customer,.ListServiceCases,field("site_id",site))?.items("cases").len() == 1
    let reply = case_message(site,id,receipt.child("case").num("version"),"Checking the reported symptom.")
    let _ = train_as(s,staff,.PostServiceCaseMessage,reply)?
    let current = train_as(s,staff,.GetServiceCase,key)?.child("case")
    let assign = field("work_item_id",current.require("work_item_id")?)
    assign.number("expected_version",current.num("work_version"))
    assign.set("assignee_pseudonym_id",staff.actor)
    assign.set("idempotency_key","assign-response")
    let _ = train_as(s,staff,.UpdateWorkItem,assign)?
    key
}

priv fn finish_repair(s: TrainingSession,customer: Principal,key: Doc,reviewer: Principal,observation: str,result: str)
    needs { std.sys.Fs,std.sys.Clock,std.sys.Random,std.test.Asserts } fails { Fault } {
    let staff = technician(s)
    let current = train_as(s,staff,.GetServiceCase,key)?.child("case")
    assert current.text("lifecycle_state") == "IN_PROGRESS"
    let ticket = field("id_or_display_key",current.require("work_item_id")?)
    let work = train_as(s,staff,.GetWorkItem,ticket)?.child("work_item")
    assert work.text("visibility") == "MSP_INTERNAL" && work.text("severity") == "MAJOR" && work.num("priority") == 3
    assert work.text("assignee_pseudonym_id") == staff.actor && !work.text("assigned_team_id").is_empty()
    assert (try train_as(s,customer,.GetWorkItem,ticket)).is_err()

    let note = field("work_item_id",current.require("work_item_id")?)
    note.set("body_md",observation)
    note.set("visibility","MSP_INTERNAL")
    note.set("idempotency_key","record-check")
    let logged = train_as(s,staff,.AppendTimelineEntry,note)?
    assert train_as(s,staff,.AppendTimelineEntry,note)?.ordered() == logged.ordered()
    let evidence = "timeline/${logged.child("entry").require("id")?}"
    let reviewed = train_as(s,reviewer,.ListTimelineEntries,field("work_item_id",work.require("id")?))?
    assert reviewed.items("entries")[0].text("body_tokenized_md") == observation

    let close = case_message(key.require("site_id")?,key.require("case_id")?,current.num("version"),result)
    close.set("reason","Checked the reported symptom")
    close.set("evidence_reference",evidence)
    assert current.num("work_version") > 1
    close.number("expected_work_version",current.num("work_version")-1)
    assert (try train_as(s,reviewer,.ResolveReportedCase,close)) is .Err(e) && e.status == 409
    close.number("expected_work_version",current.num("work_version"))
    let incomplete = close.clone()
    incomplete.set("evidence_reference"," ")
    assert (try train_as(s,reviewer,.ResolveReportedCase,incomplete)) is .Err(e) && e.status == 400
    assert (try train_as(s,customer,.ResolveReportedCase,close)).is_err()
    assert train_as(s,staff,.GetServiceCase,key)?.child("case").ordered() == current.ordered()
    let saved = train_as(s,reviewer,.ResolveReportedCase,close)?
    assert train_as(s,reviewer,.ResolveReportedCase,close)?.ordered() == saved.ordered()
    let final = train_as(s,customer,.GetServiceCase,key)?
    assert final.child("case").text("lifecycle_state") == "RESOLVED"
    assert final.items("messages").len() == 3 && final.items("messages")[0].text("body") == result
    assert !final.ordered().contains("work_item_id") && !final.ordered().contains(evidence) && !final.ordered().contains(observation)
    assert train_as(s,staff,.GetServiceCase,key)?.child("case").text("evidence_reference") == evidence
    assert prepare_sample(s,.VerifyAuditChain,Doc {})?.flag("chain_intact")
}

priv fn compare_supply(lab: ServiceLab,net: SupportedSite,cold: SupportedSite,power: TrainingSource)
    needs { std.sys.Fs,std.sys.Clock,std.sys.Random,std.sim.ClockCtrl,std.test.Asserts } fails { Fault } {
    std.sim.ClockCtrl.advance(60000000000)
    training_sample(lab.carrier,lab.fibre,false)?
    let _ = lab_assessment(net,"loss")?
    let _ = lab_assessment(cold,"loss")?
    assert lab_customer(net,.ListServiceCases)?.items("cases").len() == 1
    assert lab_customer(net,.ListServiceNotices)?.items("notices").is_empty()
    let cases = lab_customer(cold,.ListServiceCases)?.items("cases")
    assert cases.len() == 2
    let incident = ""
    for entry in cases {
        if entry.text("origin") == "MONITORING" { incident = entry.require("id")? }
    }
    customer_recovery(cold,incident,false)?
    std.sim.ClockCtrl.advance(60000000000)
    training_sample(lab.facilities,power,false)?
    training_sample(lab.carrier,lab.fibre,true)?
    let _ = lab_assessment(cold,"fibre-only")?
    customer_recovery(cold,incident,false)?
    for stage in ["power-back","confirmed"] {
        std.sim.ClockCtrl.advance(120000000000)
        training_sample(lab.carrier,lab.fibre,true)?
        training_sample(lab.network,net.signal,true)?
        training_sample(lab.facilities,cold.signal,true)?
        training_sample(lab.facilities,power,true)?
        let _ = lab_assessment(net,stage)?
        let _ = lab_assessment(cold,stage)?
        customer_recovery(cold,incident,stage == "confirmed")?
    }
    let notices = lab_customer(cold,.ListServiceNotices)?.items("notices")
    assert notices.len() == 2 && notices[0].text("kind") == "RESTORED" && notices[1].text("kind") == "OUTAGE"
    assert lab_customer(net,.ListServiceNotices)?.items("notices").is_empty()
}

test "three private repair reports remain independent of a shared outage and verified recovery" {
    provide { std.sim.SimClockStore,std.sim.SimClock,std.sim.SimDisk,std.sys.SimFs,std.sim.SimTapeStore,std.sim.SimRandom } {
        std.sim.TapeCtrl.seed(547)
        std.sim.ClockCtrl.set_wall_base(1800000000000000000)
        let lab = carrier_lab()?
        let net = lab_site(lab,lab.network,.Requester)?
        let dept = training_department(lab.facilities,"utilities","Facilities")?
        let remote = training_site(lab.facilities,"hill","Hill depot",[dept.clone()])?
        let power = training_monitor(lab.facilities,remote,"power","Power",.Power)?
        let supply = cooled_delivery(lab.facilities,remote,"supply","Cooler power",power)?
        let cold = lab_site(lab,lab.facilities,.Manager,.Some(supply.clone()))?

        let office = lab_company(lab.carrier.server,"office","Office Services")?
        let team = training_department(office,"estates","Estates")?
        let site = training_site(office,"east","East office",[team.clone()])?
        let customer = training_identity(.Requester)
        customer.tenant = office.tenant.clone()
        training_grant(office,site,.Requester,[.View,.Support,.SignOff])?
        let fan = training_monitor(office,site,"ahu","AHU-3 power",.Power)?
        let definition = map_input(site,"office-air","ventilation")
        definition.set("name","Office ventilation")
        map_binding(mut definition,fan.id)
        let air = prepare_sample(office,.RegisterServiceDelivery,definition)?.child("delivery")
        let bare = prepare_sample(office,.RegisterServiceDelivery,map_input(site,"manual","ventilation"))?.child("delivery")

        std.sim.ClockCtrl.advance(60000000000)
        training_sample(lab.carrier,lab.fibre,true)?
        training_sample(lab.network,net.signal,true)?
        training_sample(lab.facilities,cold.signal,true)?
        training_sample(lab.facilities,power,true)?
        training_sample(office,fan,true)?
        let director = Principal { actor:"Depot manager",tenant:lab.facilities.tenant.clone(),role:.Admin }
        assert training_support(lab.facilities,dept,remote,[power.id.clone()],director,[],"power-desk")?.flag("ready")
        grant_lab_support(net)?
        grant_lab_support(cold)?
        assert training_support(office,team,site,[fan.id.clone()],customer)?.flag("ready")
        training_coverage(office,site,.Customer)?

        let unsupported = repair_input(site,bare,"Noise","Office air handler rattles.")?
        assert eligibility_error(try train_as(office,customer,.RequestServiceSupport,unsupported),409,"aborted","review service readiness")
        assert train_as(office,customer,.ListServiceCases,field("site_id",site))?.items("cases").is_empty()
        let intake = field("kind","TROUBLE_TICKET")
        intake.set("title","Report an unmonitored issue for triage")
        intake.set("idempotency_key","triage")
        let ticket = train_as(office,customer,.CreateWorkItem,intake)?.child("work_item")
        assert ticket.has("id") && !ticket.has("service_case_id")
        assert train_as(office,customer,.ListServiceCases,field("site_id",site))?.items("cases").is_empty()

        let fan_case = start_repair(office,customer,repair_input(site,air,"Noise","Office air handler rattles.")?)?
        let net_case = start_repair(net.company,net.customer,repair_input(net.site,net.service,"Access","Intermittent access.")?)?
        let cold_case = start_repair(cold.company,cold.customer,repair_input(cold.site,cold.service,"Display","Display flickers.")?)?
        compare_supply(lab,net,cold,power)?
        let reviewer = Principal { actor:"Quality manager",tenant:office.tenant.clone(),role:.Admin }
        finish_repair(office,customer,fan_case,reviewer,
            "AHU-3 panel secured; no rattle when running.","Noise gone on retest.")?
        assert train_as(office,customer,.ListServiceNotices,field("site_id",site))?.items("notices").is_empty()
        finish_repair(net.company,net.customer,net_case,technician(net.company),
            "Rechecked endpoint after replacing patch lead.","Access retested.")?
        finish_repair(cold.company,cold.customer,cold_case,technician(cold.company),
            "Display connection restored and values compared.","Display retested.")?
    }
}
```
