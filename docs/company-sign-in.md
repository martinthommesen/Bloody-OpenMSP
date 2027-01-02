# Review a responder's company sign-in

Use a disposable store, a trusted loopback host and synthetic data. One company administrator can enroll **one test operator**, require a second factor and review continued access. This is an offline identity provider exercise, not an OIDC or SAML connection. It tests how OpenMSP handles a provider's evidence, not a password, authenticator or physical security key.

## Prepare the local provider

In Bash, follow [Try a private local database](../README.md#try-a-private-local-database) through creation of Acme, `INC-1` and the administrator key `TOKEN`. Stop before `serve`. Keep that shell open, disable tracing and use a **separate** random code for each sign-in. The server receives only its SHA-256 digest. Do not put codes or access keys in URLs, screenshots, logs or command arguments.

```sh
set +x
CODE=$(./openmsp generate-key)
hash=$(printf '%s' "$CODE" | openssl dgst -sha256 -r)
issued=$(date +%s)
export OPENMSP_FIXTURE_IDP="[
  {\"code_sha256\":\"${hash%% *}\",\"email\":\"shared@example.invalid\",
   \"evidence\":{\"tenant_id\":\"acme\",\"issuer\":\"desk-id\",\"subject\":\"id-73\",
     \"audience\":\"openmsp:acme\",\"factor\":\"SECURITY_KEY\",
     \"issued_at\":$issued,\"expires_at\":$((issued+3600))}}]"
```

Have `TOKEN` and `CODE` available for private entry. Start `./openmsp serve 3000` in the same shell. Open `http://127.0.0.1:3000/` in two separate browser profiles that support secure cookies on loopback. Do not forward the port. `demo` ignores the fixture and `gateway` rejects it.

1. In the **administrator** profile, select **Use an access key instead** and sign in with `TOKEN`. In **Directory → Company sign-in**, enter operator `responder`, issuer `desk-id`, subject `id-73`, **Security key only** and a seven-day review interval. Confirm and grant access. The first grant fixes the operator account; verify it before saving. `local` is reserved for recovery.
2. In the **responder** profile, enter organization `acme` and the value of `CODE`, not its digest. Open the account menu. Check the operator name, verified issuer, subject, company and second factor. Open `INC-1` and add an internal note. Keep the ticket open.
3. As administrator, review the account, choose **Revoke access now**, enter a reason, confirm and record the decision. Check the reviewer and time under **Access reviews**. Refresh the responder's page. The first protected request should return 403 and clear the session; a later navigation asks for sign-in. A new unused code for this grant cannot sign in either.

For multiple profiles, prepare a JSON array with a fresh code digest per profile before starting. Supply 1–64 distinct rows, at most 65,536 bytes total. Use 64 lowercase hex characters for each code and digest. Trusted startup configuration supplies the evidence; the form accepts only the company and code. The optional `email` is discarded. Never reuse a fixture after restart: redeemed codes and sessions are held only in this process.

## Check which identity is allowed

The [grant](reference/organization.md#configurecompanysignin) fixes an issuer, provider subject and operator in one company. IDs are 1–64 lowercase ASCII letters, digits or hyphens, with no leading or trailing hyphen. The audience must be `openmsp:` followed by the company ID. The issue and expiry times are Unix seconds. The server accepts the issue instant but not the expiry instant, with a maximum lifetime of one hour. A session lasts no longer than the evidence or the [session limit](runtime.md#settings).

| Administrator's choice | Required provider evidence |
| --- | --- |
| One-time code or security key (`MFA`) | Simulated password plus `OTP` or `SECURITY_KEY` |
| Security key only (`SECURITY_KEY`) | Simulated password plus `SECURITY_KEY` |

A missing factor or `NONE` never suffices. An unknown issuer, wrong subject, wrong audience, other company, expired evidence or reused code cannot sign in. The same [retry budget](workspace.md#retry-a-private-sign-in) applies to key and company sign-ins. Directory provisioning, a matching email and team membership convey no grant. An enrolled operator cannot fall back to a static key or bearer, even after revocation. Other accounts keep their own roles and credentials.

## Review or recover access

Choose **Retain access** to schedule the next review 1–365 days from the decision, using the configured interval. The clock, not a background job or notification, determines when the review is due. Access pauses at the deadline. A late retain changes the grant and requires evidence issued **after** the missed deadline. A suspended and restored company needs revocation and a replacement grant. An operator cannot review their own access.

Revocation applies to the next authorization check, including downloads and retries. A command that already obtained a snapshot may finish. OpenMSP sends `Cache-Control: no-store` and checks conditional reads, but cannot erase an already rendered page, a browser's restored snapshot, downloaded files or saved copies. There is no push logout. Close stale views on the device.

**Authorized owner:** if the provider or browser is unavailable, stop `serve` and keep the original database, matching executable and [original key source](runtime.md#select-the-store-key). Unset `OPENMSP_FIXTURE_IDP`. Local `call` uses owner authority and does not need provider access. For an active company, inspect the current status and version:

```sh
./openmsp call GetCompanySignIn '{"tenant_id":"acme"}'
```

If the grant is still open, use the exact version in the response (here `1`) and a fresh request key:

```sh
./openmsp call ReviewCompanyAccess '{"tenant_id":"acme","expected_version":1,"decision":"REVOKE","reason":"End of rotation","idempotency_key":"acme-end-1"}'
./openmsp call GetCompanySignIn '{"tenant_id":"acme"}'
```

Check `REVOKED` and the recorded reviewer `local`. If the version changed, review the latest decision before acting. Restart without the fixture to keep ordinary administrator access available. To replace a revoked grant, prepare fresh evidence issued **after** revocation and enroll the same operator again with the intended issuer, subject, factor and interval. Old sessions and saved request keys do not transfer. Never reset a store or relax remote transport to regain access.

## Check a replacement issuer after restore

Use this [installed exercise](../evidence/private-install/issuer.py) to
verify which decisions survive a restore. It creates two synthetic
companies on a new desk and uses the offline provider only. It cannot
qualify a remote provider, physical factor or browser.

Use an isolated, unprivileged [Linux x86-64-v3 lab](deployment/single-server.md#1-receive-two-selected-builds)
with Python 3.11 or later, Bash, GNU coreutils, procfs and a private
memory-backed `/dev/shm`. Reserve `127.0.0.1:3000` without forwarding.
Use a clean shell without `OPENMSP_*` settings. Set `volume` to the
canonical absolute path of a private local volume with at least 64 MiB free.

[Stage and verify one build](deployment/native.md#stage-on-the-build-host).
Set `STAGE` to its canonical absolute directory. Use the trusted build
record for the full source commit `REVISION`, executable SHA-256 `EXE_SHA`
and SHA-256 of `SHA256SUMS` in `MANIFEST_SHA`. From the reviewed checkout
root, copy both scripts to a fresh directory.

```bash
set +x
set -euo pipefail
umask 077
run=$(mktemp -d "${volume:?select the lab volume}/issuer.XXXXXXXX")
printf 'Private run %s\n' "$run"
mkdir "$run/desk"
install -m 0400 evidence/private-install/{issuer,rehearse}.py "$run/"
python3 -I -B "$run/issuer.py" "$run/desk" \
  --stage "${STAGE:?}" "${REVISION:?}" "${EXE_SHA:?}" "${MANIFEST_SHA:?}"
```

1. Acme revokes the original grant, enrolls the same responder with a new
   issuer and subject, then retains the new grant. West retains its own
   grant. The driver records the verified checkpoint in `desk/checkpoint`
   before copying. A closed backup and a separate restored copy must both
   verify against it.
2. Expect both active grants and all three review decisions in the
   restored desk. The check compares the full policies and review records,
   including grant IDs, reviewer, reason, times and next review dates.
3. A fresh company sign-in must show the new issuer, subject and factor
   alongside Acme's original `INC-1`. The driver checks the installed
   workspace over loopback. The original, backup and restored database
   must still match byte for byte.

Stop on any mismatch. Preserve the run directory and the separate keys
named by `desk/key-directory` before reboot. Check the build, saved
checkpoint and review history. If the checkpoint is missing, hold the
copy and repeat in a fresh directory. Never derive the expected checkpoint
from the copy under review. After reviewing the results, dispose of the
lab and temporary keys privately.

## Tested combinations

For the [interoperability trial](https://github.com/martinthommesen/Bloody-OpenMSP/issues/623), these are separate results, not an end-to-end qualification. The local build used the v25 store, Blood 0.0.23 and OpenSSL 3.5.10 on Ubuntu 24.04.5 LTS x86-64.

| Connection | Mode and result | Evidence and limits |
| --- | --- | --- |
| Google Chrome 159.0.8154.112 to OpenMSP `serve` | Real browser, local SQLite, trusted loopback HTTP, session cookie: passed | Account menu, case, note, exact retry, revocation and browser history below. No remote transport tested. |
| Offline `desk-id` fixture to OpenMSP | Simulated provider in the same process, no network: passed | Security key claim in Chrome; both factor policies, invalid evidence and scoped decisions in [Blood](verification/workspace.md#company-sign-in-and-recurring-reviews). No real factors, provider signatures or discovery. |
| Remote provider, browser redirect or token exchange | Disabled | No qualified identity peer. The [gateway](transport.md) requires verified TLS 1.3, ML-KEM-1024, ML-DSA-87 and AES-256-GCM without fallback. It does not accept this fixture. Ordinary HTTPS is insufficient. |
| Monitoring input and service desk delivery | Simulated peers pass in the [interoperability record](interoperability.md#compatibility-record); real peers open | Separate approved versions, real installations, delivery reconciliation and operator acceptance remain open in the trial. |

Run `blood test tests/company_sign_in tests/state/company_sign_in.blood --engine native` for the [reproducible exercise](../tests/company_sign_in/workspace.blood) and finite model. Provision Acme and West with `shared@example.invalid` and a Responders group in each. Use `desk-id` subjects `id-73` and `id-74` respectively, with each company's own audience. Grant only Acme. To repeat the browser checks, use four separate Acme profiles so that one refusal cannot clear another probe's session. Leave one ticket open, save and repeat the exact note submission in the second profile, navigate from the ticket to the queue in the third, and keep the fourth ready for a new queue request. After the administrator's revoke POST returns 303, start the four checks together.

At **2027-01-01 03:36:35 UTC**, refresh returned 403 after 61.3 ms, the identical saved POST after 52.1 ms, Back after 68.2 ms and the next queue request after 56.1 ms. Back made a fresh request and displayed neither the case nor the note. These elapsed times run from observing the administrator's 303 response to completion of each check, not from the button click or a measured invalidation event. They are one observation, not a latency guarantee. Before revocation the retry returned 303. The timeline still contained exactly one note afterward, and fresh Acme and West sign-ins were refused.
