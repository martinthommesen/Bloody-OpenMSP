# UI prototype

Compare meaningful choices about hierarchy or interaction. Use [Logic](LOGIC.md) for state-machine questions.

Use realistic sample content, surrounding navigation, density, vocabulary and the project's design conventions. Vary the uncertain part. For a settings page, one design could use an index with a detail pane and another an inline searchable list. Keep the same tasks and data. Compare only as many distinct options as the decision warrants.

## In the response

For a text comparison, show labeled layouts and the steps for the same task. For an interactive comparison, use local controls. Keep the active option labeled. Prefer accessible native tabs or a simple switcher with local state for comparisons. Ensure keyboard operation, visible focus and readable controls at narrow widths. Preserve input state across variants when it helps the comparison. No real writes, secret values, tracking or external service calls.

## In an explicitly requested project experiment

Preserve the host page's existing behavior. Use a development-only view near that page where feasible. Use a separate clearly named route only when a host would distort the experiment. A `?variant=` parameter can make comparisons reproducible. Keep the normal route and production output unchanged. Ensure keyboard shortcuts never steal input navigation.

Verify each variant with the same task and at least one dense or empty state. If running a local project, check the relevant behavior in a local preview where available. Follow [the delivery rules](SKILL.md) for reporting, handoff and any subsequent implementation request.
