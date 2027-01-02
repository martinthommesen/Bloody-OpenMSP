# Run a disconnected Kubernetes qualification Job

Use this optional exercise to check a staged Linux x86-64-v3 image that includes `verify-runtime`. The Pod runs `/opt/openmsp/openmsp verify-runtime` once per start. It initializes a disposable store with synthetic data, runs a command, checks status, reopens the store and checks a named time zone. It needs no compiler, cloud identity, application credentials, external listener or persistent volume.

**Scope.** This checks a local runtime in a sandbox. It does not provision a cluster or qualify any cloud, production readiness, throughput, backups or failover. Keep the [v25 store](../store-formats.md) off network filesystems. Never point this Job at an installation or use it to start replicas. See the [separate qualification plan, target matrix and service recovery procedure](../verification/kubernetes.md) before interpreting a pass.

## Decide whether the lab can run it

Use a disposable cluster with a supported Kubernetes release. An authorized administrator must supply a trusted management path, offline node access and an unused `openmsp-qualification` namespace name. Follow the [security policy](../../SECURITY.md). Require verified post-quantum protection for remote paths, including administration, log collection and artifact transfer. If the platform cannot meet the requirements, stop at offline rendering and record the cluster run as blocked.

| Candidate | Additional checks before scheduling |
| --- | --- |
| Amazon EKS | Use EC2 Linux nodes with a supported [network policy engine](https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy.html). For VPC CNI, verify [strict mode](https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy-configure.html) from Pod startup. Restrict [instance metadata](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) separately. This exercise excludes Fargate. |
| Azure AKS | Use a Linux pool with [policy enforcement](https://learn.microsoft.com/en-us/azure/aks/use-network-policies), such as Azure CNI Powered by Cilium. Verify [metadata isolation](https://learn.microsoft.com/en-us/azure/aks/imds-restriction) on the actual pool and reject workload identity injection. |
| Google GKE | Use Standard nodes with [network policy enforcement](https://cloud.google.com/kubernetes-engine/docs/how-to/network-policy), such as Dataplane V2. Block the [metadata server](https://cloud.google.com/kubernetes-engine/docs/concepts/workload-identity). This workflow requires node access for preloading and excludes [Autopilot](https://cloud.google.com/kubernetes-engine/docs/concepts/autopilot-security). |
| On premises | Verify the actual Linux runtime, node isolation, offline preload, policy enforcement and admission settings. Reserve the nodes for the lab. |

The following gates apply everywhere.

1. Verify the guest CPU and operating system support x86-64-v3 on every eligible node. The architecture label `amd64` alone cannot establish this. Require the Node authorizer and [NodeRestriction](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) with administrator-controlled labels. Only after verifying the node and image may an administrator set `openmsp.node-restriction.kubernetes.io/qualification=linux-amd64-v3`. Repeat after replacement, reboot or cache eviction.
2. Require [restricted Pod admission](https://kubernetes.io/docs/concepts/security/pod-security-standards/) with no exemption. Reject extra containers, mounts, credentials, image substitutions and changes to the sandbox before any Pod can start. Disable automatic mesh and identity injection. The dedicated [service account](../../deploy/kubernetes/service-account.json) must have no bindings, cloud associations or image pull secrets. Both it and the Pod [disable token mounting](https://kubernetes.io/docs/concepts/security/service-accounts/).
3. Independently enforce isolation from first startup, including node services and metadata. [Network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) need a compatible plugin, combine additively and allow traffic to and from the local node. Require separate node or sandbox isolation. The lab must allow no other workloads or policies that grant traffic.
4. Confirm the sandbox can run as UID and GID 10001 with all capabilities dropped, the runtime's default seccomp policy and a read-only root. Give each Pod its own empty memory-backed `/tmp` with group 10001 and a 64 MiB limit. Disable swap and core dumps. [Memory-backed volumes](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) count against memory use. Measure peak use against the trial budget of one CPU, 512 MiB memory including scratch and 32 MiB local ephemeral storage.

## Stage the exact image

On a trusted build station, verify the release provenance and its [OCI image manifest](https://github.com/opencontainers/image-spec/blob/v1.1.1/manifest.md). Set `OPENMSP_MANIFEST_DIGEST` to the approved `sha256:` plus 64 lowercase hexadecimal digits. For an [image index](https://github.com/opencontainers/image-spec/blob/v1.1.1/image-index.md), select the Linux amd64 child manifest. Verify that blob against the approved digest, its configuration and layer digests, the numeric user `10001:10001` and the executable entrypoint. A digest of the index, archive, binary or image configuration cannot identify the selected manifest.

Complete the [disconnected image checks](oci.md) first. Keep the independently verified staging receipt for all seven files, the tested local image ID and the approved platform manifest digest separate. The [renderer](../../.agents/skills/guide-setup/kubernetes.blood) accepts only the digest and writes JSON to standard output. An index or configuration digest also has the right syntax. Do not transfer the rendered Job on that basis.

Use Bash, GNU coreutils, `cmp`, `tar` and the [pinned tooling](../development.md) from the trusted checkout root. This Linux check requires an OCI index as the tested local image ID, as with the Docker containerd image store. Retain `image`, `docker_bin`, `socket` and `trial` from the disconnected build. For that **locally built** image only, export its raw content-addressed blobs into a new private directory. Never unpack an untrusted archive. Keep both directories under exclusive control.

```sh
set -euo pipefail
umask 077
bundle=$(realpath "$(mktemp -d)")
layout=$(realpath "$(mktemp -d)")
archive="$layout/image.tar.part"
timeout --kill-after=10s 240s env -i HOME="$trial/client" PATH=/usr/local/bin:/usr/bin:/bin \
    "$docker_bin" --config "$trial/client" --host "unix://$socket" \
    image save "${image:?use the tested OCI index ID}" -o "$archive"
size=$(stat -c %s "$archive")
(( size >= 1024 && size % 512 == 0 ))
tail -c 1024 "$archive" | cmp -n 1024 - /dev/zero
tar -xf "$archive" -C "$layout" blobs/sha256
blood run .agents/skills/guide-setup/kubernetes.blood -- "${OPENMSP_MANIFEST_DIGEST:?select the approved platform manifest}" > "$bundle/job.json"
cp deploy/kubernetes/{namespace,network-policy,resource-quota,service-account}.json "$bundle/"
blood run .agents/skills/guide-setup/check_job.blood -- \
    "$image" "$OPENMSP_MANIFEST_DIGEST" "$layout/blobs/sha256" "$bundle"
```

The export has 240 seconds plus 10 seconds to terminate. A failed or timed-out client, incomplete tar blocks or missing pair of zero end blocks stops the procedure before extraction. The archive is scratch only. Never resume a partial export or reuse its layout, even if files are present. Check the local daemon and start again with fresh directories.

Require exit zero and just the approved platform digest on stdout. The [input check](../../.agents/skills/guide-setup/check_job.blood) verifies the index hash, exactly one Linux amd64 selection, the selected manifest, runtime configuration and every referenced compressed layer by size and SHA-256. It compares the exact renderer output with the [review copy](../../deploy/kubernetes/job.json.in) and the other four files byte for byte with the checkout. It does not execute, decompress or authenticate the publisher of an image. It makes no cluster calls.

This narrow profile accepts OCI v1 metadata up to 1 MiB each, 1 to 32 gzip layers up to 256 MiB each and 512 MiB total, and the fixed non-root command, working directory and PATH. Use canonical absolute input directories, single-link regular files, no aliases, no extra bundle files and no edits. On failure, stop: check the tested index and approved child, regenerate from intact inputs and repeat with fresh paths. Never replace a pin with one read from a suspect copy. Transfer only the five approved JSON files as a bundle. Transfer and verify the exact image and evidence separately. Recheck after transfer before preload; if the check cannot run, leave the result blocked.

Have the node administrator import the verified image offline using the node runtime's supported procedure. Preserve the exact repository and digest below in the image store used by the kubelet. A workstation's image cache is insufficient. With [crictl](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/) configured for that same local CRI endpoint, check each eligible node.

```sh
image="openmsp.invalid/qualification/openmsp@${OPENMSP_MANIFEST_DIGEST:?select the approved platform manifest}"
crictl inspecti --quiet -o json "$image"
```

Require a successful lookup by that reference and an exact `$image` match in the [reported repository digests](https://github.com/kubernetes/cri-api/blob/v0.36.0/pkg/apis/runtime/v1/api.proto#L1595-L1599). Record the associated runtime image ID separately. The ID alone may identify the configuration. If the reference is missing, changed by import or requires a credential check that cannot run offline, stop. Keep [imagePullPolicy Never](https://kubernetes.io/docs/concepts/containers/images/). Verify the node can also start its Pod sandbox without network downloads.

## Admit and observe the Job

Use one Bash session with GNU `timeout` and `jq` in the verified bundle directory on the operator station. Set `LAB_CONTEXT` to the independently confirmed lab context. Use fresh creates so an occupied name stops the exercise. The [namespace](../../deploy/kubernetes/namespace.json) requests the latest [restricted admission policy](https://kubernetes.io/docs/concepts/security/pod-security-admission/). Record the actual version.

```sh
set -euo pipefail
kubectl --context "${LAB_CONTEXT:?select the authorized lab}" create --validate=strict -f namespace.json
kubectl --context "$LAB_CONTEXT" create --validate=strict -f network-policy.json
quota_uid=$(kubectl --context "$LAB_CONTEXT" create --validate=strict -f resource-quota.json -o jsonpath='{.metadata.uid}')
kubectl --context "$LAB_CONTEXT" create --validate=strict -f service-account.json

require_empty_quota() {
    timeout --kill-after=5s 60s bash -eu -s -- "$LAB_CONTEXT" "${quota_uid:?missing quota UID}" <<'CHECK'
while :; do
    current=$(kubectl --context "$1" --request-timeout=5s -n openmsp-qualification \
        get resourcequota one-runtime-check -o json </dev/null)
    if jq -se --arg uid "$2" --slurpfile reviewed resource-quota.json '
        $reviewed[0].spec as $spec |
        ($spec.hard | length) == 11 and length == 1 and
        (.[0] | .metadata.uid == $uid and .metadata.deletionTimestamp == null and
            .spec == $spec and .status.hard == $spec.hard and
            .status.used == ($spec.hard | map_values("0")))
    ' <<<"$current" >/dev/null; then
        exit 0
    fi
    sleep 1
done
CHECK
}
require_empty_quota
kubectl --context "$LAB_CONTEXT" create --dry-run=server --validate=strict -f job.json -o json
```

Require the [namespace quota](../../deploy/kubernetes/resource-quota.json) controller and admission plugin. Before both dry run and submission, allow 60 seconds for reconciliation, with five seconds per request and five seconds to terminate. Require the same live quota UID and reviewed specification, all 11 limits in `status.hard` and an explicit `"0"` for every key in `status.used` in one response. Missing usage is **not** zero. On error or timeout, stop without submitting the Job. Inspect the existing quota and controller; do not skip the check or recreate the namespace over an existing trial.

Stop if the lab needs Secrets, Services, claims, Pod overhead beyond the budget or other workloads. One Job and one Pod object fit, with no spare CPU, memory or ephemeral-storage allowance. Count quotas include retained objects, but cannot prevent a replacement after deletion. Verify actual admission, refusal of excess objects and resource consumption on each target. A reconciled snapshot is not a reservation or proof of enforcement.

Confirm [server-side validation](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_create/) is active. Verify the [deny policy](../../deploy/kubernetes/network-policy.json) is enforced and the account remains isolated. Inspect the admitted Job for mutations. A [server dry run](https://kubernetes.io/docs/reference/using-api/api-concepts/) does not start or admit the future Pod. Require independent evidence that Pod admission will reject changes to the profile. Stop on a discrepancy.

Save the [UID](https://kubernetes.io/docs/concepts/overview/working-with-objects/names/#uids) from creation. A later Job with the same name has a different UID. If the create response is lost or the UID is missing, the Job might still be running. Stop and have the administrator match the original submission to the API audit and admission records. Do not resubmit or delete by name. Without a confirmed UID, leave the trial unresolved.

Wait for completion and check **all** Pods in this dedicated namespace, including any without the Job label. Require the Job's start and completion. On the node, the Pod must start at or before the container starts, and the container must finish at or after it starts. All three events can occur in the same UTC second. The controller and node clocks may differ, so check the Job interval separately. Compare each timestamp with the same field on the second read.

```sh
set -euo pipefail
require_empty_quota
job_uid=$(kubectl --context "$LAB_CONTEXT" create --validate=strict -f job.json -o jsonpath='{.metadata.uid}')
printf 'Submitted Job UID %s\n' "${job_uid:?missing Job UID}"
lab=(kubectl --context "$LAB_CONTEXT" -n openmsp-qualification)
"${lab[@]}" wait --for=condition=complete --timeout=220s job/openmsp-check

observe_check() {
    local job pods
    job=$("${lab[@]}" --request-timeout=10s get job openmsp-check -o json) || return 1
    pods=$("${lab[@]}" --request-timeout=10s get pods -o json) || return 1
    printf '%s\n' "$job" "$pods" | jq -sce --arg uid "$job_uid" --slurpfile reviewed job.json '
        def present: type == "string" and length > 0;
        def utc_second: type == "string" and ((try (fromdateiso8601 | todateiso8601) catch null) == .);
        def interval($start; $end): ($start | utc_second) and ($end | utc_second) and $start <= $end;
        def live: .metadata.namespace == "openmsp-qualification" and .metadata.deletionTimestamp == null;
        def runtime($expected):
            .restartPolicy == "Never" and (.initContainers | length) == 0 and
            (.ephemeralContainers | length) == 0 and (.containers | length) == 1 and
            (.containers[0] | .name == "check" and .image == $expected.image and
                .imagePullPolicy == "Never" and .command == null and .args == ["verify-runtime"] and
                .resources.limits == $expected.resources.limits);
        select(length == 2 and ($reviewed | length) == 1) |
        .[0] as $j | .[1] as $list | $list.items[0] as $p |
        $reviewed[0].spec.template.spec.containers[0] as $expected |
        $p.status.containerStatuses[0] as $c |
        select($j | live and .metadata.uid == $uid and .metadata.name == "openmsp-check" and
            (.spec.template.spec | runtime($expected)) and .status.succeeded == 1 and
            interval(.status.startTime; .status.completionTime) and
            (.status.active // 0) == 0 and (.status.failed // 0) == 0 and (.status.terminating // 0) == 0 and
            any(.status.conditions[]; .type == "Complete" and .status == "True") and
            all(.status.conditions[]; (.type != "Failed" and .type != "FailureTarget") or .status != "True")) |
        select(($list.metadata.continue // "") == "" and ($list.items | length) == 1) |
        select($p | live and (.metadata.name | startswith("openmsp-check-")) and (.metadata.uid | present) and
            (.metadata.ownerReferences | length) == 1 and (.metadata.ownerReferences[0] |
                .apiVersion == "batch/v1" and .kind == "Job" and .name == $j.metadata.name and
                .uid == $uid and .controller == true) and
            (.spec.nodeName | present) and (.spec | runtime($expected)) and
            .status.phase == "Succeeded" and interval(.status.startTime; $c.state.terminated.startedAt) and
            (.status.containerStatuses | length) == 1) |
        select($c | .name == "check" and .restartCount == 0 and (.lastState | length) == 0 and
            .state.terminated.exitCode == 0 and (.state.terminated.signal // 0) == 0 and
            (.state.terminated | interval(.startedAt; .finishedAt)) and
            (.state.terminated.containerID == null or .state.terminated.containerID == .containerID) and
            (.imageID | present) and (.containerID | present)) |
        {job: $uid, pod: $p.metadata.name, uid: $p.metadata.uid, node: $p.spec.nodeName,
            jobStartedAt: $j.status.startTime, jobCompletedAt: $j.status.completionTime,
            podStartedAt: $p.status.startTime, startedAt: $c.state.terminated.startedAt,
            finishedAt: $c.state.terminated.finishedAt,
            image: $expected.image, imageID: $c.imageID, containerID: $c.containerID}'
}
observed=$(observe_check) || { echo 'Check Job and Pod identity, settings, execution times and completion.' >&2; exit 1; }
printf '%s\n' "$observed"
```

Stop on any error or missing identity or timing record. Match both UIDs against the admission and runtime records. Independently verify the actual Job and Pod settings, node, image reference and CRI identity, resource limits and mounts. Check the full start history for replacements, retries or earlier containers. An API snapshot can miss deleted Pods and a [restart count](https://kubernetes.io/docs/reference/kubernetes-api/core/pod-v1/) can reset after node failure.

After those checks, compare the [container log](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) byte for byte with `{"ready":true}` and one newline. Request up to 16 bytes so a sixteenth byte also fails. Read the identities and execution times again to detect changes during collection.

```sh
set -euo pipefail
pod=$(jq -er '.pod' <<<"$observed")
"${lab[@]}" --request-timeout=10s logs "$pod" -c check --limit-bytes=16 |
    cmp -s - <(printf '%s\n' '{"ready":true}') || { echo 'Missing or unexpected runtime output.' >&2; exit 1; }
confirmed=$(observe_check) && [[ "$confirmed" == "$observed" ]] ||
    { echo 'Job, Pod or execution times changed or could not be confirmed.' >&2; exit 1; }
printf '%s\n' "$confirmed"
```

Before accepting the result, have the administrator reconcile the independent admission and runtime history **through the second read**, including deleted Pods. Require one Pod and one container run for this Job. Stop if the history has gaps, conflicting times or additional starts.

Set `RUN_HISTORY` to the administrator's separate file outside the bundle. Use one JSON object per container start for this Job, with exactly the fields below. Derive them from the retained records independently of `observed` and `confirmed`. Use the Job UID for `job`, Pod UID for `uid`, node name for `node` and the runtime-qualified ID for `containerID`. Express the runtime's `startedAt` and `finishedAt` in UTC, dropping fractional seconds to match the Pod API. Never substitute audit arrival times or controller times.

```sh
set -euo pipefail
jq -en --slurpfile runs "${RUN_HISTORY:?select the independent launch history}" --argjson run "$confirmed" '
    $runs == [($run | {job, uid, node, containerID, startedAt, finishedAt})]' >/dev/null ||
    { echo 'Cannot match exactly one recorded container start and finish.' >&2; exit 1; }
printf 'Runtime logs and execution record matched for Job %s, Pod %s\n' "$job_uid" "$pod"
```

The [Job controller](https://kubernetes.io/docs/concepts/workloads/controllers/job/) can start a program twice even with one completion, parallelism one and restart policy `Never`. Scratch belongs to the individual Pod. Reject multiple starts or incomplete observations. The Job disables failure retries and sets a 180-second deadline. A timeout leaves the result uncertain. Inspect the existing Job, Pod conditions, exit status and events before considering another attempt. Check scheduling and image preload for pending Pods, memory and scratch pressure for termination, and release dependencies for nonzero exits. Never switch to an online pull or add a persistent store.

Retain a redacted record of revision, digest, observed identities, runtime versions, policy evidence, timing, resource peaks, outcomes and interventions. Mark each check passed, failed, blocked or untested. On a failed read, changed identity or unexpected output, preserve the evidence and investigate before cleanup.

Have the administrator remove only the submitted Job with foreground propagation and the saved Job UID as a [delete precondition](https://kubernetes.io/docs/reference/generated/kubernetes-api/v1.36/#preconditions-v1-meta). Stop on a mismatch or if the client cannot enforce the precondition. Deleting by name after a separate read can remove a replacement. Verify the Job and Pods are gone. Before retiring the dedicated namespace, confirm its identity and contents. Start a fresh trial after any image or sandbox change.

## Verify the layout offline

From the checkout root, enter the contributor package. Run the [manifest tests and state model](../../.agents/skills/guide-setup/kubernetes_test.blood).

```sh
cd .agents/skills
blood test guide-setup/kubernetes_test.blood guide-setup/check_job_test.blood --engine native
```

Require no skips or refusals and exhaustive `Proved` for both models. `RuntimeJob` checks 14 inputs and 40 transitions against the full Job layout. From the first digest it can select every input. Each other input can repeat or recover to the first digest. The generated check uses 64 trials and seed 6591. Keep any replay token. [JobInputs](../../.agents/skills/guide-setup/check_job_test.blood) varies seven index selections and ten runtime configurations, changing either field at each step (70 states, 1,190 transitions). Linux examples check damaged or missing blobs, altered and linked manifests, quota and policy changes, unchanged files and recovery. These checks do not execute an image or test a cluster, CPU, admission, network or storage behavior.
