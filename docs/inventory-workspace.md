# Check installed equipment in the workspace

Choose **Operations → Inventory checks** in a company workspace. Start on a [site](sites.md), follow the link from [Monitoring](monitoring-workspace.md) or use the site selector above the source list. Change company to inspect another tenant. The screen and its direct links require an owner with a selected company, a company administrator or an operator. Client staff and requesters cannot access collector settings, technical observations or discrepancy reviews.

See [collector progress](monitoring-workspace.md#check-collector-progress) for the shared deadline, retry and failure labels. A completed collection still needs review against the saved installation.

## Enroll a source

1. An owner or administrator chooses **Add source** and an active site. Enter a stable company-wide code, a name and the exact worker identity. The site and code stay fixed.
2. Select [declared equipment, IETF hardware or OpenConfig](discovery-formats.md). Opt in to skipping recognized logical components without serial numbers only when the supplier uses the documented IETF or OpenConfig representation. A report must still contain identifiable physical equipment.
3. Set the freshness limit in seconds. A poll interval of 0 selects authenticated direct submission. A positive interval must be shorter than freshness and requires an [independently approved worker feed](inventory-worker.md). Never put a credential or export address in a source field.
4. On **Reconciliation**, match the company, source ID, site, worker account and revision to the deployment. **Collection** shows the schedule, last attempt and last sample when available. Repetition and failed collection cannot refresh an observation. Check the current [reconciliation result](inventory.md#read-the-result) separately.

When an interval is invalid, correct it in place. The form retains the source identity and other settings.

Every edit, pause and resume starts another revision. Recheck the deployment pin for scheduled feeds. While a site is suspended, you can inspect its observation history. Resume the site to open **Onboarding approval** or make changes. Resolve outstanding discrepancies before disabling a source.

## Establish an installation

Open **History** and inspect an accepted report for exact source keys. History retains the latest 16 observations. It shows normalized identities, parent keys, collection time, skipped logical components, the source and installation revisions and the digest of the document. Each detail URL binds a sequence. An overwritten sequence returns a missing record.

1. In **Installation**, filter units deployed at this site by state and optionally by exact serial. Follow an existing unit link to inspect its [asset record](assets.md#in-the-workspace). Choose a unit, enter the source position and, for a child, the direct parent position. Keep casing and punctuation intact. Position keys use at most 128 UTF-8 bytes.
2. Choose **Add position**. Find the next unit or remove a previous position. [PreviewExpectedInventory](reference/inventory.md#previewexpectedinventory) checks source and installation revisions and shows the current unit identity and revision. Confirm changed placements by removing and reselecting the unit.
3. Review the complete plan, give a reason and select **Save installation**. The form carries the unfinished plan. Navigating away discards the draft. Only the final [save](reference/inventory.md#setexpectedinventory) writes a new installation. If another operator changes it first, reopen the current plan and review your changes again.
4. Collect a new report acquired in a **later second**. An earlier or same-second report stays in history without confirming this installation.

**Keyboard and refresh.** Pressing Enter in a text field leaves the draft unchanged. To remove a position, move to its **Remove** button and activate it. While the editor is open, the workspace **Refresh** link reopens the saved installation for this company and source. Refresh discards unsaved changes. If the source or installation has changed and the editor closes, open the installation again to review the current positions.

**Correct a rejected position.** The error links back to the unit search, keys and reason. An invalid entry keeps both pages, the staged plan, the reason and the selected unit if its revision is still listed. Correct the keys and choose **Add position**, or choose **Discard pending position** to clear just the selection and both keys. Discard keeps your mapped positions, search, pages and reason. Check the plan before choosing **Save installation**.

**Find units** applies any edited filters and returns to the first page. Paging through units moves focus to the new range. If the unit or page changed, use **Find units** and confirm its current placement before selecting again. A unit transferred away cannot be added here. The draft stays on the original site. If the installation changed, reopen it to review the latest plan.

The installation must contain 1–1,024 distinct positions and deployed units. Parents must exist and form an acyclic hierarchy. Another enabled source cannot own the same unit. The server checks all these conditions and every asset revision in the save transaction. A preview never reserves equipment or changes custody.

## Resolve discrepancies

Use **Open reviews** across the company, at one site or under one source. Open a review to compare the original discrepancy with expected unit labels. Inspect the physical placement and its records. Correct errors through the authorized equipment or installation workflow. A report can transfer equipment only when it matches a separate, [approved replacement plan](replacements.md#confirm-what-happened).

When a single discrepancy qualifies for a time-limited exception, follow **Request exception** to choose the responsible person, describe the safeguard and [request customer approval](handover-workspace.md#handle-an-inventory-exception). An exception never closes the review.

After fresh evidence confirms all positions, check the latest match and enter a reason and an inspection reference. **Resolve review** checks both the review revision and the exact confirming observation. A newer observation, an expired sample or another operator's decision prevents an outdated approval. Reopen the review and inspect the current evidence. An exact repeat of a successful submission reuses its receipt.

**Resolved** records the original discrepancy, reviewer, decision time, inspection reference and confirming sequence. An original discrepancy survives observation rotation. New discrepancies can open further reviews. A clean match stays **Provisional** until the lead approves the current installation. Open **Onboarding approval** to inspect [the scope and decision](handover-workspace.md#prepare-support). **Verified** still requires separate customer sign-off before support starts.

## Compare discovery fields

Open the installed asset at an active site and choose **Compare discovery fields**. If there is no policy, ask an administrator to [bind the exact source positions and rank each field](inventory.md#compare-fields-across-sources). Do not guess the mapping from similar names.

1. Compare the accepted manufacturer, model and serial number with each report. Check the source, position, observation time, revision and expiry interval. The lowest rank wins for that field only. A tie for first place, ambiguous identity or unusable report holds the decision for review.
2. Choose **Assign to me** on an unassigned discrepancy. An administrator or owner can enter a staff actor and role instead. Expand **Original finding** to see the comparison that opened the review.
3. Check the equipment and correct the underlying report. When every source agrees, the assignee can enter a reason and evidence reference, then resolve that field. If the evidence changes before submission, reload and inspect it again. A later change marks a resolution as outdated until another finding replaces it. A provider who returns on a new shift needs an administrator to reassign an open review.

Resolving one field leaves the other reviews, accepted equipment and installation unchanged. Complete separate installation reviews on the source page.

## Verify a change

Run from the package root.

```sh
blood check --all-errors
blood test tests/inventory tests/state/inventory tests/workspace/inventory tests/state/inventory_ui tests/state/workspace.blood tests/state/reference.blood --engine native
blood lint
```

The [draft proof](../tests/state/inventory_ui/draft.blood) exercises three reachable plans and ten production edits per state. It also checks a 1,024-position escaped form. The [authority proof](../tests/state/inventory_ui/actions.blood) checks ten scenarios for each of four roles against HTTP and an encrypted simulated store. The [paging proof](../tests/state/inventory_ui/paging.blood) and [HTTP scenarios](../tests/workspace/inventory/paging.blood) distinguish a legal numeric offset from a page with deployed units. See the [paired walkthrough](verification/enterprise-journeys.md) for the browser exercise and its limits.

These checks use synthetic observations. They do not establish physical identity or confirm a supplier's data. The local browser journey should include a second company, a denied client, stale forms and a narrow display.
