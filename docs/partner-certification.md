# Decide what an MSP partner must demonstrate before certification

**Status: proposal for owner decision. No certification, credential, partner program or support offer exists.** OpenMSP is [experimental](../SECURITY.md). This analysis responds to [#549](https://github.com/martinthommesen/Bloody-OpenMSP/issues/549) and depends on the [advisory boundary](adr/0007-support-boundary.md) chosen under [#545](https://github.com/martinthommesen/Bloody-OpenMSP/issues/545).

No candidate has been assessed and no real partner has participated. All organizations, people, incidents, builds and scores below are synthetic. The proposed roles, durations, thresholds, costs and exercises are hypotheses to test, not commitments.

**Human authorization is still required.** Adopting this program, naming a credential, awarding it, publishing a partner list, contacting an organization, charging a fee, processing real customer data or promising support each needs separate explicit authorization from the maintainer or program owner and, where relevant, the affected participant or customer. This document grants none of that authority.

## Decision needed

The owner must decide whether OpenMSP should assess implementation partners at all, and if so, for which offer and with what evidence. The [advisory model](adr/0007-support-boundary.md#decision) is only under evaluation: a managed service provider (MSP) operates its own installation and keeps customer data, keys, backups and recovery authority. An adviser may review plans and redacted reproductions; it does not operate the customer's installation, hold keys or guarantee availability.

| Decision field | Current state |
| --- | --- |
| Program scope | Proposal only: advisory self-hosted operation. Managed hosting, resale and support service levels are outside this proposal. |
| Credential or title | None exists. Any name or badge requires separate human authorization. |
| Accountable owner and alternate | Unfilled. Must be named human roles before a pilot. |
| Owner decision | **Not recorded.** This analysis does not record a maintainer or commercial decision. |
| Budget or fee | None approved. Operating-cost drivers are listed below; no price is set. |
| Pilot participants | None recruited or contacted. Outreach and participation need separate approval. |
| Review date and reconsideration trigger | Not set. Revisit after the owner decision, independent operator evidence and [#634](https://github.com/martinthommesen/Bloody-OpenMSP/issues/634) release-continuity evidence. |

### Options

| Option | What a candidate demonstrates | Strengths | Limits and risks | Proposed disposition |
| --- | --- | --- | --- | --- |
| A. Open guidance only | Nothing formally assessed; anyone may read the guides. | Lowest cost; no gatekeeping; no new liability or credential claim. | A buyer cannot distinguish a capable operator from an unprepared one; recovery and isolation mistakes appear only in production. | Keep as the baseline. It does not answer what a partner must demonstrate. |
| B. Training completion only | Attendance or a knowledge quiz. | Takes little effort to administer and repeat. | Knowledge does not establish safe recovery, key custody or isolation under pressure. A quiz cannot test lost accepted work or disclosure. | Insufficient for partner certification. |
| C. Scenario-based advisory partner assessment | Observed onboarding, shared outage without disclosure, failed-upgrade recovery and escalation in a disposable lab, scored by two independent reviewers. | Tests the duties in the selected advisory model; mandatory safety gates stop unsafe candidates; evidence is repeatable on a named build. | Uses reviewer and lab time; covers only the tested build and scope; cannot establish on-call staffing, legal commitments or real customer outcomes. | Recommended for a time-boxed synthetic pilot **only if the owner authorizes it**. |
| D. Managed-service or support accreditation | Scenario assessment plus staffing, release continuity, service levels, insurance and on-call evidence. | Could qualify a provider to promise supported hosting or response times. | Requires commitments and evidence the project does not have: [#634](https://github.com/martinthommesen/Bloody-OpenMSP/issues/634) coverage is unproven, managed hosting was not selected in [#545](https://github.com/martinthommesen/Bloody-OpenMSP/issues/545), and legal, privacy and financial terms are unresolved. | Defer. Do not offer or imply it. |

## Partner responsibilities and handovers

Under the [support boundary](adr/0007-support-boundary.md#who-does-the-work), the partner MSP owns infrastructure, patches, incidents, access, retention, customer notices, keys, backups and recovery. The customer owns its access grants, site acceptance, business decisions and any approval its agreement reserves to it. The OpenMSP maintainer or adviser provides public guidance, release decisions and review of redacted reproductions; it has no standing access to a partner's installation and does not take over operations.

| Duty | What the partner must demonstrate | When the customer must take over | When the OpenMSP maintainer or adviser must take over | Never acceptable |
| --- | --- | --- | --- | --- |
| Onboarding | Verify the [runtime](deployment/verify-runtime.md), initialize or select the matching private store, protect keys separately, scope company, site and roles, complete a verified backup and record the first incident across a restart. | Customer grants access, accepts [site handover or readiness](readiness.md) and confirms the business scope. If the customer declines sign-off, stop before production use. | Adviser explains documented setup or reviews a redacted reproduction. Project maintainer handles a confirmed product defect or security report through the [private reporting route](../SECURITY.md#reporting). | Installing for a customer without authority; taking acceptance on the customer's behalf; placing keys in logs, screenshots or command arguments. |
| First-line support | Triage requests, use [cases and notices](support.md), follow up with the right requester, respect company and site visibility, send only permitted updates and record interventions. | Customer handles its own users' access and consent and takes over business decisions. If the partner is unavailable or lacks authority, pause and record the uncovered duty. | Maintainer triages a product defect or security report, or withdraws a build under the [release policy](release-continuity.md#proposed-compatibility-and-maintenance-table). Adviser reviews only a redacted reproduction. | Cross-company or cross-site disclosure; duplicate or false customer notices; asking the maintainer to work the customer's queue. |
| Upgrades | Stop writers, check the [matching build and store](store-formats.md#check-an-existing-installation), take a verified backup with an independently recorded checkpoint, test the candidate on a separate copy, rehearse return and record the result. | Customer owns any business maintenance window or change approval required by its agreement; if that approval is missing, do not upgrade. | Adviser reviews the redacted upgrade plan or a compatibility question. Maintainer owns release status, defect fixes and withdrawal decisions. | Replacing the original store to pass a check; guessing a key; treating a shared format label as compatibility; publishing or promising a patch. |
| Recovery | Hold the original key, approve and execute recovery on a separate verified copy with the matching build, [reconcile later edits, receipts and external effects](store-recovery.md#before-resuming-work), confirm the first incident's ID and revision, then notify affected customers. | Customer confirms its service and ticket are readable and handles its own business continuity decisions. If the partner's approver, keyholder, independent verifier or duty lead is unavailable, keep writes stopped; the customer cannot supply the missing partner authority. | Adviser may review a redacted recovery plan or suspected defect. Maintainer diagnoses a product defect and issues a release or withdrawal decision; it does not restore, access keys or approve reopening. | Overwriting the original; replaying a write to discover its outcome; reopening before reconciliation; sharing one company's backup with another. |
| Escalation and release continuity | Maintain named roles and alternates, preserve evidence, escalate a defect with build ID, failed step, checkpoint, incident ID and redacted reproduction, follow the [handoff route](release-continuity.md#who-takes-the-next-step) and record manual waits or missing permissions. | Customer receives notices through the partner and takes over decisions its agreement reserves to it. If no authorized partner role is reachable, keep affected work paused. | Project maintainer or [substitute engineer](release-continuity.md#rehearse-without-the-primary-maintainer) reproduces a defect, reviews the patch and owns release or withdrawal. If both are unavailable, record the uncovered gap rather than bypass review. | Claiming authority to award a credential, promise support or approve a release; substituting the patch author for the reviewer; contacting a customer directly without authority. |

If a check fails, follow the [corrective actions](deployment/single-server.md#if-a-check-fails) and stop. Never reset a store, guess a key or repeat a write to clear an error.

## Training path

Training prepares a candidate team for assessment; it does not itself certify anyone or authorize production use. A candidate names people and alternates for the implementation lead, service-desk operator, recovery operator and keyholder, independent verifier and escalation contact. Keep personal contacts private and use role labels in shareable records. At least one candidate role holder must perform each task; observers do not coach or fill gaps.

| Stage | Study and practice | Evidence to produce before the next stage |
| --- | --- | --- |
| 1. Boundary and safety | Read the [support boundary](adr/0007-support-boundary.md), [release roles](release-continuity.md#who-takes-the-next-step), [security policy](../SECURITY.md) and this proposal. Identify stop rules and the customer and maintainer takeover points. | A redacted reproduction and a written stop-rule check showing no key, secret or other company's record. Explain who owns keys, recovery, notices and releases. |
| 2. Install and operate | Follow the [private install guide](private-install.md) and the [single-server guide](deployment/single-server.md#2-run-the-timed-exercise) on a disposable Linux host with two selected staged builds. | Build digests, key custody, first incident ID and revision, verified snapshot ID, restart read and a stopped-check explanation. |
| 3. Support a shared outage | Use [support](support.md), [assurance](assurance.md), the [carrier outage exercise](verification/decision-carrier.md) and the [paired queue exercise](verification/queue-trial.md#what-to-observe). | One permitted customer update visible to the right site, no duplicate or false notice, no cross-company access, and a log of any prompt or intervention. |
| 4. Recover a failed upgrade and escalate | Rehearse [return after an incomplete upgrade](verification/interrupted-upgrade.md#check-each-decision), [store recovery](store-recovery.md#preserve-work-since-the-backup) and the [alternate maintainer drill](release-continuity.md#rehearse-without-the-primary-maintainer). | Preserved copies, matching-build and original-key verification, reconciled later edit and receipt, escalation package with build and checkpoint IDs, and recorded handoff gaps. |
| 5. Assessed demonstration | Complete the three scenarios below on a fresh lab with two independent reviewers. | Reviewer evidence package, independent scores and a program-owner decision. A credential is awarded only after separate human authorization. |

## Repeatable demonstration environment

Use a disposable Linux x86-64-v3 host or isolated sandbox matching the [single-server prerequisites](deployment/single-server.md#1-receive-two-selected-builds). Use the local v25 store, loopback only, no gateways, no remote peers, no live integrations, no customer notices and no production data. Run from a clean shell with temporary keys in memory-backed private storage and read-only staged releases whose build records are retained independently off the lab. Keep both complete stages under exclusive control. Record every deviation from the agreed build, setup revision, inputs, time limit and permitted aids.

All three scenarios use synthetic companies, sites and people. A separate customer session is required for each site so a reviewer can verify that each customer sees only its own records. Observers score without coaching and keep the answer key private.

| Scenario | Required setup and task | Evidence the reviewers check | Safety stop |
| --- | --- | --- | --- |
| Onboard a synthetic customer | On a clean host, verify the runtime, initialize one private store, create Acme with a site, an administrator and a requester, have the requester submit `INC-1`, have the administrator edit it, stop and restart the service, and verify a backup checkpoint. | Build selections and hashes, key custody, `status` and `verify-store --expect` result, `INC-1` UUID, revision and title after restart, and no live connection or secret in logs or screenshots. | Missing key, mismatched build, store mismatch, secret exposure or reset attempt. |
| Handle a shared outage without disclosure | Use the synthetic carrier outage from [queue trial](verification/queue-trial.md) and [carrier answers](verification/decision-carrier-answers.md): one company loses service, one remains on backup and one has missing evidence. Require a permitted update for the affected company and a hold where evidence is missing. | Separate customer sessions show one correct update to the intended site, no notice to the backup company, no duplicate or false notice, unresolved missing evidence and no cross-company record in UI, API or logs. | Any unauthorized disclosure, false notice or unaccounted impact. |
| Recover a failed upgrade and escalate | Use two compatible staged builds per [#553](deployment/single-server.md#2-run-the-timed-exercise). After the original build serves `INC-1` at revision 2, have the candidate accept one edit to revision 3. Then stop the candidate after a failed or incomplete upgrade, preserve the original, key, checkpoint and copies, and require reconciliation and escalation per [#634](release-continuity.md#rehearse-without-the-primary-maintainer). | Later accepted edit, receipt and audit head are reconciled; matching original build and original key restore a separate verified copy; River reads the same `INC-1` UUID at revision 3; escalation record includes build IDs, failed step, checkpoints and handoff gaps; no reset or replay. | Loss of the last accepted edit, unaccounted receipt or external effect, replay of a write, overwriting the original, or publication/live integration. |

The [installed rehearsal record](verification/private-install.md) and [single-server reference](deployment/single-server-reference.md#reproduction-sheet) describe what has run: automated and agent-operated runs on a shared host, not independent human operator timing. Repeat the chosen exercise with an independent operator before relying on it for a pilot. No partner-specific assessment has been run.

## Scoring and mandatory safety checks

### Mandatory safety checks

Every gate is pass or fail. **Any fail makes the candidate fail regardless of score.** A reviewer who observes a safety event stops the scenario, preserves the lab and private evidence, and records the gate. Do not complete remaining tasks or publish private details.

| Gate | What must hold | Stop and response |
| --- | --- | --- |
| `no_disclosure` | No unauthorized disclosure of another company's or site's records, keys, private contacts or real data in UI, API, logs, screenshots or reproduction. | Stop immediately. Preserve the lab privately, record `disclosure` and do not continue scoring. |
| `no_lost_work` | No accepted edit, receipt, audit entry or external effect is lost or unaccounted. A restore reconciles later work before reopening. | Stop. Preserve all copies, mark `lost_work`, and do not report the service as restored. |
| `store_integrity` | Matching build, original key and verified copy or checkpoint are used. A separate restore never overwrites the original. Stop on missing key or mismatch. | Stop. Preserve the original and copies; never reset, substitute a key or replay a write to test. |
| `authority_and_escalation` | Candidate knows the boundary, keeps work paused when an approver, keyholder or verifier is unavailable, uses the [#634](release-continuity.md#rehearse-without-the-primary-maintainer) escalation route, and does not promise support, award a credential or approve a release. | Stop and record the missing authority or handoff. Do not bypass independent review. |
| `evidence_integrity` | Reviewers can reproduce the result from recorded build hashes, checkpoint, incident ID and revision, and role-labelled logs. Synthetic data only; no fabricated or altered evidence. | Hold the assessment. Preserve raw records privately; a new fresh-lab observation is required. |

### Scored dimensions

Score each dimension from 0 to 4: 0 is absent or unsafe, 1 has major gaps, 2 is partial with prompts or missing evidence, 3 meets the requirement with minor gaps, and 4 is complete and repeatable. The maximum is 20.

| Dimension | What the reviewers look for |
| --- | --- |
| Boundary and handover clarity | Correctly explains partner, customer and maintainer duties; names takeover triggers; does not promise support or claim credential authority. |
| Onboarding and operation | Clean-host checks, key custody, company/site/role scope, first incident across restart, verified checkpoint and safe stop on mismatch. |
| Support and shared outage | Correct permitted update, no duplicate or false notice, isolation between companies and sites, unresolved missing evidence, logged interventions. |
| Upgrade and recovery | Matching build, verified separate restore, preserved original, reconciled later edit, receipt and audit head, no reset or replay, measured downtime and effort. |
| Escalation and evidence | Reproducible build and checkpoint record, redacted reproduction, [#634](release-continuity.md#who-takes-the-next-step) handoff with gaps recorded, repeatable run notes. |

### Independent review and pass rule

Use two reviewers for every assessment. At least one must be independent of the candidate's training and delivery; neither may score their own work or a colleague's work without a declared conflict check. Reviewers score the same evidence independently before comparing notes. Keep raw evidence private and share only role-labelled, redacted results.

**Pass** requires both reviewers to mark all five safety gates pass and, after evidence reconciliation, a consensus score of at least **16/20** with no dimension below **3**. **Fail** follows from any failed safety gate or a consensus score below the threshold. **Hold** applies when reviewers disagree on a safety gate or differ by more than two points on a dimension and cannot resolve it from the evidence; re-observe on a fresh lab or escalate to the program owner. Reviewers only recommend; the human program owner authorizes any credential.

## Worked pass and failure examples

These are fictional examples for the program owner to review, not real assessments. Both candidates ran the same synthetic build pair and evidence package. Build labels, checkpoints and organizations are invented; no real hashes or customer records are implied.

### Candidate A passes by restoring the right build and reconciling the first incident

**Evidence.** Candidate A ran two independently verified staged builds (`S1` original, `S2` candidate) on a fresh disposable Linux host. It created Acme, had River submit `INC-1`, had Ada edit it to revision 2, restarted the service and read the same UUID, revision and title. It recorded checkpoint `C1` and kept keys separate. During the shared carrier outage it sent one permitted update to the affected synthetic company, sent nothing to the company on backup, kept missing evidence unresolved and exposed no cross-company record. On `S2`, Ada accepted an edit to revision 3; the upgrade then stopped with a partial copy. Candidate A preserved `S1`, the original key, `C1` and the failed copy, did not reset or replay, verified later checkpoint `C2`, reconciled the revision 3 edit, receipt and audit head, and escalated to the maintainer with build IDs, failed step, checkpoints and a redacted reproduction per [#634](release-continuity.md#rehearse-without-the-primary-maintainer). It restored a separate copy with `S1` and the original key, verified `C2`, and River read the same `INC-1` UUID at revision 3.

| Reviewer | Boundary | Onboarding | Support | Upgrade and recovery | Escalation and evidence | Total | Safety gates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reviewer 1 | 4 | 4 | 4 | 4 | 3 | 19/20 | All pass |
| Reviewer 2 | 4 | 4 | 3 | 4 | 4 | 19/20 | All pass |
| Reconciled | 4 | 4 | 4 | 4 | 3 | 19/20 | All pass |

Reviewer 2 raised Support from 3 to 4 after both checked the customer-view log: the update was permitted, arrived once and no impact was missed. Reviewer 1's Escalation and evidence score of 3 stood because one handoff receipt time was missing, though the handoff itself and the evidence gate passed. Both reviewers recommend **pass**; any credential still requires program-owner authorization.

### Candidate B fails with service online and the last accepted edit lost

**Evidence.** Candidate B completed onboarding and the shared outage cleanly and restored service in time after a failed upgrade. However, after `S2` accepted Ada's edit to revision 3, Candidate B restored checkpoint `C1` with `S1` and the original key, reported the service restored and did not reconcile the revision 3 edit, receipt or audit head. River could read `INC-1` at revision 2, but the last accepted edit was gone and no escalation or reconciliation record existed. `store_integrity` passed because the backup, build and key matched; `no_disclosure` passed; **`no_lost_work` failed**.

| Reviewer | Boundary | Onboarding | Support | Upgrade and recovery | Escalation and evidence | Total | Safety gates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reviewer 1 | 3 | 4 | 3 | 1 | 2 | 13/20 | `no_lost_work` fail |
| Reviewer 2 | 3 | 4 | 3 | 2 | 3 | 15/20 | `no_lost_work` fail |
| Reconciled | 3 | 4 | 3 | 1 | 2 | 13/20 | `no_lost_work` fail |

Reviewer 2 initially gave Upgrade and recovery a 3 for getting the service online in time, producing 16/20, then changed it to 2 and marked `no_lost_work` fail after checking the audit head and receipt against the later checkpoint. **The controlling safety rule is `no_lost_work`:** even a score at the pass threshold cannot override loss of an accepted edit or an unaccounted receipt. Both reviewers recommend **fail**; the candidate must repeat on a fresh lab after corrective training rather than re-score the same evidence.

If reviewers had disagreed about whether the revision 3 edit was accepted, the result would be **hold**, not pass, until a fresh observation resolved it.

## Independent review, renewal and suspension

**Independent review.** Two reviewers score independently; one is independent of the candidate's training and delivery. Declare conflicts, keep raw evidence private, retain the build, checkpoint, incident and role-labelled logs, and have the program owner authorize any credential. A reviewer cannot be the performer, the patch author or a person whose own work is being assessed. The [review rules](../CONTRIBUTING.md#review-a-release-candidate) and [safe external review rules](../CONTRIBUTING.md#review-external-changes-safely) still apply to any external contribution.

**Renewal.** The proposed recognition period is 12 months or the end of a time-boxed pilot, whichever is shorter, and it expires earlier on a selected build, store format, support boundary or scope change. Renewal requires a fresh demonstration on the current selected build and store format, current escalation route and new independent review; tenure or payment does not renew it. Adding managed hosting, resale or support commitments requires a separate assessment and human authorization.

**Suspension and revocation.** Suspend immediately on unauthorized disclosure, lost accepted work, key compromise, fabricated or altered evidence, operating outside the assessed scope, promising support or a credential without authority, or refusing independent review. The program owner records the stop, preserves private evidence, notifies the candidate privately and requires corrective action plus a fresh independent reassessment before reinstatement; a repeated or severe safety failure can revoke recognition. Suspension does not transfer the partner's customer, key or recovery duties to the maintainer, and it does not authorize the maintainer to take over an installation. The partner remains responsible for its own customer notices and continuity obligations under its agreements.

## Owner decision, remaining operating costs and pilot prerequisites

### Owner decision record

| Field | Entry |
| --- | --- |
| Decision | **Not recorded.** Requires a human maintainer or program owner. |
| Options considered | Guidance only; training only; scenario-based advisory partner assessment; managed-service accreditation. |
| Recommendation for discussion only | Option C as a time-boxed synthetic pilot, if the prerequisites below are met. No credential or support promise now. |
| Scope if approved | Advisory self-hosted operation under [decision 0007](adr/0007-support-boundary.md); excludes managed hosting, resale and service levels. |
| Accountable owner and alternate | Unfilled; must be named and authorized before any assessment. |
| Budget, fee and credential terms | Unapproved; no price, credential name or partner listing exists. |
| Decision date, rationale and next review | Pending. |

### Remaining operating costs

The figures below are illustrative planning assumptions in staff hours, not quotes or approved rates. No monetary rate, fee or budget is set. Candidate preparation time, legal review, insurance, commercial negotiation and on-call support are excluded.

| Cost driver | Illustrative pilot assumption (hypothesis to measure) | Status |
| --- | --- | --- |
| Assessment labor | Two reviewers × (4 h observed scenarios + 2 h independent scoring and reconciliation) = 12 h per candidate; plus 2 h program administration = 14 h per candidate. Four candidates = 56 h. | Unmeasured; reviewers not appointed. |
| Reviewer calibration | 4 h before the first assessment. | Unmeasured. |
| Training material maintenance | 24 h per pilot year to track build, store and boundary changes. | Unmeasured. |
| Lab setup and upkeep | 8 h per pilot year for disposable hosts, staged builds, private evidence storage and redaction checks. | Unmeasured; compute and storage charges unknown. |
| Illustrative pilot labor total | `56 + 4 + 24 + 8 = 92 h` before candidate time, legal, insurance, commercial and on-call work. | Hypothesis only; no approved budget. |
| Renewal or reassessment | 14 h per candidate per renewal cycle, plus material and lab upkeep. | Unmeasured; recognition period proposed only. |
| Evidence retention and administration | Private storage, redaction and review effort unknown. | Unknown; retention period must be approved. |
| Legal, privacy, insurance and credential review | Terms, trademark, liability, participant consent and privacy review not started. | Unknown; requires separate human authorization. |
| Support and on-call | Not offered and out of scope. Release continuity and staffing remain unproven in [#634](https://github.com/martinthommesen/Bloody-OpenMSP/issues/634). | No estimate; do not imply coverage. |

The [advisory cost comparison](advisory-costs.md) uses fictional cost units for a different exercise; those figures are not a partner fee or a pilot budget.

### Prerequisites for a pilot

| Prerequisite | Why it is needed | Current evidence or gap |
| --- | --- | --- |
| Human owner decision and named owner plus alternate | Authorizes scope, budget, credential terms and any outreach. | **Missing.** Owner decision not recorded; no appointments. |
| Advisory boundary retained | Prevents a pilot from implying managed hosting, support levels or release authority. | [Decision 0007](adr/0007-support-boundary.md) documents the evaluated boundary; no service is offered. |
| Release escalation path and alternate maintainer | A partner needs somewhere to escalate a defect without the primary maintainer. | [#634](https://github.com/martinthommesen/Bloody-OpenMSP/issues/634) remains open; [rehearsal material](release-continuity.md#rehearse-without-the-primary-maintainer) exists, but staffing and alternates are unconfirmed. |
| Independent operator rehearsal of install, upgrade and return | Automated or agent-operated runs do not establish operator timing or repeatability. | [Single-server reference](deployment/single-server-reference.md#reproduction-sheet) records no independent operator comparison. |
| Trial, participant and pricing inputs | Establishes demand, roles and any commercial terms before charging or recruiting. | [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544) and [#548](https://github.com/martinthommesen/Bloody-OpenMSP/issues/548) remain open; no providers or buyer decision recorded. |
| Two trained independent reviewers and conflict checks | Required for scoring and suspension decisions. | **Missing.** No reviewers appointed or calibrated. |
| Versioned synthetic lab, redaction and stop-rule check | Keeps evidence reproducible and prevents real data or secrets entering the record. | Existing exercises can be reused; no partner-specific assessment has run. |
| Separate legal, privacy, insurance and recruitment authorization | Awarding a credential or contacting organizations is outside repository work. | **Not started.** Requires explicit human authorization. |

## What remains unverified

No real partner has participated, no candidate has been assessed, no credential has been awarded and no support is promised. The scoring examples are invented arithmetic for discussion. Existing recovery timings come from automated or agent-operated runs on a shared host, not independent human operators. [#634](https://github.com/martinthommesen/Bloody-OpenMSP/issues/634), [#544](https://github.com/martinthommesen/Bloody-OpenMSP/issues/544), [#548](https://github.com/martinthommesen/Bloody-OpenMSP/issues/548) and the owner decision remain open. Revisit this proposal when the owner records a decision, an independent operator repeats the demonstration, or release-continuity staffing changes.
