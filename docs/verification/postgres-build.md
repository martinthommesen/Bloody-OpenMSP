# PostgreSQL build directory

Run the [source workflow tests](../../tests/state/postgres_build_workflow.blood) from the checkout root:

```sh
blood test tests/state/postgres_build_workflow.blood --engine native --show-output
```

The [Linux source build](../toolchain.md#ci-postgresql-source-build) needs a place for its private build root. These tests trace `RUNNER_TEMP` in the `postgres-source` build step, from the unprivileged account check up to `repo=$PWD`. Other steps have similar checks. Editing one of those does not exercise this fragment.

| Check | What can fail |
| --- | --- |
| `source_preconditions` on every host | A change to the reviewed bytes or extraction boundaries fails the digest check. Review the diff before updating the single digest. The 1,507 extracted bytes agree in the archived `workflow-evidence` tree, [#616](https://github.com/martinthommesen/Bloody-OpenMSP/pull/616) and [#639](https://github.com/martinthommesen/Bloody-OpenMSP/pull/639). |
| `PostgresSourcePolicy` on every host | `source_temp` supplies absent, empty, `/` and a path with a space. The portable classifier checks these inputs against `expected_pg_source`. It cannot detect a Bash behavior change after repinning. The other account, tool, cache and evidence checks still inspect shell text. For example, the cache directory test is pinned, but a regular file in place of the cache has no separate refusal case here. |
| `observe_precondition` on Linux and macOS | Bash runs the extracted fragment in a clean environment with substituted account, UID and host and disposable files. `PreReady` must exit 0 and reach the marker in the working directory. `PreTempRoot`, `PreTempMissing` and `PreTempEmpty` must exit 1 without the marker. The private fixture directory must remain empty in every case. The test never uses the supplied value as a cleanup target. Windows runs the portable checks only. |
| `PostgresSource` on Linux | Compare the observed results with the same `expected_pg_source` used by the portable model. Other cases exercise controlled tools, process outcomes and cleanup. The preconditions finish before `mktemp`; the separate lifecycle tests cover trap installation, stopping and preserving or removing a created root. |
| [Full CI job](../../.github/workflows/blood.yml) | Use the runner's actual identity, permissions, tools and temp directory, create the root, build and exercise PostgreSQL 18.7, then check shutdown and cleanup. A successful build exercises the accepted environment. Deliberately refused inputs stay in the disposable fixtures. |

Both decision models require exhaustive `Proved`. Adding the empty value takes each from 47 states and 2,209 edges to 48 and 2,304: 4 accepts, 28 refusals (16 precondition refusals), 3 removals, 1 removal after failure and 12 preserved roots. The whole file still has 12 tests on Linux and 5 with 7 Linux-only skips on macOS and Windows. There is one extra Bash invocation on Linux and macOS and no additional build job.

To check sensitivity in disposable copies, change only the `postgres-source` build step's `test "$RUNNER_TEMP" != "/" ||` and review and repin `source_preconditions` each time. With `[[ "$RUNNER_TEMP" != / ]] ||` all 12 Linux tests passed. With `test "$RUNNER_TEMP" != "/forbidden" ||` the portable model passed, but `PostgresSource` reported a `PreTempRoot` violation: the script reached the marker for `/`. Both controls stop before root creation. Discard both copies.
