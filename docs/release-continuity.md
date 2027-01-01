# Check a build and rehearse a patch

**Experimental. There is no supported release or commitment to response hours.** Use synthetic data only. `main` is the [integration branch](../CONTRIBUTING.md#review-a-release-candidate). A package version and passing checks do not make a release. The [changelog](../CHANGELOG.md) records unreleased work.

## Is this installation affected?

1. Identify the actual executable and working directory for each service and worker. Compare its SHA-256 with the independently retained build record. For a [staged Linux build](deployment/native.md#verify-without-blood), verify the manifest and all files **before execution**. Match `source_commit`, target and libraries in `RELEASE.json` to that record. Checksums alone do not establish who built or approved it.
2. With the matching build, original key and absolute store path, check [status](runtime.md#check-readiness). Compare the build, format, host, configuration and affected operation with the defect report or upgrade notice. A path fingerprint does not identify the contents. If identity or applicability is uncertain, treat the installation as potentially affected and stop the upgrade.
3. Today there is no supported patch channel. For a non-sensitive defect, follow the [contribution route](../CONTRIBUTING.md#propose-a-change-without-repository-access) with the revision, host and a synthetic reproduction. Use [private reporting](../SECURITY.md#reporting) for sensitive incidents. Never include keys, customer data or private contacts.

## Proposed compatibility and maintenance table

This is a proposal for review, not a support offer. Record one exact combination per decision; do not infer compatibility from a shared version label.

| Component | Experimental reference for the drill | What a patch decision would need |
| --- | --- | --- |
| Application | The two revisions below both say `0.1.0` in `package.blood`. | Record the commit, executable and manifest digests, affected behavior, tests, independent review, installation and withdrawal results for the exact bytes. |
| Store | [Encrypted local SQLite v25](store-formats.md) for the CLI, listener and workers. The [PostgreSQL comparison](adr/0006-record-storage.md) is not a replacement. | Name the tested source and target pair. Verify a separate copy and the return to the original build with its own checkpoint and key. There is no v24 to v25 migration. Even v25 builds can be incompatible. |
| Blood | Both drill revisions pin `0.0.23`. Check the application and contributor manifests and both `package.lock` files at the chosen commit. | Record compiler identity, lock digests and build options. A changed compiler or dependency needs separate [qualification](https://github.com/martinthommesen/Bloody-OpenMSP/issues/632). |
| Host | [Linux x86-64-v3](development.md), glibc 2.27+, Clang 16+, threaded OpenSSL 3.5+ in the 3.x series and libpq 17 or 18 development files. | Match the tested OS, CPU, loader, actual runtime libraries, system time zones, private local storage with SQLite locking and writable temporary space. [Contributor checks](development.md#what-ci-verifies) on other hosts do not qualify deployments. |

For example, both drill revisions predate the [required attachment index](attachments.md#store-compatibility). Do not substitute a newer `main` build for either one, even for a store with no attachments.

| Build state | Maintenance and exit under the proposal |
| --- | --- |
| Experimental | Evaluation only. No support dates or backports. Reproduce against a named commit, not a moving branch. |
| Candidate | One frozen build for review on disposable hosts. No coverage. Any changed input or failed check stops promotion; start a new review or withdraw it. |
| Supported | Only after explicit authorization, for the listed combination from its recorded UTC start until its UTC end or earlier withdrawal. Missing dates, owners or evidence mean no coverage. Consider security, data integrity and workflow corrections, not feature changes. Each fix starts as a new candidate. |
| Retired | At end or withdrawal, stop distribution and fixes for that build. Follow the named successor's verified upgrade path or isolate the old installation and escalate. Preserve the original with its matching build and separate key. An incompatible build needs a new path and key; that does not move the data. |

Before an upgrade or retirement, the release lead would give operators a dated notice naming affected and replacement builds, impact, prerequisites, dates, action, rollback point and escalation route. For withdrawal, send a stop-use notice identifying the rejected digests and safe alternative, even if the only option is to stay offline. Track receipt. Obtain any fix through the approved distribution route in the notice with [separate trust material](https://github.com/martinthommesen/Bloody-OpenMSP/issues/555), never from a ticket attachment.

## Who takes the next step?

The [model under evaluation](https://github.com/martinthommesen/Bloody-OpenMSP/issues/545) is recurring advice for an MSP-operated installation. The MSP owns operations, data, keys, backups, upgrade decisions and recovery. It approves **and executes** restores. The adviser can explain a notice or review a redacted reproduction, but has no standing access, release vote or guaranteed availability. Project approval of a build is not MSP approval to install it.

These roles are not appointments. Keep assignees, tested permissions, escalation routes and UTC coverage in a private roster. Treat every unconfirmed hour as uncovered.

| Handoff | Accountable role → alternate | Evidence for the next person |
| --- | --- | --- |
| Intake | MSP service desk lead → duty operator | Record impact, incident ID, last good read, build and safe reproduction. Escalate to the MSP incident lead. |
| Triage | MSP incident lead → deputy | Contain the failure and identify affected installations. Request guidance from the adviser or alternate adviser if available. Route defects to the project maintainer or substitute and sensitive reports privately. |
| Fix | Project maintainer → substitute engineer | Reproduce, isolate the correction and supply clean build records and checks. |
| Independent review | Qualified non-author → another qualified non-author | Reproduce a failure or rollback and record the decision for that revision and digest. Keep operator acceptance separate. |
| Release or withdrawal | Project release lead → authorized deputy | Check approvals and provenance, identify the allowed or withdrawn bundle, and notify MSP leads. |
| Operator communication | MSP incident lead → communication deputy | Relay impact, hold or upgrade instructions and the next update point. Track acknowledgements and failed upgrades. The MSP handles customer notices. |
| Recovery | MSP recovery lead → authorized recovery deputy | Stop writers. With MSP approval and its key custodian, the MSP operator restores a separate copy. Verify it and reconcile later work. The operator confirms the ticket. |

If the primary is absent, try the named alternate, then escalate missing project authority to the project owner or missing host authority to the MSP owner. If the MSP approver or key custodian is unavailable, keep the affected work paused. An adviser cannot fill that gap. Never substitute the patch author for the reviewer.

## Rehearse without the primary maintainer

Use a private lab, no live integrations and **no publication**. For external changes, [inspect and isolate before setup](../CONTRIBUTING.md#review-external-changes-safely). For each transfer record sender, recipient, UTC sent and accepted times, permission required and available, build ID, result and evidence reference. Note manual steps, waiting time and anything only the absent person knew or could authorize.

1. On [the historical baseline](https://github.com/martinthommesen/Bloody-OpenMSP/commit/e5d8831d9d20ed28d9e6e2ec41a72b49bb8fc217), create [Acme's first ticket](../README.md#try-a-private-local-database). [Edit the title](reference/workspace.md#updateworkitem) and record the ID, revision and accepted title. Stop writers, save a [verified backup](store-recovery.md#record-a-checkpoint) and keep the original untouched.
2. On a disposable copy, have the operator report the result of [saving a calendar](reference/coverage.md#upsertbusinesscalendar) with a space on each side of `Europe/Oslo` and [listing calendars](reference/coverage.md#listbusinesscalendars) in a new process. On this baseline the save succeeds and `status` reports ready, but the list fails with `400 invalid_argument`. The substitute reproduces it on another copy.
3. Have the substitute [build and test](development.md#build-and-test) the [historical correction](https://github.com/martinthommesen/Bloody-OpenMSP/commit/aef5901d2b01c9cf442388885fe508c70c1fdaa0) from a clean checkout. Keep the toolchain fixed. Check the ELF dynamic section first: the [stager](../.agents/skills/guide-setup/stage_native.blood) refuses `RPATH` and `RUNPATH`, even if the development binary runs. Obtain [independent review](../CONTRIBUTING.md#review-a-release-candidate) and approval for the exact build before staging.
4. [Stage the build](deployment/native.md) and have the release deputy bind the manifest digest to the approved executable and commit. With explicit lab permission, the substitute installs the bundle offline on an empty disposable Linux host, verifies it before execution and checks the installed [runtime](deployment/verify-runtime.md). The MSP operator verifies a fresh copy of the backup against its saved snapshot, then repeats the calendar exercise there. Expect one calendar with `Europe/Oslo` and the same ticket. Record the operator's result separately.
5. Rehearse a withdrawal even after success. Stop use, quarantine the candidate, account for every copy and relay the hold. On a failed upgrade, preserve both histories and escalate with the failed step, build IDs and last verified checkpoint. [Reconcile later edits, receipts and external effects](store-recovery.md#preserve-work-since-the-backup) before any restart. Never reset a store or replay a write to discover its outcome.
6. The MSP approves and executes a separate restore of the untouched backup. Its alternate verifies the old executable digest and the restored copy with the original key, `verify-store --expect` and `status`. The operator reads `INC-1` and compares its ID, revision and title. Record both results, elapsed time and unresolved gaps. Restoring the baseline does not fix its defect.

Stop at a missing permission or failed check. A walkthrough cannot establish staffing, [review enforcement](https://github.com/martinthommesen/Bloody-OpenMSP/issues/631), artifact trust or [installed host qualification](https://github.com/martinthommesen/Bloody-OpenMSP/issues/652). Record those gaps before considering a support offer.
