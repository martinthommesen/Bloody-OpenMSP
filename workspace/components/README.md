# Workspace components

The [queue](queue.blood) combines the [page layout](layout.blood), [actions](controls.blood) and [pagination](pagination.blood). For example, this fragment renders the title and a recovery message for an empty search:

```blood
let title = heading(page_title(c,.Queue),create_link(c))
let empty = empty_state("No matching work","Change a filter or try another search.")
html"$title $empty"
```

[Form values](../forms/fields.blood) · [Review protocols](../form_review.blood) · [Theme tokens](styles/token.blood) · [Workspace scenarios](../../docs/workspace.md)
