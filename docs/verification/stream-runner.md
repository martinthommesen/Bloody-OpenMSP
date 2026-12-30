# Check an interrupted transfer after restart and restore

Use `--stream` to check that the five-scope [interruption exercise](record-stream.md) survives a PostgreSQL restart and a logical restore. The [runner](../../.agents/skills/guide-setup/try_postgres.blood) creates both clusters and the archive. It accepts only a synthetic trial. Keep customer data and credentials out of the environment.

## Run the comparison

Follow the [account and installation checks](postgres-runner.md#exercise-the-private-database) first. Use an unprivileged Linux x86-64 account, the [pinned Blood compiler](../toolchain.md) and matching PostgreSQL tools and libpq. From the checkout root, substitute your absolute PostgreSQL binary directory in this example.

```sh
(
    unset OPENMSP_TEST_MEASURE OPENMSP_TEST_CYCLES
    blood run .agents/skills/guide-setup/try_postgres.blood -- --stream /usr/lib/postgresql/17/bin "$(/usr/bin/id -un)"
)
```

For a separate target installation, append its absolute binary directory after the username. The runner accepts 17 to 17, 18 to 18 and a logical upgrade from 17 to 18. Keep `--stream` first after the argument separator. Either timing mode prevents a stream run.

Record the two private paths the runner prints before startup. In each phase the owner checks the [record layout and grants](postgres-runner.md#check-the-record-layout) before the restricted client connects. Both flags must be true and the format must be `record-qualification/12`. The full dump uses `--quote-all-identifiers --load-via-partition-root` so the target routes each row through its own partition rules.

| Phase | What the runner checks |
| --- | --- |
| Fresh | The [interruption test](../../tests/postgres/stage_resume.blood) stages the synthetic source, exercises lost replies and applies the later writes. The final inventory and records establish the two fingerprints after the [owner query](return-inventory.md) agrees. |
| Reopen | The source server restarts on the same data. A [read-only test](../../tests/postgres/stage_readback.blood) reconstructs the evidence without importing again. Both fingerprints must match Fresh and the owner query must pass before the dump. |
| Restored | The target restores the private dump. The same read-only test and owner query must agree with Fresh. |

Each native run must report one uncached direct pass. The restricted client checks the [contents of all five scopes](return-records.md). The runner supplies the inventory fingerprint to the [owner SQL](../../tests/postgres/return_inventory.sql). In one read-only transaction the owner [rechecks the session and layout](../../tests/postgres/private_owner.sql) and looks for extra scopes that row security could hide. Require exit zero and exactly two rows, each containing `1`.

Require exit zero and this final line on standard error after both clusters stop and both private directories have been removed.

```text
PostgreSQL stream comparison passed. Fresh, reopened and restored native runs each executed=1 passed=1 failed=0 skipped=0 refused=0 cached=0
```

A failed phase leaves the comparison unconfirmed. Use the reported phase and stage to distinguish a layout or privilege failure (`Grants`), a native test or fingerprint failure (`Live`) and an owner inventory failure (`Records`). If the run stops unexpectedly or retains either directory, follow the [interruption procedure](postgres-runner.md#if-the-runner-is-interrupted). Start another trial with fresh directories. A pass covers this fixture and these installations only. It does not establish crash recovery, a production cutover or protection against concurrent writers.

## Check the runner offline

These checks use synthetic process replies and need no database. Start at the checkout root.

```sh
cd .agents/skills
blood test guide-setup/stream.blood guide-setup/stream_model.blood --engine native
cd ../..
```

Require four passing tests with no skips or refusals. Both models must return a nonempty exhaustive `Proved` verdict.

| Model | Bounds and invariant |
| --- | --- |
| [PostgresProfileArguments](../../.agents/skills/guide-setup/stream.blood) | 3 states and 9 edges. In each timing mode, check four argument forms with or without the stream option and a separate target, plus twelve malformed forms. Only the unmeasured mode admits a stream run. |
| [PostgresStream](../../.agents/skills/guide-setup/stream_model.blood) | 9 states and 128 edges. Fresh can establish three fingerprint pairs, each carried through Reopen and Restored. Each of the seven active states tries eighteen responses, including blank rows and padded values. An empty grants result must stop the trial before the restricted client runs. The runner must select the expected test and connection, stop at the first refusal, preserve earlier evidence and accept only matching readbacks and exact owner results. A failed or completed trial can only restart from Fresh. |

The [native controls](../../.agents/skills/guide-setup/stream_model.blood) also reject missing, repeated, malformed or extra evidence and unsuccessful test summaries. They check the final status with missing results, uncertain shutdown and failed cleanup. The models exercise the argument parser and qualification steps. They exclude arbitrary paths and account names, host environment discovery, operating system process control, database execution and filesystem cleanup. See the [shared lifecycle checks](postgres-runner.md#what-the-model-proves) for the archive and directory conditions.
