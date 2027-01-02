# Compare a Blood upgrade before switching

[Installation](../toolchain.md) · [Native gates](../development.md#build-and-test) · [Qualification issue](https://github.com/martinthommesen/Bloody-OpenMSP/issues/632)

The 0.0.23 and 0.0.30 Linux builds returned the same three business records. This was an automated rehearsal, **not independent approval or a support commitment**. A second engineer must repeat it without the author's help and record their own decision. Keep the old checkout, compiler, locks and matching store together. Never open one build's store with the other.

## Read the inputs before running either build

- **Lost reply.** Start with the [JSON request and answer key](../../tests/incident_storage/fixtures/lost_reply_v1.json). Create one ticket, resolution policy and subscription per tenant. Use each generated ticket ID only within its tenant. The `acme` operator `responder` resolves version 1 seven seconds after opening; discard the first reply. Resolve `west` separately with its own operator and key. After another 60 seconds replay both exact requests. Try a premature close before resolution, then a stale version with a new key, changed reason with the original key, the `relief` operator and an `acme` operator writing `west`. [The adapter test](../../tests/incident_storage/v25.blood) reopens SQLite per command on a simulated disk and clock and checks the original delivery and the new event's identity.
- **Shared outage.** Use the [network, contract, operator and witness streams and independent arithmetic](decision-carrier-answers.md). On 14 April 2027 the circuit fails from 10:00 to 11:00 UTC. Separate buyers and a resolver review evidence against a 99.9% target. Compare the 20-minute eligible notice with an equal window outside the loss. Repeat the supplier claim with its original key. Finally move only the store witness end to 11:01. [The comparison](decision-carrier.md) checks decisions after reopening a temporary SQLite database, plus separate notice, visibility and deadline cases.

| Observation | Expected | 0.0.23 | 0.0.30 |
| --- | --- | --- | --- |
| Ticket state, version, stopped clock | RESOLVED, 2, 7 s | RESOLVED, 2, 7 s | RESOLVED, 2, 7 s |
| Requester timeline, creation + pending resolution deliveries | 1, 1 + 1 | 1, 1 + 1 | 1, 1 + 1 |
| Saved replies, total receipts after both retries | Both identical, 2 | Both identical, 2 | Both identical, 2 |
| Premature, stale, changed, other actor; foreign | 409 × 4; 403 | 409 × 4; 403 | 409 × 4; 403 |
| Warehouse availability; separate supplier proposal | 100.0000%; £35 | 100.0000%; £35 | 100.0000%; £35 |
| Store, all 60 of 43,200 minutes counted | 99.8611%; £100 | 99.8611%; £100 | 99.8611%; £100 |
| Eligible notice, 40 of 43,180 minutes counted | 99.9074%; £0 | 99.9074%; £0 | 99.9074%; £0 |
| Clinic missing both reports; depot sharing one source | Both unresolved | Both unresolved | Both unresolved |
| Changed witness | Only store mismatches; no store credit | Only store; £0 | Only store; £0 |
| Supplier retry; issued bills | One claim; 0 | One claim; 0 | One claim; 0 |

The £100 customer credit and £35 supplier claim are separate **proposals**, never netted. A later notice revision clears the prior selection and pending credit. The native tests also reject buyer self-resolution, a stale report and reuse of claim evidence. The printed records summarize the reopened cases, not every assertion. No real carrier, notification receiver, billing export, payment, power loss, live PostgreSQL server or deployed upgrade is exercised by these examples.

## Reproduce on two clean checkouts

Use the [0.0.23 baseline](https://github.com/martinthommesen/Bloody-OpenMSP/commit/2e3fcebda3ae50e2e0060d3da9ee78bd8f508107) and [0.0.30 migration](https://github.com/martinthommesen/Bloody-OpenMSP/commit/a648a8c8349d38eac017bdae8abbc7a2e6da5251). Both include the [same fixtures](https://github.com/martinthommesen/Bloody-OpenMSP/commit/fdaa708158be829c04ff5f7e3f952dd131726b81), the [impact fixture fix](https://github.com/martinthommesen/Bloody-OpenMSP/pull/693) and [test-only verification dependencies](dependencies.md). Before that fixture fix, both compilers rejected `Partition {}` because its required `lookups` field was missing.

The counts and method comparison below apply to **that pair**, not later `main`. Both predate [indexed execution traces](../store-formats.md#check-an-existing-installation). The same v25 label does not make a later store readable by either build. Repeat the checks with a separate, fresh store for the revision actually under review.

Use [safe external review](../../CONTRIBUTING.md#review-external-changes-safely) for contributed work. For trusted code, use separate fresh worktrees and follow **each revision's** [host setup](../development.md) in a new shell. The three contributor targets are Linux x86-64, Apple Silicon macOS and x64 Windows (experimental upstream); a pass on one does not qualify another.

The rehearsal used Ubuntu 24.04 x86-64, glibc 2.39, Clang 18.1.3, threaded OpenSSL 3.5.10 and libpq 18.7. A private Clang wrapper supplied the native library search paths and runtime paths. Both used `blood-dev 0.4.0`, development builds and the same [Blood Web revision](https://github.com/anomalyco/blood-web/tree/328759dad33720f41270fd8295c7d2e09df8872e).

The migration required source-qualified grants, target-specific FFI links, `.Random` for BSQLite, an explicit TLS provider for HTTP socket calls and copies of borrowed fields. The application still [authenticates peers with OpenSSL](../transport.md#dependencies). The [0.0.23 WAL writer](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/pkg/bsqlite/storage/wal_write.blood#L686) flushed macOS commits even when the reported default was `1`. With 0.0.30 that default defers the flush. The Linux regression forced `NORMAL` and observed `1` instead of `2` until the adapter explicitly requested `FULL`.

The intermediate 0.0.29 suite passed its tests but failed the coverage check. Like that release, [0.0.30](https://github.com/anomalyco/blood/blob/v0.0.30/compiler/drive/test_run/replay.blood#L1324-L1335) no longer assigns an engine during `--list`. The [gate](../../.agents/skills/suite.blood) now requires that unexecuted inventory and verifies every required ID and name against completed **native** observations in the same revision's workspace run. A successful test count alone is insufficient.

After `verify` moved to `test_deps`, clean resolution succeeded but `blood check` rejected 48 contributor model definitions in 17 files outside the inferred test paths. An explicit [test batch](../../.agents/skills/package.blood) keeps those proofs and their helpers out of the production build without giving it access to `verify`. The [directory trial test](../../.agents/skills/guide-setup/postgres_directory_test.blood) moved into that batch with its existing `trial()` fixture. On Apple Silicon, [0.0.30 also raises the compiler minimum](../development.md#macos) to Apple Clang 17 or upstream Clang 18.

| Input | Baseline | Candidate |
| --- | --- | --- |
| Release and upstream revision | [0.0.23](https://github.com/anomalyco/blood/tree/f3fc22cb0beab5bef698feaf274a7d472deb61af) | [0.0.30](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) |
| Linux compiler / standard store vintage | `304e45c1` / `ce5d0f30` | `b47e811c` / `0a10e4f8` |
| Application lock SHA-256 | `7066401bca3babeef471f956a222b2c72b20874aaac3a1ce7e2916a280fa30eb` | `0925c41b6372b9b6ba46efa29d8942944560426a3b4dac691bb158cbae814bb8` |
| Contributor lock SHA-256 | `62e91113f5db9eea7c02bab73a55c293073a0fbfc06a921ea36ec06e47ae1945` | `04b6801dd5b62bac129bb5afac177845dc746cb22530273b95088033ab3e5233` |
| Uncached application passes (required native subset) | 2,707 (781) | 2,708 (782), including the new WAL regression |
| Native contributor passes | 149 | 150, including the new arm64 compiler check |
| Incident / carrier passes | 4 / 11 | 4 / 11 |

No tests were skipped or refused on Linux. Both builds returned the same 481 CLI methods. Start in each clean checkout root. Run this Linux Bash block once per side, keeping both shells open and recording the printed directories. The old compiler refused `--frozen` on an empty package cache before it could verify the official workspace. Fetch first, reject any change to the checked-in locks, then verify frozen resolution. Use an absolute scratch directory outside both checkouts. Allow several GiB per build.

```bash
set -euo pipefail
umask 077
unset BLOOD_TOOLCHAIN BLOOD_STD_STORE BLOOD_DB BLOOD_OBJ_CACHE OPENMSP_DB OPENMSP_SECRET
export BLOOD_TOOLCHAIN_AUTO=0 BLOOD_NO_VERDICT_CACHE=1 BLOOD_JOBS=3
test -z "$(git status --porcelain)" && test ! -e openmsp || exit 1
record=$(mktemp -d "${TMPDIR:-/tmp}/openmsp-qualification.XXXXXXXX")
printf 'Results: %s\n' "$record"
export BLOOD_PKG_CACHE="$record/packages" BLOOD_CACHE_DIR="$record/cache"
mkdir "$BLOOD_PKG_CACHE" "$BLOOD_CACHE_DIR"
git rev-parse HEAD
blood --version | tee "$record/blood-version"
sha256sum package.lock .agents/skills/package.lock
blood pkg fetch
(cd .agents/skills && blood pkg fetch)
git diff --exit-code HEAD -- package.lock .agents/skills/package.lock
blood pkg fetch --frozen
(cd .agents/skills && blood pkg fetch --frozen)
blood run .agents/skills/guide-setup/doctor.blood
blood run .agents/skills/check.blood
env -i ./openmsp methods --json > "$record/methods.json"
sha256sum package.lock .agents/skills/package.lock openmsp > "$record/build.sha256"
compare_examples() {
  local out=$1 marker
  blood test tests/incident_storage tests/state/incident_storage.blood --engine native --show-output 2>&1 | tee "$out/incident"
  blood test tests/decisions/carrier tests/decisions/period/comparison.blood tests/state/topology/shared.blood tests/state/decisions/period/evidence.blood --engine native --show-output 2>&1 | tee "$out/carrier"
  grep -Fx 'ok listed=0 picked=4 executed=4 passed=4 failed=0 skipped=0 refused=0' "$out/incident"
  grep -Fx 'ok listed=0 picked=11 executed=11 passed=11 failed=0 skipped=0 refused=0' "$out/carrier"
  grep -hE '^OPENMSP_(INCIDENT|CARRIER|CARRIER_CHANGED) ' "$out/incident" "$out/carrier" | LC_ALL=C sort > "$out/outcomes"
  for marker in INCIDENT CARRIER CARRIER_CHANGED; do
    test "$(grep -c "^OPENMSP_$marker " "$out/outcomes")" = 1
  done
  sha256sum "$out/outcomes"
}
compare_examples "$record"
git diff --exit-code HEAD -- package.lock .agents/skills/package.lock
```

Set `base` and `candidate` to the two result directories. `diff -u "$base/outcomes" "$candidate/outcomes"` and `diff -u "$base/methods.json" "$candidate/methods.json"` must be empty. Each outcome line is a label, a space and a JSON object with stable business fields. Compare both with the keys above, not just each other. The sorted Linux records had SHA-256 `4076ff3bd9919e546a66b44339c554b511fa5f761f41141a097bda08bfe7a96d`. Do not compare ciphertext, database pages or generated IDs. The [incident](../../tests/state/incident_storage.blood), [shared path](../../tests/state/topology/shared.blood) and [period evidence](../../tests/state/decisions/period/evidence.blood) models separately require exhaustive `Proved` over 4/20, 512/8,704 and 1,210/33,880 states/edges.

## Reject a bad candidate

Use two more **disposable candidate checkouts**, neither containing a prior binary. Keep the original answer keys and both result directories outside them.

1. Change only `expected.delivery_count` in the copied incident JSON from `2` to `3`. Run `BLOOD_NO_VERDICT_CACHE=1 blood test tests/incident_storage/v25.blood -k 'a keyed incident resolution' --engine native --show-output`. The rehearsal exited 1 with `incident.delivery_count: expected 3, observed 2`. A different failure or no executed test is not this control.
2. In the other copy remove only `source: .Blood,` from the `http` → `schedule` grant in [package.blood](../../package.blood). Run `blood build --dev -o openmsp`. The rehearsal exited 2 with `Grant needs a field 'source'` and produced no executable. Never run a leftover binary as evidence of a successful build.
3. Refuse promotion for a failed build, lock drift, missing observation, unexpected difference or incomplete native suite. Stop candidate processes. Return to the unchanged **baseline** shell and checkout. Recheck the compiler, locks and original binary, then exercise fresh synthetic stores. Do not reset, downgrade or copy a candidate store over the baseline.

```bash
blood --version | diff -u "$record/blood-version" -
sha256sum --check "$record/build.sha256"
recovery=$(mktemp -d "$record/recovery.XXXXXXXX")
compare_examples "$recovery"
diff -u "$record/outcomes" "$recovery/outcomes"
blood run .agents/skills/guide-setup/try_store.blood
```

After both refusals the baseline binary and locks matched their original digests. All 4 incident and 11 carrier checks passed again with identical records. The CLI found one `INC-1` after replay and reopen, verified the audit chain, retained four items and three links, and restored the same Oslo calendar and snapshot from a closed copy.

As a separate [process restart check](dependencies.md#restart-the-server), run `python3 evidence/monitor-restart/check.py` from each built checkout. On both builds three successive loopback processes preserved the alarm streak, the exact push retry and the single-use poll lease. This tests completed commands, not interruption during commit.

## Recheck later integrations

The [incident workload meter](../../tests/incident_latency/instrument.blood) must follow BSQLite's [main file open mode](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/bsqlite/storage/snapshot_guard.blood#L361-L368). With 0.0.30, watching `ReadWrite` missed every handle and the server returned no timing headers. Watching `ReadWriteNoFollow` restored the queue, detail and reply measurements without changing the [HTTP assertions](../../tests/incident_latency/fixture.blood). The [published latency results](../incident-latency.md) describe their original build, not this compiler.

The [PostgreSQL incident drill](record-incident.md#run-the-drill) refused its own private directory before the first live observation. Blood 0.0.30 [writes the PID and nonce in lowercase base 36](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/std/test/temp_dir.blood#L90-L113), not decimal. The [selector](../../tests/postgres/incident_evidence.blood) still requires `/tmp/.openmsp-pg.blood-tmp-` followed by exactly two canonical positive fields within their integer bounds. Run trials serially and require exactly one uncached native pass in each phase, fresh and reopened.

## Decide who can support the pin

These are responsibilities, not promises from named maintainers. Assign a person to each role before support. Blood is [pre-alpha](https://github.com/anomalyco/blood/blob/v0.0.30/CONTRIBUTING.md): upstream accepts minimal issue reports, not outside PRs, and gives no pre-1.0 compatibility guarantee. Use [private reporting](../../SECURITY.md#reporting) for sensitive findings.

| Decision owner | Dependency and boundary | Decision for this trial |
| --- | --- | --- |
| Build maintainer | Blood compiler, runtime, standard library, workflow tools and [Clang](https://llvm.org/docs/HowToSubmitABug.html) | Pin compiler and locks together. If a clean native gate cannot be reproduced, keep the last qualified build. |
| Storage maintainer | BSQLite behind the [transaction adapter](../../adapters/database/open.blood); [libpq support](https://www.postgresql.org/support/) for the [PostgreSQL comparison](postgres.md) | Keep SQLite. Explicit `synchronous=FULL` preserves the prior per-commit WAL flush despite the [macOS flush change](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/bsqlite/storage/wal_write.blood#L673-L676). [The regression](../../tests/database_snapshot.blood) checks the setting, not physical durability. Qualify a replacement separately against command, audit, receipt and recovery behavior before any switch. |
| Transport and security maintainers | Blood HTTP, [native OpenSSL](https://openssl-library.org/policies/releasestrat/) and stored-record protection | Keep [OpenSSL peer verification](../transport.md). The [HTTP manifest](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/http/package.blood#L8) still requires process authority ([#615](https://github.com/martinthommesen/Bloody-OpenMSP/issues/615)). Isolate any replacement behind the socket adapter. Upstream calls [native Blood cryptography unaudited](https://github.com/anomalyco/blood/blob/v0.0.30/README.md#cryptography-and-tls); this test does not qualify it for production. |
| Verification and workspace maintainers | `verify`, guide checks and [experimental Blood Web](https://github.com/anomalyco/blood-web/blob/328759dad33720f41270fd8295c7d2e09df8872e/README.md) | Keep the native proofs and locked rendering dependency. Lost proof coverage or a changed requester outcome blocks promotion; compare any replacement against the same cases. |

Record the independent engineer's name, host, exact commits, hashes, fixes, unavailable steps, both refusal results and decision. Record [operator acceptance](../../CONTRIBUTING.md#review-a-release-candidate) separately. Until both exist, treat this combination as [experimental](../release-continuity.md).
