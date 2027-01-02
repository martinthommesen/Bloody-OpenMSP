# Can one carrier event reach the service desk?

**End-to-end support: open.** A real Chrome session on the same machine reached a case and a simulated desk recorded one update, including when its acknowledgement was lost. None of the three proposed external products took part. Keep the incumbent authoritative for live work. This is evidence for [the interoperability trial](https://github.com/martinthommesen/Bloody-OpenMSP/issues/623), not a release, migration or purchase decision.

## Compatibility record

One proposed lab set, **not yet agreed with a buyer or provider**. The browser stays on the OpenMSP host. The identity, monitoring and desk owners must each approve the proposed build, patch level, isolation and connection before attempting the real trial. The product links identify versions, not compatible configurations. A change of version, operating system, authentication, endpoint or transport needs a new result. The table below is generated from the [checked compatibility record](../evidence/interoperability/matrix.json); edit the record and rerun the matrix check, not the table by hand.

**O** = OpenMSP 0.1.0 development [9f39e48d](https://github.com/martinthommesen/Bloody-OpenMSP/commit/9f39e48d8f55a54165acb21bc2ef3807963710bb), with the [offline connector](connector-catalog.md) and this trial's test files. Blood 0.0.23 development build, OpenSSL 3.5.10, encrypted SQLite v25. Tested executable SHA-256 `a5a563d574d1d78e64f40d624aca21a971200f9e3da78db30791f64b302c7031`. Record the source and digest of **your** build; recompilation need not produce identical bytes.

<!-- interoperability-matrix:start --> **Computed end-to-end verdict: open.** Not qualified: candidate set is not agreed; identity_provider, monitoring_input, service_desk are not real test installations; identity_provider, monitoring_input, service_desk have remaining blockers; browser, identity_provider, monitoring_input, service_desk lack owner acceptance.

| Connection | Versions | Path, authentication and transport | Test mode, result and detail | Evidence | Owner and blocker |
| --- | --- | --- | --- | --- | --- |
| Browser to OpenMSP `serve` | 0.1.0 development (9f39e48d); Google Chrome 159.0.8154.112 on Ubuntu 24.04.5 LTS x86-64 | Private `serve`, HTTP on `127.0.0.1` only. Authentication: Company code, secure session cookie, same-origin form token. Transport: Loopback HTTP on `127.0.0.1` only; no remote transport tested | **Real test installation, passed.** Followed the impact to the case and recorded an operator review; after revocation, both an open form and case refresh returned 403. | [evidence/interoperability/check.py](../evidence/interoperability/check.py)<br>[tests/interoperability.blood](../tests/interoperability.blood) | Workspace operator. No blocker recorded for this proposed connection. |
| [Keycloak 26.6.3](https://www.keycloak.org/2026/06/keycloak-2663-released) to OpenMSP via OIDC authorization code, password and security key | 0.1.0 development (9f39e48d); Keycloak 26.6.3 (proposed); exercised in-process `desk-id` fixture (simulated) | OIDC authorization code, password and security key; exercised one-use assertion for `id-73`, audience `openmsp:acme`, security key required, seven-day review. Authentication: One-use offline assertion; no real password, key or issuer signature tested. Transport: In-process fixture, no network; remote redirect, token exchange and issuer verification disabled | **Simulated peer, passed.** Verified responder and MFA label in both runs; unused code returned 401 after revocation. | [tests/company_sign_in/workspace.blood](../tests/company_sign_in/workspace.blood)<br>[tests/company_sign_in/provider.blood](../tests/company_sign_in/provider.blood)<br>[tests/company_sign_in/policy.blood](../tests/company_sign_in/policy.blood)<br>[tests/state/company_sign_in.blood](../tests/state/company_sign_in.blood)<br>[docs/company-sign-in.md](../docs/company-sign-in.md) | Identity administrator. No isolated realm or qualified redirect, token exchange and issuer verification. The gateway rejects fixture mode. |
| [Zabbix 7.0.26](https://www.zabbix.com/rn/rn7.0.26) to OpenMSP via [webhook](https://www.zabbix.com/documentation/7.0/en/manual/config/notifications/media/webhook) to authenticated worker RPC | 0.1.0 development (9f39e48d); Zabbix 7.0.26 (proposed); exercised synthetic carrier sender (simulated) | Webhook to `/rpc/RecordMonitorSnapshot` with `DECLARED` push profile revision 1 and Acme worker `source-1` bearer. Authentication: Acme worker `source-1` bearer; synthetic carrier sender. Transport: Loopback HTTP to worker RPC; remote connection to this RPC disabled | **Simulated peer, passed.** No bearer 401, wrong worker 403, accepted reading 200, identical replay duplicate. One service case at the right site and observation second. | [tests/interoperability.blood](../tests/interoperability.blood)<br>[tests/state/feed_authority.blood](../tests/state/feed_authority.blood)<br>[tests/state/assurance/severity.blood](../tests/state/assurance/severity.blood)<br>[evidence/interoperability/check.py](../evidence/interoperability/check.py) | Monitoring owner. No isolated Zabbix sender or verified mapping and remote connection to this RPC. A JSON test is not a Zabbix test. |
| OpenMSP to [GLPI 11.0.9](https://www.glpi-project.org/en/new-versions-glpi-11-0-9-glpi-10-0-27/) via scoped OAuth2 [API v2](https://help.glpi-project.org/documentation/modules/configuration/general/api/restful-api-v2) ticket follow-up and readback | 0.1.0 development (9f39e48d); GLPI 11.0.9 (proposed); exercised `sandbox.desk` 1.0.0 / `fixture-desk/1.0.0` (simulated) | Acme administrator bearer to local RPC, then `sandbox.desk` 1.0.0, then `fixture-desk/1.0.0`, `offline://desk/updates`, in process. Authentication: Acme administrator bearer to local RPC; no peer credentials. Transport: In-process simulated peer; no network worker installed | **Simulated peer, passed.** Exact target qualified. One applied `carrier-1` receipt per fresh store; lost acknowledgement reconciled. The receipt represents one simulated note, not a visible GLPI follow-up. | [tests/integrations/connector_catalog.blood](../tests/integrations/connector_catalog.blood)<br>[tests/state/integrations/connector_catalog.blood](../tests/state/integrations/connector_catalog.blood)<br>[docs/connector-catalog.md](../docs/connector-catalog.md) | Service desk administrator. No isolated GLPI instance or approved adapter for authenticated append, deduplication and receipt lookup. No network worker installed. |

**Untested and disabled combinations:**

- **Remote browser to OpenMSP.** Blocked because it requires the enforced mutual post-quantum profile (TLS 1.3, ML-KEM-1024, ML-DSA-87, TLS_AES_256_GCM_SHA384, mutual chain and exact DNS name). Do not forward the loopback port.
- **Keycloak 26.6.3 real OIDC or SAML sign-in, redirect or token exchange.** Blocked. No isolated realm or qualified issuer verification exists; the gateway rejects fixture mode.
- **Zabbix 7.0.26 real webhook sender or remote RPC.** Blocked. No isolated sender, verified mapping or remote connection to RecordMonitorSnapshot exists.
- **GLPI 11.0.9 real API v2 adapter.** Blocked. No isolated instance, approved adapter for authenticated append, deduplication and receipt lookup, or network worker exists.
- **Any other release, OS, authentication, endpoint or transport.** Untested. Requires a new result on the exact proposed installation and the enforced profile for any remote peer.
<!-- interoperability-matrix:end -->

All other combinations are untested or blocked. Keep remote paths disabled. Before sending credentials or work to any real peer, require the [enforced profile](transport.md#enforced-profile-and-limits): TLS 1.3, ML-KEM-1024, ML-DSA-87, TLS_AES_256_GCM_SHA384, mutual chain and exact DNS name verification. Ordinary HTTPS, an unverified bridge or a downgrade is not a substitute.

### Check the compatibility record

The record lives in [matrix.json](../evidence/interoperability/matrix.json) and uses only the Python 3 standard library. Edit the record, not the table, then render or check the block in this guide. The check verifies required fields, evidence paths, the four connection rows and that the verdict remains open while any leg is simulated, blocked or untested, the candidate set is unagreed or an owner has not accepted. From the repository root:

```sh
python3 -I -B evidence/interoperability/matrix.py --check docs/interoperability.md
python3 -I -B evidence/interoperability/test_matrix.py
```

To update the rendered table after editing the record:

```sh
python3 -I -B evidence/interoperability/matrix.py --render
```

A qualified verdict requires one row each for browser, identity provider, monitoring input and service desk with `test_mode: "real"`, `result: "passed"`, no blocker and `owner_accepted: true`, plus `candidate_set.agreed: true` and passing normal, lost-acknowledgement and revoked-access checks. Keep remote paths disabled; the [enforced profile](transport.md#enforced-profile-and-limits) still applies.

## Repeat the local trial

Use a trusted checkout on a private Linux host with the [build tools](development.md), Google Chrome and Python 3.12 with Playwright for Python 1.66.1 already available. Playwright is only for this optional exercise, not an OpenMSP dependency. Use the installed Chrome channel, not an unrelated bundled browser. Disable debug logging and tracing. Do not supply real credentials, data or a database.

To repeat the historical run, use a separate trusted checkout of O. Copy only [the browser exercise](../evidence/interoperability/check.py) and [the native test](../tests/interoperability.blood) from this revision into the same relative paths there. For a new result, use the current build. From the selected repository root:

```sh
git rev-parse HEAD
blood build --dev -o openmsp
python3 evidence/interoperability/check.py
```

The script starts a new loopback listener with a private temporary store, random keys, isolated browser contexts and synthetic identities for each run. It removes those stores on exit. It never calls the three proposed products. A build without the desk catalog exercises only the first three connections and exits nonzero with **Blocked**. That happened on [c8eb6d90](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c8eb6d9040c9f8fca24e301f476aa01944304535); do not substitute a different destination. The full local run needs the commands in O.

1. Open **Acme**, then **Oslo**, then **branch-network**, and check the delivery. The synthetic onboarding lead and site reviewer accept the handover. The repair terms permit an automatic case and deny notices. No real customer, notification route or production account participates.
2. Sign in as `responder`. Change the carrier's `ready` value from 1 to 0. Check the saved observation time, one outage case and its separate private incident. Open **View customer case** and record **Investigating** on the impact. An Acme session must not open the West scope.
3. The separate `coordinator` account checks the decision and queues only **Service interruption under investigation.** against that case ID and reference `carrier-1`. This explicit administrator action simulates approval. The test scenario joins the case and receipt, not an automatic forwarding rule. It sends neither the private review nor the ticket.
4. In a second, fresh store repeat with `lost_ack`. Expect `uncertain`. Replay the identical dispatch command and key to recover the same reply, **not** a new dispatch. Reconcile the original request and target to `applied`. In both runs a new queue of that update must return 409.
5. Revoke the grant with the review form still open. Submit a different decision, refresh the case in the other session and try a fresh sign-in. Expect 403, 403 and 401 respectively. Check unchanged review and desk binding, no customer notices, and an intact audit with exactly one `desk_receipt` write. Revocation does not erase a previously rendered page.

### Observed on 1 January 2027 UTC

Each line below is one independent run on O. Both receipts were `carrier-1`, sequence 49 in their own Acme journal. The elapsed times cover **both sequential browser checks** from the administrator's successful revoke RPC reply, not a logout guarantee. Compare identities within a single run; database-local IDs alone do not identify an installation.

- **09:36:58, normal:** monitor `1183db27-8989-8f09-aa21-6d11799380ce` led to impact `f6cce242-354b-82f2-ac0e-f73688fa3680` and case `84aa8054-a924-8430-a761-a782d76d2921`, then applied once. Both refusals in 141.6 ms.
- **09:37:00, lost acknowledgement:** monitor `b0e7db6c-ca5b-8d20-ad35-db6e2b6611a6` led to impact `af229a67-f65d-8d43-a9c6-18c6c6ac4982` and case `c74af9e5-11f5-8e64-a452-f158a78fee1f`, then the result was uncertain, then applied once. Both refusals in 141.5 ms.

For the native exercise and supporting models, [bypass the verdict cache](verification.md#rerun-unchanged-tests) and run:

```sh
blood test tests/interoperability.blood tests/company_sign_in tests/state/company_sign_in.blood tests/state/feed_authority.blood tests/state/assurance/severity.blood tests/integrations/connector_catalog.blood tests/state/integrations/connector_catalog.blood --engine native
```

The native exercise uses the HTTP handler, disposable encrypted storage and a fixed clock. It compares verified snapshots on rejected input and replay, checks the private incident link, and retries the exact saved review before and after revocation (303 then 403). After reconciliation it checks the single stored desk receipt against the entire approved update and destination. The separate exhaustive models asserted `Proved` for company sign-in (140 states / 2,520 edges), collector authority (12 / 60), case impact (32 / 224) and desk recovery (16 / 96). These are bounded component results, not a proof of the combined workflow or a network.

## What would change the verdict?

The trial owner and participating administrators must agree on the set, MFA policy and exact isolated installations. Record the date, owners, source and binary IDs, approved mappings, authentication, negotiated transport and evidence separately for each connection in [matrix.json](../evidence/interoperability/matrix.json). Set `candidate_set.agreed` only after all parties agree, update each connection row and the three workflow checks from the real installations, and rerun the [matrix check](#check-the-compatibility-record). Use dedicated synthetic accounts, a test realm, one carrier feed and an empty private desk with notifications disabled. Stop on a policy mismatch, unexpected recipient or disclosure.

Repeat both runs **on those installations**. Link the source event and observation, company, site, case, approved text, destination ticket, stable request ID and actual receipt. Have the desk operator count visible updates before and after reconciliation. Check a retained session, saved request and fresh sign-in after revocation. If the destination cannot prove the outcome, hold the update; do not infer absence from a timeout or send a new ID. Only a complete trace, a single visible update in each run and owner acceptance can change the verdict. No such agreement, independent observation or acceptance is recorded here.
