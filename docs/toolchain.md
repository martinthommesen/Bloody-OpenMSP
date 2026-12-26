# Select one Blood toolchain

Use Blood **0.0.23** for both the [application](../package.blood) and [agent tools](../.agents/skills/package.blood). The compiler and the optional `blood-dev` utility have separate version numbers. Both executables must come from the same release directory.

## Install in a private directory

On a shared runner or workstation, give each installation its own directory. Run the following in a fresh shell on 64-bit Linux. The [verification job](../.github/workflows/blood.yml) uses the same installer, digest and version. The example leaves the workspace and the default launchers under `$HOME/.blood` untouched.

```sh
set -eu
version=0.0.23
root=$(mktemp -d)
curl --fail --silent --show-error --location --proto '=https' \
  https://raw.githubusercontent.com/anomalyco/blood/f3fc22cb0beab5bef698feaf274a7d472deb61af/tools/install/install.sh \
  --output "$root/install.sh"
echo "efcfc001edd1fe2ca77705a0efbed7b780ce7efc7516ed6d64ec13699e1c6fc3  $root/install.sh" | sha256sum --check
sh "$root/install.sh" --root "$root" --version "$version" --no-default
tools="$root/toolchains/v$version"
export PATH="$tools:$PATH"
export BLOOD_TOOLCHAIN_AUTO=0
test "$(command -v blood)" = "$tools/blood"
selected=$(blood --version)
echo "$selected"
test "${selected%% (*}" = "blood $version"
if command -v blood-dev >/dev/null || test -e "$tools/blood-dev"; then
  test "$(command -v blood-dev)" = "$tools/blood-dev"
  blood-dev --version
fi
```

The installer prints a generic suggestion to add the root's `bin` directory. With `--no-default`, use the versioned directory shown above. For a lasting installation, allocate a private directory on persistent storage in place of `mktemp -d`. Keep it for the entire build. Start a new shell with the same directory first on `PATH` to use it again. Remove unrelated Blood directories from that shell's search path if the optional launcher comes from another installation. Clear conflicting overrides such as `BLOOD_TOOLCHAIN` before checking the selection.

## When a root has to be shared

The [pinned installer](https://github.com/anomalyco/blood/blob/f3fc22cb0beab5bef698feaf274a7d472deb61af/tools/install/install.sh#L729-L750) locks publication of each version. It releases the lock before changing `default`, `bin/blood` and `bin/blood-dev`. Installations of different versions can overlap. The [upstream revision checked](https://github.com/anomalyco/blood/blob/c18fc8d686282bed8be138bb416b573dbf933a41/tools/install/install.sh#L729-L750) still has this sequence.

If a shared default is unavoidable, serialize **all** installers and updates for that root, across versions. Use one provisioning job or one common lock held through installation and verification. Do not change the default while another build uses it. A version-specific lock does not cover the shared selection. Check that `default` points to `toolchains/v0.0.23`, that `bin/blood` resolves to its compiler and that `bin/blood-dev` resolves to its utility. If the release omits the utility, the optional launcher must be absent, including any dangling link. Stop on a mismatch and use a fresh private installation.

## Verify an installer change

Test only in disposable roots with an isolated home. Use two local archives and their verified checksums, one with an executable `blood-dev` and one without. Run the installer with `--archive` and `--checksums`.

1. Install into separate roots with `--no-default`. Complete the two jobs in both orders. Repeat each installation. Check each selected binary's absolute path and version after each run. Neither root should have a default launcher.
2. Repeat with one serialized shared root and default selection enabled. Verify both installation orders and repeat the last selection. Switching to the smaller archive must leave no old optional launcher.
3. If changing the installer, pin its full revision and checksum together here and in CI. Keep the release aligned with both package manifests and lockfiles. Run [all verification gates](verification.md) and the [skill package gates](../AGENTS.md#change-and-verify) before switching.
