# Can one carrier event reach the service desk?

**End-to-end support: open.** A real Chrome session on the same machine reached a case and a simulated desk recorded one update, including when its acknowledgement was lost. None of the three proposed external products took part. Keep the incumbent authoritative for live work. This is evidence for [the interoperability trial](https://github.com/martinthommesen/Bloody-OpenMSP/issues/623), not a release, migration or purchase decision.

## Compatibility record

One proposed lab set, **not yet agreed with a buyer or provider**. The browser stays on the OpenMSP host. The identity, monitoring and desk owners must each approve the proposed build, patch level, isolation and connection before attempting the real trial. The product links identify versions, not compatible configurations. A change of version, operating system, authentication, endpoint or transport needs a new result.

**O** = OpenMSP 0.1.0 development [c30869bc](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c30869bcf3d614890fa90e61d09153f988e5d5d9), the [offline connector candidate](https://github.com/martinthommesen/Bloody-OpenMSP/pull/723) on [1ba771e2](https://github.com/martinthommesen/Bloody-OpenMSP/commit/1ba771e2193cbdecb1125ccc21204422a0367a03). Blood 0.0.23 development build, OpenSSL 3.5.10, encrypted SQLite v25. Tested executable SHA-256 `39040b7a55b92c04c7787e4e90e50517c011401ee27a8c09272811556f8352a2`. Record the source and digest of **your** build; recompilation need not produce identical bytes.

| Proposed connection | Authentication and path exercised | Mode, result and evidence | Owner and blocker |
| --- | --- | --- | --- |
| Chrome 159.0.8154.112 on Ubuntu 24.04.5 LTS x86-64 → O | Private `serve`, HTTP on `127.0.0.1` only. Company code, secure session cookie, same-origin form token. | **Real, local pass.** In [Chrome](../evidence/interoperability/check.py), followed the impact to the case and recorded an operator review. After revocation, both an open form and case refresh returned 403. | Workspace operator. Remote browser access **blocked** without verified mutual transport. Do not forward the port. |
| [Keycloak 26.6.3](https://www.keycloak.org/2026/06/keycloak-2663-released) → O via OIDC authorization code, password and security key | O's [in-process `desk-id` fixture](company-sign-in.md) supplied a one-use assertion for `id-73`, audience `openmsp:acme`. Security key required; seven-day review. | **Simulated pass.** Verified responder and MFA label in both runs; unused code returned 401 after revocation. No actual password, key or issuer signature tested. | Identity administrator. **Blocked**: no isolated realm or qualified redirect, token exchange and issuer verification. The gateway rejects fixture mode. |
| [Zabbix 7.0.26](https://www.zabbix.com/rn/rn7.0.26) → O via [webhook](https://www.zabbix.com/documentation/7.0/en/manual/config/notifications/media/webhook) to authenticated worker RPC | The synthetic carrier sender in [the exercise](../evidence/interoperability/check.py) posted `DECLARED` push profile revision 1 to `/rpc/RecordMonitorSnapshot` by loopback HTTP, Acme worker `source-1` bearer. | **Simulated source, real HTTP pass.** No bearer 401, wrong worker 403, accepted reading 200, identical replay duplicate. One service case at the right site and observation second. [Native scope checks](../tests/interoperability.blood). | Monitoring owner. **Blocked**: no isolated Zabbix sender or verified mapping and remote connection to this RPC. A JSON test is not a Zabbix test. |
| O → [GLPI 11.0.9](https://www.glpi-project.org/en/new-versions-glpi-11-0-9-glpi-10-0-27/) via scoped OAuth2 [API v2](https://help.glpi-project.org/documentation/modules/configuration/general/api/restful-api-v2) ticket follow-up and readback | Acme administrator bearer → local RPC → `sandbox.desk` 1.0.0 → [fixture-desk/1.0.0](https://github.com/martinthommesen/Bloody-OpenMSP/blob/c30869bcf3d614890fa90e61d09153f988e5d5d9/docs/connector-catalog.md#compatibility-record), `offline://desk/updates`, in process, no peer credentials. | **Simulated pass.** Exact target qualified. One applied `carrier-1` receipt per fresh store; lost acknowledgement reconciled. The receipt represents one simulated note, not a visible GLPI follow-up. | Service desk administrator. **Blocked**: no isolated GLPI instance or approved adapter for authenticated append, deduplication and receipt lookup. No network worker installed. |

All other combinations are untested. Keep remote paths disabled. Before sending credentials or work to any real peer, require the [enforced profile](transport.md#enforced-profile-and-limits): TLS 1.3, ML-KEM-1024, ML-DSA-87, TLS_AES_256_GCM_SHA384, mutual chain and exact DNS name verification. Ordinary HTTPS, an unverified bridge or a downgrade is not a substitute.

## Repeat the local trial

Use a trusted checkout on a private Linux host with the [build tools](development.md), Google Chrome and Python 3.12 with Playwright for Python 1.66.1 already available. Playwright is only for this optional exercise, not an OpenMSP dependency. Use the installed Chrome channel, not an unrelated bundled browser. Disable debug logging and tracing. Do not supply real credentials, data or a database.

To repeat the historical run, use a separate trusted checkout of O. Copy only [the browser exercise](../evidence/interoperability/check.py) and [the native test](../tests/interoperability.blood) from this revision into the same relative paths there. For a new result, use the current build. From the selected repository root:

```sh
git rev-parse HEAD
blood build --dev -o openmsp
python3 evidence/interoperability/check.py
```

The script starts a new loopback listener with a private temporary store, random keys, isolated browser contexts and synthetic identities for each run. It removes those stores on exit. It never calls the three proposed products. A build without the desk catalog exercises only the first three connections and exits nonzero with **Blocked**. That happened on [c8eb6d90](https://github.com/martinthommesen/Bloody-OpenMSP/commit/c8eb6d9040c9f8fca24e301f476aa01944304535); do not substitute a different destination. The full local run needs the commands in O.

1. Check the **Acme → Oslo → branch-network** delivery. The synthetic onboarding lead and site reviewer accept the handover. The repair terms permit an automatic case and deny notices. No real customer, notification route or production account participates.
2. Sign in as `responder`. Change the carrier's `ready` value from 1 to 0. Check the saved observation time, one outage case and its separate private incident. Open **View customer case** and record **Investigating** on the impact. An Acme session must not open the West scope.
3. The separate `coordinator` account checks the decision and queues only **Service interruption under investigation.** against that case ID and reference `carrier-1`. This explicit administrator action simulates approval. The harness joins the case and receipt, not an automatic forwarding rule. It sends neither the private review nor the ticket.
4. In a second, fresh store repeat with `lost_ack`. Expect `uncertain`. Replay the identical dispatch command and key to recover the same reply, **not** a new dispatch. Reconcile the original request and target to `applied`. In both runs a new queue of that update must return 409.
5. Revoke the grant with the review form still open. Submit a different decision, refresh the case in the other session and try a fresh sign-in. Expect 403, 403 and 401 respectively. Check unchanged review and desk binding, no customer notices, and an intact audit with exactly one `desk_receipt` write. Revocation does not erase a previously rendered page.

### Observed on 1 January 2027 UTC

Each line below is one independent run on O. Both receipts were `carrier-1`, sequence 49 in their own Acme journal. The elapsed times cover **both sequential browser checks** from the administrator's successful revoke RPC reply, not a logout guarantee. Compare identities within a single run; database-local IDs alone do not identify an installation.

- **04:52:23, normal:** monitor `f059d806-e75e-85c3-a71d-58c1f405e615` → impact `3026fb78-c709-840e-ac35-79fd6f7963ac` → case `0d0bb08d-1ee0-8fe2-a4a8-55445ba845eb` → applied once. Both refusals in 181.3 ms.
- **04:52:25, lost acknowledgement:** monitor `9c0a4142-1fea-8e73-ac59-f5fb19984984` → impact `d6adef64-b89e-8376-aa40-161e3f14aa91` → case `e6bb4b18-5cef-8e95-a7eb-d0b9d1581b13` → uncertain, then applied once. Both refusals in 150.8 ms.

For the native exercise and supporting models, [bypass the verdict cache](verification.md#rerun-unchanged-tests) and run:

```sh
blood test tests/interoperability.blood tests/company_sign_in tests/state/company_sign_in.blood tests/state/feed_authority.blood tests/state/assurance/severity.blood --engine native
```

The native exercise uses the HTTP handler, disposable encrypted storage and a fixed clock. It compares verified snapshots on rejected input and replay, checks the private incident link, and retries the exact saved review before and after revocation (303 then 403). On O, including the [desk command and model selection](https://github.com/martinthommesen/Bloody-OpenMSP/blob/c30869bcf3d614890fa90e61d09153f988e5d5d9/docs/connector-catalog.md#for-integration-authors), 18 native tests passed. The separate exhaustive models asserted `Proved` for company sign-in (140 states / 2,520 edges), collector authority (12 / 60), case impact (32 / 224) and desk recovery (16 / 96). These are bounded component results, not a proof of the combined workflow or a network.

## What would change the verdict?

The trial owner and participating administrators must agree on the set, MFA policy and exact isolated installations. Record the date, owners, source and binary IDs, approved mappings, authentication, negotiated transport and evidence separately for each connection. Use dedicated synthetic accounts, a test realm, one carrier feed and an empty private desk with notifications disabled. Stop on a policy mismatch, unexpected recipient or disclosure.

Repeat both runs **on those installations**. Link the source event and observation, company, site, case, approved text, destination ticket, stable request ID and actual receipt. Have the desk operator count visible updates before and after reconciliation. Check a retained session, saved request and fresh sign-in after revocation. If the destination cannot prove the outcome, hold the update; do not infer absence from a timeout or send a new ID. Only a complete trace, a single visible update in each run and owner acceptance can change the verdict. No such agreement, independent observation or acceptance is recorded here.
