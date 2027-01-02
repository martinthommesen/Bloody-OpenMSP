# Qualify a Blood upgrade against portable business examples

[Installation](../toolchain.md) · [Native gates](../development.md#build-and-test) · [Qualification issue](https://github.com/martinthommesen/Bloody-OpenMSP/issues/632)

**Repo-side qualification kit; independent rehearsal pending.** This guide, its portable fixtures and its scripts let a second engineer decide whether a Blood toolchain change preserves business behavior. They are **not independent approval or a support commitment**. A genuinely independent engineer must still perform the clean rehearsal and record their own decision. Named component owners and separate operator acceptance are also pending. OpenMSP and Blood are experimental; use synthetic data and disposable stores only.

## What is qualified

The comparison covers two portable business examples:

- **Incident edit with a lost reply.** One authorized staff resolution is committed after the caller discards the reply, another tenant resolves separately, both exact requests are replayed after 60 seconds, and five conflicting or foreign attempts are refused. The portable input and answer key are in [incident_lost_reply_v1.json](../../tests/qualification/fixtures/incident_lost_reply_v1.json). The native gate is [v25.blood](../../tests/incident_storage/v25.blood); the portable output gate is [portable.blood](../../tests/qualification/portable.blood).
- **Shared carrier outage.** Four sites share one April 2027 circuit failure. Separate operator and witness reports, missing evidence, a shared causal source, an eligible maintenance notice, a changed witness end, separate customer credit and supplier claim proposals, and same-key retries are compared against the [existing carrier answer key](decision-carrier-answers.md). The portable expected values are in [carrier_outage_v1.json](../../tests/qualification/fixtures/carrier_outage_v1.json), which references the [carrier fixtures](../../tests/decisions/carrier/fixtures) pinned for issue 622. The native gates remain [the carrier tests](../../tests/decisions/carrier) and the period evidence models.

The comparison checks identities, authorization, clocks, evidence, notices, balances and retry outcomes. It compares only business values. It rejects storage layout, ciphertext, database pages, generated identifiers and other non-business fields as unexpected observations. It never opens a Blood store.

## Baseline and build inputs

The current repository baseline is pinned to Blood **0.0.23** in both manifests. Record the exact candidate revision, compiler, locks, manifests and host tools in the independent record before building.

| Input | Recorded baseline |
| --- | --- |
| Blood compiler | `0.0.23` |
| Upstream Blood revision | `f3fc22cb0beab5bef698feaf274a7d472deb61af` |
| Linux x86-64 archive SHA-256 | `22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a` |
| macOS arm64 archive SHA-256 | `f211878a859e2c230a952092a10b07979783afc18d68ab321f4ea927c3e34355` |
| Windows x64 archive SHA-256 | `5db3eb5c56217271f373b0000e5e6f8943a2eb22bf043af9d9da8aa95a2869dc` |
| Pinned installer SHA-256 | `efcfc001edd1fe2ca77705a0efbed7b780ce7efc7516ed6d64ec13699e1c6fc3` |
| `package.lock` SHA-256 | `7066401bca3babeef471f956a222b2c72b20874aaac3a1ce7e2916a280fa30eb` |
| `.agents/skills/package.lock` SHA-256 | `62e91113f5db9eea7c02bab73a55c293073a0fbfc06a921ea36ec06e47ae1945` |
| `package.blood` SHA-256 | `fa4c78bac1bb75c2445f9fda36e5b19ce3003d82819e9c0762082bf91de2fb85` |
| `.agents/skills/package.blood` SHA-256 | `c5b12503e7b3cbdd225ea3e337c3a7e4de3ce950ff15cddf3650e93cf1cc2123` |
| `blood-dev` | `0.4.0` |
| Blood Web revision | `328759dad33720f41270fd8295c7d2e09df8872e` |

Build inputs are the checkout revision, both package manifests, both lock files, the source tree, and the selected host tools and libraries. Use a fresh private package cache, build cache and synthetic store for each side. Clear `BLOOD_TOOLCHAIN`, `BLOOD_STD_STORE`, `BLOOD_DB`, `BLOOD_OBJ_CACHE`, `OPENMSP_DB` and `OPENMSP_SECRET` before building; set `BLOOD_TOOLCHAIN_AUTO=0`. Never reuse one side's store, key or executable with the other side.

| Host | Prerequisites | Status |
| --- | --- | --- |
| Linux x86-64 | x86-64-v3 CPU, glibc 2.27+, Clang 16+, threaded OpenSSL 3.5+ in the 3.x series with development headers and CLI, libpq 17 or 18 development files, Git, `shasum`, curl 8.4+, GNU coreutils, findutils, gzip and tar | CI-qualified contributor host; deployment still needs separate operator acceptance |
| macOS 15+ on Apple Silicon | Native arm64 shell, Xcode Command Line Tools with Clang 16+, Homebrew `openssl@3`, Git and `shasum` | CI-qualified contributor host; no Intel Mac or native Windows on Arm result |
| Windows x64 | Windows 10 or 11 x64, PowerShell 7.4+, LLVM 16+, Visual Studio C++ Build Tools, Windows SDK, x64 static OpenSSL libraries for the dynamic C runtime (MD) and Git | Experimental upstream Blood support |

The candidate is whatever revision and compiler release is under review. Open [PR 750](https://github.com/martinthommesen/Bloody-OpenMSP/pull/750) proposes Blood 0.0.30 and reports an automated author-run rehearsal in which both 0.0.23 and 0.0.30 matched the expected rows above. It is not merged, not independently repeated and not a support commitment. Do not copy its counts or observations into an independent record without running the procedure below.

## Portable business examples

The expected values below come from the portable fixtures. The baseline and candidate columns are intentionally **pending independent rehearsal**; fill them from the independent engineer's run records and the comparator's side-by-side output. The [synthetic rehearsal script](../../evidence/blood-upgrade/qualify.py) demonstrates how the table is produced, but it is not a Blood build.

| Observation | Expected answer key | Baseline 0.0.23 (independent) | Candidate (independent) |
| --- | --- | --- | --- |
| Incident identity, state, version and stopped clock | `acme` incident, `RESOLVED`, version 2, resolved at `2027-01-15T08:00:07Z`, 7 active seconds, clock stopped | Pending | Pending |
| Incident timeline and visibility | 1 timeline entry, `PUBLIC_REQUESTER`, journal delta `timeline`, `work_item`, `delivery` | Pending | Pending |
| Incident deliveries after a lost reply | 2 total, 1 original creation delivery retained, 1 pending resolution delivery, 0 resolution attempts, event identity matches | Pending | Pending |
| Incident retries and receipts | Both tenants' replies identical on replay, 1 receipt before the west edit and 2 after both retries | Pending | Pending |
| Incident authorization refusals | Premature close, stale version, changed request and other operator all 409; cross-tenant write 403 | Pending | Pending |
| Carrier warehouse | 100.0000% availability, target met, 0 customer credit, separate £35 supplier claim `PROPOSED` | Pending | Pending |
| Carrier store baseline | 99.8611% availability from 60 of 43,200 minutes, target missed, £100 customer credit `PROPOSED` | Pending | Pending |
| Carrier eligible notice | 99.9074% availability from 40 of 43,180 minutes, target met, £0 credit, `CLOSED_NO_REMEDY` | Pending | Pending |
| Carrier missing and shared evidence | Clinic `MISSING_BOTH` and depot `NOT_INDEPENDENT`, both `UNRESOLVED`, no finding or credit | Pending | Pending |
| Carrier changed witness | Store `CONTRADICTORY` and `UNRESOLVED`, only store mismatch flagged, no store credit, 0 bills | Pending | Pending |
| Carrier retries and balances | One supplier claim and one customer credit across same-key retries, separate proposals never netted, 0 issued bills, 0 authorized exports, 0 settled | Pending | Pending |

## Independent qualification procedure

This procedure must be performed by a second engineer who is independent of the implementation author, on two clean checkouts, without help from the author. Use [safe external review](../../CONTRIBUTING.md#review-external-changes-safely) for contributed work. Record every command, exit code, manual fix and unreproducible step in [independent_record_template_v1.json](../../tests/qualification/fixtures/independent_record_template_v1.json).

1. **Prepare two clean checkouts and record inputs.** Check out the baseline and candidate revisions in separate worktrees. In each fresh shell record the commit, compiler, lock and manifest digests, host OS/CPU/compiler/OpenSSL/libpq versions, and confirm the two stores and caches are separate. Follow each revision's [host setup](../development.md).

```sh
git rev-parse HEAD
blood --version
sha256sum package.lock .agents/skills/package.lock package.blood .agents/skills/package.blood
```

2. **Build and run the native gates on each side.** Use fresh private caches outside both checkouts and record lock digests before and after package fetch. Stop on any lock drift, failed build, missing executable or incomplete native receipt.

```sh
blood pkg fetch
(cd .agents/skills && blood pkg fetch)
sha256sum package.lock .agents/skills/package.lock > locks-after.sha256
blood run .agents/skills/check.blood
blood test tests/qualification/portable.blood tests/decisions/carrier/reopen.blood --engine native --show-output 2>&1 | tee portable-outcomes.log
sha256sum package.lock .agents/skills/package.lock openmsp > build.sha256
```

Keep the native gates in the procedure. Also run the focused incident and carrier gates and record their receipts:

```sh
blood test tests/incident_storage tests/state/incident_storage.blood --engine native
blood test tests/decisions/carrier tests/decisions/period/comparison.blood tests/state/topology/shared.blood tests/state/decisions/period/evidence.blood --engine native
```

The portable run must print exactly one `OPENMSP_INCIDENT`, one `OPENMSP_CARRIER` and one `OPENMSP_CARRIER_CHANGED` line. Keep the baseline log as `baseline-outcomes.log` and the candidate log as `candidate-outcomes.log` outside both checkouts. Extract the business observations with the language-independent helper:

```sh
python3 -I -B evidence/blood-upgrade/qualify.py extract --log portable-outcomes.log --out outcomes.json
```

3. **Compare expected, baseline and candidate side by side.** Build a run record for each side with revision, compiler, host, lock digests, build exit, executable SHA-256, native gate receipts and extracted outcomes. A record has this shape; fill every placeholder from the independent run and never copy expected values into it:

```json
{
  "schema": "openmsp.blood-upgrade.run.v1",
  "role": "candidate",
  "revision": "0000000000000000000000000000000000000000",
  "compiler": "0.0.23",
  "host": {"os": "Linux", "architecture": "x86_64"},
  "locks_before": {"package.lock": "0000000000000000000000000000000000000000000000000000000000000000", ".agents/skills/package.lock": "0000000000000000000000000000000000000000000000000000000000000000"},
  "locks_after": {"package.lock": "0000000000000000000000000000000000000000000000000000000000000000", ".agents/skills/package.lock": "0000000000000000000000000000000000000000000000000000000000000000"},
  "build": {"command": "blood build --dev -o openmsp", "exit": 0, "executable_sha256": "0000000000000000000000000000000000000000000000000000000000000000"},
  "native_gates": {"commands": [{"name": "full-check", "exit": 0, "receipt": "ok picked=1 executed=1 passed=1 cached=0 skipped=0 refused=0"}]},
  "outcomes": {"incident": {}, "carrier": {}, "carrier_changed": {}}
}
```

The synthetic records in the [qualification tests](../../evidence/blood-upgrade/test_qualify.py) show a complete accepted record. Run the gate on the two records:

```sh
python3 -I -B evidence/blood-upgrade/qualify.py validate
python3 -I -B evidence/blood-upgrade/qualify.py compare --baseline baseline-outcomes.log --candidate candidate-outcomes.log
python3 -I -B evidence/blood-upgrade/qualify.py evaluate --baseline-record baseline.json --candidate-record candidate.json
```

`compare` prints the expected, baseline and candidate values side by side and exits 1 on any difference. `evaluate` refuses promotion with exit 2 on a failed build, missing executable, lock drift, incomplete native gate or missing observation; it exits 1 on an outcome mismatch and 0 only as **promotion-eligible**, never as approval. Record the output and the independent engineer's decision.

4. **Exercise an intentional outcome mismatch.** In a disposable copy of the candidate checkout only, change `expected.delivery_count` in `tests/qualification/fixtures/incident_lost_reply_v1.json` from `2` to `3`. Run the focused portable test. Require exit 1 with `incident.delivery_count: expected 3, observed 2`; a different failure or no executed test is not this control. The comparator also flags the same difference when given a disposable expected copy with `--expected-file incident=disposable.json`.

```sh
blood test tests/qualification/portable.blood -k 'portable incident lost reply' --engine native --show-output
```

5. **Exercise a failed candidate build.** In a second disposable candidate copy, make one manifest change that must be refused. For a Blood 0.0.30 candidate, remove only `source: .Blood,` from the `http` to `schedule` grant in `package.blood`; the build must exit 2 with `Grant needs a field 'source'` and leave no executable. For a candidate with different manifest syntax, break one required manifest field in the disposable copy and record the exact refusal. Never run a leftover binary as evidence of a successful build.

```sh
blood build --dev -o openmsp
test ! -e openmsp
```

6. **Reject promotion and return to the verified baseline.** Stop on a failed build, lock drift, missing observation, unexpected difference or incomplete native gate. Stop candidate processes and leave the candidate store untouched; do not reset, downgrade or open it with the baseline build. Return to the unchanged baseline checkout, compiler, locks and executable, verify their digests, then exercise fresh synthetic stores and repeat the baseline comparison.

```sh
blood --version
sha256sum --check build.sha256
blood test tests/qualification/portable.blood tests/decisions/carrier/reopen.blood --engine native --show-output 2>&1 | tee recovery-outcomes.log
python3 -I -B evidence/blood-upgrade/qualify.py compare --baseline baseline-outcomes.log --candidate recovery-outcomes.log
blood run .agents/skills/guide-setup/try_store.blood
```

The synthetic rehearsal script exercises the same refusal and baseline-return rules without a compiler or store. It must report `rehearsal-passed` and label itself synthetic:

```sh
python3 -I -B evidence/blood-upgrade/qualify.py rehearse
python3 -I -B evidence/blood-upgrade/test_qualify.py
```

## Component owners and decisions

The machine-readable decision record is [component_decisions_v1.json](../../tests/qualification/fixtures/component_decisions_v1.json). Roles are responsibilities, not named commitments; assign a named person to each role before support. The decision policy defines three outcomes: **keep the pin** while clean gates and portable examples pass; **isolate behind an existing contract** so a replacement can be qualified without changing domain or workspace behavior; **qualify a replacement** only after the same examples, gates, refusal controls and rollback rehearsal pass for the exact revision.

| Component | Owner role (named owner pending) | Upstream support | Decision for this trial |
| --- | --- | --- | --- |
| Blood compiler, runtime, standard library and workflow tools | Build maintainer | Pre-alpha; minimal issue reports, no outside PRs, no pre-1.0 compatibility guarantee | Keep pin; keep compiler and locks together |
| BSQLite behind `adapters/database/open.blood` | Storage maintainer | Pre-alpha package shipped with Blood; application owns store compatibility | Keep pin; keep writes behind the transaction adapter |
| Blood HTTP, listeners and socket codec | Transport maintainer | Pinned package still requires `.Process`; issue 615 open | Isolate behind the gateway/socket contract |
| Native OpenSSL peer verification and record protection | Transport and security maintainer | OpenSSL 3.5+ release and support policy; native Blood cryptography unaudited | Keep pin; keep OpenSSL peer verification |
| Test-only `verify` dependency | Verification maintainer | Pre-alpha package; locks mark `test_only` | Keep pin; production builds must omit it |
| Blood Web rendering dependency | Workspace maintainer | Experimental upstream; pinned git revision | Isolate behind the workspace response contract |
| libpq and optional PostgreSQL comparison | Storage maintainer | PostgreSQL 17/18 client support windows; default store remains SQLite | Keep pin; keep comparison optional and separate |
| Clang/LLVM host compiler | Build maintainer | LLVM upstream bug reports; host distributions own packaging | Keep pin; update host minimum only after native gates pass |

One upgrade rehearsal is required before any support commitment. The repository-side synthetic rehearsal and the automated author observations in open PR 750 do not replace a second engineer's clean baseline and candidate run. Record the independent engineer's name, host, exact commits, hashes, manual fixes, unreproducible steps, both refusal results and decision using [independent_record_template_v1.json](../../tests/qualification/fixtures/independent_record_template_v1.json), then record [operator acceptance](../../CONTRIBUTING.md#review-a-release-candidate) separately. Until both exist, treat the combination as experimental and keep the pin.

## Native gates and untested behavior

The native Blood gates remain authoritative and are not replaced by this comparison. The portable fixtures and comparator leave the following untested:

- Real carrier networks, probes, circuits, notification receivers, billing exports, payments and settlements.
- Power loss during commit, concurrent writers, live PostgreSQL failover, deployed upgrades and installed-host recovery.
- Storage layout, ciphertext, database pages, generated identifiers and other implementation details.
- Months, policies, targets, prices, credit rules or sites other than the synthetic April 2027 carrier fixture and January 2027 incident fixture.
- UI rendering, browser behavior, external integrations and native Blood cryptography; OpenSSL peer verification remains the transport boundary.
- Other host targets, compilers, OpenSSL or libpq versions outside the recorded host matrix.
- Independent source custody and operator acceptance.

Run the fixture validation and comparison tests from the checkout root with Python 3.9 or later. They need no third-party packages and open no store:

```sh
python3 -I -B evidence/blood-upgrade/qualify.py validate
python3 -I -B evidence/blood-upgrade/qualify.py rehearse
python3 -I -B evidence/blood-upgrade/test_qualify.py
```

Record the exact tested tree, platform, executed and cached passes, skips and refusals for each native run. See [what CI verifies](../development.md#what-ci-verifies) and [dependency and restart checks](dependencies.md) for the wider proof scope.
