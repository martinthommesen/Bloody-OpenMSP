# Verify the Blood Web migration

Keep the current workspace as the default. Record passed, failed and untested cases by revision, renderer, route, role and host. Exclude credentials, cookies and form tokens from evidence.

## Compare one requester journey

Run `./openmsp demo 3000` and visit `http://127.0.0.1:3000/` in a clean profile. Follow the [ordinary journey](workspace.md#compare-two-companies) first. Restart with fresh demo data for each comparison. Include a run without JavaScript.

For Casey’s **demo only**, open `/app/queue?tenant=northstar&renderer=blood-web` after sign-in. Follow **New request** to `/app/new` with the same selector. Confirm Blood Web rendered both pages. Record any navigation back to the original renderer separately. The POST and redirect omit the selector.

| Exercise | Required result |
| --- | --- |
| Alex Kim → **Work queue** before any changes | Open, Mine and Unassigned show 8, 3 and 2. Sign out between [roles](../workspace/demo/identities.blood). |
| Casey Liu → **My requests** | Northstar shows Casey’s VPN incident and analytics request. Payroll stays private. Only Open and Closed appear as work tabs. Compare IDs, order, counts and deadlines with the [authorized queue](../domains/queue.blood). |
| Search for `VPN`, filter to P1, sort by deadline, open `INC-1` and return | [Selection and page](../workspace/work/return.blood) survive. A changed search starts on page one. Clear search and filters independently. Check [recovery links](../tests/workspace/wayfinding.blood) for no matches and an outdated page. |
| **New request** → **Cancel**, then reopen from the selected queue | Cancel and an empty required title create nothing. Enter `Printer <A> & 東京` and a description. Leave [priority at P3](../workspace/components/work.blood). Omitting it selects the [command default P2](reference/workspace.md#createworkitem). No assignment or SLA picker appears. |
| **Submit**, then refresh | One POST to `/app/new` creates one incident. A 303 leads to its detail page. Check the literal title, description, P3 and company. Find the same key once in each queue. |
| Alex → same incident → **Provider staff only**, then **Reply to requester** | Casey sees only the reply. Alex sees both. Check [company and site restrictions](../tests/demo/company.blood) as Morgan and Noor. |

If a browser returns to sign-in, [check its loopback support](workspace.md#retry-a-private-sign-in) at the exact printed origin. Compare the same browser against the base. Record blocked journeys separately. Keep the session cookie policy intact.

## Check the boundary

Compare candidate behavior with these [HTTP scenarios](../tests/workspace.blood) and [state checks](verification/workspace.md). Run from the checkout root.

```sh
blood test tests/workspace/blood_web_forms.blood tests/workspace/blood_web.blood --engine native
blood test tests/workspace/blood_web_generated.blood
blood test tests/state/blood_web.blood --engine native
blood test tests/workspace.blood tests/workspace/decisions.blood tests/workspace/wayfinding.blood --engine native
blood test tests/state/workspace.blood tests/state/workspace_search.blood tests/state/workspace_commands.blood tests/state/screen_policy.blood --engine native
```

- Expect original behavior, including denials, without the selector, outside the demo, for other roles or screens, for fulfillment and for [planned changes](../workspace/suppliers/planning.blood). Reads leave the store unchanged.
- Preserve the [HTTP adapter’s](../workspace/http.blood) cookie and content security policies, exact origin, submission token and private `no-store` responses. Only the versioned stylesheet gets immutable caching.
- In disposable fixtures replay Casey’s accepted form with its action key. Expect the same redirect and no extra write. Changed input returns 409, duplicate fields 400, wrong company or missing token 403. Recheck [authority on replay](../application/receipts.blood) after access loss. Compare work, receipts, journal and outbox across refusals.
- Try stale edits in two tabs, sign-out, expiry, role changes and offline history. Old forms cannot commit under a new identity. Check menu and direct access for [all roles](../tests/state/workspace.blood), including auditors, machine accounts and [restricted responders](../tests/workspace/ticket_access.blood).
- Require [nonempty exhaustive proofs](verification.md#adding-a-state-check) with rejection and recovery. Record bounds, exclusions, test counts, skips, refusals and failure replays. Compare `./openmsp methods --json` with the base. Run [both packages and host checks](development.md#build-and-test) on Linux, macOS and Windows.

## Decide whether to expand

Before changing the default, complete these checks using synthetic data and offline providers. Private recovery applies to the original workspace now and to Blood Web when a later phase supports private stores.

| Gate | Evidence still required beyond HTTP fixtures |
| --- | --- |
| Accessibility and appearance | Inspect screenshots and accessibility trees on phone, landscape tablet and desktop with enlarged text, compact density and dark mode. Check [focus, touch targets, labels and table headers](blood-web-design.md#check-the-rendered-page), error announcements and keyboard recovery. |
| Performance | Match build settings, host, browser, viewport and data. Separate cold and warm runs. Alternate renderers on empty, 25-row and paged queues. Record sample counts, median and p95 time to first byte, largest contentful paint and submit-to-detail time, transferred bytes, requests and peak server memory. Expect zero script or WASM downloads with JavaScript enabled. Resolve repeatable regressions beyond baseline variation. [Monitoring tests](../tests/performance/) measure a different workload. |
| Install and recovery | Follow [private setup](../README.md#try-a-private-local-database) through company creation. Use separate [requester and admin bindings](runtime.md#bind-an-identity) with `./openmsp serve 3000`. Create the first ticket as requester and reply as admin. Restart, sign in again and check the ticket, reply, readiness and audit chain. Stop writers, record the original checkpoint, [restore separately](store-recovery.md) and run `verify-store --expect` with that ID before any write. Repeat the reads on the copy. |
| Full coverage | Recheck each migrated workflow against the accepted base. Include the [service journeys](service-platform.md#acceptance-journeys), guided drafts, files, exports, independent approvals, revoked grants and uncertain supplier outcomes. |

For a timing review, compare two matched optimized builds. Alternate which runs first across at least three pairs of batches. Measure 100 warm reads per case and 30 completed form journeys per batch. Compare the spread as well as the median. Proposed review thresholds are a 10% increase in p95 end-to-end or p75 task time, a 15% increase in peak memory or ordinary response size, or a 10% fall in throughput at equal concurrency. These are starting points for review. Investigate noise or inconsistent tails before drawing conclusions.

If evidence is missing or a check fails, remove the selector and reopen the original queue. Verify the same company and ticket before any retry. Never reset the store, restore an earlier snapshot or repeat a write to switch views. Require independent review before expansion.
