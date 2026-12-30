# Check a Linux image offline

Build an image and confirm it contains the [staged Linux release](native.md) you approved. The [Dockerfile](../../deploy/oci/Dockerfile) installs the release and time-zone data. Its default process runs the [disposable runtime check](verify-runtime.md) and exits. The offline runner also [checks the release](verify-release.md) against your staging record. Neither check needs a compiler in the image, a database mount, credentials, a listener or an external connection. Running a service, attaching a persistent volume and enabling remote access require separate qualification.

Use a trusted Linux x86-64-v3 host, a local Docker Engine with BuildKit, Buildx and delegated cgroup v2 controllers for CPU, memory and process limits, Bash, GNU coreutils and an unprivileged account. Access to a Docker socket grants control over that daemon. Use a dedicated builder. Keep the host, daemon and build context under your control throughout.

## Prepare the inputs

1. Stage the release using the [native procedure](native.md#stage-on-the-build-host). Retain the approved binary digest and the separately recorded SHA-256 of `SHA256SUMS`. Use the latter as `MANIFEST_SHA256` for both the build and the trial. It has 64 lowercase hexadecimal digits with at least one nonzero digit and no `sha256:` prefix. Keep the original staged directory unchanged.
2. Preload the pinned Linux amd64 base from the [Ubuntu official image](https://hub.docker.com/_/ubuntu). Verify its manifest against the digest in the Dockerfile. The base supplies the loader, C runtime and OpenSSL. It lacks the Oslo zone.
3. Obtain `tzdata_2026f-0ubuntu0.26.04.1_all.deb` from the [Ubuntu archive](https://archive.ubuntu.com/ubuntu/pool/main/t/tzdata/). Check the package hash against the signed Ubuntu 26.04 `resolute-updates` main index. If the archive has advanced, review the new package, update the pin and repeat the checks. Do the same when updating the base or runtime libraries. A missing library or zone must stop the build.

Use a connected staging machine or an approved offline mirror to acquire the verified inputs. In a disconnected build the local builder must already have the base and frontend. The network setting below applies to build steps. Registry and image transfer are separate from those steps.

## Build without a store or keys

From the checkout root, set `release` to the absolute staged directory, `MANIFEST_SHA256` to the independently retained SHA-256 of `SHA256SUMS` and `TZ_PACKAGE` to the absolute package filename. Set `DOCKER_SOCKET` to the local daemon's absolute Unix socket path. Use a fresh private context so no unrelated files are sent to the builder.

```bash
set -euo pipefail
umask 077
docker_bin=$(type -P docker)
socket=$(realpath "${DOCKER_SOCKET:?select a local Unix socket}")
test -S "$socket"
trial=$(mktemp -d "$HOME/openmsp-image.XXXXXXXX")
mkdir "$trial/context" "$trial/client"
for name in openmsp LICENSE package.blood package.lock INSTALL.md RELEASE.json SHA256SUMS
do
    cp -- "${release:?select the staged release}/$name" "$trial/context/$name"
done
cp -- "${TZ_PACKAGE:?select the verified package}" "$trial/context/tzdata_2026f-0ubuntu0.26.04.1_all.deb"
env -i HOME="$trial/client" PATH=/usr/local/bin:/usr/bin:/bin \
    "$docker_bin" --config "$trial/client" --host "unix://$socket" \
    buildx build --builder default --platform linux/amd64 \
    --network none --load --iidfile "$trial/image.id" \
    --build-arg "MANIFEST_SHA256=${MANIFEST_SHA256:?select the manifest digest}" \
    --file deploy/oci/Dockerfile "$trial/context"
image=$(cat "$trial/image.id")
```

The empty client configuration and environment prevent a saved context or builder selection from redirecting this build. Install Buildx as a trusted system plugin. The default builder must use the selected local daemon's Docker driver.

The build checks the manifest and all six files, checks and installs the pinned package, and runs the installed binary as UID and GID 10001. Keep the generated image ID with the build record. Check the builder and release evidence before running it. Avoid publishing a development build.

## Run the checks

With the same shell and local daemon, use the [Blood runner](../../.agents/skills/guide-setup/try_container.blood). The ID from `image.id` must match the local image ID reported by that daemon's `docker image inspect`. It must be `sha256:` plus 64 lowercase hexadecimal digits. Tags and remote endpoints are rejected. Supply the independently retained native release digest as the fourth argument.

```bash
blood run .agents/skills/guide-setup/try_container.blood -- "$docker_bin" "$socket" "$image" "$MANIFEST_SHA256"
```

Require exit zero and just the expected ID on standard output. The runner checks the image identity, OS, architecture, user, entry point and default arguments. It checks the Docker driver and controllers before starting any containers. A [rootless daemon](https://docs.docker.com/engine/security/rootless/tips/#limiting-resources) with no cgroup driver can accept resource flags and ignore them. If the engine check fails, inspect `docker info` on the same daemon and confirm that it has all three controllers.

The runner starts four fresh containers in sequence. Each has a private cgroup namespace, no external network, no Linux capabilities, a read-only root filesystem and a 64 MiB temporary filesystem at `/tmp`.

1. Read [the cgroup v2 limits](https://docs.kernel.org/admin-guide/cgroup-v2.html) inside the first container with `/usr/bin/cat`. Require `100000 100000` in `cpu.max` for one CPU with the [default Docker period](https://docs.docker.com/engine/containers/resource_constraints/#cpu), `536870912` bytes in `memory.max` and `128` tasks in `pids.max`. A missing file, different value or daemon warning stops the check.
2. Run `verify-release --expect "$MANIFEST_SHA256"` in `/opt/openmsp`. The check needs a genuine, readable `/proc/self/exe`. After confirming the executable and staged files, it runs the disposable probe. The runner requires exit zero, empty standard error and exactly `{"ready":true,"release_sha256":"<pin>"}` followed by one LF. Here `<pin>` stands for the supplied native digest. A generic readiness line or a different digest stops the trial before the remaining checks.
3. Run the default command and require the separate `{"ready":true}` line.
4. Run `verify-runtime extra` and require its usage error without a success report.

The readback checks the first container’s configuration. Verify actual enforcement and application behavior under load separately on each host.

If any check fails, the runner stops before printing the image ID. Discard incomplete output on a write failure. Check the named step and inspect the daemon locally. For `Release`, check the independent staging record, installed files and access to procfs. Rebuild from a verified release if they disagree. A successful default command alone cannot identify the release. Check the runtime libraries and time-zone package if either probe fails.

A warning on a child process's error stream can invalidate the result. A 240-second client timeout can leave a container running. Identify it by its exact image ID and start time before stopping it. Remove only the disposable context and image from this exercise once no longer needed. Keep the verified release, its digest and the image ID together with the evidence.

For the [optional Kubernetes exercise](kubernetes.md), independently verify, record and preload the **platform manifest digest** for the approved Linux amd64 image. The local image ID alone does not establish that digest. A multi-platform index can refer to several manifests.

## Check the runner

From the checkout root, enter the contributor package and run the checks.

```sh
cd .agents/skills
blood test guide-setup/container_model.blood --engine native
```

Require no skips or refusals. The [model](../../.agents/skills/guide-setup/container_model.blood) requires an exhaustive `Proved` result over 54 states and 486 transitions. It crosses six exact command positions with nine process outcomes. Each refusal must stop before the next command and leave standard output empty. The native cases also check argument rejection, image configuration, release receipts and a fresh attempt. These simulated outcomes do not establish daemon access, image provenance, procfs availability or host resource enforcement.
