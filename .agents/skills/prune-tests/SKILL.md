---
name: prune-tests
description: "Assess redundant or brittle tests and preserve unique coverage when simplifying."
---

# Prune tests

Preserve unique model transitions, negative authorization cases and replay witnesses. A native state check and a matching end-to-end test answer different questions.

Remove maintenance work while preserving the regressions the suite can catch. Respect the requested path. For a review, report candidates and evidence without editing. For pruning, limit changes to tests unless the user also requested production cleanup.

## Establish what matters

Read the relevant callers, contracts and test setup. Before editing, run the affected tests using the project's normal runner. Record existing failures and confirm the intended cases actually ran.

For each candidate, name a plausible change that should make it fail. Check these distinctions.

- **Duplicate checks.** Compare inputs, setup, execution path and failure mode. A unit test of tax rounding and a checkout test of tax wiring can assert the same total while guarding different regressions.
- **Removed features.** An old filename may be irrelevant after a move. A retired endpoint required to return HTTP 410 still has a public contract.
- **Ineffective checks.** A test that mocks the subject and checks the mock's return value may exercise no application logic. A browser test can still guard the app's event binding. A type guarantee may end at an external input.
- **Implementation details.** Replace private state, duplicated calculations or incidental call order with an observable outcome. Preserve ordering when callers rely on it.

## Decide and verify

Delete only when you can point to a surviving check that catches the same regression under equivalent conditions, show that no application behavior is exercised, or establish that the requirement is obsolete. Rewrite a brittle test that protects unique behavior. Keep uncertain cases and say what evidence is missing.

Check a rewrite against a plausible failure. For example, use a counterexample or a controlled fault in an isolated copy. Avoid changing the user's production files to test the assertion. If a check is blocked, keep cases whose removal depends on it and continue independent work.

If production cleanup was requested, verify a helper has no remaining consumers, including exports, external callers and dynamic references. Leave it in place if uncertain.

Rerun the affected suite and any relevant build or type checks after changes. Compare with the baseline, inspect the diff for lost cases and fix new failures. Summarize removals with evidence, rewrites, retained uncertainties, and any checks that failed or could not run. Link the changed files and surviving tests in Codex chat.

## Examples

Use an independently known result for the discount. Keep the original paid book and check the cart's public contents. Add a separate case with a fresh cart for a free book. Each assertion should fail if the cart drops that kind of item.

```diff
--- a/pricing.test.ts
+++ b/pricing.test.ts
@@
 test("applies the discount", () => {
-  const price = 100;
-  expect(applyDiscount(price, 0.2)).toBe(price - price * 0.2);
+  expect(applyDiscount(100, 0.2)).toBe(80);
 });
--- a/cart.test.ts
+++ b/cart.test.ts
@@
 test("adds an item to the cart", () => {
   cart.add(book);
-  expect(cart._items.length).toBe(1);
+  expect(cart.items()).toEqual([book]);
+});
+
+test("adds a free item to the cart", () => {
+  const cart = new Cart();
+  const freeBook = { ...book, price: 0 };
+  cart.add(freeBook);
+  expect(cart.items()).toEqual([freeBook]);
 });
```

Use the actual public query available in the project. If a duplicate test only repeats the second assertion below with identical setup, keep the first test and remove the duplicate.

```ts
test("includes tax in the total", () => {
  const cart = cartWithOneBookAt(10);
  expect(cart.subtotal()).toBe(10);
  expect(cart.total({ tax: 0.1 })).toBe(11);
});
```
