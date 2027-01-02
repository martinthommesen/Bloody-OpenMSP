# Toolchains and connections

Check local setup, portable clocks, native cryptography and process metrics. For a toolchain change, [rehearse the upgrade and refusal cases](blood-upgrade.md).

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check CI host selection for the current host with this command from the checkout root. The [documented installer pins](../../.agents/skills/tests/guides/installer_pins.blood) check the manual setup version, archive and installer pins.

```sh
blood test tests/state/native_selection.blood --engine native
```

## Set up a contributor machine

For a compiler-free host, [stage a Linux release](../deployment/native.md), then [check the runtime](../deployment/verify-runtime.md). The [Kubernetes Job](../deployment/kubernetes.md) uses the same command in a disposable namespace.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Installed runtime](../../tests/state/runtime_check.blood) | The model checks local scratch path selection. A second model checks readiness, format, location and matching provider records after a write and reopen. [Native checks](../../tests/runtime_check.blood) exercise time zones, configuration isolation and cleanup. | Drive mappings, permissions, power loss, simultaneous failures and readiness of an existing store |
| [Installed release](../../tests/state/release_check.blood) | [Release checks](../deployment/verify-release.md) reconstruct the seven-file manifest, bind the Linux process to its executable and refuse altered evidence. The [native tests](../../tests/release_check.blood) include unconfirmed cleanup. | Modelled filesystem and executable identity; use the installed exercise for real process checks. Neither verifies publisher custody. |
| [Native staging](../../.agents/skills/guide-setup/native_stage_model.blood) | The [image and directory checks](../deployment/native.md) cover executable and PIE admission and exclusive staging destinations, including a timed-out child with a zero exit status. | Binary provenance, distribution support and hostile changes during staging |
| [Local image](../../.agents/skills/guide-setup/container_model.blood) | The model checks inspection, controller availability, limit readback, both runtime outcomes and a matching release receipt in the [offline container exercise](../deployment/oci.md). | Daemon access, provenance and resource enforcement |
| [Kubernetes image selection](../../.agents/skills/guide-setup/kubernetes_test.blood) | [The Job renderer](../deployment/kubernetes.md) binds a platform digest to a fixed local repository. The model compares the whole Job with the reviewed manifest. | Cluster admission, network policies and execution on a node |
| [Disconnected Job inputs](../../.agents/skills/guide-setup/check_job_test.blood) | [Check the bundle](../deployment/kubernetes.md#verify-the-layout-offline) against the tested index and approved Linux amd64 manifest. The model varies platform selection and runtime settings. Linux tests change files and check refusal without repair. | Publisher approval, layer contents after decompression, concurrent modification, [cluster and service recovery](kubernetes.md) |
| [Contributor environment files](../../.agents/skills/guide-setup/env.blood) | [Line-ending model](../../.agents/skills/guide-setup/line_endings.blood) checks edits/retries; [Windows permission model](../../.agents/skills/guide-setup/acl_model.blood) rejects missing protection, extra grants and truncated ACLs; [disk persistence checks](../../.agents/skills/guide-setup/persistence_model.blood) cover locks, failed writes, replacement and rejection of a 1,048,577-byte edit unchanged. Native Git checks cover the 1 MiB limit and retries. | Concurrent external editors after the final identity check and filesystems without local access controls |
| [Tool diagnostics](../../.agents/skills/guide-setup/doctor_model.blood) | Check executable names, required tools, probe budgets and distinct setup errors across hosts and version outcomes (84 states / 588 edges). [Native tests](../../.agents/skills/guide-setup/doctor_effects.blood) check PATH resolution, arguments, process errors, exit codes, timeouts even with a valid banner and the installed compiler. | Native linking, binary provenance and tool installations outside PATH |
| [Terminal setup](../../.agents/skills/model.blood) | The model covers optional submissions, interruptions and uncertain outcomes; a second checks edits and retries across independent environment entries. | Live GitHub writes and concurrent editors |
| [Review prompts](../../.agents/skills/interaction_model.blood) | The model distinguishes yes, no, unknown and invalid responses. Each valid proposal has a scoped implementation and verification prompt. Multiple proposals also offer one combined action. | Rendering and human decisions |
| [Local CLI](../../.agents/skills/guide-setup/store_model.blood) | 55 states and 275 edges cover 11 stages from key generation to verifying the reopened database. Initialization and readiness precede company creation. [Discovery](command-effects.md) must match the local schema. Each stage stops on missing or inconsistent output, timeout or process failure. | OS process isolation and real disk errors |
| [Problem link CLI](../../.agents/skills/guide-setup/relay_model.blood) | The model covers matching and changed fields, empty output and failed process. Each reply is checked with both cleanup outcomes. A failed check reports its stage even if cleanup also fails. Only a complete success prints records. | Other work inputs, actual process execution, filesystem failures and link replay. The [local binary check](../development.md#verify-the-local-binary) exercises real writes and replay. |
| [Windows application layout](../../tests/state/windows_artifact.blood) | All hosts check the setup example against the Windows filename rule and the packaged Oslo clock. On Windows the model selects among the [fixture results](../development.md#check-a-proposed-windows-artifact) for each transition. Payload corruption with a stale manifest, a substituted notice with a matching manifest and a missing notice are rejected. Only the complete layout and the repaired directory may pass. | Archive extraction, executable provenance, runtime dependencies and installation on a specific host |
| [Guide links](../../.agents/skills/tests/guides/model.blood) | The model checks Markdown references, missing or renamed targets, local navigation, JSON examples and decision numbering in a simulated checkout. | Browser-specific Markdown, raw HTML, historical renumbering and external network availability |
| [Proof index](../../.agents/skills/tests/guides/proof_index.blood) | The model checks whether a link to a state test or its suite is specific enough for readers to find the source. | The accuracy of written bounds, test names and exclusions |
| [Test commands](../../.agents/skills/tests/guides/selections.blood) | The model checks the spelling and package of literal paths in inline examples, tables and shell blocks. | Shell expansion, option syntax and which tests the compiler selects |
| [Generated tests](../../.agents/skills/tests/guides/engines.blood) | In two simulated packages, a literal selection ending only in `--engine native` flags each matching file with a one-line `std.Tape` test header once per page. Includes tabs, spaces, overlapping directories, mixed files and automatic selection. | A guide convention, not a compiler capability probe. Filters, other options, multiline declarations and escaped names are outside the check. A declaration inside a raw string may match. |
| [CLI examples](../../.agents/skills/tests/guides/calls.blood) | The guide reader compares literal commands with case-sensitive reference headings, checks single-line JSON object arguments and looks up Blood scripts. It also compares literal `./openmsp` process names with the CLI help source and checks literal Python and PowerShell script paths exist in the checkout. The model varies the spelling, reference, body and script in shell, PowerShell, client, inline and output examples. | [Scope and separate execution checks](guides.md#record-a-walkthrough). No shell evaluation, request validation or network access by the reader. |
| [Guide diagnostics](../../.agents/skills/tests/guides/diagnostics.blood) | Checks the runtime verification and store recovery guides against current production diagnostics, status codes, success output and the historical decision-trial marker. | Running the installed commands, time-zone or store corruption and real recovery |
| [Module boundaries](../../.agents/skills/review-architecture/layers_model.blood) | The model checks calls across groups, both path separators, folder-module (directory) dependency cycle rejection in the root package and `.agents/skills`, and sample signatures for host, query, review and submission effects. Another model checks resolved caller reports for storage, command and disposable initializer boundaries, including the narrow capacity exception, test/package callers and fail-closed malformed or incomplete data. | Transitive wrappers, argument values, locally provided capabilities, record ownership and calls within a group |
| [Proof callers](../../.agents/skills/review-architecture/proofs_model.blood) | The model tests complete, missing, misplaced, empty and malformed caller reports in each package. | Checking the same value, reachability of assertions, adequacy of the model and whether every feature has a model |
| [PR titles and commit subjects](../../.agents/skills/tests/subjects.blood) | The model covers plain, scoped and breaking subjects, invalid separators, empty text, malformed scopes and retries. | Meaning of the description, merge commits and edits after the triggering event |
| [Test receipts](../../.agents/skills/tests/suite.blood) | The model covers compact summaries. Workspace cases check revisions, cached passes, engine selection, distinct tests, completion, refusals, exclusions and omitted cases. | Compiler versions with different output formats and tests outside the selected suite |
| [CI selection](../../.agents/skills/tests/ci.blood) | Regular guide edits, application fixtures, mixed changes, deletions, renames, modes, symlinks, Unicode and incomplete Git input. | Hosted event delivery and Actions metadata availability |
| [Contributor checks](../../.agents/skills/guide-setup/check_model.blood) | The model covers command selections, Windows and Unix output paths, successful runs and refusal at each step. The runner stops at the first failure. The [editor task test](../../.agents/skills/tests/editor.blood) checks starting states against the checked-in workspace. | Native linker behavior, package availability and running a binary on each supported host |
| [Active file](../../.agents/skills/guide-setup/file_model.blood) | The model selects tests from the package that owns a file. Preserve spaces and Unicode in one argument. Reject paths that leave the checkout. | VS Code variable substitution, filesystem links and which tests reach the selected file |
| [macOS OpenSSL in CI](../development.md#macos-openssl-in-ci) | The [setup and archive model](../../tests/state/macos_openssl.blood) checks pinned setup/archive/installation/library; the [setup guard model](../../tests/state/macos_openssl.blood) checks all 13 OpenSSL/dyld overrides before Blood; the [loaded-image model](../../tests/state/macos_openssl.blood) checks observations, canonical paths, link/loaded selection shape (only exact Apple system LibreSSL ignored; other SSL/crypto extras refused), all 13 final guards and fixed diagnostics (exact exit, empty stdout). Inherited overrides are rejected; synthetic cache-hit/corrupt-prefix cases check fallback without live cache/loader proof. | Downloads, source builds, the runner's Apple toolchain and the actual Apple loader observation require native CI. |
| [Native prerequisites](../development.md) | On Windows, [host selection](../../tests/state/native_selection.blood) checks synthetic OpenSSL layouts; on macOS/Linux it checks Apple shell/account rules. [Synthetic release checks](../../tests/state/native_archives.blood) cover pre-install validation; [portable clock model](../../tests/state/portable_zones.blood) covers zones, seasons and repeated reads; [every packaged TZif](../../tests/zones.blood) parses with the locked time library. | Future upstream packages, other architectures and time-zone rule changes |
| [Linux installer source](../../tests/state/installer_source.blood) | On Linux, the installer may switch endpoints only for curl error 22 with status 502, 503 or 504. Other hosts check the reviewed rule against the workflow. | Network availability, curl retry timing and transferred bytes |
| [Toolchain selection](../toolchain.md) | [Layout model](../../tests/state/toolchain.blood) applies the local workflow check to private directories, file modes, links, missing files and a restricted size budget. | Network availability, release provenance and filesystem quotas |
| [PostgreSQL source workflow](../toolchain.md#ci-postgresql-source-build) | [Source workflow model](../../tests/state/postgres_build_workflow.blood) checks the pinned PostgreSQL 18.7 job against extracted workflow fragments: [preconditions](postgres-build.md), peer/session/preflight evidence, cleanup, timezone hard-link topology and alias detachment, early-root traps, `pg_ctl` guards and `preserve_root` behavior. | Full workflow execution, real downloads/builds/server, real `pg_ctl`/`psql`/preflight, hard cancellation, process-group cleanup, runner prerequisites and timing; non-Linux hosts skip Linux-only models. |
| [PostgreSQL recovery workflow](record-linux.md) | The [recovery checks](../../tests/state/postgres_recovery_workflow.blood) verify the two version pairs, reviewed shell fragments, sealed tools, runner evidence and cleanup. Linux fixtures exercise controlled processes and failures. | The real 17.12 to 18.7 and 18.7 to 18.7 comparisons require separate Linux jobs. A portable pass cannot confirm live SQL, timing or cleanup. |
| [PostgreSQL validator](../toolchain.md#validate-a-sealed-postgresql-toolchain) | [Validator model](../../.agents/skills/guide-setup/postgres_toolchain_model.blood) and [probe model](../../.agents/skills/guide-setup/postgres_toolchain_probe.blood) check identity, ownership, canonical paths, library/tool probes, bounded process capture, cancellation and typed refusals. Run the models for current state and probe bounds. | Real `/usr/bin/id`/`stat`/`pg_config`/`ldd`, loader, filesystem metadata, concurrent replacement, native spawn/wait/read/abort and Linux execution; native controls skip Windows/Wasm and some cancellation controls skip the VM/fiber engine. |

## Native certificate checks

Run `BLOOD_NO_VERDICT_CACHE=1 blood test tests/transport/identity_profile.blood tests/state/identity_profile.blood --engine native --show-output` with a matching OpenSSL executable and libraries. On macOS 27.3.1 (Apple silicon), Blood 0.0.23 and OpenSSL 3.5.10 (`0x305000a0`), each row below used fresh local certificates. The dispatch counter increases on entry to the test application, before it checks the route.

| Local identity or pair | Role checked | Startup or outbound preflight | Connection | Dispatches |
| --- | --- | --- | --- | ---: |
| Same signing root, exact names and usages | Both | Accepted | Authorized POST returned 200 | 1 |
| Client SAN names another host | Client | Accepted | Server refused handshake | 0 |
| Client uses its own unrelated trust root | Client | Accepted | Client refused handshake | 0 |
| Server SAN matches its configured name, client expects a different name | Server | Accepted | Client refused handshake | 0 |
| Server uses its own unrelated trust root | Server | Accepted | Client refused handshake | 0 |
| Unrelated issuer for configured root | Server | Certificate error | No connection | 0 |
| Unrelated issuer for configured root | Client | Certificate error | No connection | 0 |
| Wrong private key | Server | Key error | No connection | 0 |
| Wrong private key | Client | Key error | No connection | 0 |
| Missing root CA constraint | Server | Certificate error | No connection | 0 |
| Missing root key usage | Server | Certificate error | No connection | 0 |
| Root permits only digital signatures | Server | Certificate error | No connection | 0 |
| Extra root key usage | Server | Certificate error | No connection | 0 |
| Expired root | Server | Certificate error | No connection | 0 |
| Root valid in the future | Server | Certificate error | No connection | 0 |
| CA leaf | Server | Certificate error | No connection | 0 |
| Leaf without basic constraints | Server | Certificate error | No connection | 0 |
| Missing leaf key usage | Server | Certificate error | No connection | 0 |
| Leaf permits encipherment only | Server | Certificate error | No connection | 0 |
| Extra leaf key usage | Server | Certificate error | No connection | 0 |
| Client authentication only | Server | Certificate error | No connection | 0 |
| Both authentication roles | Server | Certificate error | No connection | 0 |
| Any extended usage | Server | Certificate error | No connection | 0 |
| Extra extended usage | Server | Certificate error | No connection | 0 |
| Unknown extended usage | Server | Certificate error | No connection | 0 |
| Missing extended usage | Server | Certificate error | No connection | 0 |
| Missing subject alternative name | Server | Certificate error | No connection | 0 |
| Multiple DNS names | Server | Certificate error | No connection | 0 |
| IP address as the only name | Server | Certificate error | No connection | 0 |
| ML-DSA-65 leaf | Server | Certificate error | No connection | 0 |
| Expired leaf | Server | Certificate error | No connection | 0 |
| Leaf valid in the future | Server | Certificate error | No connection | 0 |
| Wildcard | Server | Name error | No connection | 0 |
| Control byte in a DNS name | Server | Name error | No connection | 0 |
| Non-ASCII byte in a DNS name | Server | Name error | No connection | 0 |
| Backslash in a DNS name | Server | Name error | No connection | 0 |
| Configured server name differs from certificate | Server | Name error | No connection | 0 |
| Server authentication only | Client | Certificate error | No connection | 0 |
| Extra leaf key usage | Client | Certificate error | No connection | 0 |
| Extra extended usage | Client | Certificate error | No connection | 0 |
| Control byte in a DNS name | Client | Name error | No connection | 0 |

The [matrix](../../tests/transport/identity_profile.blood) lists the individual certificate fixtures, including each extended usage variant. It also checks that outbound refusal leaves the listener idle. A connection refusal requires a certificate, name, chain or handshake error on at least one side. The other side may observe a socket reset. The [finite model](../../tests/state/identity_profile.blood) covers 34 profile states and 1,156 transitions. Native exchange exercises the library and transport separately from that model.

## Connect and observe the service

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Channel](../../tests/state/tls.blood) | Observations taken from two native peers include sending before authentication, a refused client, reply, closure and restart. | Cryptographic correctness or exhaustive protocol traces |
| [Certificate profile](../../tests/state/identity_profile.blood) | Compare root and leaf constraints, key usage, extended usage, names and validity at their boundaries. The [native matrix](../../tests/transport/identity_profile.blood) creates disposable identities, exercises startup and connections in both directions and checks application dispatch. | External issuers, revocation, key custody and production certificate renewal |
| [Company metrics arguments](../../tests/state/metrics_arguments.blood) | The model covers argument lists per command, including retries and corrections. Only `metrics-gateway` requires a profile. Both commands require one company slug and accept 1 to 604800 seconds, defaulting to 3600. [CLI tests](../../tests/provider/metrics.blood) check usage errors, empty standard output on rejection and unchanged store bytes. | Other argument strings, profile contents, listeners and live collectors |
| [HTTP process metrics](../../tests/state/observability/) | The startup model covers 68 states and 1,292 transitions: 17 configurations, two application modes and a profile round trip. Other models cover duration buckets, response classes and shutdown. [Native tests](../../tests/observability/) exercise busy ports, reuse after cleanup, copied credentials and separate TLS scrapes. [Company tests](../../tests/provider/metrics.blood) check suspension and elevation on read. | External collectors, file changes during startup, other processes' secrets and timing |
| [HTTP routes](../../tests/state/http_endpoints.blood) | The model checks compiled path, verb, upload cap, client budget and metric label for a match, absent path and wrong method across registered routes. [Gateway tests](../../tests/gateway_identity.blood) use real cookies and bearer credentials on a simulated disk. | Operating system scheduling and remote peers |
| [Bearer scheme](../../tests/state/bearer_scheme.blood) | The model covers all case spellings with one or three spaces. Keep the exact configured principal or issued SCIM identity; reject a changed key, changed SCIM prefix or missing token. [HTTP tests](../../tests/bearer_scheme.blood) check gateway admission, RPC dispatch, SCIM revocation and unchanged directory history on refusal. | Other header formats, remote peers and credential storage |
