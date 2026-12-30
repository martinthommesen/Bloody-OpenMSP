# Compare records after a restart or restore

## Read back a populated trial

Stay in the shell from the [live interruption exercise](record-stream.md#live-interruption-exercise) with the same account, client library and private socket. Keep that cluster running and leave its records unchanged. Save both original `PostgreSQL return` lines before running this command from the checkout root.

```sh
(
    unset OPENMSP_TEST_RECOVERY OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES OPENMSP_TEST_INVENTORY OPENMSP_TEST_CHECKED_ALARM
    export OPENMSP_TEST_STREAM=1 OPENMSP_TEST_SOCKET="$SOCKET" OPENMSP_TEST_USER="$ACCOUNT"
    export BLOOD_NO_VERDICT_CACHE=1 LD_LIBRARY_PATH="$CLIENT_LIB"
    timeout 1800s blood test tests/postgres/stage_readback.blood --engine native --show-output
)
```

Require exit 0, `PostgreSQL stream readback verified.` and one executed and passed test with no cached result, skip or refusal. Compare the `inventory` and `records` lines byte for byte with the saved pair. A timeout, missing line or mismatch leaves the comparison unconfirmed. The test can pass without contacting PostgreSQL when the profile is unset.

Run the [owner check](return-inventory.md) with the original inventory fingerprint to include scopes the client cannot see. Follow the [shutdown procedure](stage-lab.md#stop-the-cluster) when finished. To exercise a restart and restore automatically, run the [stream runner](stream-runner.md) in a separate lab.

## Check the model offline

Run this offline check from the checkout root with the [pinned toolchain](../toolchain.md). Leave the PostgreSQL test settings unset.

```sh
blood test tests/state/return_records.blood --engine native
```

Require both tests to pass and a nonempty exhaustive `Proved` verdict for [ReturnRecords](../../tests/state/return_records.blood).

## What the two fingerprints cover

The [owner inventory](return-inventory.md) binds the transfer and checkpoint generations. It can stay the same when two observations contain different records. The [readback](../../tests/postgres/stage_readback.blood) also hashes the transfer fingerprint followed by five distinct record digests in transfer order. Each input is 64 lowercase hexadecimal characters. Changing a digest or swapping two changes the result.

The [inventory reader](../../tests/postgres/stage_resume/inventory.blood) includes sealed records and selection entries. It sorts text keys bytewise and positions numerically. The [fresh exercise](record-stream.md) and the later readbacks use the same five synthetic scopes. The readback checks all five partitions in one read-only transaction and reports only aggregate fingerprints after commit and close. Compare both against the fresh result.

## Model bounds

The model checks 120 states and 1,920 transitions. It crosses five scope positions with eight content cases and three transfer fingerprints. It tries unchanged, replaced, exchanged, repeated, short, uppercase, missing and surplus digests. The transfer fingerprint can be original, different or absent. Only complete inputs produce fingerprints. A separate test checks the late receipt at generation four and a substitution that leaves the owner inventory unchanged.

The model checks how the application combines observations. It assumes authenticated inputs and excludes SQL execution, restarts, backup integrity and concurrent writers. The live fixture checks up to 200 records and 200 selection entries per scope. These checks do not qualify a production handoff.
