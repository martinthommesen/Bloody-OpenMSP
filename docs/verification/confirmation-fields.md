# Check the fields sent by a confirmation form

A confirmation must send the values the person reviewed. The [workspace test reader](../../tests/workspace/confirmation_fields.blood) selects one complete form by action and, for entitlement usage, by usage kind. It reads the single-quoted inputs from [hidden](../../workspace/components/elements.blood), decodes HTML references once and URL-encodes each submitted name and value. The caller supplies visible edits separately.

Run the focused scenarios and both state checks from the checkout root.

```sh
blood test tests/workspace/confirmation_fields.blood tests/workspace/approval_retries.blood tests/workspace/impacts/settings.blood tests/workspace/service_orders/entitlements.blood --engine native
blood test tests/state/confirmation_fields.blood tests/state/action_review.blood --engine native
```

- [Approval retries](../../tests/workspace/approval_retries.blood) change only the amendment digest. Even with a valid digest in the vote form, the amendment must return 409 and show reload guidance. Check unchanged storage before correcting the submission and retrying it.
- [Impact settings](../../tests/workspace/impacts/settings.blood) preserve `Field & lab` through the preview. [Subscription requests](../../tests/workspace/service_orders/entitlements.blood) preserve the literal plus in `Ops+field`. Both scenarios check rejected changes before accepting and replaying the original confirmation.
- The reader test passes an escaped field name, Unicode, an apostrophe and the literal text `&amp;` through the [form decoder](../../workspace/http/forms.blood). An explicitly blank hidden input remains present. An editable input stays out of the submission.

Require a nonempty exhaustive `Proved` result for each model.

| Model | Scope and invariant |
| --- | --- |
| [Confirmation fields](../../tests/state/confirmation_fields.blood) | 24 states and 144 edges. The [allocation and consumption forms](../../workspace/components/service_orders/entitlements/balances.blood) share an action and subscription ID. Try both choices and both orders with the selected code present, missing or repeated. Each state can switch choices, reverse the forms, add or remove a stray allocation reset time or set any of the three code conditions. Only the chosen form can supply its code. Consumption requires a reset time. If the allocation form contains one, the test must send it so the [handler](../../workspace/service_orders/entitlements/submit.blood) can reject it. A missing or repeated code must fail before submission. |
| [Action reviews](../../tests/state/action_review.blood) | The [56 states and 896 edges](actions.md) also check that both eligible forms carry the current approval digest and distinct action keys. |

These checks use the workspace renderer and synthetic requests. The confirmation model excludes browser parsing, arbitrary markup, concurrent edits and persisted effects. The HTTP scenarios exercise authorization and storage.
