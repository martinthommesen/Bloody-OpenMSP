# Evaluate recurring advice for self-hosted OpenMSP

## Decision

On 1 January 2027 the maintainer chose to [evaluate recurring advice](https://github.com/martinthommesen/Bloody-OpenMSP/issues/545) for self-hosting managed service providers (MSPs). Troubleshooting and upgrade reviews could fund core maintenance while the MSP keeps control of operations, customer data and keys.

Self-service alone provides no contracted funding. One-off setup help eases adoption but brings irregular income. Hosting could help teams without operators, but adds recovery duties without proven staffing or key custody.

OpenMSP remains [experimental](../../SECURITY.md). Use synthetic data locally. This decision launches no service, sets no fee and promises neither staffing nor service levels. The [MIT license](../../LICENSE) is unchanged.

## Operate without a contract

Keep security fixes, isolation, access controls, audit, recovery checks, export tools and their instructions open.

- **Install.** [Check the runtime](../deployment/verify-runtime.md). [Encrypt private data](../private-install.md) with AES-256-GCM and store the key separately. Restrict access by company, site, role and current assignment. Keep HTTP on trusted loopback. Disable remote peers without verified post-quantum exchange and authentication.
- **Upgrade.** Stop writers, keep the [matching build](../store-formats.md#check-an-existing-installation) and take a consistent backup. Record the original snapshot ID independently off-host. [Verify a separate restore](../store-recovery.md) before testing the upgrade. Stop on mismatch. Never replace the original to bypass a check.
- **Leave.** Inventory [dependencies](../dependencies.md), records, attachments and holds. Check permitted exports for completeness and readability at the destination before revoking access. Never give one company the shared backup. [Single-company recovery](https://github.com/martinthommesen/Bloody-OpenMSP/issues/546) remains unproven.

## Who does the work?

| Duty | Advice for self-hosting | Managed hosting, not selected |
| --- | --- | --- |
| Infrastructure and patches | MSP pays for and monitors infrastructure, tests and applies patches. Adviser reviews the plan. | Host pays for and monitors infrastructure, tests and applies patches with MSP approval. |
| Incidents and data | MSP handles incidents, access, retention and notices. Adviser sees only a redacted reproduction. | Host handles platform incidents and alerts the MSP. MSP directs access, retention and customer notices. |
| Recovery | MSP holds keys, backs up, approves the recovery point, restores and verifies. | Host backs up and restores under supervision. MSP controls keys, approves and verifies. Runtime key access needs testing. |

Assume weekday daytime help only from either adviser or host. These annual estimates per installation assume ten ordinary months, two peak months and four upgrades:

| Illustrative work | Small MSP (hours) | Larger MSP (hours) |
| --- | --- | --- |
| Advice, six hours of administration and one hour per upgrade review | 10 × 1 + 2 × 3 + 6 + 4 = 26 | 10 × 2 + 2 × 5 + 6 + 4 = 40 |
| Operations including two hours per upgrade | 10 × 4 + 2 × 6 + 8 = 60 | 10 × 10 + 2 × 16 + 8 = 140 |

With hosting, the support team takes on both rows: 86 or 180 hours, excluding incidents, standby and development. For self-hosting, [compare a year of advisory costs](../advisory-costs.md) using the same workloads.

## An upgrade fails at 02:00 on Saturday

Only the MSP holds the original database key. Assume the operator making the change is present and authorized to stop writes, pause workers, preserve originals and send a private alert outside OpenMSP.

- **Self-hosted:** The MSP operator stops the change and alerts the incident lead and affected customers.
- **Managed:** The host operator stops the change and alerts the MSP. Only the MSP notifies downstream companies. Those notices stall if its duty lead is unavailable.

**Both restores are blocked:** the MSP approver, keyholder and independent verifier are unreachable. Without the operator, even containment and initial notice lack cover. Keep writes stopped until the verifier reconciles the approved restore with the latest accepted edits, receipts and [external effects](../store-recovery.md#before-resuming-work) and the MSP authorizes reopening.

## When to reconsider

The maintainer will revisit after a second reader [reproduces the quotes](https://github.com/martinthommesen/Bloody-OpenMSP/issues/548) and operators [rehearse recovery](https://github.com/martinthommesen/Bloody-OpenMSP/issues/553), or sooner if custody, coverage or funding assumptions fail. Check whether renewals could cover the work and leave time for core fixes.

Retain MSP authority in [partner assessments](https://github.com/martinthommesen/Bloody-OpenMSP/issues/549) and the [alternate maintainer drill](https://github.com/martinthommesen/Bloody-OpenMSP/issues/634). On-call and release cover remain unproven.
