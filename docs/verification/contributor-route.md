# Check the outside contributor route

[CONTRIBUTING.md](../../CONTRIBUTING.md#propose-a-change-without-repository-access) explains how someone without repository access can propose a change while [only collaborators can open pull requests](../../CONTRIBUTING.md#prepare-a-pull-request). [README.md](../../README.md) is the starting point for both an [outside contributor](../../CONTRIBUTING.md#propose-a-change-without-repository-access) and an [existing collaborator](../../CONTRIBUTING.md#start-a-change). Sensitive reports stay on the [private reporting route](../../SECURITY.md#reporting).

On 2 January 2027, [GitHub repository metadata](https://api.github.com/repos/martinthommesen/Bloody-OpenMSP) reported `pull_request_creation_policy: collaborators_only` and `has_issues: true`. Recheck both fields before repeating the exercise. This exercise does not grant repository access or change repository settings.

## Routes to check

| Contributor | Entry point | Proposal or change path | Where to follow the decision |
| --- | --- | --- | --- |
| Outside contributor, no assumed collaborator rights | [README](../../README.md) -> [Propose a change without repository access](../../CONTRIBUTING.md#propose-a-change-without-repository-access) | Private reporting for sensitive behavior; otherwise search issues, open a synthetic proposal or ask for review on an existing issue. A maintainer assesses scope and can sponsor a branch. | Subscribe to the issue; follow the linked PR, checks, revisions and merge commit, or the recorded reason if declined. |
| Existing collaborator | [README](../../README.md) -> [Start a change](../../CONTRIBUTING.md#start-a-change) | Create a branch and worktree, run the [host check and model](../../CONTRIBUTING.md#start-a-change), [update the changelog](../../CONTRIBUTING.md#update-the-changelog) and [prepare a PR](../../CONTRIBUTING.md#prepare-a-pull-request) with the template. | Follow the PR review and checks. |
| Reviewer of external work | [README: Build](../../README.md#build) -> [Review external changes safely](../../CONTRIBUTING.md#review-external-changes-safely) | Inspect the exact revision as text and isolate execution before running any contributed command or example. | Record approval or checks not run on the review. |

## Controlled synthetic exercise

This exercise checks the route from the project introduction without posting anything or changing settings. It requires an independent tester with no assumed collaborator rights. Automated checks verify links and required text; they do not establish an outsider's permissions or experience, and independent participation must not be fabricated.

1. Start at [README.md](../../README.md) and find the route for someone who cannot open a pull request. Record the first actionable step and the elapsed time from the start.
2. Follow the link to [Propose a change without repository access](../../CONTRIBUTING.md#propose-a-change-without-repository-access). For the synthetic scenario "a cancelled synthetic order still shows a pending task", draft the reproducer from the [synthetic issue draft](../../evidence/contributor-route/synthetic-issue.md): revision, platform, synthetic inputs, steps, expected outcome and observed result. Do not post it.
3. Locate the [private reporting route](../../SECURITY.md#reporting) for a sensitive variant and the [issue search](https://github.com/martinthommesen/Bloody-OpenMSP/issues?q=is%3Aissue) for a non-sensitive proposal. Confirm where a maintainer assesses scope, how sponsorship retains credit and records adaptations, when contributor access may be considered and what happens if participation is restricted.
4. Identify how the tester would follow a decision: subscribe to the issue, follow the linked PR and its revisions and checks, and read the merge commit or decline reason. Stop before sending any issue, PR or comment.
5. Confirm the public tracker has no test traffic and repository settings and access are unchanged. Record dead ends, the time to the first actionable step and the decision-following route below.

| Exercise record | Value |
| --- | --- |
| Independent tester with no assumed collaborator rights | Pending. Requires a person outside the collaborator group; not fabricated. |
| Date and starting route | Pending |
| First actionable step and elapsed time | Pending |
| Dead ends or confusing instructions | Pending |
| How the tester would follow a decision | Pending |
| Confirmation of no public test traffic and no settings or access change | Pending |

Do not mark the exercise complete from the automated check alone. Update this record with the tester's observations after the walkthrough.

## Automated checks

The [contributor route check](../../.agents/skills/tests/guides/contributor_route.blood) verifies the README and contribution-guide links, required policy and sponsorship text, the private reporting link, the collaborator route and the synthetic exercise record. It reads the working tree as text and never posts or changes settings.

```sh
cd .agents/skills
blood test tests/guides/contributor_route.blood --engine native
```

Run the wider guide checks with the [contributor guide](../development.md#verify-a-guide).
