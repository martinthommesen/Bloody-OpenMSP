"""Exercise the local build with Chrome and synthetic peers, never an existing store."""

import contextlib
from datetime import datetime, timezone
import hashlib
import http.client
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import secrets
import socket
import subprocess
import tempfile
import time

from playwright.sync_api import Error as BrowserError, sync_playwright


BINARY = Path(__file__).resolve().parents[2] / "openmsp"
DESK = dict(connector="sandbox.desk", connector_version="1.0.0", peer="fixture-desk/1.0.0",
            destination="offline://desk/updates", transport="in_process", openmsp="0.1.0")


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


@contextlib.contextmanager
def installation(methods):
    roles = {
        "coordinator": "admin", "onboarding-lead": "operator", "lee": "requester",
        "source-1": "worker", "source-2": "worker", "contracts": "owner",
    }
    keys = {actor: secrets.token_hex(32) for actor in roles}
    codes = [secrets.token_hex(32) for _ in range(3)]
    issued = int(time.time())
    evidence = dict(tenant_id="acme", issuer="desk-id", subject="id-73", audience="openmsp:acme",
                    factor="SECURITY_KEY", issued_at=issued, expires_at=issued + 600)
    with tempfile.TemporaryDirectory(prefix="carrier-case-") as store:
        env = {
            "PATH": os.environ["PATH"], "OPENMSP_DB": str(Path(store).resolve() / "test.db"),
            "OPENMSP_SECRET": secrets.token_hex(32),
            "OPENMSP_KEYS": json.dumps({
                keys[actor]: dict(actor=actor, role=role, tenant="*" if role == "owner" else "acme")
                for actor, role in roles.items()
            }),
            "OPENMSP_FIXTURE_IDP": json.dumps([
                dict(code_sha256=hashlib.sha256(code.encode()).hexdigest(), evidence=evidence)
                for code in codes
            ]),
        }
        for args, data in [
            (["init-store"], {}),
            (["call", "CreateTenant", "-"], dict(slug="acme", display_name="Acme")),
            (["call", "CreateTenant", "-"], dict(slug="west", display_name="West")),
        ]:
            result = subprocess.run([BINARY, *args], cwd=store, env=env, input=json.dumps(data),
                                    text=True, capture_output=True, timeout=15)
            check(result.returncode == 0, f"{args[0]} failed")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        process = subprocess.Popen([BINARY, "serve", str(port)], env=env, cwd=store,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def rpc(method, actor="coordinator", expected=200, **body):
            check(process.poll() is None, "server exited")
            with contextlib.closing(http.client.HTTPConnection("127.0.0.1", port, timeout=8)) as conn:
                if method:
                    if methods[method] in ("require_key", "replay"):
                        body.setdefault("idempotency_key", secrets.token_hex(16))
                    headers = {"Content-Type": "application/json"}
                    if actor:
                        headers["Authorization"] = "Bearer " + keys[actor]
                    conn.request("POST", "/rpc/" + method, json.dumps(dict(body, tenant_id="acme")), headers)
                else:
                    conn.request("GET", "/readyz")
                response = conn.getresponse()
                check(response.status == expected, f"{method or 'readyz'}: HTTP {response.status}, wanted {expected}")
                if method and expected == 200:
                    return json.loads(response.read())

        try:
            deadline = time.monotonic() + 8
            while True:
                try:
                    rpc("")
                    break
                except ConnectionRefusedError:
                    check(time.monotonic() < deadline, "listener unavailable")
                    time.sleep(0.05)
            yield rpc, f"http://127.0.0.1:{port}", codes
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise


def prepare(rpc):
    rpc("ConfigureCompanySignIn", expected_version=0, issuer="desk-id", subject="id-73",
        operator_actor="responder", required_mfa="SECURITY_KEY", review_days=7)
    site = rpc("RegisterSite", code="oslo", name="Warehouse oslo", iana_timezone="UTC", address="Building 12")["site"]["id"]
    policy = dict(kind="GAUGE", unit="boolean", history_limit=5, stale_after_secs=20,
                  threshold=dict(direction="LOW", trigger=0, clear=1))
    signal = dict(key="ready", impact="AVAILABILITY", policy=policy)
    monitor = rpc("RegisterMonitor", site_id=site, code="carrier", name="Service signal",
                  resource_uri="sid:device:carrier", source_actor="source-1",
                  profile=dict(format="DECLARED", channel="PUSH", interval_secs=5, measures=[signal]))["monitor"]["id"]
    node = rpc("RegisterServiceResource", site_id=site, code="uplink", name="Service uplink",
               category="connection", monitor_id=monitor, monitor_profile_version=1)["resource"]["id"]
    service = rpc("RegisterServiceDelivery", site_id=site, code="branch-network", name="Service branch-network",
                  category="connection", requirements=[dict(name="access", minimum=1, members=[node])],
                  dependency_versions={node: 1})["delivery"]["id"]
    settings = dict(site_id=site, service_id=service, expected_version=0, enabled=True, reason="Isolated carrier trial")
    response = dict(settings, service_version=1, recovery_hold_secs=0)
    review = rpc("PreviewServiceResponse", **response)
    rpc("ConfigureServiceResponse", review_token=review["review_token"], **response)
    observed = int(time.time())
    rpc("RecordMonitorSnapshot", "source-1", monitor_id=monitor, expected_version=1, observed_at=observed,
        values={"ready": {"value": 1}})
    team = rpc("UpsertTeam", slug="dispatch", display_name="Operations desk")["team"]["id"]
    rpc("SetTeamMember", team_id=team, expected_version=1, subject_pseudonym_id="pager-1", remove=False)
    guide = rpc("UpsertKnowledgeEntry", title="Escalation instructions", body_markdown="Check the test desk",
                entry_kind="runbook", visibility="MSP_INTERNAL")["knowledge_entry_id"]
    config = dict(team_id=team, runbook_id=guide, minimum_responders=1, monitor_ids=[monitor])
    for actor, role, rights in [("lee", "requester", ["VIEW", "SUPPORT", "SIGN_OFF"]),
                                ("onboarding-lead", "operator", ["VIEW", "ONBOARDING_LEAD"])]:
        rpc("GrantSiteAccess", subject=actor, subject_role=role, site_id=site, rights=rights,
            starts_at=datetime.fromtimestamp(observed, timezone.utc).isoformat(),
            ends_at=datetime.fromtimestamp(observed + 3600, timezone.utc).isoformat())
    rpc("PrepareSiteOnboarding", site_id=site, expected_version=0, onboarding_version=0,
        support_summary="Contact the test desk.", config=config)

    def approve(actor, step, key):
        current = rpc("GetSite" + step, actor, site_id=site)[key]
        return rpc("DecideSite" + step, actor, site_id=site, expected_version=current["version"],
                   review_token=current["review_token"], decision="APPROVE", reason="Checked synthetic scope",
                   evidence_reference="handover/2027")[key]

    scope = approve("onboarding-lead", "Onboarding", "onboarding")
    rpc("SubmitSiteReadiness", site_id=site, expected_version=scope["handover_version"], onboarding_version=scope["version"])
    approve("lee", "Readiness", "readiness")
    party = rpc("RegisterAgreementParty", "contracts", code="support", name="Test desk", role="PROVIDER")["party"]["id"]
    term = dict(id="restore", party_id=party, party_role="PROVIDER", promise="CUSTOMER", responsibility="ACCOUNTABLE",
                duty="repair", support="ALLOW", automatic_case="ALLOW", notification="DENY", scope=dict(kind="SITE", id=site))
    rpc("PublishAgreement", "contracts", code="operations", name="Operations", reason="Sandbox terms", clauses=[term])
    actions = dict(settings, response_version=1, handover_version=2,
                   policy=dict(duty="repair", create_cases=True, publish_notices=False,
                               include_impairment=False, outage_priority=2, impairment_priority=3))
    review = rpc("PreviewServiceActionPolicy", "contracts", **actions)
    rpc("SetServiceActionPolicy", "contracts", review_token=review["review_token"], **actions)
    return site, service, monitor, observed


def sign_in(browser, origin, code, expected=303):
    page = browser.new_page(service_workers="block")
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/") else route.abort())
    page.set_default_timeout(5000)
    page.goto(origin)
    page.get_by_label("Organization ID").fill("acme")
    try:
        page.get_by_label("Provider code").fill(code)
    except BrowserError:
        raise RuntimeError("cannot enter the synthetic provider code") from None
    with page.expect_response(origin + "/login") as login:
        page.get_by_role("button", name="Continue with company").click()
    check(login.value.status == expected, "unexpected company sign-in result")
    return page


def deliver(rpc, case_id, request_id, simulation):
    entry, = rpc("ListConnectorCatalog", search=DESK["destination"])["entries"]
    check(entry["target"] == DESK and not entry["remote_supported"], "unreviewed desk target")
    proof = rpc("QualifySandboxConnector", target=DESK)["qualification"]
    check(proof["manifest"] == entry and len(proof["checks"]) == 6, "wrong qualification")
    installed = rpc("InstallSandboxConnector", expected_version=0, target=DESK, evidence_id=proof["evidence_id"])
    update = dict(request_id=request_id, case_id=case_id, note="Service interruption under investigation.")
    queued = rpc("QueueSandboxUpdate", target=DESK, update=update, expected_version=installed["binding"]["version"])
    dispatch = dict(target=DESK, expected_version=queued["binding"]["version"], request_id=update["request_id"],
                    simulation=simulation, idempotency_key="dispatch-" + request_id)
    result = rpc("DispatchSandboxUpdate", **dispatch)
    if simulation == "lost_ack":
        check(result["binding"]["status"] == "uncertain", "lost acknowledgement reported as success")
        check(rpc("DispatchSandboxUpdate", **dispatch) == result, "changed retry reply")
        result = rpc("ReconcileSandboxUpdate", request_id=update["request_id"], expected_version=result["binding"]["version"])
    binding = result["binding"]
    check(binding["status"] == "applied" and binding["attempt_target"] == DESK and binding["update"] == update,
          "wrong desk result")
    rpc("QueueSandboxUpdate", expected=409, target=DESK, update=update, expected_version=binding["version"])
    return binding


def verify_receipt(rpc, binding):
    check(rpc("ListConnectorCatalog")["binding"] == binding, "binding changed after replay or revocation")
    audit = rpc("ListAuditEntries", verify=True, page={"page_size": 500})
    check(audit["verification"]["chain_intact"] and len(audit["entries"]) == audit["head_seq"], "incomplete audit")
    receipts = [e["seal"] for e in audit["entries"] if e["seal"]["collection"] == "desk_receipt"]
    check(len(receipts) == 1 and receipts[0]["entity_id"] == binding["update"]["request_id"] and
          receipts[0]["actor"] == "coordinator" and not receipts[0]["deleted"], "expected one desk receipt")
    print(f"Desk {binding['status']}: {receipts[0]['entity_id']}, one receipt at sequence {receipts[0]['tenant_seq']}")


def review_form(page, decision, reason, reference):
    page.get_by_text("Record operator review", exact=True).click()
    page.get_by_label("Assessment").select_option(decision)
    page.get_by_label("Reason", exact=True).fill(reason)
    page.get_by_label("Evidence reference").fill(reference)
    return page.get_by_role("button", name="Record review")


def exercise(browser, methods, simulation):
    with installation(methods) as (rpc, origin, codes):
        site, service, monitor, observed = prepare(rpc)
        responder = sign_in(browser, origin, codes[0])
        viewer = sign_in(browser, origin, codes[1])
        if int(time.time()) == observed:
            time.sleep(1)
        event = dict(monitor_id=monitor, expected_version=1, observed_at=int(time.time()), values={"ready": {"value": 0}})
        rpc("RecordMonitorSnapshot", None, 401, **event)
        rpc("RecordMonitorSnapshot", "source-2", 403, **event)
        check(not rpc("ListServiceCases", site_id=site)["cases"], "unexpected case before event")
        receipt = rpc("RecordMonitorSnapshot", "source-1", **event)
        check(receipt["raised"] == 1 and not receipt["duplicate"], "carrier event not accepted")
        check(rpc("RecordMonitorSnapshot", "source-1", **event)["duplicate"], "unrecognized replay")
        case, = rpc("ListServiceCases", site_id=site)["cases"]
        check(case["site_id"] == site and case["service_id"] == service and case["current_impact"] == "OUTAGE"
              and case["impact_observed_at"] == event["observed_at"], "wrong site, service or observation")
        action, = rpc("ListServiceActions", site_id=site)["actions"]
        check(action["case_id"] == case["id"], "wrong case")
        url = f"{origin}/app/impacts?tenant=acme&tab=detail&id={action['impact_id']}"
        viewer.goto(url)
        viewer.get_by_role("link", name="View customer case").click()
        check(case["id"] in viewer.url and site in viewer.url, "wrong case link")
        body = viewer.locator("body").text_content()
        check(all(s in body for s in ["branch-network", "Service outage", "Verified by desk-id", "MFA: security key"]),
              "missing case or sign-in evidence")
        responder.goto(url)
        review_form(responder, "INVESTIGATING", "Carrier signal lost", "carrier-1").click()
        view = rpc("GetServiceImpact", impact_id=action["impact_id"])["impact"]
        review = view["review"]
        check(review["reviewed_by"] == "responder" and review["decision"] == "INVESTIGATING"
              and review["evidence_reference"] == "carrier-1", "wrong responder review")
        print(f"{simulation or 'no desk'}: {event['observed_at']} monitor {monitor} impact {action['impact_id']} case {case['id']}")
        if simulation:
            binding = deliver(rpc, case["id"], review["evidence_reference"], simulation)
        submit = review_form(responder, "DISPUTED", "Stale form", "carrier-2")
        rpc("ReviewCompanyAccess", expected_version=1, decision="REVOKE", reason="Rotation ended")
        start = time.monotonic()
        with responder.expect_response(lambda r: r.request.method == "POST") as stale:
            submit.click()
        check(stale.value.status == 403, "revoked form allowed")
        check(viewer.reload().status == 403 and "branch-network" not in viewer.locator("body").text_content(),
              "revoked case visible")
        print(f"Revoked POST and refresh both 403 within {(time.monotonic() - start) * 1000:.1f} ms")
        sign_in(browser, origin, codes[2], 401)
        check(rpc("GetServiceImpact", impact_id=action["impact_id"])["impact"] == view, "revoked edit changed state")
        check(not rpc("ListServiceNotices", site_id=site)["notices"], "unexpected customer notice")
        if simulation:
            verify_receipt(rpc, binding)


if __name__ == "__main__":
    check(BINARY.is_file() and not BINARY.is_symlink(), "build ./openmsp first")
    registry = subprocess.check_output([BINARY, "methods", "--json"], env={"PATH": os.environ["PATH"]}, timeout=10)
    methods = {item["name"]: item["retry"] for item in json.loads(registry)}
    print("OpenMSP binary SHA-256", hashlib.sha256(BINARY.read_bytes()).hexdigest())
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome", headless=True)
        print("Chrome", chrome.version, platform.freedesktop_os_release()["PRETTY_NAME"], platform.machine(),
              "Playwright", version("playwright"))
        try:
            if "ListConnectorCatalog" not in methods:
                exercise(chrome, methods, None)
                raise SystemExit("Blocked: this build has no offline desk catalog. No update sent.")
            for scenario in ("success", "lost_ack"):
                exercise(chrome, methods, scenario)
            print("Local simulation only. Real peer qualification still open.")
        finally:
            chrome.close()
