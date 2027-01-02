#!/usr/bin/env bash
# Validate recorded release-review evidence or a disposable review rehearsal.
# This checks the record's structure and revision binding only. It cannot
# verify a person's identity, run a reproduction or enforce GitHub rules.
set -euo pipefail

usage() {
  printf 'Usage: %s evidence FILE | rehearsal FILE\n' "$0" >&2
  exit 2
}

[[ $# -eq 2 ]] || usage
mode=$1
file=$2

command -v jq >/dev/null 2>&1 || {
  printf 'refused: jq is required to validate a review record\n' >&2
  exit 2
}
[[ -f $file ]] || {
  printf 'refused: record file not found: %s\n' "$file" >&2
  exit 2
}
jq -e 'type == "object"' "$file" >/dev/null 2>&1 || {
  printf 'refused: record is not a valid JSON object: %s\n' "$file" >&2
  exit 2
}

report_problems() {
  local problems=$1
  if [[ -z $problems ]]; then return 0; fi
  local line
  while IFS= read -r line; do
    if [[ -n $line ]]; then printf 'refused: %s\n' "$line" >&2; fi
  done <<< "$problems"
  exit 1
}

validate_evidence() {
  local problems
  problems=$(jq -r '
    def s: if type == "string" then . else "" end;
    def nonempty: if type == "string" then test("\\S") else false end;
    def sha40: if type == "string" then test("^[0-9a-f]{40}$") else false end;
    def sha64: if type == "string" then test("^[0-9a-f]{64}$") else false end;
    def utc: if type == "string" then test("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$") else false end;
    def obj: if type == "object" then . else {} end;
    def arr: if type == "array" then . else [] end;
    def allowed_categories: ["storage-recovery","customer-visibility","money","timers","irreversible-external-effects","release-tooling"];
    . as $root |
    ($root.candidate // {} | obj) as $cand |
    ($root.checks // {} | obj) as $checks |
    ($root.independent_approval // {} | obj) as $approval |
    ($root.operator_acceptance // {} | obj) as $operator |
    ($root.rollback // {} | obj) as $rollback |
    ($root.categories // [] | arr) as $cats |
    ($approval.reproduced // {} | obj) as $repro |
    ($root.classification == "consequential") as $consequential |
    [
      (if $root.record != "release-evidence" then "record must be \"release-evidence\"" else empty end),
      (if ($root.classification == "consequential" or $root.classification == "routine") then empty else "classification must be consequential or routine" end),
      (if ($consequential and (($cats | length) == 0)) then "consequential record needs at least one category" else empty end),
      (if ($root.classification == "routine" and (($cats | length) > 0)) then "routine record must not list consequential categories" else empty end),
      ($cats[] as $cat | if ($cat | type) == "string" and ((allowed_categories | index($cat)) != null) then empty else "unknown category: \($cat | tostring)" end),
      (if $cand.branch == "main" then empty else "candidate branch must be main" end),
      (if ($cand.revision | sha40) then empty else "candidate revision must be 40 lowercase hex" end),
      (if ($cand.tree | sha40) then empty else "candidate tree must be 40 lowercase hex" end),
      (if ($cand.base | sha40) then empty else "candidate base must be 40 lowercase hex" end),
      (if (($cand.build_sha256 // "") == "") or ($cand.build_sha256 | sha64) then empty else "candidate build_sha256 must be 64 lowercase hex when present" end),
      (if $checks.conclusion == "success" then empty else "checks conclusion must be success" end),
      (if $checks.revision == $cand.revision then empty else "checks revision does not match candidate revision" end),
      (if $checks.tree == $cand.tree then empty else "checks tree does not match candidate tree" end),
      (if ($checks.run_url | nonempty) then empty else "checks run_url is required" end),
      (if ($checks.scope == "full" or $checks.scope == "guides" or $checks.scope == "verified") then empty else "checks scope must be full, guides or verified" end),
      (if ($checks.jobs | arr | length) > 0 then empty else "checks jobs must list executed jobs" end),
      (if (($checks.jobs | arr | index("plan")) != null) and (($checks.jobs | arr | index("verify")) != null) then empty else "checks jobs must include plan and verify" end),
      (if ($checks.reused | type) == "boolean" then empty else "checks reused must be boolean" end),
      (if $consequential and $checks.scope == "guides" then "consequential checks must use full or verified scope" else empty end),
      (if $consequential then (if ($approval.reviewer | nonempty) then empty else "independent approval needs a reviewer" end) else empty end),
      (if $consequential then (if ($approval.author | nonempty) then empty else "independent approval needs the author" end) else empty end),
      (if $consequential and ($approval.reviewer | nonempty) and ($approval.author | nonempty) and (($approval.reviewer | s | ascii_downcase) == ($approval.author | s | ascii_downcase)) then "reviewer must be someone other than the author" else empty end),
      (if $consequential then (if ($approval.reviewer_kind | s | ascii_downcase) == "human" then empty else "reviewer_kind must be human; automated review or bots cannot approve" end) else empty end),
      (if $consequential then (if $approval.revision == $cand.revision then empty else "independent approval revision does not match candidate revision" end) else empty end),
      (if $consequential then (if ($repro.kind == "failure" or $repro.kind == "refusal" or $repro.kind == "rollback") then empty else "independent approval must reproduce a failure, refusal or rollback" end) else empty end),
      (if $consequential then (if ($repro.steps | nonempty) then empty else "independent approval must record reproduction steps" end) else empty end),
      (if $consequential then (if ($repro.observed | nonempty) then empty else "independent approval must record the observed result" end) else empty end),
      (if $consequential then (if ($repro.date_utc | utc) then empty else "independent approval reproduction date_utc must be a UTC timestamp" end) else empty end),
      (if $consequential then (if $approval.decision == "approved" then empty else "independent approval decision must be approved" end) else empty end),
      (if $consequential then (if ($approval.recorded_at_utc | utc) then empty else "independent approval recorded_at_utc must be a UTC timestamp" end) else empty end),
      (if $consequential then (if ($operator.operator | nonempty) then empty else "operator acceptance needs an operator" end) else empty end),
      (if $consequential then (if $operator.revision == $cand.revision then empty else "operator acceptance revision does not match candidate revision" end) else empty end),
      (if $consequential then (if ($operator.task | nonempty) then empty else "operator acceptance needs the changed critical task" end) else empty end),
      (if $consequential then (if ($operator.observed | nonempty) then empty else "operator acceptance needs the observed result" end) else empty end),
      (if $consequential then (if $operator.decision == "accepted" then empty else "operator acceptance decision must be accepted" end) else empty end),
      (if $consequential then (if ($operator.date_utc | utc) then empty else "operator acceptance date_utc must be a UTC timestamp" end) else empty end),
      (if $consequential then (if ($rollback.boundary | nonempty) then empty else "rollback boundary is required" end) else empty end),
      (if $consequential then (if ($rollback.steps | nonempty) then empty else "rollback steps are required" end) else empty end)
    ] | .[]
  ' "$file") || {
    printf 'refused: cannot validate %s\n' "$file" >&2
    exit 2
  }
  report_problems "$problems"
  local classification revision
  classification=$(jq -r '.classification' "$file")
  revision=$(jq -r '.candidate.revision' "$file")
  if [[ $classification == routine ]]; then
    printf 'ok: routine change evidence for %s; focused check only, not a release authorization\n' "$revision"
  else
    printf 'ok: consequential release evidence for %s; recorded evidence only, not a substitute for human review\n' "$revision"
  fi
}

validate_rehearsal() {
  local problems
  problems=$(jq -r '
    def s: if type == "string" then . else "" end;
    def nonempty: if type == "string" then test("\\S") else false end;
    def sha40: if type == "string" then test("^[0-9a-f]{40}$") else false end;
    def utc: if type == "string" then test("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$") else false end;
    def obj: if type == "object" then . else {} end;
    def arr: if type == "array" then . else [] end;
    . as $root |
    ($root.observations // {} | obj) as $obs |
    ($obs.checks_alone // {} | obj) as $alone |
    ($obs.independent_approval // {} | obj) as $approved |
    ($obs.changed_after_approval // {} | obj) as $changed |
    ($approved.reproduced // {} | obj) as $repro |
    ($root.operator_acceptance // {} | obj) as $operator |
    [
      (if $root.record != "review-rehearsal" then "record must be \"review-rehearsal\"" else empty end),
      (if ($root.branch | nonempty) then empty else "branch must name the disposable branch" end),
      (if ($root.base | sha40) then empty else "base must be 40 lowercase hex" end),
      (if ($root.author | nonempty) then empty else "author is required" end),
      (if ($root.reviewer | nonempty) then empty else "reviewer is required" end),
      (if ($root.author | nonempty) and ($root.reviewer | nonempty) and (($root.author | s | ascii_downcase) == ($root.reviewer | s | ascii_downcase)) then "reviewer must be someone other than the author" else empty end),
      (if ($root.reviewer_kind | s | ascii_downcase) == "human" then empty else "reviewer_kind must be human; automated review or bots cannot approve" end),
      (if ($root.rule | nonempty) then empty else "rule must name the one customer-visible rule changed" end),
      (if ($alone.revision | sha40) then empty else "checks_alone revision must be 40 lowercase hex" end),
      (if $alone.checks == "success" then empty else "checks_alone checks must be success" end),
      (if $alone.merge_decision == "blocked" then empty else "checks_alone merge_decision must be blocked; an allowed merge is an observed gap, not a passing rehearsal" end),
      (if ($alone.observed_rule | nonempty) then empty else "checks_alone must record the observed rule" end),
      (if ($alone.recorded_at_utc | utc) then empty else "checks_alone recorded_at_utc must be a UTC timestamp" end),
      (if ($approved.revision | sha40) then empty else "independent_approval revision must be 40 lowercase hex" end),
      (if $approved.revision == $alone.revision then empty else "independent_approval revision must match the checks_alone revision" end),
      (if ($approved.reviewer | nonempty) and (($approved.reviewer | s | ascii_downcase) == ($root.reviewer | s | ascii_downcase)) then empty else "independent_approval reviewer must match the recorded reviewer" end),
      (if ($approved.reviewer_kind | s | ascii_downcase) == "human" then empty else "independent_approval reviewer_kind must be human" end),
      (if ($approved.reviewer | nonempty) and ($root.author | nonempty) and (($approved.reviewer | s | ascii_downcase) == ($root.author | s | ascii_downcase)) then "independent_approval reviewer must not be the author" else empty end),
      (if ($repro.kind == "failure" or $repro.kind == "refusal" or $repro.kind == "rollback") then empty else "independent_approval must reproduce a failure, refusal or rollback" end),
      (if ($repro.steps | nonempty) then empty else "independent_approval must record reproduction steps" end),
      (if ($repro.observed | nonempty) then empty else "independent_approval must record the observed result" end),
      (if ($repro.date_utc | utc) then empty else "independent_approval reproduction date_utc must be a UTC timestamp" end),
      (if $approved.decision == "approved" then empty else "independent_approval decision must be approved" end),
      (if $approved.checks == "success" then empty else "independent_approval checks must be success" end),
      (if $approved.merge_decision == "allowed" then empty else "independent_approval merge_decision must be allowed" end),
      (if ($approved.observed_rule | nonempty) then empty else "independent_approval must record the observed rule" end),
      (if ($approved.recorded_at_utc | utc) then empty else "independent_approval recorded_at_utc must be a UTC timestamp" end),
      (if ($changed.previous_approval_revision | sha40) then empty else "changed_after_approval previous_approval_revision must be 40 lowercase hex" end),
      (if $changed.previous_approval_revision == $approved.revision then empty else "changed_after_approval previous_approval_revision must match the approved revision" end),
      (if ($changed.revision | sha40) then empty else "changed_after_approval revision must be 40 lowercase hex" end),
      (if $changed.revision != $changed.previous_approval_revision then empty else "changed_after_approval revision must differ from the approved revision" end),
      (if $changed.checks == "success" then empty else "changed_after_approval checks must be success" end),
      (if $changed.merge_decision == "blocked" then empty else "changed_after_approval merge_decision must be blocked; old approval cannot cover changed behavior" end),
      (if $changed.approval_covers_final_revision == false then empty else "changed_after_approval approval_covers_final_revision must be false" end),
      (if ($changed.observed_rule | nonempty) then empty else "changed_after_approval must record the observed rule" end),
      (if ($changed.recorded_at_utc | utc) then empty else "changed_after_approval recorded_at_utc must be a UTC timestamp" end),
      (if ($operator.operator | nonempty) then empty else "operator_acceptance operator is required" end),
      (if $operator.revision == $changed.revision then empty else "operator_acceptance revision must match the final revision" end),
      (if ($operator.task | nonempty) then empty else "operator_acceptance task is required" end),
      (if ($operator.observed | nonempty) then empty else "operator_acceptance observed result is required" end),
      (if $operator.decision == "accepted" then empty else "operator_acceptance decision must be accepted" end),
      (if ($operator.date_utc | utc) then empty else "operator_acceptance date_utc must be a UTC timestamp" end),
      (if ($root.remaining_exceptions | type) == "array" then empty else "remaining_exceptions must be an array" end),
      (($root.remaining_exceptions | arr)[] as $item | if ($item | nonempty) then empty else "remaining_exceptions entries must be non-empty strings" end)
    ] | .[]
  ' "$file") || {
    printf 'refused: cannot validate %s\n' "$file" >&2
    exit 2
  }
  report_problems "$problems"
  local revision
  revision=$(jq -r '.observations.changed_after_approval.revision' "$file")
  printf 'ok: review rehearsal for %s; recorded decisions only, not branch-rule enforcement\n' "$revision"
}

case "$mode" in
  evidence) validate_evidence ;;
  rehearsal) validate_rehearsal ;;
  *) usage ;;
esac
