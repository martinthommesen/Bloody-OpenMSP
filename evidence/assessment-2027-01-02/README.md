# Enterprise assessment snapshot, 2 January 2027

`prs.tsv` records the pull-request accounting behind the [platform assessment](../../docs/assessment.md).

**Snapshot:** 2 January 2027 10:49 UTC, `main` at `262ee086cc3fb035830ec37c181f85bc98a98bbc` (PR #811). The handoff baseline is `67b9fd46e713d77bdf59c3c88d0d28a78ed294a8` (PR #639, 31 December 2026 14:21 UTC). Later commits, merges and open pull requests are not included.

Rows cover every PR merged after the handoff baseline plus every PR open at the snapshot. The fields come from Git history and the GitHub API: `in_main` tests whether the merge commit is an ancestor of the snapshot `main`; `review_decision` is GitHub's value; `independent_human_review` is `no` for every row; `capy_check` records the external `capy/review` check (`MISSING` means it did not run); `automated_reviewers` lists bot reviewers or commenters; `blood_verify`, `native_macos`, `native_windows`, `postgres_source` and the two recovery columns record the latest workflow conclusions; `post_merge_status` records the push run for direct `main` merges (`covered-by-parent-main-run` for stacked PRs reachable through a parent; `not-in-main` for stacked PRs merged only into open branches). A blank `post_merge_run` means no direct main run applied.

These are recorded observations, not a release decision. The snapshot was collected with `gh` and `git` while several workflow runs were queued or cancelled; see the assessment for the limits and the remaining human and external checks.
