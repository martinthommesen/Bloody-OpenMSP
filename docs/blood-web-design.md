# Keep the workspace familiar in Blood Web

Use [OpenMSP at 6ce6a349](https://github.com/martinthommesen/Bloody-OpenMSP/tree/6ce6a3490ba50269d2caabe71659f22bf1528ca5) as the visual and interaction baseline. A requester should still be able to open **My requests**, find their work, submit **New request** and recognize the same company throughout. Keep the [design rules](../DESIGN.md) and [shared components](../workspace/components/README.md) for both renderers.

## Render inside the shared document

Keep [session checks and response headers](../workspace/http.blood) and [screen dispatch](../workspace/http/screens.blood) in OpenMSP. For a migrated screen, build a [`web.View<web.NoMsg>`](https://github.com/anomalyco/blood-web/blob/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web/view.blood#L192-L215) on each authorized request. Resolve fallible reads before entering the view callbacks. Propagate failures to the existing handler. [`render_html(.Static)`](https://github.com/anomalyco/blood-web/blob/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web/diff.blood#L643-L714) produces a fragment without hydration markers. Pass it to [`workspace_document`](../workspace/components/layout.blood) for the `.content` region. Keep personalized HTML out of build output and shared caches.

Use fixed element and attribute names. Pass values through `text` and `attr` once. Build internal links with [`address`](../workspace/navigation.blood) and [`link_with`](../workspace/pagination.blood). Blood Web's [URL checks](https://github.com/anomalyco/blood-web/blob/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web/safe.blood) allow other origins. Limit the trusted markup conversion to the completed static view. Pass typed data to each view and reject raw HTML nodes. Never treat a query, field or record string as markup.

Keep [OpenMSP's document](../workspace/components/elements.blood). The pinned [Blood Web document](https://github.com/anomalyco/blood-web/blob/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web/doc.blood) lacks slots for the three root appearance attributes. Its default `view_transitions` also emits inline CSS even with `strict_csp`. OpenMSP permits only same-origin stylesheets. These pages need no scripts, WASM, live sessions or streaming.

## Map the components

Use [native view helpers](https://github.com/anomalyco/blood-web/blob/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web/html.blood) as each component moves. Compare each change with these requirements and record the [acceptance results](blood-web-acceptance.md) separately.

| Existing owner | Preserve when drawing the view |
| --- | --- |
| [Shell](../workspace/components/layout.blood) and [company context](../workspace/administration/context.blood) | Keep the skip link to `main#main[tabindex="-1"]` via `main_el`, one rail, the top bar, refresh and compact company context. Keep one `h1` in `.title-row`. Use the loaded brand and company, including the auditor's bound slug. |
| [Menu buttons and icons](../workspace/components/graphics.blood) | Keep `popover_target("navigation")` on both buttons and `popovertargetaction="hide"` on Close. Give the buttons accessible names. [Draw decorative glyphs](../workspace/components/blood_web.blood) with `svg`, `aria_hidden()` and `svg_el("path")`. Reuse `icon_path` for the path data. |
| [Navigation](../workspace/navigation.blood) and [provider links](../workspace/components/administration/operations/navigation.blood) | Use `home`, `can_visit` and `page_title` for real anchors. Owners get Provider, assigned operators get their company list and auditors start at Audit. New and Detail select Queue. Set `aria("current","page")` only on the current rail link. [Rail CSS](../workspace/components/styles/shell.blood) matches attribute presence, including a value of `false`. |
| [Account](../workspace/components/preferences.blood) and [preferences](../workspace/preferences.blood) | Use `details` and `summary` with separate POST forms for appearance and sign-out. Preserve the cookie, CSRF checks and [allowed return fields](../workspace/navigation/context.blood). A local-storage theme toggle would lose system mode and bypass that return path. |
| [Stylesheet](../workspace/components/styles.blood), [tokens](../workspace/components/styles/token.blood) and [appearance](../workspace/components/styles/appearance.blood) | Reuse `/workspace.css?v=…`, `data-theme`, `data-density` and `data-accent`. Preserve system sans, tabular counts and times, monospace identifiers, `--solid` with `--on-solid` for primary controls and text alongside status colors. |
| [Fields](../workspace/components/fields.blood) and [decisions](../workspace/components/controls.blood) | Use `label`, `select`, `option`, `bool_attr` and `button`. Preserve each choice's value, label and selection. Retain UTC and duration conversion, named submitters, initially blank decisions, required acknowledgements and [review seals](../workspace/form_review.blood). |

## My requests

Use [queue](../workspace/components/queue.blood) links for Open and Closed. Keep Mine, Unassigned and Order reviews out of the requester's controls. Render totals and up to 25 items from the same [authorized query](../domains/queue.blood). Mark the current work view with `aria-current="page"` and the active sort with `aria-current="true"`. Keep Filter and Sort as native disclosures sharing `name="tools"`.

Use `table` with `aria_label("Work items")` and `th` with `scope="col"`. Give each row one `.subject` link containing the key, kind and title. Keep the priority text beside decorative bars. A requester waiting on their own response sees **Needs your reply**.

Search starts at page one. [Clear search and Clear filters](../workspace/components/work/context.blood) work independently. [Return from an item](../workspace/work/return.blood) restores the page. An empty later page offers [First page](../workspace/components/pagination.blood) with the selection intact.

## New request

Keep the [editor](../workspace/components/work.blood) as a native `form` with classes `editor stack`. Focus **Affected service** first when the selector is present. Paging clears the form, so give the requester a chance to choose a service before entering a title. Otherwise focus **Title**. Keep the required title (`maxlength="250"`) and optional description (`rows="6"`, `maxlength="20000"`). Use `bool_attr("selected", choice.selected)` for the priority options with P3 selected. Keep `aria-describedby="priority-guide"`, the audience explanation, Cancel, catalog and help links. Retain [planning checks](../workspace/suppliers/planning.blood) and separate guided and staff flows.

POST to `/app/new` for the selected company. Keep `tenant`, `csrf`, `action_key`, `action=create`, `kind=TROUBLE_TICKET` and `visibility=PUBLIC_REQUESTER`. The [optional service field](verification/request-service.md) submits one `impacted_cfs_uri`. The [existing handler](../workspace/work.blood) passes a nonempty choice in `impacted_cfs_uris` to `CreateWorkItem` and redirects to the item on success. Check [retry and rejection](../tests/workspace.blood) using fields from this form, separate from the account menu.

## Check the rendered page

- At [61.25em and below](../workspace/components/styles/responsive.blood), open the single navigation popover, close with Escape and check focus returns. Tab both ways through the disclosures. Check the fallback rail without popover support. Aim for 44 CSS pixels on touch, including landscape tablets, and at least 24 for standalone links.
- When the [`.work-list` container](../workspace/components/styles/queue.blood) is narrower than 43rem, keep one table with column headers in the accessibility tree. Read subject, priority, state, assignee and SLA in order. Test long names, enlarged text, visible keyboard focus, forced colors and the [theme, density and accent combinations](../tests/state/administration/appearance.blood).
