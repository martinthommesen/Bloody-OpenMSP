# Check a Linux image offline

Build an image that checks its own runtime without a compiler, database mount, credentials, listener or external connection. The [Dockerfile](../../deploy/oci/Dockerfile) installs one [staged Linux release](native.md) with the client libraries and time-zone data for the [runtime check](verify-runtime.md). The default process exits after that check. Running a service, attaching a persistent volume and enabling remote access require separate qualification.

Use a trusted Linux x86-64-v3 host, a local Docker Engine with BuildKit, Buildx and delegated cgroup v2 controllers for CPU, memory and process limits, Bash, GNU coreutils and an unprivileged account. Access to a Docker socket grants control over that daemon. Use a dedicated builder. Keep the host, daemon and build context under your control throughout.

## Prepare the inputs

1. Stage the release using the [native procedure](native.md#stage-on-the-build-host). Retain the approved binary digest and the separately recorded manifest digest. Keep the original staged directory unchanged.
2. Preload the pinned Linux amd64 base from the [Ubuntu official image](https://hub.docker.com/_/ubuntu). Verify its manifest against the digest in the Dockerfile. The base supplies the loader, C runtime and OpenSSL. It lacks the Oslo zone and the [PostgreSQL client](../verification/postgres.md) libraries. A Linux binary can require `libpq.so.5` at process startup even when the command uses only local storage.
3. Obtain the paths in the [package list](../../deploy/oci/ubuntu-amd64.sha256) from the [Ubuntu archive](https://archive.ubuntu.com/ubuntu/). Preserve the paths under a private directory. Check the hashes against the signed Ubuntu 26.04 `resolute` and `resolute-updates` main amd64 indexes. The list includes tzdata, [libpq5](https://packages.ubuntu.com/resolute/libpq5) and its missing dependencies. On an update review the full set against the base, update the list and its SHA-256 in the Dockerfile, then repeat the build and checks. A missing library or zone must stop the build.

Use a connected staging machine or an approved offline mirror to acquire the verified inputs. In a disconnected build the local builder must already have the base and frontend. The network setting below applies to build steps. Registry and image transfer are separate from those steps.

## Build without a store or keys

From the checkout root, set `release` to the absolute staged directory, `MANIFEST_SHA256` to the independently retained SHA-256 of `SHA256SUMS` and `UBUNTU_PACKAGES` to the absolute directory containing `pool/main`. Set `DOCKER_SOCKET` to the local daemon's absolute Unix socket path. Use a fresh private context so no unrelated files are sent to the builder.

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
cp -- deploy/oci/ubuntu-amd64.sha256 "$trial/context/"
while read -r digest package
do
    mkdir -p -- "$trial/context/${package%/*}"
    cp -- "${UBUNTU_PACKAGES:?select the verified packages}/$package" "$trial/context/$package"
done < deploy/oci/ubuntu-amd64.sha256
(cd "$trial/context" && sha256sum --check --strict ubuntu-amd64.sha256)
env -i HOME="$trial/client" PATH=/usr/local/bin:/usr/bin:/bin \
    "$docker_bin" --config "$trial/client" --host "unix://$socket" \
    buildx build --builder default --platform linux/amd64 \
    --network none --load --iidfile "$trial/image.id" \
    --build-arg "MANIFEST_SHA256=${MANIFEST_SHA256:?select the manifest digest}" \
    --file deploy/oci/Dockerfile "$trial/context"
image=$(cat "$trial/image.id")
```

The empty client configuration and environment prevent a saved context or builder selection from redirecting this build. Install Buildx as a trusted system plugin. The default builder must use the selected local daemon's Docker driver.

The build checks the manifest and all six files, verifies the package list and installs all eleven pinned packages, and runs the installed binary as UID and GID 10001. Keep the generated image ID with the build record. Check the builder and release evidence before running it. Avoid publishing a development build.

## Run the checks

With the same shell and local daemon, use the [Blood runner](../../.agents/skills/guide-setup/try_container.blood). The ID from `image.id` must match the local image ID reported by that daemon's `docker image inspect`. It must be `sha256:` plus 64 lowercase hexadecimal digits. Tags and remote endpoints are rejected.

```bash
blood run .agents/skills/guide-setup/try_container.blood -- "$docker_bin" "$socket" "$image"
```

Require exit zero and just the expected ID on standard output. The runner checks the image identity, OS, architecture, user, entry point and default arguments. It checks the Docker driver and controllers before starting any containers. A [rootless daemon](https://docs.docker.com/engine/security/rootless/tips/#limiting-resources) with no cgroup driver can accept resource flags and ignore them. If the engine check fails, inspect `docker info` on the same daemon and confirm that it has all three controllers.

The runner uses three fresh containers. Each has a private cgroup namespace, no external network, no Linux capabilities, a read-only root filesystem and a 64 MiB temporary filesystem at `/tmp`.

1. Read [the cgroup v2 limits](https://docs.kernel.org/admin-guide/cgroup-v2.html) inside the first container with `/usr/bin/cat`. Require `100000 100000` in `cpu.max` for one CPU with the [default Docker period](https://docs.docker.com/engine/containers/resource_constraints/#cpu), `536870912` bytes in `memory.max` and `128` tasks in `pids.max`. A missing file, different value or daemon warning stops the check.
2. Run the default command and require readiness.
3. Add an extra argument and require a usage error without a success report.

The readback checks the first container’s configuration. Verify actual enforcement and application behavior under load separately on each host.

For a refusal, check the named step and inspect the daemon locally. The container checker withholds child output. If the image build ran the check and logged a fault, follow the [runtime recovery instructions](verify-runtime.md#diagnose-a-failed-check). If the command failed to start, check the executable and runtime libraries. A warning on a child process's error stream can invalidate the observed result. A 240-second client timeout can leave a container running. Identify it by its exact image ID and start time before stopping it. Remove only the disposable context and image from this exercise once no longer needed. Keep the verified release and evidence.

For the [optional Kubernetes exercise](kubernetes.md), independently verify, record and preload the **platform manifest digest** for the approved Linux amd64 image. The local image ID alone does not establish that digest. A multi-platform index can refer to several manifests.

## Check the runner

From the checkout root, enter the contributor package and run the checks.

```sh
cd .agents/skills
blood test guide-setup/container_model.blood --engine native
```

The [model](../../.agents/skills/guide-setup/container_model.blood) requires an exhaustive `Proved` result over 45 states and 405 transitions. It varies five steps and nine process outcomes, checks that failures prevent the next step or a success receipt, and permits a fresh attempt. The native cases also check the arguments and image configuration. These simulated outcomes do not establish daemon access, image provenance or host resource enforcement.
