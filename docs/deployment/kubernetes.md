# Run a disconnected Kubernetes qualification Job

Use this optional exercise to check a staged Linux x86-64-v3 image that includes `verify-runtime`. The Pod runs `/opt/openmsp/openmsp verify-runtime` once per start. It initializes a disposable store with synthetic data, runs a command, checks status, reopens the store and checks a named time zone. It needs no compiler, cloud identity, application credentials, external listener or persistent volume.

**Scope.** This checks a local runtime in a sandbox. It does not provision a cluster or qualify any cloud, production readiness, throughput, backups or failover. Keep the [v25 store](../store-formats.md) off network filesystems. Never point this Job at an installation or use it to start replicas.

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

Use Bash and the [pinned tooling](../development.md) from the checkout root. The [renderer](../../.agents/skills/guide-setup/kubernetes.blood) accepts only the digest and writes JSON to standard output. It makes no cluster calls and cannot establish image provenance.

```sh
set -eu
umask 077
bundle=$(mktemp -d)
blood run .agents/skills/guide-setup/kubernetes.blood -- "${OPENMSP_MANIFEST_DIGEST:?select the approved platform manifest}" > "$bundle/job.json"
cp deploy/kubernetes/namespace.json deploy/kubernetes/network-policy.json deploy/kubernetes/service-account.json "$bundle/"
```

Require exit zero. Discard incomplete output on any failure. Compare the result with the [review copy](../../deploy/kubernetes/job.json.in). Only `MANIFEST_DIGEST` may change apart from whitespace. Transfer just the four approved JSON files to the operator. Keep the image and its release evidence separate.

Have the node administrator import the verified image offline using the node runtime's supported procedure. Preserve the exact repository and digest below in the image store used by the kubelet. A workstation's image cache is insufficient. With [crictl](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/) configured for that same local CRI endpoint, check each eligible node.

```sh
image="openmsp.invalid/qualification/openmsp@${OPENMSP_MANIFEST_DIGEST:?select the approved platform manifest}"
crictl inspecti --quiet -o json "$image"
```

Require a successful lookup by that reference and an exact `$image` match in the [reported repository digests](https://github.com/kubernetes/cri-api/blob/v0.36.0/pkg/apis/runtime/v1/api.proto#L1595-L1599). Record the associated runtime image ID separately. The ID alone may identify the configuration. If the reference is missing, changed by import or requires a credential check that cannot run offline, stop. Keep [imagePullPolicy Never](https://kubernetes.io/docs/concepts/containers/images/). Verify the node can also start its Pod sandbox without network downloads.

## Admit and observe the Job

Use the verified bundle directory on the operator station. Set `LAB_CONTEXT` to the independently confirmed lab context. Use fresh creates so an occupied name stops the exercise. The [namespace](../../deploy/kubernetes/namespace.json) requests the latest [restricted admission policy](https://kubernetes.io/docs/concepts/security/pod-security-admission/). Record the actual version.

```sh
set -eu
kubectl --context "${LAB_CONTEXT:?select the authorized lab}" create --validate=strict -f namespace.json
kubectl --context "$LAB_CONTEXT" create --validate=strict -f network-policy.json
kubectl --context "$LAB_CONTEXT" create --validate=strict -f service-account.json
kubectl --context "$LAB_CONTEXT" create --dry-run=server --validate=strict -f job.json -o json
```

Confirm [server-side validation](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_create/) is active. Verify the [deny policy](../../deploy/kubernetes/network-policy.json) is enforced and the account remains isolated. Inspect the admitted Job for mutations. A [server dry run](https://kubernetes.io/docs/reference/using-api/api-concepts/) does not start or admit the future Pod. Require independent evidence that Pod admission will reject changes to the profile. Stop on a discrepancy.

```sh
kubectl --context "$LAB_CONTEXT" create --validate=strict -f job.json
kubectl --context "$LAB_CONTEXT" -n openmsp-qualification wait --for=condition=complete --timeout=220s job/openmsp-check
kubectl --context "$LAB_CONTEXT" -n openmsp-qualification get job openmsp-check -o json
kubectl --context "$LAB_CONTEXT" -n openmsp-qualification get pods -l batch.kubernetes.io/job-name=openmsp-check -o json
```

If `kubectl wait` fails, the shell can exit before either inspection. Keep the existing Job. In a fresh shell, confirm the same lab context and run only the two `get` commands above. A timeout leaves the result uncertain.

Verify the Job UID owns exactly one observed Pod. Check the admission record, node, image reference and runtime identity, resource limits and actual mounts. Require one completed container named `check`, zero restarts and exit code zero. Using the verified Pod name, require one output line containing exactly `{"ready":true}`.

```sh
kubectl --context "$LAB_CONTEXT" -n openmsp-qualification logs "${CHECK_POD:?select the verified Pod}" -c check
```

If the verified container logged a fault, use the [runtime recovery instructions](verify-runtime.md#diagnose-a-failed-check). A missing success line or a nonzero exit fails the exercise.

The [Job controller](https://kubernetes.io/docs/concepts/workloads/controllers/job/) can start a program twice even with one completion, parallelism one and restart policy `Never`. Scratch belongs to the individual Pod. Reject multiple starts or incomplete observations. The Job disables failure retries and sets a 180-second deadline. Inspect the existing Job, Pod conditions, exit status and events before considering another attempt. Check scheduling and image preload for pending Pods, memory and scratch pressure for termination, and release dependencies for nonzero exits. Never switch to an online pull or add a persistent store.

Retain a redacted record of revision, digest, node and runtime versions, policy evidence, timing, resource peaks, outcomes and interventions. Mark each check passed, failed, blocked or untested. After capturing evidence, confirm the same Job UID and remove that trial with `kubectl --context "$LAB_CONTEXT" delete --cascade=foreground --wait=true -f job.json`. Verify no Pods remain. Have the administrator retire the dedicated namespace only after confirming its identity and contents. Start a fresh trial after any image or sandbox change.

## Verify the layout offline

From the checkout root, enter the contributor package. Run the [manifest tests and state model](../../.agents/skills/guide-setup/kubernetes_test.blood).

```sh
cd .agents/skills
blood test guide-setup/kubernetes_test.blood --engine native
```

Require no skips or refusals and an exhaustive `Proved` verdict for `RuntimeJob` with **14 states and 40 transitions**. The model checks two valid and twelve invalid argument lists against the full Job layout. From the first digest it can select every input. Each other input can repeat or recover to the first digest. The generated check uses 64 trials and seed 6591. Keep any replay token. Tests also exercise rejected extra arguments, output failure, retry and the three setup manifests. These checks do not execute the image or test a cluster, CPU, admission, network or storage behavior.
