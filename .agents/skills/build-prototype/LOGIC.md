# Logic prototype

Use this for questions such as whether partial fulfillment permits cancellation or whether two events in a different order should reach the same state. Use [UI comparisons](UI.md) when layout is the main uncertainty.

Pick a small portable model. A reducer works for discrete events, a transition table for legal actions, pure functions for transformations and a small stateful module for ongoing activity. Keep domain logic independent of the rendering and input handlers. Use the project's terms.

Show the relevant state with readable labels. Let the user apply actions and see their effects, including why an action is unavailable. Provide a way to start over. For a difficult sequence, offer a guided scenario that resets to a known state and runs the same actions as free exploration.

For example, start with two ordered items. Dispatch one, attempt to cancel both and compare the remaining inventory and refund with the stated policy. Verify a normal path, an illegal transition and repeated events where relevant. A disabled button alone does not prove the underlying rule holds.

For an explicitly requested portable offline demo, use one self-contained file with no external dependencies. Otherwise follow [the prototype delivery rules](SKILL.md). Keep the result focused on the decision. Retain the verified rule and counterexample in the handoff.
