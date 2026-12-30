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

If no attempt produced an intact receipt, retry with `--begin`. Otherwise use `--after` with the latest intact receipt across all attempts. Recovery verifies each committed scope’s progress binding and rejects records or memberships in any uncommitted scope. After a successful trial pass, the stream reissues any missing receipt before committing another scope.

## Live interruption exercise

[Start a fresh private cluster](stage-lab.md) on Linux x86-64. Use a new, empty qualification database for this test alone. Stay in that shell with the matching PostgreSQL library. Do not supply a store key. Run only the named test with its three settings.

```sh
(
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES
    export OPENMSP_TEST_STREAM=1 OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 1800s blood test tests/postgres/stage_resume.blood --engine native --show-output
)
```

Require exit 0, `PostgreSQL stream recovery verified.` and one executed and passed test with no cached result, skip or refusal. A timeout leaves the trial unconfirmed. Without `OPENMSP_TEST_STREAM=1`, the ordinary suite checks the configuration parser only. An invalid setting must fail. The [admission model](record-read-cycles.md) checks which fixture each accepted mode selects. The [environment test](../../tests/postgres/stage_resume.blood) checks that a stream profile excludes the alarm fixture and a fresh alarm profile excludes the stream fixture.

The [live test](../../tests/postgres/stage_resume.blood) rejects an unsupported subscription in the last company before any commit. A second source has five scopes, including a numeric company and a company known only to the directory. A stopped writer simulates lost replies. Fresh sessions [compare the target](../../tests/postgres/stage_resume/inventory.blood) and check that a partial transfer refuses both commands and an atomic retry. A complete transfer must reconcile without changes. A later write that only saves a reply must block another transfer.

The same exercise checks [read-only comparison](verify-stage-protocol.md) on the empty target and after one, two, four and five confirmed scopes. Only the complete target with the correct source and trusted checkpoint may pass. Compare both successful receipts to the digest computed independently from all six progress rows. A later saved reply must block comparison even if the journal and transfer fingerprint stay the same. Check that each comparison leaves the target inventory and source unchanged.

This trial leaves the target populated. [Stop it](stage-lab.md#stop-the-cluster) and preserve evidence of any failure. Use a separate cluster for the [restart and restore comparison](postgres-runner.md).
