# Track included use and request a change

North clinic buys service for two switches. Each switch includes four installed ports and three support visits per UTC month. The provider can assign eight ports now. After two visits the clinic has four visits left this month. Assigning ports or recording visits never posts a charge.

Start with a fresh [private local store and key](../README.md#try-a-private-local-database) before making writes. Use synthetic data. The [storage format](architecture.md#storage-protection) rejects older files that lack the agreed duration and entitlements. The provider can use local `call` for setup. Use [separate authenticated actors](transport.md#call-from-a-client) for a customer request and a provider decision.

## Define the plan

Create `acme` and [register the clinic](sites.md). Review and publish this plan as the provider owner with Bash and [jq](https://jqlang.org/).

```sh
plan='{"tenant_id":"acme","code":"managed","name":"Managed ports","unit":"switch","currency":"NOK","monthly_unit_minor":999,"activation_unit_minor":140,"initial_term_days":31,"entitlements":[{"code":"ports","name":"Installed ports","unit":"port","kind":"CAPACITY","units_per_quantity":4},{"code":"visits","name":"Support visits","unit":"visit","kind":"MONTHLY_ALLOWANCE","units_per_quantity":3}]}'
review=$(./openmsp call PreviewSubscriptionPlan "$plan")
printf '%s\n' "$review" | jq -e '.review'
```

Check the proposed terms and affected purchases. When they match the [intended plan](publication.md), publish with this owner’s token.

```sh
request=$(jq -cn --argjson plan "$plan" --argjson review "$review" '$plan + {review_token:$review.review_token,idempotency_key:"managed-plan"}')
./openmsp call ConfigureSubscriptionPlan "$request"
```

Publish the plan in a [site offer](site-orders.md) and buy two switches. For an existing installation, [record the sale directly](subscriptions.md#record-the-sale). Keep the resulting subscription ID.

- A fixed term runs for the agreed number of 24-hour days. It starts on fulfillment or the direct sale’s start date. An omitted or zero `initial_term_days` leaves a site purchase open-ended. Use `ends_at` on a direct sale for a separate fixed end when the plan leaves the duration open.
- The buyer sees the duration before ordering. The independent reviewer also sees the prices and included units. Approval requires current terms. A plan edit after approval leaves this purchase unchanged, even when fulfillment is pending.
- A change of plan preserves the subscription’s current end date. A renewal can extend that end. Adding 31 days early starts the extension at the old end. Adding 31 days after expiry starts the extension when the renewal takes effect, leaving the gap intact.

## Check availability

Open **Service orders**, choose the site, then **Subscriptions** and **View entitlements**. Customers need `VIEW` and `SUBSCRIPTIONS` at this site. `BILLING` alone grants no access. Customers with all three rights can follow **View charges** on the subscription to see its [posted charges](finance.md). The [balance command](reference/subscriptions.md#getsubscriptionentitlements) also accepts an instant for a historical check or a projection from known terms and usage.

| Kind | How much is available |
| --- | --- |
| `MONTHLY_ALLOWANCE` | The active quantity times units per switch, less use since the first second of the current UTC month. The entire allowance resets at the next UTC month. There is no carry-over or proration. |
| `CAPACITY` | The smallest applicable quantity limit across the current and scheduled terms, less open allocations. An allocation stays open until released or revoked, including across month boundaries. |

A paused, pending, expired or cancelled contract admits no new use. A plan change keeps usage for the same code. Changing its kind or unit after use requires a new code. A reduction may leave more monthly use than the new limit, with zero available until the balance resets or grows. Release capacity before removing it, reducing it below the amount held or cancelling. A scheduled cancellation prevents new allocations.

### Reserve and return four ports

Use [GetSubscriptionEntitlements](reference/subscriptions.md#getsubscriptionentitlements) with `site_id` and `subscription_id`. On a new sale, expect eight ports and six visits available. As provider owner, send this example to [RecordEntitlementUsage](reference/subscriptions.md#recordentitlementusage). Replace the IDs and copy `subscription_version`, `term_index` and `usage_version` from the latest balance.

```json
{
  "tenant_id": "acme",
  "site_id": "SITE",
  "subscription_id": "SUBSCRIPTION",
  "kind": "ALLOCATE",
  "entitlement_code": "ports",
  "units": 4,
  "expected_version": 1,
  "expected_term_index": 0,
  "expected_usage_version": 0,
  "external_usage_ref": "clinic-rack-1",
  "idempotency_key": "install-1"
}
```

Expect four ports available. An exact retry returns the same event. To release the four ports, get a fresh balance and choose **Open allocations** or send `RELEASE` with `allocation_id` from `event.id` in place of the code and units. Use a new reference and key. `REVOKE` also requires a [visible reason](actions.md#reasons-and-independent-evidence) of up to 750 UTF-8 bytes. The same limit applies to change requests, withdrawals, decisions and schedule revocations. Each closes one whole allocation, even when the contract is suspended or expired. An event with the same external reference under another key fails.

To record two visits, choose `CONSUME`, `visits` and two units with another reference, key and a fresh balance. Copy the `visits` balance’s `reset_at` to `expected_reset_at`. If the UTC month changes before submission, review the new allowance first. Only provider owners can record use or see the source, operator and revocation reason. A provider can separately [record a billable item](reference/subscriptions.md#recordsubscriptioncharge) after checking the contract and the source. A subscription entitlement never grants a support duty under an [agreement](agreement-workspace.md).

## Follow a request

1. As a client, requester or company administrator with `VIEW`, `ORDER` and `SUBSCRIPTIONS`, open **Request a change** on the subscription. Choose **Change quantity** and enter 3. Enter a future UTC instant and a reason. The optional decision deadline can be earlier. Select **Review change**.
2. Compare the quantity, dates, included units and activation effect. With this plan the full active monthly amount changes from NOK 19.98 to NOK 29.97. The activation charge applies once. Review the [site bill](subscriptions.md#check-the-amount) for proration and separate charges. Choose **Submit request**. Through the API, review [PreviewSubscriptionChange](reference/subscriptions.md#previewsubscriptionchange), then send the identical proposal with its `request_token` and a fresh key.
3. As a different provider owner, open **Changes** and the pending request. Compare the same facts. Add a reason and approve or reject before the deadline. [GetSubscriptionChange](reference/subscriptions.md#getsubscriptionchange) supplies the reviewer's token. Reusing another person’s token fails.
4. Check the subscription at the effective instant. A scheduled quantity change needs a fresh [activation](service-activation.md) for the new quantity. A suspension pauses this purchase’s commercial link. Resume can restore the link if the signed scope still matches. Switching to a different plan or unit requires resolving the purchase mismatch. Review other subscriptions and agreements separately.

| Result | What to do |
| --- | --- |
| `PENDING` | The requester may withdraw. Only one request can await review for the subscription. |
| `STALE` or `EXPIRED` | Review current authority, plan, assignment, balances and dates. Start a new request. A revoked and replaced delegation cannot revive the old request. The encrypted record keeps the original site revision and both levels of any delegation. These grant IDs stay out of the response. |
| `WITHDRAWN` or `REJECTED` | No subscription change was scheduled. Review the reason before a new request. |
| `SCHEDULED` | The owner can revoke the latest unchanged schedule before it starts. A fresh detail read supplies a new review token and the scheduled subscription version. A later change must use a later instant and prevents revocation. Approval and revocation also recheck [billing limits](subscriptions.md#keep-a-month-billable) after concurrent sales. |
| `REVOKED` | The previous terms continue under a new version. |
| `EFFECTIVE` | The date has arrived. Follow the current effective terms for another change. Cancellation is terminal. |

The decision and effective deadlines exclude the instant itself. A customer request needs an effective subscription with no future term already scheduled. An expired fixed term can still be renewed. Revocation after an accepted decision requires the owner’s separate action. Revoking site access removes visibility and blocks retries without rewriting an approved contract.

## Verify the boundaries

Run `blood test tests/subscriptions/entitlements tests/state/subscriptions tests/workspace/service_orders/entitlements.blood --engine native`. The [journey](../tests/subscriptions/entitlements/journey.blood) covers a delegated site order and signed service activation. [Usage scenarios](../tests/subscriptions/entitlements/usage.blood) cover UTC month boundaries and reservations. The [verification index](verification.md) records each model’s finite scope.

The current implementation rebuilds a subscription’s balance from the company’s local usage journal. Costs grow with retained history. This is a synthetic deployment with whole units, explicit provider entries and a UTC calendar. It has no external meter ingestion or automatic overage billing.
