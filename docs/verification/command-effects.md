# Check a command from discovery to commit

Run from one clean checkout with the [locked tools](../development.md#build-and-test). Record `git rev-parse HEAD HEAD^{tree}`, `blood --version`, the host and the check results together. The full check builds the executable before running the disposable CLI exercise. Do not reuse a binary or a test result from another tree.

```sh
BLOOD_NO_VERDICT_CACHE=1 blood run .agents/skills/check.blood
./openmsp methods --json
```

On Windows use `.\openmsp.exe` and set `$env:BLOOD_NO_VERDICT_CACHE = '1'` before the check. To repeat just discovery and the three traces after building:

```sh
blood run .agents/skills/guide-setup/try_store.blood
blood test tests/operations.blood tests/state/reference.blood tests/state/reference_roles.blood tests/state/access.blood tests/state/receipt_modes.blood tests/state/command_effects.blood --engine native --format=json
```

## Reconcile the method list

1. [The CLI exercise](../../.agents/skills/guide-setup/try_store.blood) runs `methods --json` without credentials. It requires a nonempty, unique list of six-field descriptors and compares it to `call Schema` on a new local company. It rejects unknown retry policies and requires `write` for **every** policy except `read_only`.
2. These interfaces share a producer. [Discovery assertions](../../tests/operations.blood) therefore check the typed result against every [route](../../kernel/routes.blood) and exact wire name, including the three owners below. As [documented](../commands.md), `domain` identifies the [dispatch arm](../../application/dispatch.blood), not a role or the task grouping in the reference. The reference does not maintain a second domain registry.
3. [The reference test](../../tests/state/reference.blood) resolves every indexed heading once and compares read/write mode, access, scope and retry. [Role checks](../../tests/state/reference_roles.blood) compare the published capabilities. For each command and role the [access model](../../tests/state/access.blood) checks nine states and eight edges. For each command [key admission](../../tests/state/receipt_modes.blood) checks eight states and seven edges against receipt identity creation, including malformed and boundary keys. This checks admission, not the success of every possible request body.

## Observe the saved effects

The [native test and prefix model](../../tests/state/command_effects.blood) calls `run_command` on two synthetic companies. The host test uses temporary encrypted v25 files and a controlled clock. Each check reopens the store. It compares [verified seal heads, journal and receipt counts](../../adapters/database/verification.blood), not file timestamps or a command's success flag.

| Tenant command and owner | Native assertion | Finite scope |
| --- | --- | --- |
| [ListWebhookDeliveries](../reference/delivery.md#listwebhookdeliveries) · `event_hub` · `admin` · `read_only` | [check_delivery_list](../../tests/state/command_effects.blood) compares distinct projected IDs, subscription, attempts, status, last HTTP status, next attempt time and journal position to the stored rows. No payload, lease, audit seal or unexpected field; unchanged snapshot even with a key. | Before and after writes, subscription, status and empty dead-letter filters and a denied staff read. No paging or service notice subscriptions in this fixture. |
| [ClaimDelivery](../reference/delivery.md#claimdelivery) · `event_hub` · `worker` · `no_receipt` | [check_delivery_claim](../../tests/state/command_effects.blood) matches the grant to the saved revision, actor, lease digest, subscription version, callback URL, attempt and next due time. It checks `unavailable` and `expired_deliveries`; one journal change per grant, no new delivery or receipt. | No selector or a stale destination stays idle; explicit key rejected; one eligible subscription, idle at 59 seconds, replacement at 60 with a different lease. No external send. |
| [TransitionWorkItem](../reference/workspace.md#transitionworkitem) · `operations` · `staff` · `replay` | [check_transition_replay](../../tests/state/command_effects.blood) rejects a disallowed transition and a stale first request without changing work, history or the key. Resolution with title and priority edits changes the work and clock once, with one status entry, delivery and receipt. Current access recovers the original reply without another write. | One client, one incident, a Unicode key. A staff edit hides the record (404 on retry); restoring visibility recovers the first reply, not the edited revision. |

[Scope and capability checks](../../kernel/access.blood) precede [snapshot acquisition](../../adapters/database/transactions.blood). The transaction samples time after acquisition and [authorizes](../../application/authorization.blood) before looking up a receipt. A matching fingerprint still goes through [current visibility](../../application/receipts.blood). A new command reaches the [handler](../../application/dispatch.blood); [execution](../../application/command.blood) processes eligible shared signals and the [outbox](../../domains/deliveries/outbox.blood) from the new journal range before retaining a keyed result. Changed partitions and receipts commit together. A failed operation discards provisional changes. A `commit_unknown` is **not** a confirmed refusal: [reconcile it](command-commit.md#reconcile-an-uncertain-outcome) before another attempt.

`CommandEffects` exhausts seven prefixes and six edges: pending → leased, then either early → replaced or resolved → hidden → restored. Each prefix uses fresh simulated storage and time with the same adapter and assertions. The two leaves are intentional. This is not all interleavings or a simulation of physical power loss. Separate [delivery revisions](../../tests/state/delivery_revision.blood) (16 states, 256 edges), [incident storage](../../tests/state/incident_storage.blood) (4, 20) and [host retries](../../tests/incident_storage/v25.blood) check cancellation, conflicting requests and tenant isolation.

## Qualify a result

- Require `Proved` and the asserted nonzero state and edge counts, not just [calls to proof APIs](../../.agents/skills/review-architecture/proofs.blood). [The suite](../../.agents/skills/suite.blood) joins required native test IDs and names to completed observations at the same Blood head. Require zero cached results for a fresh baseline. Do not count a listing, a compile error, a refusal, a timeout or a skipped branch as an executed proof.
- Run the supported host jobs. Target exclusions require the recorded Linux-only reason. Host branches still matter: for example [Windows artifact exploration](../../tests/state/windows_artifact.blood) runs only on Windows even when the enclosing test passes elsewhere. A passing Linux job cannot replace it.
- For sensitivity use a separate disposable checkout. Change **one** expectation, such as the listed count, returned lease revision or restored retry reply. Rerun the affected file uncached. Require a native `Failed` observation at the intended assertion or invariant; then restore the file and require `Complete`. A wrong command name is not a failed lookup of a record: [scoped refusals](../../tests/state/scoped_commands.blood) distinguish them in 16 states and 96 edges, checking status, actor, company and both partitions.
- Check [malformed entries](../../tests/state/command_entry.blood), [clock handoff](../../tests/state/handoff.blood), [contention](../../tests/database/contention.blood), [queue pressure](../../tests/transport/admission_gate.blood), [rollback and uncertain commits](../../tests/state/command_commit.blood), [restart](dependencies.md) and [interrupted or refused transfers](store-format.md) separately. The transfer is a test-only rehearsal, not an in-place migration.
- Keep [dependency grants](dependencies.md), [toolchain selection](../toolchain.md), [PostgreSQL qualification](postgres-build.md) and [policy preview/submit conformance](../../tests/state/assurance/policy_input.blood) distinct. Recheck on the integrated revision after a compiler or route change. Record any mismatch with the failing command, observed effect and correction or remaining gap; none of these tests authorizes a release, live transfer or automatic retry.

## Recorded check

On 2 January 2027, a local macOS 27.3.1 arm64 check used Blood 0.0.23 (`d1b78d0b`) and the locked package files. `blood check` passed for both packages; `blood lint` exited 0 with existing advice. The contributor package passed the architecture layer check, the proof caller check, the uncached native suite (165 passed, 0 failed, 0 skipped and 0 refused, including 15 guide tests) and the `workflows` build. The guide text checks validated local links, headings, JSON examples and literal test paths without executing examples.

Native application linking and the three command traces were not run on this host because OpenSSL 3 development libraries were unavailable (only LibreSSL 3.3.6 was installed). Hosted Linux, macOS and Windows jobs are the delivery gates for the application, build, architecture and platform checks. The [dependency grant](dependencies.md) remains outstanding upstream ([#615](https://github.com/martinthommesen/Bloody-OpenMSP/issues/615)), and a second engineer's upgrade qualification ([#632](https://github.com/martinthommesen/Bloody-OpenMSP/issues/632)) is separate. The [PostgreSQL workflow](postgres-build.md) ([#636](https://github.com/martinthommesen/Bloody-OpenMSP/issues/636)) and [typed command policy](../commands.md#extend-a-reviewed-command) ([#637](https://github.com/martinthommesen/Bloody-OpenMSP/issues/637)) checks are recorded separately.
