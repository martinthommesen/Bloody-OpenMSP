# Check the private PostgreSQL preparer

[Prepare a target](stage-lab.md) when a staging, recovery or comparison exercise needs an empty `qualification` database. Use a trusted checkout on Linux x86-64. The [preparer](../../.agents/skills/guide-setup/prepare_stage.blood) uses installed PostgreSQL tools. It runs once and retains the directory. It never selects the application store or uses a store key. It refuses `PG*`, `OPENMSP_*`, `LD_LIBRARY_PATH` and `LD_PRELOAD` variables even when empty.

## What the operator gets

Run `prepare-stage --synthetic BIN CLIENT_LIB ACCOUNT` only as shown in the [lab procedure](stage-lab.md#start-an-empty-cluster). Never pass an existing cluster path. Use a single normalized absolute path for each directory. Avoid control characters, colons, semicolons and dollar signs. The tool rejects them before it sets the library path. The [prerequisite check](../../.agents/skills/guide-setup/prepare_tools.blood) verifies the OS account and the versions of `postgres`, `pg_ctl`, `initdb`, `psql`, `pg_dump` and `pg_restore`. Keep the checkout, binaries, libraries and OS account under your exclusive control. The tool does not verify package provenance.

1. The program reserves a private directory under sticky `/tmp` and reports `RESERVED` before initializing the cluster. Keep both lines of output in a private file.
2. It starts its own PostgreSQL process with checksums, synchronous writes, no TCP listener and a private Unix socket on port 57543. The [startup checks](../../.agents/skills/guide-setup/prepare_checks.blood) confirm the owner connection and create the restricted login and database.
3. The [application preflight](postgres-preflight.md) checks that login before schema installation. After installation the preparer checks the [same layout and grants](postgres-runner.md#check-the-record-layout) as the comparison runner. The owner must see one row in `work.record_layout` with both `attached` and `isolated` true and `record_format` equal to `record-qualification/12`. A mismatch stops preparation before the client and empty-table checks. The application can read the view and use the parent tables. It has no direct grants on any leaf.
4. After checking the restricted client, the owner counts all four logical tables in one unfiltered snapshot. Require zero rows in `work.records`, `work.members`, `work.source_snapshot` and `work.transfer_progress`. The first two counts include all attached partitions. A restricted login with no selected company could see zero records in a populated database.
5. The preparer stops its own process. It verifies exit, both directory identities, private permissions and absence of the PID, socket and socket lock. Only then can it report `STOPPED`.

The `openmsp-stage/1` notice format is independent of the database layout. Both notices identify the socket directory, OS account, PostgreSQL version and device and inode of the reserved directory. The second also identifies the data directory. Identifiers are decimal strings to preserve all digits. The file helps you find the right directory. It grants no access and establishes no transfer or backup.

## If preparation stops

- **Exit 2** means the host, arguments, environment or installation did not pass the prerequisite check. Start in the checkout root with the clean invocation in the lab guide. Check executable permissions, the installed versions, both libpq links and the built preflight program.
- **Exit 1, interruption or malformed output** leaves the result unconfirmed. Preserve the log and any reserved directory. Never import into it or continue partial initialization. Check the failing phase, correct the cause and prepare a fresh target.
- **Uncertain shutdown** requires inspection first. Use the original account and trusted tools. Confirm the exact directory, process owner, data directory and socket before following the [shutdown procedure](stage-lab.md#stop-the-cluster). Never signal a process based only on a PID in a file. A missing response or socket is insufficient evidence of shutdown.

After **successful setup**, a later interruption during import requires the [same target](stage-lab.md#recover-an-interrupted-shell) and original transfer inputs. A fresh empty database cannot establish whether an earlier transfer committed.

## Verify the controls

Run the offline tests from the checkout root.

```sh
cd .agents/skills
blood test guide-setup/postgres_setup_model.blood guide-setup/prepare_tools_model.blood guide-setup/prepare_checks_model.blood guide-setup/prepare_stage_model.blood --engine native
blood test guide-setup/postgres_model.blood guide-setup/postgres_completion.blood guide-setup/stream.blood guide-setup/stream_model.blood --engine native
cd ../..
```

Require nonempty exhaustive `Proved` results, no refusals and no skips.

| Model | States | Transitions | What must hold |
| --- | ---: | ---: | --- |
| [Prerequisites](../../.agents/skills/guide-setup/prepare_tools_model.blood) | 30 | 900 | Only the valid account, tool set, environment, files and host pass. |
| [Shared setup](../../.agents/skills/guide-setup/postgres_setup_model.blood) | 14 | 196 | Six setup stages share success replies, including the owner’s empty database check. The preparer never runs the [three temporary checks](postgres-runner.md#check-the-temporary-comparisons) or the durable alarm trial. |
| [Database checks](../../.agents/skills/guide-setup/prepare_checks_model.blood) | 63 | 567 | Seven steps and nine response conditions enforce order and stop on the first missing or incorrect reply. |
| [Stopped target](../../.agents/skills/guide-setup/prepare_stage_model.blood) | 48 | 768 | Across four server outcomes and twelve filesystem observations, only a verified, stopped server with both directories intact can issue the second notice. |

The [completion model](postgres-runner.md#what-the-model-proves) also checks preparation against ten invalid grant replies. The models use simulated effects. They exclude OS scheduling, power loss and the behavior of installed binaries.

Run the [lab](stage-lab.md) on matching 17 and 18 installations separately. Check that preparation leaves no active server before you restart it. After restart require a successful preflight and `require_layout` before the [transfer](stage-cli.md). Finish with the [owner check](stage-owner.md) and a clean stop. This local trial uses one OS identity and temporary storage. It cannot qualify unattended service startup, durable hosting, remote authentication or failover.
