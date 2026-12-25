# Examples

Use the smallest complete example that answers the reader's question. Keep imports, setup and dependencies available. Fold boilerplate only if the renderer preserves the full example for copying and checking.

Verify executable snippets against the version the page documents. Use a tested source example or extract the complete block and run the project's compiler, type checker or doctest runner. For a promised runtime outcome, exercise it in an isolated fixture and compare actual output when possible. A successful compile alone does not establish runtime behavior.

Identify pseudocode, shell transcripts, partial snippets and expected output so the checker can treat them appropriately. Check safe shell examples separately. Keep live writes, paid operations and real secrets out of automated examples.

When an example cannot run, identify the missing dependency or permission, report which checks succeeded and continue other examples. A requested CI check should identify the failing page and block, and detect a broken example in an isolated fixture.
