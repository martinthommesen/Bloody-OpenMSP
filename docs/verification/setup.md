# Toolchains and connections

Check local setup, portable clocks, native cryptography and process metrics.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check the installation commands for the current host and the rules for selecting a toolchain. Run this command from the checkout root.

```sh
blood test tests/state/native_selection.blood --engine native
```

## Set up a contributor machine

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Contributor environment files](../../.agents/skills/guide-setup/SKILL.md) | [48 line-ending states and 432 edges](../../.agents/skills/guide-setup/line_endings.blood) check edits and retries. [32 Windows permission states and 320 edges](../../.agents/skills/guide-setup/acl_model.blood) reject missing protection, extra grants and truncated access lists. [Five disk states and 45 edges](../../.agents/skills/guide-setup/persistence_model.blood) cover locks, failed writes and replacement. | Concurrent external editors after the final identity check and filesystems without local access controls |
| [Tool diagnostics](../../.agents/skills/guide-setup/doctor_model.blood) | 60 states and 300 transitions cover three hosts, four tools and five version command outcomes. Check executable names, required tools and distinct setup errors. [Native tests](../../.agents/skills/guide-setup/doctor_effects.blood) check PATH resolution, command arguments, process errors, exit codes and the installed compiler. | Native linking, binary provenance and tool installations outside PATH |
| [Terminal setup](../../.agents/skills/model.blood) | 10 states and 50 transitions cover two optional submissions, interruptions and uncertain outcomes. 16 states and 112 transitions check edits and retries across two independent environment entries. | Live GitHub writes and concurrent editors |
| [Review prompts](../../.agents/skills/interaction_model.blood) | 30 states and 150 transitions distinguish yes, no, unknown and invalid responses. Only valid, distinct proposals yield actions. | Rendering in the host and human decisions |
| [Local CLI](../../.agents/skills/guide-setup/store_model.blood) | 36 states and 144 transitions exercise nine stages from key generation to verifying the reopened database. Initialization and readiness must precede company creation. Each stage accepts valid output and stops on missing or inconsistent output or a failed process. | OS process isolation and real disk errors |
| [Problem link CLI](../../.agents/skills/guide-setup/relay_model.blood) | 11 states and 121 transitions cover a matching problem, eight changed fields, empty output and a failed process. Each reply is checked with both cleanup outcomes. A failed check reports its stage even if cleanup also fails. Only a complete success prints records. | Other work inputs, actual process execution, filesystem failures and link replay. The [local binary check](../development.md#verify-the-local-binary) exercises real writes and replay. |
| [Windows application layout](../../tests/state/windows_artifact.blood) | All hosts check the setup example against the Windows filename rule and the packaged Oslo clock. On Windows the model selects among 19 [fixture results](../development.md#check-a-proposed-windows-artifact) over 361 transitions. Four cases change one bit in a different payload each time while keeping the original manifest. Only the complete layout and the repaired directory may pass. | Archive extraction, executable provenance, runtime dependencies and installation on a specific host |
| [Guide links](../../.agents/skills/tests/guides/model.blood) | 88 states and 2,112 transitions check Markdown references, missing or renamed targets, local navigation and JSON examples in a simulated checkout. | Browser-specific Markdown, raw HTML and external network availability |
| [Proof index](../../.agents/skills/tests/guides/proof_index.blood) | 28 states and 196 transitions check whether a link to a state test or its suite is specific enough for readers to find the source. | The accuracy of written bounds, test names and exclusions |
| [Test commands](../../.agents/skills/tests/guides/selections.blood) | 84 states and 504 transitions check the spelling and package of literal paths in inline examples, tables and shell blocks. | Shell expansion, option syntax and which tests the compiler selects |
| [Module boundaries](../../.agents/skills/review-architecture/layers_model.blood) | 512 states and 16,896 transitions check the direction of calls between every pair of 16 groups under Windows and POSIX paths. | Runtime effects, record ownership and calls within a group |
| [Contributor checks](../../.agents/skills/guide-setup/check_model.blood) | 64 states and 644 transitions cover four command selections, Windows and Unix output paths, successful runs and refusal at each step. The runner stops at the first failure. The [editor task test](../../.agents/skills/tests/editor.blood) checks all eight starting states against the checked-in workspace. | Native linker behavior, package availability and running a binary on each supported host |
| [Active file](../../.agents/skills/guide-setup/file_model.blood) | 48 states and 672 transitions select tests from the package that owns a file. Preserve spaces and Unicode in one argument. Reject paths that leave the checkout. | VS Code variable substitution, filesystem links and which tests reach the selected file |
| [Native prerequisites](../development.md) | [Host selection](../../tests/state/native_selection.blood) checks the Windows SDK in 8 layouts with 64 edges. On macOS and Linux it exercises the Apple shell and account checks in 5 states with 25 edges. [Seven archive cases and 49 edges](../../tests/state/native_archives.blood) check the release before installation. [24 clock states and 192 edges](../../tests/state/portable_zones.blood) cover six zone names, two seasons and repeated reads. [Every packaged TZif](../../tests/zones.blood) parses with the locked time library. | Future upstream packages, other architectures and time-zone rule changes |
| [Linux installer source](../../tests/state/installer_source.blood) | 50 states and 750 edges pair five curl results with ten HTTP statuses. On Linux, the installer may switch endpoints only for curl error 22 with status 502, 503 or 504. Other hosts check the reviewed rule against the guide. | Network availability, curl retry timing and transferred bytes |
| [Toolchain selection](../toolchain.md) | [12 layouts and 144 edges](../../tests/state/toolchain.blood) apply the local workflow check to private directories, file modes, links, missing files and a restricted size budget. | Network availability, release provenance and filesystem quotas |

## Connect and observe the service

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Channel](../../tests/state/tls.blood) | Four peer states and 20 transitions. Observations taken from two native peers include sending before authentication, a refused client, reply, closure and restart. | Cryptographic correctness or exhaustive protocol traces |
| [HTTP process metrics](../../tests/state/observability/) | Three models cover 80 states and 752 transitions across duration buckets, response classes, setup and paired listener shutdown. [Native tests](../../tests/observability/) exercise the router, occupy either socket and rebind both addresses after cleanup. | External collector behavior and timing |
| [HTTP routes](../../tests/state/http_endpoints.blood) | 93 states and 124 transitions cover 31 routes. Check the compiled path, verb, upload cap, client budget and metric label for a match, absent path and wrong method. [Gateway tests](../../tests/gateway_identity.blood) use real cookies and bearer credentials on a simulated disk. | Operating system scheduling and remote peers |
