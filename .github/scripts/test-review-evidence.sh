#!/usr/bin/env bash
# Synthetic fixtures for .github/scripts/review-evidence.sh.
# Never calls GitHub, a reviewer, an operator or a store.
set -euo pipefail

root=$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)
helper="$root/.github/scripts/review-evidence.sh"
work=$(mktemp -d "${TMPDIR:-/tmp}/review-evidence-fixture.XXXXXX")
trap 'rm -rf -- "$work"' EXIT HUP INT TERM

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

pass() {
  printf 'ok: %s\n' "$*"
}

evidence="$work/evidence.json"
routine="$work/routine.json"
rehearsal="$work/rehearsal.json"
case_file="$work/case.json"

cat > "$evidence" <<'EOF'
{
  "record": "release-evidence",
  "classification": "consequential",
  "categories": ["storage-recovery"],
  "candidate": {
    "branch": "main",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tree": "dddddddddddddddddddddddddddddddddddddddd",
    "base": "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
    "build_sha256": "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
  },
  "checks": {
    "run_url": "https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/1",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tree": "dddddddddddddddddddddddddddddddddddddddd",
    "conclusion": "success",
    "scope": "full",
    "jobs": ["plan", "verify", "Native on macos-15", "Native on windows-2025", "PostgreSQL 18.7 source qualification", "PostgreSQL 17.12 to 18.7 recovery qualification", "PostgreSQL 18.7 to 18.7 recovery qualification"],
    "reused": false,
    "automated_review": "synthetic fixture only"
  },
  "independent_approval": {
    "reviewer": "qualified-reviewer",
    "author": "author-login",
    "reviewer_kind": "human",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "reproduced": {
      "kind": "rollback",
      "steps": "Restore the synthetic backup on a disposable store.",
      "observed": "The restored copy held the earlier revision.",
      "date_utc": "2027-01-02T10:00:00Z"
    },
    "decision": "approved",
    "recorded_at_utc": "2027-01-02T10:05:00Z"
  },
  "operator_acceptance": {
    "operator": "synthetic-operator",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "task": "Rehearse the changed critical workflow on disposable data.",
    "observed": "The operator saw the changed workflow behave as described.",
    "decision": "accepted",
    "date_utc": "2027-01-02T10:10:00Z"
  },
  "rollback": {
    "boundary": "commit eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee on main",
    "steps": "Revert the change and restore the disposable store."
  }
}
EOF

cat > "$routine" <<'EOF'
{
  "record": "release-evidence",
  "classification": "routine",
  "categories": [],
  "candidate": {
    "branch": "main",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tree": "dddddddddddddddddddddddddddddddddddddddd",
    "base": "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
  },
  "checks": {
    "run_url": "https://github.com/martinthommesen/Bloody-OpenMSP/actions/runs/2",
    "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tree": "dddddddddddddddddddddddddddddddddddddddd",
    "conclusion": "success",
    "scope": "guides",
    "jobs": ["plan", "verify"],
    "reused": false
  }
}
EOF

cat > "$rehearsal" <<'EOF'
{
  "record": "review-rehearsal",
  "branch": "rehearsal/customer-visible-rule",
  "base": "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "author": "author-login",
  "reviewer": "qualified-reviewer",
  "reviewer_kind": "human",
  "rule": "One workspace form refusal message and its focused test.",
  "observations": {
    "checks_alone": {
      "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "checks": "success",
      "merge_decision": "blocked",
      "observed_rule": "Review required: one approving review is required.",
      "recorded_at_utc": "2027-01-02T11:00:00Z"
    },
    "independent_approval": {
      "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "reviewer": "qualified-reviewer",
      "reviewer_kind": "human",
      "reproduced": {
        "kind": "refusal",
        "steps": "Submit the disposable form with the documented input.",
        "observed": "The refusal message matched the proposed wording.",
        "date_utc": "2027-01-02T11:10:00Z"
      },
      "decision": "approved",
      "checks": "success",
      "merge_decision": "allowed",
      "observed_rule": "Approved revision could be merged after required checks passed.",
      "recorded_at_utc": "2027-01-02T11:15:00Z"
    },
    "changed_after_approval": {
      "previous_approval_revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "revision": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "checks": "success",
      "merge_decision": "blocked",
      "approval_covers_final_revision": false,
      "observed_rule": "Review required: approval dismissed after new commit.",
      "recorded_at_utc": "2027-01-02T11:25:00Z"
    }
  },
  "operator_acceptance": {
    "operator": "synthetic-operator",
    "revision": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "task": "Exercise the changed customer-visible rule on disposable data.",
    "observed": "The operator saw the final behavior and accepted it.",
    "decision": "accepted",
    "date_utc": "2027-01-02T11:30:00Z"
  },
  "remaining_exceptions": []
}
EOF

expect_ok() {
  local label="$1" mode="$2" file="$3" expected="$4" output status
  if output=$(bash "$helper" "$mode" "$file" 2>&1); then status=0; else status=$?; fi
  [[ $status -eq 0 ]] || fail "$label: expected success, got exit $status: $output"
  printf '%s\n' "$output" | grep -Fq "$expected" || fail "$label: missing '$expected' in: $output"
  pass "$label"
}

expect_refused() {
  local label="$1" mode="$2" file="$3" expected="$4" code="${5:-1}" output status
  if output=$(bash "$helper" "$mode" "$file" 2>&1); then status=0; else status=$?; fi
  [[ $status -eq $code ]] || fail "$label: expected exit $code, got $status: $output"
  printf '%s\n' "$output" | grep -Fq "$expected" || fail "$label: missing '$expected' in: $output"
  pass "$label"
}

evidence_refused() {
  local label="$1" filter="$2" expected="$3"
  jq "$filter" "$evidence" > "$case_file"
  expect_refused "$label" evidence "$case_file" "$expected"
}

rehearsal_refused() {
  local label="$1" filter="$2" expected="$3"
  jq "$filter" "$rehearsal" > "$case_file"
  expect_refused "$label" rehearsal "$case_file" "$expected"
}

expect_ok "valid consequential evidence" evidence "$evidence" "ok: consequential release evidence for aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
expect_ok "valid routine evidence" evidence "$routine" "ok: routine change evidence for aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
expect_ok "routine record ignores consequential evidence fields" evidence "$routine" "focused check only"

jq '.categories = ["money"]' "$routine" > "$case_file"
expect_refused "routine record rejects a consequential category" evidence "$case_file" "routine record must not list consequential categories"
evidence_refused "consequential record needs a category" '.categories = []' "consequential record needs at least one category"
evidence_refused "unknown category is refused" '.categories = ["other"]' "unknown category"
evidence_refused "release candidate must be on main" '.candidate.branch = "feature"' "candidate branch must be main"
evidence_refused "malformed candidate revision is refused" '.candidate.revision = "short"' "candidate revision must be 40 lowercase hex"
evidence_refused "malformed build digest is refused" '.candidate.build_sha256 = "short"' "candidate build_sha256 must be 64 lowercase hex"
evidence_refused "failed checks are refused" '.checks.conclusion = "failure"' "checks conclusion must be success"
evidence_refused "checks for another revision are refused" '.checks.revision = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"' "checks revision does not match candidate revision"
evidence_refused "checks for another tree are refused" '.checks.tree = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"' "checks tree does not match candidate tree"
evidence_refused "checks must name plan and verify" '.checks.jobs = ["plan"]' "checks jobs must include plan and verify"
evidence_refused "consequential change cannot use guides scope" '.checks.scope = "guides"' "consequential checks must use full or verified scope"
evidence_refused "missing independent approval is refused" 'del(.independent_approval)' "independent approval needs a reviewer"
evidence_refused "self approval is refused" '.independent_approval.reviewer = .independent_approval.author' "reviewer must be someone other than the author"
evidence_refused "self approval ignores login case" '.independent_approval.reviewer = "AUTHOR-LOGIN"' "reviewer must be someone other than the author"
evidence_refused "automated review cannot approve" '.independent_approval.reviewer_kind = "automated"' "reviewer_kind must be human"
evidence_refused "approval for another revision is refused" '.independent_approval.revision = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"' "independent approval revision does not match candidate revision"
evidence_refused "approval without reproduction kind is refused" '.independent_approval.reproduced.kind = "review"' "independent approval must reproduce a failure, refusal or rollback"
evidence_refused "approval without observed result is refused" '.independent_approval.reproduced.observed = "  "' "independent approval must record the observed result"
evidence_refused "blocked review cannot approve" '.independent_approval.decision = "blocked"' "independent approval decision must be approved"
evidence_refused "missing operator acceptance is refused" 'del(.operator_acceptance)' "operator acceptance needs an operator"
evidence_refused "operator acceptance for another revision is refused" '.operator_acceptance.revision = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"' "operator acceptance revision does not match candidate revision"
evidence_refused "rejected operator acceptance is refused" '.operator_acceptance.decision = "rejected"' "operator acceptance decision must be accepted"
evidence_refused "missing rollback boundary is refused" '.rollback.boundary = ""' "rollback boundary is required"

expect_ok "valid review rehearsal" rehearsal "$rehearsal" "ok: review rehearsal for bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
rehearsal_refused "checks alone must be blocked" '.observations.checks_alone.merge_decision = "allowed"' "checks_alone merge_decision must be blocked"
rehearsal_refused "checks alone must record the observed rule" '.observations.checks_alone.observed_rule = ""' "checks_alone must record the observed rule"
rehearsal_refused "rehearsal rejects self review" '.reviewer = .author | .observations.independent_approval.reviewer = .author' "reviewer must be someone other than the author"
rehearsal_refused "rehearsal rejects automated approval" '.observations.independent_approval.reviewer_kind = "bot"' "reviewer_kind must be human"
rehearsal_refused "rehearsal approval must match the checked revision" '.observations.independent_approval.revision = "cccccccccccccccccccccccccccccccccccccccc"' "independent_approval revision must match the checks_alone revision"
rehearsal_refused "rehearsal approval needs a reproduction" '.observations.independent_approval.reproduced.kind = "review"' "independent_approval must reproduce a failure, refusal or rollback"
rehearsal_refused "rehearsal approval must be approved" '.observations.independent_approval.decision = "blocked"' "independent_approval decision must be approved"
rehearsal_refused "rehearsal approval must allow the approved revision" '.observations.independent_approval.merge_decision = "blocked"' "independent_approval merge_decision must be allowed"
rehearsal_refused "changed behavior cannot merge on old approval" '.observations.changed_after_approval.merge_decision = "allowed"' "changed_after_approval merge_decision must be blocked"
rehearsal_refused "old approval cannot cover the final revision" '.observations.changed_after_approval.approval_covers_final_revision = true' "changed_after_approval approval_covers_final_revision must be false"
rehearsal_refused "changed revision must differ from the approved revision" '.observations.changed_after_approval.revision = .observations.independent_approval.revision' "changed_after_approval revision must differ from the approved revision"
rehearsal_refused "rehearsal rejects missing operator acceptance" 'del(.operator_acceptance)' "operator_acceptance operator is required"
rehearsal_refused "rehearsal operator must accept the final revision" '.operator_acceptance.revision = .observations.independent_approval.revision' "operator_acceptance revision must match the final revision"
rehearsal_refused "rehearsal rejects a rejected operator decision" '.operator_acceptance.decision = "rejected"' "operator_acceptance decision must be accepted"
rehearsal_refused "rehearsal exceptions must be an array" '.remaining_exceptions = "none"' "remaining_exceptions must be an array"

printf '{bad\n' > "$case_file"
expect_refused "malformed JSON is refused" evidence "$case_file" "not a valid JSON object" 2
expect_refused "missing file is refused" evidence "$work/missing.json" "record file not found" 2
expect_refused "unknown mode is refused" review "$evidence" "Usage:" 2

printf 'all review evidence fixtures passed\n'
