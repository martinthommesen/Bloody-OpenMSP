# Check release evidence before installation

Use the **separate verifier** to inspect a Linux x86-64 evaluation bundle without executing anything from it. Check the installed directory again before switching to it. The verifier neither installs nor starts OpenMSP. No supported release, production signer, key custody, independent assessment or [SLSA level](https://slsa.dev/spec/v1.2/build-track-basics) is claimed.

## Establish trust separately

Use an unprivileged account on an offline host with a trusted clock and a private, stable local filesystem. Obtain the verifier and OpenSSL 3.5+ with ML-DSA-87 independently of the candidate. Use a trusted absolute `PATH` with no working, candidate or writable shared directories; the verifier resolves `openssl` there and runs it with a clean environment. Do not run a downloaded verifier from the release. To build one from a separately reviewed checkout with the [pinned compiler](../development.md) and cached packages:

```sh
cd .agents/skills
blood pkg fetch --offline
blood build release_evidence.main --release -o /absolute/private/path/release-evidence
```

Transfer a separate private **trust directory** via an authenticated administrative channel. Never derive expected values from the candidate. Verify the provenance of these inputs, the toolchain and the reviewer's independence before using them. Withdraw a compromised or superseded selection offline; there is no revocation lookup.

| Trusted input | What the administrator must establish |
| --- | --- |
| `build.json` | Original build record: Git revision, successful [staging receipt](native.md#stage-on-the-build-host), Blood version and actual compiler SHA-256 (not a wrapper), builder identity and UTC build time. |
| `builder.pem` | Independently approved ML-DSA-87 public key for this builder, in OpenSSL `pkey -pubout` PEM form. |
| `reviewer.txt`, `reviewer.pem` | One reviewer name followed by LF and the separately approved reviewer's public key in the same format. Required to recognize a review. Distinct keys and names cannot establish organizational independence. |

Keep private keys, credentials, confidential findings and stores out of all inputs. Use separate canonical absolute directories, mode 0700, and single-link regular files, mode 0600 except `openmsp` (0700). Keep them under exclusive control throughout; concurrent replacement is outside this check.

## Inspect the bundle, then compare the installation

The bundle contains `release/` (the complete **unchanged** [Linux stage](native.md)), `SBOM.json`, `PROVENANCE.json` and its detached `PROVENANCE.sig`. Include both `REVIEW.json` and `REVIEW.sig` for an assessed build. These sidecars belong **outside** `release/`. Do not add evidence files to the installed application directory.

Set `verifier`, `bundle`, `trust` and, for the second command, `installed` to their separate absolute paths. Start outside the bundle. Run each command separately and check its exit status and JSON before proceeding.

```sh
"$verifier" inspect "$bundle" "$trust"
```

```sh
"$verifier" admit "$bundle" "$trust" "$installed"
```

| Result | Meaning and next action |
| --- | --- |
| 0 | `bundle_verified:true` and `assessment_status:"current"` for the original signed build. `inspect` reports `installation:"not_checked"` and never admits. Only `admit` with `installation:"matched"` sets `admitted_for_evaluation:true`. This is not production approval. |
| 3 | The files verified but the review is `unassessed`, `expired` or `not_endorsed`. Hold the installation; obtain independent review of that exact build. |
| 1 | Stop. Preserve the previous program, closed store and matching keys. Check the selection, signature, missing evidence, `bundle_verified`, installation mismatch or `invalid` assessment. Recover a complete copy in a fresh location; never regenerate trust from a failed copy. If build evidence cannot be authenticated, there is a diagnostic and no procurement report. |
| 2 | Incorrect arguments. Supply exactly the inputs shown. |

The report separates the signed build record, its provenance digest, the time of checking, the candidate bytes, the installed bytes and the dated assessment **of the original build**. A current review cannot make altered bytes pass. Missing `release/` or an unexpected bundle entry fails the bundle check without discarding an authenticated review. Neither review file means `unassessed`; only one means `invalid`. Only an authenticated, releasable review appears in `assessment`. Read the owners, evidence dates, exclusions and expiry before sharing the report. After admission, separately verify [runtime assets](verify-runtime.md), library selection, store readiness and worker progress. Neither a digest nor a signature demonstrates that the service runs.

## Produce and sign evaluation evidence

The [Blood producer](../../.agents/skills/guide-setup/release/bundle.blood) handles a clean `blood build openmsp.main --release -o openmsp` staged with the selected executable digest. It does **not** witness compilation. Record the actual inputs on the build host. `build.json` is compact UTF-8 JSON, fields in this order, followed by LF; replace the explanatory values:

```json
{"source_commit":"40 or 64 lowercase hex","manifest_sha256":"64 lowercase hex from staging","blood":"version","compiler_sha256":"64 lowercase hex","builder":"build identity","built_at":"2027-01-01T00:00:00Z"}
```

Run `"$verifier" emit "$bundle/release" "$trust"` to get an unsigned JSON receipt with `sbom` and `provenance` strings. Write their exact bytes with `jq -jr .sbom` and `jq -jr .provenance` respectively. The terminal LF is part of each string. Sign the latter file with OpenSSL `pkeyutl -sign -rawin` and a disposable builder key, not a release key. The [rehearsal](../../evidence/release/rehearse.sh) demonstrates the full sequence. The read-only verifier only consumes public keys.

* `openmsp-sbom-v1` binds target, source, compiler version, direct library names from `RELEASE.json`, [locked dependencies](../../.agents/skills/guide-setup/release/inventory.blood), and sizes and SHA-256 for `openmsp`, `LICENSE`, `BLOOD-WEB-NOTICE.txt`, `package.blood`, `package.lock`, `INSTALL.md`, `RELEASE.json` and `SHA256SUMS`. The last file covers the first seven, in that order. Dependency rows preserve source order, URL, version, ref, commit, hash, path, complete direct edges, capabilities and test-only status. The full, nonzero Git source ID must match `RELEASE.json` exactly; dependency commits still require 40 digits.
* The release profile compares the application's `deps` and `test_deps` with lock roots, including the Blood tag, capabilities and pinned Git source. It accepts the repository's canonical declaration layout, not arbitrary Blood syntax. Unknown lock fields, missing targets, duplicate nodes, self-links and cycles fail closed. This is not an inventory of all packages on the receiving host.
* `openmsp-build-v1` binds the exact build record, build command, evaluation-only purpose and SBOM SHA-256. Verification reconstructs the statement and the SBOM, including the checksum manifest and dependency graph, rather than trusting the supplied inventory. Limits: 256 MiB executable, 1 MiB companion or JSON document (including the final LF when emitting or reading the SBOM), 256 KiB lock, 256 dependency records of at most 4 KiB each and 8 KiB per signature.

## Independent review and procurement

A qualified non-author independent of the builder and operator must confirm scope and evidence on the selected build. Give each control a responsible owner, date and explicit exclusions. Record unresolved blockers privately; do not issue a positive verdict when a required control was not assessed. Use [private reporting](../../SECURITY.md#reporting), not bundle fields, PRs, issues or logs, for confidential findings.

| Control, in required order | What the reviewer must cover |
| --- | --- |
| `storage` | Private persisted content, journal and backups, recovery with the correct key, refusal and preservation with the wrong one. |
| `transport` | Listener exposure, authenticated peer and protocol requirements, credential isolation and refusal without an approved connection. |
| `key_custody` | Generation, access, separation, rotation, revocation and recovery of store, transport and release keys, including separation from the assessor. |
| `tenant_separation` | Authorized reads and writes, cross-company refusal, delegation changes, retries, workers and restored data. |

The [review contract](../../.agents/skills/guide-setup/release/review.blood) accepts compact JSON plus LF in this order: `format` (`openmsp-assessment-v1`), `provenance_sha256` (exact signed document), `reviewer`, `independent`, `releasable`, `positive` (three booleans), `assessed_at`, `expires_at`, `controls`. Each control has `scope`, `owner`, `evidence_at`, `exclusions`. Use nonblank printable ASCII labels up to 256 bytes, canonical UTC RFC 3339 timestamps and no extra fields. The reviewer signs those exact bytes separately. The review cannot predate the build or postdate the check. Evidence must exist by the assessment date. Expiry is exclusive; at the expiry instant the same signed review changes from `current` to `expired`. No user-supplied clock override is accepted.

## Reproduce the checks

From the checkout root, with a separately selected local installation, its trusted inputs and an **unused** absolute lab path outside the installation, run:

```sh
bash evidence/release/rehearse.sh "$verifier" "$installed" "$revision" "$manifest_sha256" "$blood_version" "$compiler_sha256" "$lab"
```

The Linux lab uses Bash, jq, GNU tools, OpenSSL and a private temporary directory on `/dev/shm` for disposable keys. It uses the local copy's modification time as an illustrative build time, changes only a copy, never runs the candidate and leaves JSON reports in the lab. Both signatures come from one test process. They demonstrate mechanics, not custody or an actual assessment.

On [the installed-build candidate](https://github.com/martinthommesen/Bloody-OpenMSP/commit/d5a8619c96089906b048b831e0f37b40a8d8c4ef), an offline Linux x86-64 run reproduced executable SHA-256 `07aeae1718ea8b09dba3582d384af2168cad74fc4c6a67743112810b45b4b1bd` and staging receipt `ce9416afc269566253ddd126faf1c201557cd488ace832d5ba4107027a21d483`. The Blood 0.0.23 inventory had 16 dependencies. The separately held installation and closed disposable v25 database were unchanged.

| Observed case | Bundle | Installed | Synthetic assessment | Decision |
| --- | --- | --- | --- | --- |
| Intact, no review | Verified | Matched | Unassessed | Hold (3) |
| Intact, expired review | Verified | Matched | Expired; no current assurance | Hold (3) |
| Executable changed only in the bundle | Failed | Matched | Current for the original build only | Refuse (1) |
| Original restored | Verified | Matched | Current | Evaluation only (0) |

For the [native checks](../../.agents/skills/guide-setup/release/checks_test.blood), [interface regressions](../../.agents/skills/guide-setup/release/interfaces_test.blood) and [admission model](../../.agents/skills/guide-setup/release/admission_test.blood):

```sh
cd .agents/skills
blood test guide-setup/release --engine native
```

On Linux x86-64 require exhaustive `Proved`: 24 states and 216 transitions across three payloads, four review conditions and two installations. The model checks actual fixture outcomes including the nanosecond before and instant of expiry, selection and unchanged files. Separate tests check untrusted signers, revision and graph substitution, malformed or confidential review fields and a negative verdict. Other hosts check platform refusal, not installed verification. This does not prove cryptographic primitives, release custody, hardware isolation, concurrent filesystem behavior, independent human judgment or another revision.
