#!/usr/bin/env bash
set -euo pipefail

usage() {
  printf 'Usage: %s prior|select\n' "$0" >&2
  exit 2
}

output() {
  printf '%s=%s\n' "$1" "$2" >> "${GITHUB_OUTPUT:?GITHUB_OUTPUT is required}"
}

reason() {
  output reason "$1"
}

workflow_id() {
  timeout 15s gh api "repos/${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}/actions/workflows/blood.yml" 2>/dev/null |
    jq -er '.id | select(type == "number")' 2>/dev/null
}

trusted_code_git() {
  local base="$1"
  [[ $base =~ ^[0-9a-f]{40}$ ]] || return 1
  git cat-file -e "$base^{commit}" 2>/dev/null || return 1
  git diff --quiet --no-ext-diff "$base" HEAD -- \
    .github/workflows .github/scripts .agents/skills/ci.blood .agents/skills/tests/ci.blood \
    .agents/skills/tests/guides/installer_pins.blood \
    tests/state/postgres_build_workflow.blood tests/state/postgres_recovery_workflow.blood tests/state/toolchain.blood \
    tests/state/installer_source.blood tests/state/native_selection.blood \
    tests/state/native_archives.blood tests/state/macos_openssl.blood \
    .agents/skills/guide-setup/postgres_toolchain_model.blood
}

full_jobs_filter() {
  local stamp="$1"
  jq -e --arg stamp "$stamp" '
    (.total_count == 7) and ((.jobs | type) == "array") and (.jobs | length == 7) and
    all(.jobs[]; .conclusion == "success") and
    ([.jobs[].name] | sort) == (["plan","verify","PostgreSQL 18.7 source qualification",
      "PostgreSQL 17.12 to 18.7 recovery qualification","PostgreSQL 18.7 to 18.7 recovery qualification",
      "Native on macos-15","Native on windows-2025"] | sort) and
    any(.jobs[]; .name == "verify" and any(.steps[]; .name == $stamp and .conclusion == "success"))
  ' >/dev/null 2>&1
}

compatible_success_filter() {
  local stamp="$1"
  local verified="$2"
  jq -e --arg stamp "$stamp" --arg verified "$verified" '
    ([.jobs[] | select(.conclusion == "skipped") | .name] | sort) as $skipped |
    ((.jobs | type) == "array") and (.total_count == (.jobs | length)) and
    all(.jobs[]; .conclusion == "success" or .conclusion == "skipped") and
    any(.jobs[]; .name == "plan" and .conclusion == "success") and
    any(.jobs[]; .name == "PostgreSQL 18.7 source qualification" and .conclusion == "skipped") and
    any(.jobs[]; .name == "verify" and .conclusion == "success" and
      any(.steps[]; (.name == $stamp or .name == $verified) and .conclusion == "success")) and
    ([.jobs[] | select(.conclusion == "success") | .name] | sort) == ["plan","verify"] and
    any([["Native on ${{ matrix.os }}"],["Native on macos-15","Native on windows-2025"]][];
      . as $native |
      any([["PostgreSQL ${{ matrix.source }} to ${{ matrix.target }} recovery qualification"],
           ["PostgreSQL 17.12 to 18.7 recovery qualification","PostgreSQL 18.7 to 18.7 recovery qualification"]][];
        $skipped == ((. + $native + ["PostgreSQL 18.7 source qualification"]) | sort)))
  ' >/dev/null 2>&1
}

# Final confirmation before scope emission. Local Git facts cover parents, tree
# and trusted blobs; GitHub API verifies attempt-1 jobs, then the current run.
check_prior() {
  local prior="$1" tree="$2" base="$3"
  local parent0 head extra actual_tree repo id run_json jobs_json
  [[ $prior =~ ^[0-9]+$ && $tree =~ ^[0-9a-f]{40}$ && $base =~ ^[0-9a-f]{40}$ ]] || return 1
  [[ -n ${GH_TOKEN:-} ]] || return 1
  if ! read -r parent0 head extra <<< "$(git show -s --format=%P HEAD)"; then return 1; fi
  [[ $parent0 == "$base" && $head =~ ^[0-9a-f]{40}$ && -z $extra ]] || return 1
  actual_tree=$(git rev-parse 'HEAD^{tree}') || return 1
  [[ $actual_tree == "$tree" ]] || return 1
  trusted_code_git "$base" || return 1

  repo="repos/${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}/actions"
  id=$(workflow_id) || return 1
  jobs_json=$(timeout 15s gh api "$repo/runs/$prior/attempts/1/jobs" 2>/dev/null) || return 1
  full_jobs_filter "Tree $tree from $base" <<< "$jobs_json" || return 1
  run_json=$(timeout 15s gh api "$repo/runs/$prior" 2>/dev/null) || return 1
  jq -e --arg head "$head" --arg repo "$GITHUB_REPOSITORY" \
    --argjson workflow "$id" --argjson prior "$prior" '
    .id == $prior and .workflow_id == $workflow and .head_sha == $head and
    .head_repository.full_name == $repo and .event == "pull_request" and
    .path == ".github/workflows/blood.yml" and .status == "completed" and
    .conclusion == "success" and .run_attempt == 1 and
    (now - (.created_at | fromdateiso8601) | . >= 0 and . <= 86400)
  ' <<< "$run_json" >/dev/null 2>&1 || return 1
}

prior() {
  local before="${BEFORE:-}"
  local base head extra tree repo wf_id id status conclusion attempt age_status jobs_json stamp verified runs_json candidates
  local repo="repos/${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}/actions"

  if ! read -r base head extra <<< "$(git show -s --format=%P HEAD)"; then
    reason merge-unreadable
    return 0
  fi
  if [[ $base != "$before" || -z $head || -n $extra ]]; then
    reason merge-shape-mismatch
    return 0
  fi
  if ! trusted_code_git "$base"; then
    reason selection-code-changed
    return 0
  fi
  tree=$(git rev-parse 'HEAD^{tree}')
  stamp="Tree $tree from $base"
  verified="Verified tree $tree from $base"

  if ! wf_id=$(workflow_id); then
    reason workflow-unavailable
    return 0
  fi
  if ! runs_json=$(timeout 15s gh api "$repo/workflows/blood.yml/runs?event=pull_request&head_sha=$head&per_page=20" 2>/dev/null); then
    reason metadata-unavailable
    return 0
  fi
  if ! candidates=$(jq -r --arg head "$head" --arg repo "$GITHUB_REPOSITORY" \
      --argjson current "${GITHUB_RUN_ID:-0}" --argjson workflow "$wf_id" '
    if (.workflow_runs | type) != "array" then error("runs") else . end |
    .workflow_runs[] |
    select(.id != $current and .head_sha == $head and .head_repository.full_name == $repo
      and .event == "pull_request" and .path == ".github/workflows/blood.yml"
      and .workflow_id == $workflow) |
    ((now - (.created_at | fromdateiso8601)) as $age |
      [ .id, .status, (.conclusion // ""), (.run_attempt | tostring),
        (if $age < 0 then "future" elif $age > 86400 then "stale" else "ok" end) ] | @tsv)
  ' <<< "$runs_json" 2>/dev/null); then
    reason metadata-invalid
    return 0
  fi

  while IFS=$'\t' read -r id status conclusion attempt age_status; do
    [[ -n $id ]] || continue
    if [[ ! $id =~ ^[0-9]+$ ]]; then
      reason metadata-invalid
      return 0
    fi
    # A newer matching failure, cancellation or pending run blocks older success.
    if [[ $status != completed || $conclusion != success ]]; then
      reason prior-not-successful
      return 0
    fi
    if [[ $age_status == future ]]; then
      reason future-evidence
      return 0
    fi
    if [[ $age_status == stale ]]; then
      reason stale-evidence
      return 0
    fi
    if [[ $age_status != ok ]]; then
      reason metadata-invalid
      return 0
    fi
    if [[ $attempt != 1 ]]; then
      reason rerun-attempt
      return 0
    fi
    if ! jobs_json=$(timeout 15s gh api "$repo/runs/$id/attempts/1/jobs" 2>/dev/null); then
      reason jobs-unavailable
      return 0
    fi
    if full_jobs_filter "$stamp" <<< "$jobs_json"; then
      output run "$id"
      reason matched
      return 0
    fi
    # A completed-success guide or verified run proves the same tree/base and
    # can sit in front of the full PR evidence it reused. Keep walking to the
    # full five-job run; failures or pending runs above already blocked reuse.
    if compatible_success_filter "$stamp" "$verified" <<< "$jobs_json"; then
      continue
    fi
    reason jobs-mismatch
    return 0
  done <<< "$candidates"

  reason no-full-evidence
  return 0
}

choose_scope() {
  local base="${BASE:-}" prior="${PRIOR:-}" force="${FORCE:-}" attempt="${GITHUB_RUN_ATTEMPT:-0}"
  local prior_reason="${PRIOR_REASON:-}"
  local tree scope=full rationale selected emitted_prior=""

  tree=$(git rev-parse 'HEAD^{tree}')
  if [[ $force == true ]]; then
    rationale="BLOOD_CI_FULL=true forces full checks"
  elif [[ $attempt != 1 ]]; then
    rationale="rerun attempt $attempt forces full checks"
  elif [[ ! $base =~ ^[0-9a-f]{40}$ ]] || ! git cat-file -e "$base^{commit}" 2>/dev/null; then
    rationale="base revision unavailable; running full checks"
  elif ! trusted_code_git "$base"; then
    scope=full
    rationale="workflow or CI selection code changed; running full checks"
  elif [[ $prior =~ ^[0-9]+$ ]]; then
    if check_prior "$prior" "$tree" "$base"; then
      scope=verified
      rationale="reusing completed full PR run $prior for the matching tree and base"
    else
      scope=full
      rationale="prior evidence confirmation failed for run $prior; running full checks"
    fi
  else
    if selected=$(git diff --no-ext-diff --no-renames --raw --no-abbrev -z "$base" HEAD -- |
        env -u GH_TOKEN -u GITHUB_TOKEN blood run .agents/skills/ci.blood); then
      case "$selected" in
        guides)
          scope=guides
          rationale="only eligible Markdown paths changed"
          ;;
        full)
          scope=full
          rationale="changed paths require application checks"
          ;;
        *)
          scope=full
          rationale="check selection returned unexpected output; running full checks"
          ;;
      esac
    else
      scope=full
      rationale="check selection failed; running full checks"
    fi
  fi
  if [[ $scope == verified && ! $prior =~ ^[0-9]+$ ]]; then
    scope=full
    rationale="missing prior evidence; running full checks"
  fi
  case "$scope" in full|guides|verified) ;; *)
    scope=full
    rationale="invalid scope; running full checks"
    ;;
  esac
  if [[ $scope == verified ]]; then emitted_prior=$prior; fi

  printf 'scope=%s\ntree=%s\nbase=%s\nprior=%s\n' "$scope" "$tree" "$base" "$emitted_prior" >> "${GITHUB_OUTPUT:?GITHUB_OUTPUT is required}"
  if [[ -n ${GITHUB_STEP_SUMMARY:-} ]]; then
    {
      printf "Blood: **%s** for tree \`%s\` against \`%s\`.\n" "$scope" "$tree" "$base"
      printf 'Rationale: %s' "$rationale"
      if [[ $scope != verified && $prior_reason =~ ^[a-z-]+$ && $prior_reason != matched ]]; then
        printf ' (prior evidence: %s)' "$prior_reason"
      fi
      printf '.\n'
      if [[ $scope == verified ]]; then
        printf 'Full PR checks: %s/%s/actions/runs/%s\n' "${GITHUB_SERVER_URL:-}" "$GITHUB_REPOSITORY" "$emitted_prior"
      fi
    } >> "$GITHUB_STEP_SUMMARY"
  fi
}

case "${1:-}" in
  prior) prior ;;
  select) choose_scope ;;
  *) usage ;;
esac
