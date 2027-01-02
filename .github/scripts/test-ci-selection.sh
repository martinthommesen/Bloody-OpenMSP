#!/usr/bin/env bash
# Linux-only executable fixtures for .github/scripts/ci-selection.sh.
# Runs with synthetic Git, gh, jq and Blood inputs; never calls the network.
set -euo pipefail

root=$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)
helper="$root/.github/scripts/ci-selection.sh"
workflow="$root/.github/workflows/blood.yml"
work=$(mktemp -d "${TMPDIR:-/tmp}/ci-selection-fixture.XXXXXX")
trap 'rm -rf -- "$work"' EXIT HUP INT TERM

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

pass() {
  printf 'ok: %s\n' "$*"
}

extract_run_block() {
  local step="$1" target="$2"
  awk -v target="$step" '
    !found && index($0, "- name: " target) { found=1; next }
    found && /^      - (name:|uses:)/ { exit }
    found && index($0, "        run: |") == 1 { inrun=1; next }
    inrun {
      if ($0 ~ /^          /) { sub(/^          /, ""); print; next }
      if ($0 ~ /^[[:space:]]*$/) { print ""; next }
      exit
    }
  ' "$workflow" > "$target"
}

resolve_script="$work/resolve-base.sh"
extract_run_block "Resolve tested base" "$resolve_script"

bin="$work/bin"
fixtures="$work/fixtures"
mkdir -p "$bin" "$fixtures"

cat > "$bin/timeout" <<'EOF'
#!/bin/bash
shift || true
exec "$@"
EOF
chmod +x "$bin/timeout"

cat > "$bin/gh" <<'EOF'
#!/bin/bash
set -euo pipefail
printf '%s\n' "$*" >> "${GH_LOG:?}"
[[ -n ${GH_TOKEN:-} ]] || { echo 'missing synthetic GH_TOKEN' >&2; exit 1; }
[[ ${1:-} == api ]] || exit 1
path=${2:-}
if [[ ${GH_FAIL:-} == workflow && $path == repos/test/repo/actions/workflows/blood.yml ]]; then exit 1; fi
if [[ ${GH_FAIL:-} == runs && $path == repos/test/repo/actions/workflows/blood.yml/runs* ]]; then exit 1; fi
if [[ ${GH_FAIL:-} == jobs && $path == repos/test/repo/actions/runs/*/attempts/1/jobs ]]; then exit 1; fi
if [[ ${GH_FAIL:-} == run && $path == repos/test/repo/actions/runs/* && $path != */jobs ]]; then exit 1; fi
case "$path" in
  repos/test/repo/actions/workflows/blood.yml) cat "$FIXTURES/workflow.json" ;;
  repos/test/repo/actions/workflows/blood.yml/runs*) cat "$FIXTURES/runs.json" ;;
  repos/test/repo/actions/runs/*/attempts/1/jobs)
    rest=${path#repos/test/repo/actions/runs/}
    id=${rest%%/*}
    cat "$FIXTURES/jobs-$id.json"
    ;;
  repos/test/repo/actions/runs/*/attempts/1)
    rest=${path#repos/test/repo/actions/runs/}
    id=${rest%%/*}
    jq 'if .run_attempt > 1 then .run_attempt = 1 | .status = "completed" | .conclusion = "success" else . end' \
      "$FIXTURES/run-$id.json"
    ;;
  repos/test/repo/actions/runs/*)
    rest=${path#repos/test/repo/actions/runs/}
    id=${rest%%/*}
    cat "$FIXTURES/run-$id.json"
    ;;
  *) exit 1 ;;
esac
EOF
chmod +x "$bin/gh"

cat > "$bin/blood" <<'EOF'
#!/bin/bash
set -euo pipefail
if [[ -n ${GH_TOKEN+x} || -n ${GITHUB_TOKEN+x} ]]; then
  echo 'Blood inherited a token' >&2
  exit 2
fi
printf '%s\n' "$*" >> "${BLOOD_LOG:?}"
[[ ${1:-} == run && ${2:-} == .agents/skills/ci.blood ]] || exit 1
cat >/dev/null
cat "${BLOOD_RESULT:?}"
exit "${BLOOD_EXIT:-0}"
EOF
chmod +x "$bin/blood"

repo="$work/repo"
mkdir -p "$repo"
git -C "$repo" init -q
git -C "$repo" config user.email fixture@example.test
git -C "$repo" config user.name Fixture
git -C "$repo" config commit.gpgsign false
printf 'base\n' > "$repo/README.md"
git -C "$repo" add README.md
git -C "$repo" commit -q -m base
stale_base=$(git -C "$repo" rev-parse HEAD)
main_branch=$(git -C "$repo" rev-parse --abbrev-ref HEAD)
git -C "$repo" checkout -q -b feature
printf 'feature\n' > "$repo/README.md"
git -C "$repo" commit -q -am feature
head=$(git -C "$repo" rev-parse HEAD)
git -C "$repo" checkout -q "$main_branch"
git -C "$repo" commit -q --allow-empty -m advance
base=$(git -C "$repo" rev-parse HEAD)
git -C "$repo" merge -q --no-ff feature -m merge
tree=$(git -C "$repo" rev-parse 'HEAD^{tree}')

now_iso() {
  jq -nr --argjson offset "${1:-0}" 'now - $offset | todateiso8601'
}
now_fresh=$(now_iso 0)
now_stale=$(now_iso 90000)
now_future=$(now_iso -3600)
now_for_age() {
  case "$1" in
    0) printf '%s' "$now_fresh" ;;
    90000) printf '%s' "$now_stale" ;;
    -3600) printf '%s' "$now_future" ;;
    *) now_iso "$1" ;;
  esac
}

printf '{"id":123}\n' > "$fixtures/workflow.json"

runs() {
  local IFS=,
  printf '{"workflow_runs":[%s]}\n' "$*" > "$fixtures/runs.json"
}

ENTRY_HEAD="$head"
ENTRY_REPO="test/repo"
ENTRY_EVENT="pull_request"
ENTRY_PATH=".github/workflows/blood.yml"
ENTRY_WORKFLOW=123

entry() {
  local id="$1" status="$2" conclusion="$3" attempt="$4" age="$5"
  local conclusion_json="\"$conclusion\""
  if [[ -z $conclusion ]]; then conclusion_json=null; fi
  printf '{"id":%s,"status":"%s","conclusion":%s,"run_attempt":%s,"created_at":"%s","head_sha":"%s","head_repository":{"full_name":"%s"},"event":"%s","path":"%s","workflow_id":%s}\n' \
    "$id" "$status" "$conclusion_json" "$attempt" "$(now_for_age "$age")" \
    "$ENTRY_HEAD" "$ENTRY_REPO" "$ENTRY_EVENT" "$ENTRY_PATH" "$ENTRY_WORKFLOW"
}

base_jobs_json=$(jq -n --arg stamp "Tree $tree from $base" --arg verified "Verified tree $tree from $base" '
  {total_count:7, jobs:[
    {name:"plan", conclusion:"success", steps:[{name:"Select checks",conclusion:"success"}]},
    {name:"verify", conclusion:"success", steps:[{name:$stamp,conclusion:"success"}]},
    {name:"PostgreSQL 18.7 source qualification", conclusion:"success", steps:[]},
    {name:"PostgreSQL 17.12 to 18.7 recovery qualification", conclusion:"success", steps:[]},
    {name:"PostgreSQL 18.7 to 18.7 recovery qualification", conclusion:"success", steps:[]},
    {name:"Native on macos-15", conclusion:"success", steps:[]},
    {name:"Native on windows-2025", conclusion:"success", steps:[]}
  ]}')

matrix_jobs() {
  jq -n --arg step "$1" '
    {total_count:5, jobs:[
      {name:"plan", conclusion:"success", steps:[{name:"Select checks",conclusion:"success"}]},
      {name:"verify", conclusion:"success", steps:[{name:$step,conclusion:"success"}]},
      {name:"Native on ${{ matrix.os }}", conclusion:"skipped", steps:[]},
      {name:"PostgreSQL ${{ matrix.source }} to ${{ matrix.target }} recovery qualification", conclusion:"skipped", steps:[]},
      {name:"PostgreSQL 18.7 source qualification", conclusion:"skipped", steps:[]}
    ]}'
}

write_jobs() {
  local id="$1" variant="$2"
  local file="$fixtures/jobs-$id.json"
  case "$variant" in
    full) printf '%s\n' "$base_jobs_json" > "$file" ;;
    failed-job) jq '.jobs |= map(if .name == "verify" then .conclusion = "failure" else . end)' <<< "$base_jobs_json" > "$file" ;;
    failed-step) jq '.jobs |= map(if .name == "verify" then .steps[0].conclusion = "failure" else . end)' <<< "$base_jobs_json" > "$file" ;;
    wrong-stamp) jq '.jobs |= map(if .name == "verify" then .steps = [{name:"Tree deadbeef from '"$base"'",conclusion:"success"}] else . end)' <<< "$base_jobs_json" > "$file" ;;
    missing-step) jq '.jobs |= map(if .name == "verify" then .steps = [{name:"Other",conclusion:"success"}] else . end)' <<< "$base_jobs_json" > "$file" ;;
    missing-job) jq '.total_count -= 1 | .jobs |= map(select(.name != "Native on windows-2025"))' <<< "$base_jobs_json" > "$file" ;;
    missing-upgrade) jq '.total_count -= 1 | .jobs |= map(select(.name != "PostgreSQL 17.12 to 18.7 recovery qualification"))' <<< "$base_jobs_json" > "$file" ;;
    failed-restore) jq '.jobs |= map(if .name=="PostgreSQL 18.7 to 18.7 recovery qualification" then .conclusion="failure" else . end)' <<< "$base_jobs_json" > "$file" ;;
    extra-job) jq '.total_count += 1 | .jobs += [{name:"extra",conclusion:"success",steps:[]}]' <<< "$base_jobs_json" > "$file" ;;
    wrong-name) jq '.jobs |= map(if .name == "Native on windows-2025" then .name = "Native on other" else . end)' <<< "$base_jobs_json" > "$file" ;;
    wrong-total) jq '.total_count = 4' <<< "$base_jobs_json" > "$file" ;;
    skipped-native|guide-compatible|verified-compatible|verified-wrong-stamp)
      local step="Tree $tree from $base"
      if [[ $variant == verified-compatible ]]; then step="Verified tree $tree from $base"; fi
      if [[ $variant == verified-wrong-stamp ]]; then step="Verified tree deadbeef from $base"; fi
      jq --arg step "$step" '.jobs |= map(if .name == "verify" then .steps = [{name:$step,conclusion:"success"}] elif .name != "plan" then .conclusion = "skipped" else . end)' <<< "$base_jobs_json" > "$file" ;;
    verified-compatible-matrix) matrix_jobs "Verified tree $tree from $base" > "$file" ;;
    guide-compatible-matrix) matrix_jobs "Tree $tree from $base" > "$file" ;;
    malformed) printf '{broken\n' > "$file" ;;
    *) fail "unknown jobs fixture $variant" ;;
  esac
}

write_run() {
  local variant="${1:-valid}" status=completed conclusion=success attempt=1 age=0
  local run_head="$head" run_repo="test/repo" run_event="pull_request"
  local run_path=".github/workflows/blood.yml" run_workflow=123 conclusion_json
  case "$variant" in
    valid) ;;
    stale) age=90000 ;;
    future) age=-3600 ;;
    in-progress) status=in_progress; conclusion="" ;;
    rerun-in-progress) attempt=2; status=in_progress; conclusion="" ;;
    failed) conclusion=failure ;;
    attempt2) attempt=2 ;;
    wrong-head) run_head=deadbeef ;;
    wrong-workflow) run_workflow=124 ;;
    wrong-repo) run_repo=test/other ;;
    wrong-event) run_event=push ;;
    wrong-path) run_path=.github/workflows/other.yml ;;
    *) fail "unknown run fixture $variant" ;;
  esac
  conclusion_json="\"$conclusion\""
  if [[ -z $conclusion ]]; then conclusion_json=null; fi
  printf '{"id":501,"workflow_id":%s,"head_sha":"%s","head_repository":{"full_name":"%s"},"event":"%s","path":"%s","status":"%s","conclusion":%s,"run_attempt":%s,"created_at":"%s"}\n' \
    "$run_workflow" "$run_head" "$run_repo" "$run_event" "$run_path" "$status" \
    "$conclusion_json" "$attempt" "$(now_for_age "$age")" > "$fixtures/run-501.json"
}

out="$work/out.txt"
summary="$work/summary.md"
gh_log="$work/gh.log"
blood_log="$work/blood.log"
result="$work/blood-result.txt"

run_prior() {
  local before="${1:-$base}"
  : > "$out"
  : > "$summary"
  : > "$gh_log"
  (
    cd "$repo"
    env PATH="$bin:$PATH" GITHUB_OUTPUT="$out" GITHUB_STEP_SUMMARY="$summary" \
      GITHUB_REPOSITORY=test/repo GITHUB_RUN_ID=999 BEFORE="$before" GH_TOKEN=synthetic \
      GH_LOG="$gh_log" FIXTURES="$fixtures" GH_FAIL="${GH_FAIL:-}" \
      bash "$helper" prior
  )
}

expect_prior() {
  local label="$1" expected_run="$2" expected_reason="${3:-}"
  if [[ -n $expected_run ]]; then
    grep -qx "run=$expected_run" "$out" || fail "$label: expected run=$expected_run; got $(tr '\n' ' ' < "$out")"
  elif grep -q '^run=' "$out"; then
    fail "$label: expected no run; got $(tr '\n' ' ' < "$out")"
  fi
  if [[ -n $expected_reason ]]; then
    grep -qx "reason=$expected_reason" "$out" || fail "$label: expected reason=$expected_reason; got $(tr '\n' ' ' < "$out")"
  fi
  pass "$label"
}

prior_entry() {
  local label="$1" expected_run="$2" expected_reason="$3"
  shift 3
  runs "$@"
  run_prior
  expect_prior "$label" "$expected_run" "$expected_reason"
}

prior_jobs() {
  local label="$1" expected_run="$2" expected_reason="$3" id="$4" variant="$5"
  shift 5
  write_jobs "$id" "$variant"
  runs "$@"
  run_prior
  expect_prior "$label" "$expected_run" "$expected_reason"
}

# Prior evidence selection: exact identity, completed success, full five jobs, age and attempt.
write_jobs 501 full
prior_entry "fresh full five-job run is reused" 501 matched "$(entry 501 completed success 1 0)"
prior_entry "current run is excluded" 501 matched "$(entry 999 completed success 1 0)" "$(entry 501 completed success 1 0)"
prior_entry "stale evidence is rejected" "" stale-evidence "$(entry 501 completed success 1 90000)"
prior_entry "future evidence is rejected" "" future-evidence "$(entry 501 completed success 1 -3600)"
runs
run_prior
expect_prior "missing evidence falls back" "" no-full-evidence
for status in in_progress queued waiting; do
  prior_entry "$status newer run blocks older success" "" prior-not-successful \
    "$(entry 502 "$status" "" 1 0)" "$(entry 501 completed success 1 0)"
done
prior_entry "failed newer verification blocks older success" "" prior-not-successful "$(entry 502 completed failure 1 0)" "$(entry 501 completed success 1 0)"
prior_entry "cancelled newer verification blocks older success" "" prior-not-successful "$(entry 502 completed cancelled 1 0)" "$(entry 501 completed success 1 0)"
prior_entry "rerun attempt evidence is rejected" "" rerun-attempt "$(entry 502 completed success 2 0)" "$(entry 501 completed success 1 0)"

ENTRY_HEAD=deadbeef
prior_entry "mismatched head SHA is rejected" "" no-full-evidence "$(entry 501 completed success 1 0)"
ENTRY_HEAD="$head"
ENTRY_REPO=test/other
prior_entry "mismatched repository is rejected" "" no-full-evidence "$(entry 501 completed success 1 0)"
ENTRY_REPO=test/repo
ENTRY_EVENT=push
prior_entry "mismatched event is rejected" "" no-full-evidence "$(entry 501 completed success 1 0)"
ENTRY_EVENT=pull_request
ENTRY_PATH=.github/workflows/other.yml
prior_entry "mismatched workflow path is rejected" "" no-full-evidence "$(entry 501 completed success 1 0)"
ENTRY_PATH=.github/workflows/blood.yml
ENTRY_WORKFLOW=124
prior_entry "mismatched workflow id is rejected" "" no-full-evidence "$(entry 501 completed success 1 0)"
ENTRY_WORKFLOW=123

prior_jobs "mismatched tree/base stamp is rejected" "" jobs-mismatch 504 wrong-stamp "$(entry 504 completed success 1 0)"
prior_jobs "missing verify stamp is rejected" "" jobs-mismatch 505 missing-step "$(entry 505 completed success 1 0)"
prior_jobs "failed verify stamp is rejected" "" jobs-mismatch 513 failed-step "$(entry 513 completed success 1 0)"
prior_jobs "failed job inside successful run is rejected" "" jobs-mismatch 503 failed-job "$(entry 503 completed success 1 0)"
prior_jobs "missing native job is rejected" "" jobs-mismatch 506 missing-job "$(entry 506 completed success 1 0)"
prior_jobs "missing upgrade is rejected" "" jobs-mismatch 506 missing-upgrade "$(entry 506 completed success 1 0)"
prior_jobs "failed restore is rejected" "" jobs-mismatch 506 failed-restore "$(entry 506 completed success 1 0)"
prior_jobs "extra job is rejected" "" jobs-mismatch 507 extra-job "$(entry 507 completed success 1 0)"
prior_jobs "mismatched job name is rejected" "" jobs-mismatch 508 wrong-name "$(entry 508 completed success 1 0)"
prior_jobs "mismatched total_count is rejected" "" jobs-mismatch 509 wrong-total "$(entry 509 completed success 1 0)"
prior_jobs "skipped native evidence is not full coverage" "" no-full-evidence 510 skipped-native "$(entry 510 completed success 1 0)"
prior_jobs "malformed jobs JSON falls back" "" jobs-mismatch 515 malformed "$(entry 515 completed success 1 0)"

printf '{bad\n' > "$fixtures/runs.json"
run_prior
expect_prior "malformed runs JSON falls back" "" metadata-invalid
printf '{"workflow_runs":{}}\n' > "$fixtures/runs.json"
run_prior
expect_prior "wrong runs shape falls back" "" metadata-invalid
GH_FAIL=workflow run_prior
GH_FAIL=
expect_prior "workflow metadata unavailable falls back" "" workflow-unavailable
runs "$(entry 501 completed success 1 0)"
GH_FAIL=runs run_prior
GH_FAIL=
expect_prior "runs metadata unavailable falls back" "" metadata-unavailable
GH_FAIL='jobs' run_prior
GH_FAIL=
expect_prior "jobs metadata unavailable falls back" "" jobs-unavailable

# A successful title-edit/guide run in front of full evidence does not erase it.
for variant in verified-compatible guide-compatible verified-compatible-matrix guide-compatible-matrix; do
  prior_jobs "newer compatible $variant run walks back to full evidence" 501 matched 502 "$variant" \
    "$(entry 502 completed success 1 0)" "$(entry 501 completed success 1 0)"
done
prior_jobs "newer compatible run with wrong stamp is rejected" "" jobs-mismatch 502 verified-wrong-stamp \
  "$(entry 502 completed success 1 0)" "$(entry 501 completed success 1 0)"
prior_jobs "older full evidence still obeys age limit" "" stale-evidence 502 verified-compatible \
  "$(entry 502 completed success 1 0)" "$(entry 501 completed success 1 90000)"
prior_jobs "newest matching full run is selected" 502 matched 502 full \
  "$(entry 502 completed success 1 0)" "$(entry 501 completed success 1 0)"

git -C "$repo" checkout -q --detach "$head"
runs "$(entry 501 completed success 1 0)"
run_prior
git -C "$repo" checkout -q "$main_branch"
expect_prior "non-merge HEAD shape is rejected" "" merge-shape-mismatch
run_prior 0000000000000000000000000000000000000000
expect_prior "base mismatch is rejected" "" merge-shape-mismatch
run_prior "$stale_base"
expect_prior "stale event base is rejected against current merge parent" "" merge-shape-mismatch

# Pull request base resolution: the checked-out merge parent wins over the event base.
run_resolve() {
  local event_name="$1" event_before="$2" event_head="$3"
  : > "$out"
  (
    cd "$repo"
    env PATH="$bin:$PATH" GITHUB_OUTPUT="$out" EVENT_NAME="$event_name" \
      EVENT_BEFORE="$event_before" EVENT_HEAD="$event_head" bash "$resolve_script"
  )
}
run_resolve pull_request "$stale_base" "$head"
grep -qx "base=$base" "$out" || fail "pull request base must resolve from merge parent, not stale event base"
pass "pull request base resolves from checked-out merge commit"
run_resolve push "$stale_base" ""
grep -qx "base=$stale_base" "$out" || fail "push base must use the event before SHA"
pass "push base uses event before SHA"
if run_resolve pull_request "$base" "$stale_base" >/dev/null 2>&1; then
  fail "pull request merge head mismatch must fail"
fi
pass "pull request merge head mismatch is rejected"
git -C "$repo" checkout -q --detach "$head"
if run_resolve pull_request "$base" "$head" >/dev/null 2>&1; then
  fail "non-merge pull request checkout must fail"
fi
git -C "$repo" checkout -q "$main_branch"
pass "non-merge pull request checkout is rejected"

# Scope selection: verified reuse, force overrides, guide selection and safe fallback.
expect_select() {
  local label="$1" scope="$2" prior="${3:-}" expected_base="${4:-$base}"
  grep -qx "scope=$scope" "$out" || fail "$label: expected scope=$scope; got $(tr '\n' ' ' < "$out")"
  grep -qx "tree=$tree" "$out" || fail "$label: missing tree output"
  grep -qx "base=$expected_base" "$out" || fail "$label: missing base output"
  grep -qx "prior=$prior" "$out" || fail "$label: expected prior=$prior; got $(tr '\n' ' ' < "$out")"
  grep -Fq "Blood: **$scope** for tree \`$tree\` against \`$expected_base\`." "$summary" || fail "$label: missing scope summary"
  grep -Fq "Rationale:" "$summary" || fail "$label: missing rationale summary"
  if [[ -n $prior ]]; then
    grep -Fq "Full PR checks: https://github.com/test/repo/actions/runs/$prior" "$summary" || fail "$label: missing prior link"
  fi
}

select_case() {
  local label="$1" scope="$2" prior="$3" blood="$4" text="$5" blood_mode="$6"
  shift 6
  printf '%s\n' "$blood" > "$result"
  : > "$out"
  : > "$summary"
  : > "$blood_log"
  : > "$gh_log"
  local expected_base="$base"
  for item in "$@"; do case "$item" in BASE=*) expected_base="${item#BASE=}" ;; esac; done
  (
    cd "$repo"
    env PATH="$bin:$PATH" GITHUB_OUTPUT="$out" GITHUB_STEP_SUMMARY="$summary" \
      GITHUB_SERVER_URL=https://github.com GITHUB_REPOSITORY=test/repo \
      GITHUB_RUN_ATTEMPT=1 BASE="$base" PRIOR="$prior" PRIOR_REASON='' FORCE=false \
      BLOOD_LOG="$blood_log" BLOOD_RESULT="$result" BLOOD_EXIT=0 \
      GH_LOG="$gh_log" FIXTURES="$fixtures" GH_FAIL='' GH_TOKEN=synthetic \
      "$@" bash "$helper" select
  )
  expect_select "$label" "$scope" "$prior" "$expected_base"
  if [[ -n $text ]]; then
    grep -Fq "$text" "$summary" || fail "$label: missing summary text: $text"
  fi
  case "$blood_mode" in
    none) [[ ! -s $blood_log ]] || fail "$label: ci.blood should not run" ;;
    used) grep -Fq 'run .agents/skills/ci.blood' "$blood_log" || fail "$label: ci.blood did not run" ;;
  esac
  pass "$label"
}

write_run stale
runs "$(entry 501 completed success 1 90000)"
run_prior
prior_run=$(sed -n 's/^run=//p' "$out")
prior_reason=$(sed -n 's/^reason=//p' "$out")
[[ -z $prior_run && $prior_reason == stale-evidence ]] || fail "stale prior must hand off no run and its reason"
write_run valid
write_jobs 501 full
select_case "prior evidence selects verified scope" verified 501 guides "reusing completed full PR run 501" none
jobs_at=$(grep -n -Fx 'api repos/test/repo/actions/runs/501/attempts/1/jobs' "$gh_log" | cut -d: -f1 || true)
current_at=$(grep -n -Fx 'api repos/test/repo/actions/runs/501' "$gh_log" | cut -d: -f1 || true)
[[ -n $jobs_at && -n $current_at && $jobs_at -lt $current_at &&
  $(tail -n 1 "$gh_log") == 'api repos/test/repo/actions/runs/501' ]] ||
  fail "confirmation must fetch attempt-1 jobs before the final current run"
select_case "BLOOD_CI_FULL forces full over prior evidence" full "" guides "BLOOD_CI_FULL=true forces full checks" none FORCE=true PRIOR=501
[[ ! -s $gh_log ]] || fail "force must not query prior metadata"
select_case "rerun attempt forces full over prior evidence" full "" guides "rerun attempt 2 forces full checks" none GITHUB_RUN_ATTEMPT=2 PRIOR=501
[[ ! -s $gh_log ]] || fail "rerun must not query prior metadata"
select_case "guide-only diff selects guides scope" guides "" guides "only eligible Markdown paths changed" used
select_case "non-guide diff selects full scope" full "" full "changed paths require application checks" used
select_case "unexpected selector output falls back to full" full "" unexpected "check selection returned unexpected output" used
select_case "selector failure falls back to full" full "" guides "check selection failed" used BLOOD_EXIT=1
select_case "invalid base falls back to full" full "" guides "base revision unavailable" none BASE=not-a-sha
select_case "missing base commit falls back to full" full "" guides "base revision unavailable" none BASE=1111111111111111111111111111111111111111
select_case "malformed prior output cannot select verified" guides "" guides "only eligible Markdown paths changed" used PRIOR=abc
select_case "stale prior handoff selects guides and records reason" guides "$prior_run" guides "(prior evidence: $prior_reason)" used PRIOR_REASON="$prior_reason" GH_TOKEN=
[[ ! -s $gh_log ]] || fail "stale prior fallback must not query metadata"
select_case "missing confirmation token falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501 GH_TOKEN=

# Workflow or selection code changes cannot reuse prior evidence or narrow scope.
changed="$work/changed"
changed_targets=(
  .github/workflows/blood.yml
  .github/scripts/ci-selection.sh
  .github/scripts/test-ci-selection.sh
  .agents/skills/ci.blood
  .agents/skills/tests/ci.blood
  .agents/skills/tests/guides/installer_pins.blood
  .agents/skills/guide-setup/postgres_toolchain_model.blood
  tests/state/postgres_build_workflow.blood
  tests/state/postgres_recovery_workflow.blood
  tests/state/toolchain.blood
  tests/state/installer_source.blood
  tests/state/native_selection.blood
  tests/state/native_archives.blood
  tests/state/macos_openssl.blood
)
mkdir -p "$changed"
git -C "$changed" init -q
git -C "$changed" config user.email fixture@example.test
git -C "$changed" config user.name Fixture
git -C "$changed" config commit.gpgsign false
for target in "${changed_targets[@]}"; do
  mkdir -p "$changed/${target%/*}"
  printf 'base\n' > "$changed/$target"
done
git -C "$changed" add .
git -C "$changed" commit -q -m base
changed_base=$(git -C "$changed" rev-parse HEAD)
changed_main=$(git -C "$changed" rev-parse --abbrev-ref HEAD)
changed_index=0
for target in "${changed_targets[@]}"; do
  changed_index=$((changed_index + 1))
  git -C "$changed" checkout -q -B "$changed_main" "$changed_base"
  git -C "$changed" checkout -q -B "feature-$changed_index" "$changed_base"
  printf 'changed\n' >> "$changed/$target"
  git -C "$changed" commit -q -am changed
  git -C "$changed" checkout -q "$changed_main"
  git -C "$changed" merge -q --no-ff "feature-$changed_index" -m merge

  changed_out="$work/changed-out.txt"
  changed_summary="$work/changed-summary.md"
  changed_gh_log="$work/changed-gh.log"
  changed_blood_log="$work/changed-blood.log"
  : > "$changed_out"
  : > "$changed_summary"
  : > "$changed_gh_log"
  : > "$changed_blood_log"
  (
    cd "$changed"
    env PATH="$bin:$PATH" GITHUB_OUTPUT="$changed_out" GITHUB_STEP_SUMMARY="$changed_summary" \
      GITHUB_REPOSITORY=test/repo GITHUB_RUN_ID=999 BEFORE="$changed_base" GH_TOKEN=synthetic \
      GH_LOG="$changed_gh_log" FIXTURES="$fixtures" GH_FAIL="" \
      bash "$helper" prior
  )
  grep -qx "reason=selection-code-changed" "$changed_out" || fail "$target: prior must reject changed CI code"
  [[ ! -s $changed_gh_log ]] || fail "$target: changed CI code must not query prior metadata"
  (
    cd "$changed"
    env PATH="$bin:$PATH" GITHUB_OUTPUT="$changed_out" GITHUB_STEP_SUMMARY="$changed_summary" \
      GITHUB_SERVER_URL=https://github.com GITHUB_REPOSITORY=test/repo GITHUB_RUN_ATTEMPT=1 \
      BASE="$changed_base" PRIOR=501 PRIOR_REASON=matched FORCE=false \
      BLOOD_LOG="$changed_blood_log" BLOOD_RESULT="$result" BLOOD_EXIT=0 \
      GH_LOG="$changed_gh_log" FIXTURES="$fixtures" GH_TOKEN=synthetic \
      bash "$helper" select
  )
  grep -qx "scope=full" "$changed_out" || fail "$target: select must force full after CI code change"
  grep -qx "prior=" "$changed_out" || fail "$target: changed CI code must clear prior output"
  grep -Fq "workflow or CI selection code changed" "$changed_summary" ||
    fail "$target: changed CI code rationale missing"
  [[ ! -s $changed_blood_log ]] || fail "$target: changed CI code must not run path selection"
  pass "changed $target forces full scope and rejects prior reuse"
done

# Post-selection confirmation failure must select full and never emit verified.
write_run stale
select_case "expired prior evidence at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501
write_run valid
write_jobs 501 missing-job
select_case "missing full job at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501
write_jobs 501 failed-job
select_case "failed full job at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501
write_jobs 501 full
write_run wrong-workflow
select_case "mismatched workflow at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501
write_run wrong-head
select_case "mismatched head at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501
write_run valid
for variant in failed in-progress rerun-in-progress attempt2 wrong-repo wrong-event wrong-path future; do
  write_run "$variant"
  select_case "confirmation rejects $variant metadata" full "" guides "prior evidence confirmation failed" none PRIOR=501
done
write_run valid
for fail_kind in workflow run jobs; do
  select_case "API outage ($fail_kind) at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501 GH_FAIL="$fail_kind"
done
git -C "$repo" checkout -q --detach "$head"
select_case "non-merge HEAD at selection falls back to full" full "" guides "prior evidence confirmation failed" none PRIOR=501
git -C "$repo" checkout -q "$main_branch"

# First rollout: base commit has no selection helper, so plan wrappers fall back to full.
prior_script="$work/first-rollout-prior.sh"
select_script="$work/first-rollout-select.sh"
ack_script="$work/verify-ack.sh"
extract_run_block "Find full PR results for this merge or PR edit" "$prior_script"
extract_run_block "Select checks for the tested tree" "$select_script"
extract_run_block "Verified tree \${{ needs.plan.outputs.tree }} from \${{ needs.plan.outputs.base }}" "$ack_script"
: > "$out"
: > "$summary"
: > "$gh_log"
(
  cd "$repo"
  env PATH="$bin:$PATH" GITHUB_OUTPUT="$out" GITHUB_STEP_SUMMARY="$summary" \
    GITHUB_REPOSITORY=test/repo GITHUB_RUN_ID=999 BEFORE="$base" GH_TOKEN=synthetic \
    GH_LOG="$gh_log" FIXTURES="$fixtures" bash "$prior_script"
)
grep -qx "reason=selection-source-unavailable" "$out" || fail "first rollout prior must report missing base helper"
[[ ! -s $gh_log ]] || fail "first rollout prior must not query metadata"
: > "$out"
: > "$summary"
: > "$blood_log"
(
  cd "$repo"
  env PATH="$bin:$PATH" GITHUB_OUTPUT="$out" GITHUB_STEP_SUMMARY="$summary" \
    GITHUB_SERVER_URL=https://github.com GITHUB_REPOSITORY=test/repo GITHUB_RUN_ATTEMPT=1 \
    BASE="$base" PRIOR=501 PRIOR_REASON=selection-source-unavailable FORCE=false \
    BLOOD_LOG="$blood_log" BLOOD_RESULT="$result" BLOOD_EXIT=0 bash "$select_script"
)
grep -qx "scope=full" "$out" || fail "first rollout select must fall back to full"
grep -qx "prior=" "$out" || fail "first rollout select must clear prior"
grep -Fq "trusted selection helper unavailable" "$summary" || fail "first rollout rationale missing"
[[ ! -s $blood_log ]] || fail "first rollout must not run path selection"
pass "first rollout without base helper selects full"

: > "$summary"
: > "$gh_log"
(
  cd "$repo"
  env PATH="$bin:$PATH" GITHUB_OUTPUT="$out" GITHUB_STEP_SUMMARY="$summary" \
    GITHUB_SERVER_URL=https://github.com GITHUB_REPOSITORY=test/repo \
    PRIOR=501 TREE="$tree" BASE="$base" GH_LOG="$gh_log" \
    bash "$ack_script"
)
grep -Fq "Full PR checks: https://github.com/test/repo/actions/runs/501" "$summary" ||
  fail "verify acknowledgement missing prior link"
grep -Fq "reused completed full PR run 501" "$summary" || fail "verify acknowledgement missing verified summary"
[[ ! -s $gh_log ]] || fail "verify acknowledgement must not call gh"
pass "verify acknowledgement succeeds without setup or API calls"

# Workflow guards: verified runs stay green without setup or checks, while all other scopes keep gates.
awk '/^  plan:/{flag=1} /^  verify:/{flag=0} flag' "$workflow" > "$work/plan.yml"
awk '/^  verify:/{flag=1} /^  postgres-source:/{flag=0} flag' "$workflow" > "$work/verify.yml"
plan_file="$work/plan.yml"
verify_file="$work/verify.yml"
expect_contains() {
  local file="$1" pattern="$2" label="$3"
  grep -Fq -- "$pattern" "$file" || fail "$label"
}
expect_contains "$plan_file" "prior: \${{ steps.select.outputs.prior }}" "plan must expose prior output"
expect_contains "$plan_file" "name: Resolve tested base" "plan must resolve the tested base"
expect_contains "$plan_file" "id: base" "base resolution step must expose an output"
expect_contains "$plan_file" "BEFORE: \${{ steps.base.outputs.base }}" "prior lookup must use the resolved base"
expect_contains "$plan_file" "BASE: \${{ steps.base.outputs.base }}" "selection must use the resolved base"
expect_contains "$plan_file" "BASE_SHA: \${{ steps.base.outputs.base }}" "PR metadata must use the resolved base"
if grep -Fq "github.event.pull_request.base.sha" "$plan_file"; then
  fail "plan must not use the event base SHA"
fi
expect_contains "$plan_file" 'test "$base" = "$BASE_SHA"' "PR metadata must verify the resolved merge base"
expect_contains "$plan_file" 'test "$head" = "$HEAD_SHA"' "PR metadata must verify the merge head"
expect_contains "$plan_file" "git show \"\$BEFORE:.github/scripts/ci-selection.sh\" > \"\$helper\"" "plan must execute trusted base prior helper"
expect_contains "$plan_file" "git show \"\$BASE:.github/scripts/ci-selection.sh\" > \"\$helper\"" "plan must execute trusted base select helper"
expect_contains "$plan_file" "bash \"\$helper\" prior" "plan must call prior helper"
expect_contains "$plan_file" "bash \"\$helper\" select" "plan must call select helper"
expect_contains "$plan_file" "PRIOR_REASON: \${{ steps.prior.outputs.reason }}" "select must receive prior reason"
expect_contains "$plan_file" "GH_TOKEN: \${{ github.token }}" "prior step must receive read-only token"
expect_contains "$plan_file" "GH_TOKEN: \${{ steps.prior.outputs.run != '' && github.token || '' }}" "select step must receive token only for prior confirmation"
expect_contains "$plan_file" "if: env.BLOOD_INSTALL != 'false'" "pinned Blood must skip verified verify job"
plan_line() { grep -n -F -- "$1" "$plan_file" | head -n 1 | cut -d: -f1; }
blood_line=$(plan_line "name: Install pinned Blood")
select_line=$(plan_line "Select checks for the tested tree")
[[ $blood_line -lt $select_line ]] || fail "plan must install Blood before selecting scope"
expect_contains "$verify_file" "BLOOD_INSTALL: \${{ needs.plan.outputs.scope != 'verified' }}" "verify must expose BLOOD_INSTALL scope flag"
expect_contains "$verify_file" "if: needs.plan.outputs.scope == 'verified'" "verified acknowledgement condition missing"
expect_contains "$verify_file" "if: needs.plan.outputs.scope != 'verified'" "verified skip condition missing"
expect_contains "$verify_file" "name: Validate CI reuse and scope guards" "selection fixture gate missing"
fixture_gate=$(grep -B1 -A2 -F "name: Validate CI reuse and scope guards" "$verify_file")
grep -Fq "if: needs.plan.outputs.scope == 'full'" <<< "$fixture_gate" || fail "selection fixture gate must run on full only"
expect_contains "$verify_file" "run: bash .github/scripts/test-ci-selection.sh" "Linux CI must run selection fixtures"
expect_contains "$verify_file" "if: &full-checks needs.plan.outputs.scope != 'guides' && needs.plan.outputs.scope != 'verified'" "full-checks anchor changed"
expect_contains "$workflow" "if: *full-checks" "native/postgres-source full-checks gate missing"
if grep -Fq "run: bash .github/scripts/ci-selection.sh" "$workflow"; then
  fail "workflow must not execute the checked-out selection helper directly"
fi
if grep -Fq "actions: read" "$verify_file" || grep -Fq "gh api" "$verify_file" || grep -Fq "GH_TOKEN" "$verify_file" || grep -Fq "permissions:" "$verify_file"; then
  fail "verified acknowledgement must not fetch API metadata or expand permissions"
fi
if [[ $(grep -Fc "GH_TOKEN:" "$workflow") -ne 2 ]]; then
  fail "GH_TOKEN must be scoped to prior lookup and conditional select confirmation only"
fi
confirm_step=$(awk '/- name: Verified tree/{flag=1; next} /- uses:/{if(flag){exit}} flag' "$verify_file")
if grep -Fq "actions/checkout@" <<< "$confirm_step" || grep -Fq "linux-pinned-blood" <<< "$confirm_step"; then
  fail "verified acknowledgement must not checkout or install Blood"
fi
verify_header=$(awk '/^  verify:/{flag=1} /steps:/{if(flag){exit}} flag' "$workflow")
if grep -Eq '^    if:' <<< "$verify_header"; then
  fail "verify job must stay green rather than be skipped"
fi
count=$(grep -Fc "if: needs.plan.outputs.scope != 'guides' && needs.plan.outputs.scope != 'verified'" "$verify_file")
[[ $count -eq 5 ]] || fail "expected 5 non-guide/verified step conditions in verify, found $count"
if grep -Eq "^        if: needs\.plan\.outputs\.scope != 'guides'$" "$verify_file"; then
  fail "verify step still runs application checks on verified scope"
fi
pass "workflow guards preserve verified, guide-only, full and check-name behavior"

# Plan-only compiler skip: push-only step guard, numeric prior behavior, no alias or verify changes.
plan_candidate_step="Skip plan compiler setup for pushes with prior results"
plan_candidate_step_file="$work/plan-blood-candidate.yml"
plan_candidate_script="$work/plan-blood-candidate.sh"
awk -v target="$plan_candidate_step" '
  found && /^      - / { exit }
  index($0, "- name: " target) { found=1 }
  found { print }
' "$workflow" > "$plan_candidate_step_file"
extract_run_block "$plan_candidate_step" "$plan_candidate_script"
expect_contains "$plan_candidate_step_file" "if: github.event_name == 'push' && steps.prior.outputs.run != ''" "plan compiler skip must be push-only and prior-candidate gated"
candidate_line=$(plan_line "name: $plan_candidate_step")
[[ $candidate_line -lt $blood_line ]] || fail "plan compiler skip must precede the pinned Blood anchor"
[[ $(grep -Fc "name: $plan_candidate_step" "$workflow") -eq 1 ]] || fail "plan compiler skip must appear only in plan"
! grep -Fq "steps.prior.outputs.run" "$verify_file" || fail "verify must not use plan prior evidence"
candidate_env="$work/plan-blood-candidate.env"
run_candidate() {
  : > "$candidate_env"
  env PRIOR="$1" GITHUB_ENV="$candidate_env" bash "$plan_candidate_script"
  cat "$candidate_env"
}
[[ $(run_candidate 501) == "BLOOD_INSTALL=false" ]] || fail "numeric prior candidate must skip plan compiler setup"
[[ -z $(run_candidate 501x) ]] || fail "malformed prior candidate must keep plan compiler setup"
[[ -z $(run_candidate '') ]] || fail "empty prior candidate must keep plan compiler setup"
pass "plan compiler skip is push/numeric-only and isolated from verify"

printf 'CI selection fixtures passed.\n'
