# Workspace components

See the [workspace design guide](../../DESIGN.md) for visual hierarchy, list scope and recovery patterns.

The [HTTP adapter](../http.blood) selects a screen, checks the session and passes a scoped `ViewContext` to the workspace. Every screen uses the same [document and navigation](layout.blood). Keep page markup here, including views with a single caller. Use the matching feature under [workspace](../) for form parsing and submission. Domain handlers decide what a user may read or change.

## Find the owner of a change

| Change | Start here |
| --- | --- |
| Color, contrast, typography, spacing, dimensions and radii | [Theme tokens](styles/token.blood) |
| Text and controls | [Base rules](styles/base.blood), [controls](styles/controls.blood) and [forms](styles/forms.blood) |
| Company, account menu, search and page navigation | [Shell](layout.blood), [shell styles](styles/shell.blood) and [destinations](../navigation.blood) |
| Titles, tabs, lists, empty states and pagination | [Elements](elements.blood), [pagination](pagination.blood), [layout](styles/layout.blood), [tabs](styles/navigation.blood) and [records](styles/records.blood) |
| Buttons, back links, decisions and required confirmations | [Action controls](controls.blood) |
| Select menus, checkboxes, UTC inputs and durations | [Field controls](fields.blood) with [values](../forms/fields.blood), [durations](../forms/duration.blood) and [UTC conversion](../time.blood) |
| Narrow layouts and density | [Responsive rules](styles/responsive.blood) and [appearance](styles/appearance.blood) |
| One feature, such as work detail | [Work item](work.blood), [edit controls](work/edit.blood) and [work styles](styles/work_detail.blood) |

## Compose a page

Use one `page_heading` per document. Use `heading` to place the title and its actions in a wrapping row. For example, a list with a create action and an empty state can render both with the same spacing as the queue.

```blood
let title = heading(page_title(c,.Queue),create_link(c))
let empty = empty_list(c,"No matching work","Change a filter or try another search.")
html"$title $empty"
```

Use [`empty_list`](pagination.blood) when a list reads the screen’s `offset`. On the first page it shows the supplied guidance. On an empty later page it offers **First page** with the screen’s [retained filters](../navigation/context.blood). Use `empty_state` for unpaged results. If a picker lives in a POST form, [reset the picker inside the form](inventory/installation/editor.blood) to keep the draft.

Use `action_link` to navigate and `submit_button` inside a form. Set `.Primary` on the main action. A `decision_picker` starts without a selection. Use `confirmation_field` when the user must acknowledge a consequence. Its default form value is `on`. Pass a specific value when the handler requires it. Recheck the choice, permissions and version on submission. Keep each distinct submitter’s name and value when the choice itself determines the action or audience.

Use `duration_field` with `form_duration_seconds` and a limit in seconds. When reopening a draft, `set_form_duration` chooses the largest unit that represents the exact value. A disabled setting displays **Off** and reopens at zero minutes. Use `utc_field` for timestamps in UTC. `parse_utc_input` interprets the entered date and time as UTC regardless of the device time zone.

Use `form_lines` when one nonblank line means one value. It keeps the order and duplicates, trims the edges of each line and accepts both LF and CRLF. [Equipment receipts](../assets/submit.blood) use tabs to separate columns, so they need a parser that preserves leading and trailing tabs.

A page helper that needs data declares `needs { WorkspaceQueries }`. Pass the selected company to [WorkspaceQueries.get](../commands.blood). A comparison page can name a different company for each read. The [session](../http.blood) supplies the same actor for all of them. The command checks access on each call. Keep server settings, keys and host effects outside components. Put changes behind `FormActions.commit` in a submission handler. The [screen handler](../http/screens.blood) makes this service available only to submissions and attachment changes.

When a user reviews terms before submitting, declare `needs { ReviewSeals }` on the helpers that prepare or check the review. Pick a distinct [review protocol](../form_review.blood) for the feature. Use `sign_form` for the fields and `reviewed_form` to check them on submission. The [HTTP adapter](../http.blood) supplies the signing key through `SessionSeals`. Keep the key out of page code and check current authority when the command runs. The [protocol model](../../tests/state/review_protocol.blood) checks that a review belongs to one feature even if another feature uses identical controls.

Put field names, errors and recovery instructions next to the control. Render select options through `Choice` so dynamic values and labels stay escaped. Use real links, buttons and disclosures in reading order. Keep status text readable without its color. Preserve the company, identity, deadline and next action at phone widths.

## Restyle and verify

Change a shared token first. Pair `--surface` with `--ink` or `--muted`, use `--mist` for a tinted surface and `--control-border` for fields. `--teal` follows the selected accent and theme. A primary button pairs `--solid` with `--on-solid`. Keep feature selectors scoped to their workspace. Register new style groups in the [stylesheet](styles.blood) before the responsive and appearance rules. The server computes a new public stylesheet URL from its contents at startup.

Run the [workspace scenarios](../../tests/workspace/) and [navigation and form models](../../tests/state/workspace.blood). Check [appearance](../../tests/state/administration/appearance.blood) with each accent and both densities. In the [demo](../../docs/workspace.md), try a long result, an empty list, an invalid submission and a stale edit. At narrow widths, tab through the menu and back to the page. Check that the visible action order matches keyboard order.
