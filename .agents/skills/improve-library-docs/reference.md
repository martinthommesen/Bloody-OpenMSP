# Reference

Identify the public surface from published package entry points and the project's build or language tooling for the selected version. Include documented subpaths, aliases and supported modes. Separate private symbols and internal build products from the inventory.

Give each public export one canonical entry with a stable, unambiguous anchor. Supply the checked signature, behavior, defaults, inputs, outputs, errors and relevant side effects. Link to the concept behind the API. Use existing generated material for signatures where appropriate and add human explanations for contracts the type system cannot express.

## Verify coverage in both directions

Compare qualified public names with the reference index. Identify missing, stale and duplicate entries. Reconcile overloads, re-exports and aliases before reporting a mismatch. Check CLI flags, environment variables and configuration against their own definitions separately. A non-exported CLI option can have a valid reference page.

Check example calls and signature drift using [the examples guidance](examples.md). For a changed export verify the old URL behavior under [links and redirects](links.md).
