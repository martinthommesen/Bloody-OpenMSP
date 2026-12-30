# Verify interruption and resumption

Use [the operator procedure](stage-stream.md) for a disposable copy. Use the checks below to test the [stream protocol](../../adapters/database/postgres/stage_stream.blood) with controlled interruptions. The stream and [atomic import](record-stage.md) share the same encrypted header, owner bindings and completion record.

## Offline checks

Run from the checkout root with the [pinned toolchain](../toolchain.md). Leave all `OPENMSP_TEST_*` settings unset. Let Blood select the engine for generated inputs.

```sh
blood test tests/postgres/stage_stream.blood tests/postgres/stage_prefix.blood tests/stage_stream_cli.blood
blood test tests/state/record_stream.blood tests/state/record_prefix.blood tests/state/stage_stream_cli.blood --engine native
```

Require a nonempty exhaustive `Proved` verdict for each model.

| Model | Bounds | Required result |
| --- | --- | --- |
| [RecordPrefix](../../tests/state/record_prefix.blood) | 34 states, 272 edges. One to four scopes and eight actions. | The [admission check](../../adapters/database/postgres/stage_prefix.blood) allows `--begin` with zero or one committed scope. `--after` requires a positive ordinal and matching binding for the last committed scope or its immediate predecessor. The next scope must contain no records or memberships. After an uncertain commit the model blocks writes until recovery checks the target, even if the receipt and target positions agree. |
| [RecordStream](../../tests/state/record_stream.blood) | 24 states, 144 edges. One to four scopes and six incidents. | Stop on failed output. Allow at most one confirmed owner without a receipt. Reissue the missing or terminal receipt. Never finish on an incomplete or failed source read. |
| [StageStreamCli](../../tests/state/stage_stream_cli.blood) | 53 states, 2,809 edges. Begin, ten ordinal forms crossed with four binding forms, seven output cases and five failures. | The [parser and writer](../../adapters/stage_stream_cli.blood) accept canonical arguments, match the trusted checkpoint and report failures without private details. |

These checks use typed outcomes and simulated output. They exclude server execution, host identity, crash durability, message loss outside the writer, concurrent changes and access to unrelated scopes.

## What a failed stream leaves behind

If `stage-stream` fails to write a receipt, it stops and the confirmed scope stays committed. If the commit response is lost, the attempted scope may be absent or already committed. Keep both stores isolated. [Recover the stream](stage-stream.md#recover-an-interrupted-stream) with the same frozen source, key, trusted snapshot ID and target.

Repeat [`require_layout`](stage-lab.md#start-an-empty-cluster) on the original target. Stop on a mismatch. The [prefix check](../../adapters/database/postgres/stage_prefix.blood) requires attached, isolated partitions and the current membership format before reading the [transfer header](../../adapters/database/postgres/transfer.blood). An empty parent scan alone cannot establish that a scope is empty.

If no attempt produced an intact receipt, retry with `--begin`. Otherwise use `--after` with the latest intact receipt across all attempts. Recovery verifies each committed scope’s progress binding and rejects records or memberships in any uncommitted scope. After a successful trial pass, the stream reissues any missing receipt before committing another scope.

## Live interruption exercise

Use the steps below to inspect a private database yourself. For a separate run that also restarts PostgreSQL and restores a logical backup, use the [stream runner](stream-runner.md). For a [physical standby](record-standby.md), prepare the second server before this exercise. Each run needs its own empty target.

[Start a fresh private cluster](stage-lab.md) on Linux x86-64. Use a new, empty qualification database for this test alone. Stay in that shell with the matching PostgreSQL library. Do not supply a store key. Run only the named test with its three settings.

```sh
(
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_STREAM=1 OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 1800s blood test tests/postgres/stage_resume.blood --engine native --show-output
)
```

Require exit 0, `PostgreSQL stream recovery verified.` and one executed and passed test with no cached result, skip or refusal. Retain the two lines beginning `PostgreSQL return`. Use `inventory` for the [owner check](return-inventory.md) and `records` to [compare the stored contents](return-records.md). A timeout leaves the trial unconfirmed.

With the profile unset, this test checks the configuration parser only. An invalid setting must fail. The [admission model](record-read-cycles.md) checks which fixture each accepted mode selects. The [environment test](../../tests/postgres/stage_resume.blood) checks that a stream profile excludes the alarm fixture and a fresh alarm profile excludes the stream fixture.

The [live test](../../tests/postgres/stage_resume.blood) rejects an unsupported subscription in the last company before any commit. A second source has five scopes, including a numeric company and a company known only to the directory. The writer simulates losing the first receipt after commit. A second `Begin` request must reproduce that receipt before the stream advances. Fresh sessions [compare the target](../../tests/postgres/stage_resume/inventory.blood) and check that a partial transfer refuses both commands and an atomic retry. A complete transfer must reconcile without changes. A later write that only saves a reply must block another transfer.

The same exercise checks [read-only comparison](verify-stage-protocol.md) on the empty target and after one, two, four and five confirmed scopes. Only the complete target with the correct source and trusted checkpoint may pass. Compare both successful receipts to the digest computed independently from all six progress rows. A later saved reply must block comparison even if the journal and transfer fingerprint stay the same. Check that each comparison leaves the target inventory and source unchanged.

## Check a return after new writes

Use the same [live exercise](#live-interruption-exercise). It performs the following steps inside a temporary directory. Do not point a running service at either copy.

| Acme generation | Committed outcome in PostgreSQL | Check |
| --- | --- | --- |
| 1 | Original alarm and a subscription registered after ingestion | The staged source still matches its trusted checkpoint. |
| 2 | A saved reply for the existing acknowledgement state | The audit head stays fixed. Another import must fail. |
| 3 | Acknowledgement, two audit entries, a pending delivery and another reply | Rebuild a [new encrypted store](../../tests/postgres/stage_resume/rebuild.blood) and reopen it. Leave the original frozen. |
| 4 | A late request saves another reply without changing the alarm | Recover that reply, reject the first copy, take a fresh copy at an unused path and compare it with a new read-only transaction. |

The [return exercise](../../tests/postgres/stage_resume/return.blood) checks two lost replies. First it [recovers the acknowledgement](return-acknowledgement.md) that changed the alarm and queued a notification. It checks the provisional write, confirms rollback to generation 2, then commits once and looks for the saved reply, audit seal and pending delivery at generation 3. Generation 2 can prove what happened during this trial. It cannot qualify a return copy.

For the second request, the exercise predicts the late reply in memory from the verified generation 3 copy. It runs the write provisionally in PostgreSQL, checks that the new receipt exists, then closes the transaction to roll it back. A fresh read-only transaction must see exactly generation 3 and no late receipt. An ordinary command retry here could create the missing receipt and return the same alarm.

After confirming rollback, the harness commits that command once and withholds the reply from the [reader](../../tests/postgres/stage_resume/late.blood). A fresh read-only transaction checks current access and the original operator, key and request body. It must recover the exact saved reply at generation 4. Only the new receipt may change Acme’s logical contents. The transfer, other four scopes, pending delivery and journal must stay fixed. Reusing the key to request a release must fail. Count a reply or an expected refusal as evidence only after the read transaction commits and the session closes successfully. Neither observation may change the target or the first copy.

The [replay exercise](../../tests/postgres/stage_resume/replay.blood) checks all three saved replies, conflicting requests and current access on the second copy. Another operator and the same actor in an administrator role must each get a stale version error when they reuse the original claim key. Releasing the acknowledgement moves the alarm from revision 2 to 3 exactly once there. Both new journal entries must name the releasing operator and the acknowledgement command. Both delivery jobs stay pending without an attempt or lease. The fixture checks up to 200 records and 200 selection entries per scope. One company exists only in the directory and must still be empty.

[Check the final inventory as the database owner](return-inventory.md) before stopping the target. The initial owner query must still reject a target with later writes. Neither a successful comparison nor a quiet session proves that the next writer is fenced. In a real handoff, a missing reply, unconfirmed commit, unexplained difference or possible late write means **stop**. Keep the original and candidate separate. See the [cutover requirements](../adr/0006-record-storage.md).

To check the safeguards without a server, leave the profile settings unset and run these selections from the checkout root.

```sh
blood test tests/postgres/stage_resume/inventory.blood tests/postgres/stage_resume/rebuild.blood tests/postgres/stage_resume/replay.blood --engine native
blood test tests/state/return_generation.blood tests/state/return_owner.blood --engine native
blood test tests/postgres/stage_resume/late.blood tests/state/return_late.blood --engine native
```

Require nonempty exhaustive `Proved` verdicts. The [generation model](../../tests/state/return_generation.blood) crosses 15 nondecreasing pairs of generations 1 through 5 with 27 checks. Its 405 states and 11,610 edges cover a new write, recapture and repeated inspection. Only identical, complete [observations](../../tests/postgres/stage_resume/acceptance.blood) at generation 3 or 4 qualify. A separate property checks 48 generated substitutions with seed 26104. If it fails, retain the token and follow the [replay steps](../verification.md). The [owner model](return-inventory.md#verify-the-comparison) checks the final fingerprint.

The [reply models](../../tests/state/return_late.blood) cover 5 states each. Require 67 edges for the [first acknowledgement](return-acknowledgement.md) and 59 for the repeat decision. Both test 14 inspections before and after observing rollback or commit. Twelve cover ordinary inspection, withdrawn access, a changed body or key, another transfer or owner, a different checkpoint, altered receipts or order, changed history, an unexpected or missing delivery and an uncertain read commit.

Two more inspections combine withdrawn access with a failed read commit and a changed request with an uncertain read commit. In both cases the read error takes precedence. Only a confirmed inspection may return an outcome. The harness can advance from an observed rollback to a controlled commit because it knows the first writer has closed. The separate `LateReceipt` property tries 32 substitutions with seed 38801.

The live test withholds a successful answer and uses a confirmed rollback. The offline checks supply typed read errors. They do not interrupt a live connection, inject a driver cleanup failure or withdraw database write privileges. A prior image alone cannot prove rollback or authorize a retry. The models assume authenticated observations. They exclude storage failures, concurrent writers, physical crash recovery, external effects and comparison of arbitrary company histories. The live exercise uses five synthetic scopes on one host.

This trial leaves the target populated. [Stop it](stage-lab.md#stop-the-cluster) and preserve evidence of any failure. Use a separate cluster for the [restart and restore comparison](postgres-runner.md).
