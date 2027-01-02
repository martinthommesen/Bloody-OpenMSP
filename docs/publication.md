# Publish subscription plans and site offers

A clinic needs two cold rooms monitored. Start by setting the price, duration and included visits in one plan for the company. Then publish a site offer that links the plan to the clinic's installation form. A plan sets commercial terms. A site offer also selects who will fulfill the order.

For the command walkthrough, use a fresh [private database and key](../README.md#try-a-private-local-database). Stop the setup after creating `acme`. Use synthetic data. This exercise runs the local CLI as the provider owner and uses Bash and [jq](https://jqlang.org/) to copy values from JSON. For a remote client, use the [authenticated transport](transport.md#call-from-a-client) with the **same owner and company** for review and publication.

## Publish in the workspace

1. As the provider owner, open **Service orders** and choose the active site. Go to **Plans**, then **New plan**. Enter the monthly and activation prices as whole minor units. For NOK 23, enter `2300`. Add metered rates for separate charges and entitlements for included use. Review the company, terms and affected purchases before publishing.
2. Open **Offers**, then **New offer**. Name it for the buyer and choose the plan. Use the catalog search to find each current, ready edition. Select **Add item** and give the item a distinct code. If a probe requires wiring first, give the wiring item the code `power` and enter `power` in the probe's **Requires other items** field.
3. Select **Review offer**. Confirm the site, prices, checks, routing and permanent catalog reservations. To correct a detail, choose **Revise draft** and review the corrected values again. Place a test order with a separate buyer to confirm site visibility. The buyer needs `VIEW` and `ORDER`. Only people with `SUBSCRIPTIONS` can see prices.

To update a plan, review its linked offers first. To bring back an outdated offer, open **Edit offer**, select the new plan revision and replace outdated items with the current editions. An owner can withdraw a stale offer without first repairing it. The workspace supports 128 metered rates, 32 included benefits and 128 items. For larger meter sets or a review too large for the 256 KiB form limit, use the API.

## Review the company plan

A plan covers one room for 31 days. It includes three visits per UTC month and up to four assigned probes at a time. Each room costs NOK 23 per full active month and NOK 1 at activation.

```sh
plan='{"tenant_id":"acme","code":"storage","name":"Cold storage monitor","unit":"room","currency":"NOK","monthly_unit_minor":2300,"activation_unit_minor":100,"initial_term_days":31,"entitlements":[{"code":"visits","name":"Support visits","unit":"visit","kind":"MONTHLY_ALLOWANCE","units_per_quantity":3},{"code":"probes","name":"Connected probes","unit":"probe","kind":"CAPACITY","units_per_quantity":4}]}'
preview=$(./openmsp call PreviewSubscriptionPlan "$plan")
printf '%s\n' "$preview" | jq -e '.review'
```

Check the proposed terms under `after`. On an edit, compare `before` and `after`, then check `affected_offers` and `pending_approvals`. Publishing an edited plan makes the offers tied to its earlier revision unavailable for new orders. For a pending order, the buyer can [review an updated offer or cancel](site-orders.md#when-an-offer-changes-before-approval). Already approved orders and existing subscriptions keep their original terms.

When the review matches the intended change, copy its token and supply a key for this write.

```sh
request=$(jq -cn --argjson plan "$plan" --argjson preview "$preview" '$plan + {review_token:$preview.review_token,idempotency_key:"clinic-plan"}')
saved=$(./openmsp call ConfigureSubscriptionPlan "$request")
printf '%s\n' "$saved" | jq -e '.plan | {id,version}'
```

## Choose an installation form

Create one site and publish a local form. Reserved catalog keys still appear for the owner when using the `CATALOG` view.

```sh
site=$(./openmsp call RegisterSite '{"tenant_id":"acme","code":"clinic","name":"North clinic","address":"Building 12","iana_timezone":"UTC","idempotency_key":"clinic-site"}' | jq -er '.site.id')
./openmsp call ApplyBlueprint '{"key":"storage.monitor","title":"Room monitoring","json_schema":"{\"type\":\"object\",\"properties\":{\"room\":{\"type\":\"string\"},\"temperature\":{\"type\":\"integer\",\"title\":\"Temperature in °C\"}},\"required\":[\"room\",\"temperature\"]}","fulfillment_workflow_name":"recordInventoryWorkflow"}'
catalog=$(./openmsp call ListSiteOfferings "$(jq -cn --arg site "$site" '{tenant_id:"acme",site_id:$site,view:"CATALOG"}')")
item=$(jq -ce '.catalog[] | select(.key=="storage.monitor" and .ready) | {item_code:"monitor",blueprint_id,expected_spec_digest}' <<<"$catalog")
```

The catalog supplies the exact form digest for this company, including any local override. If there is no ready item, check the published form, fulfillment settings and company scope.

## Review the site offer

```sh
offer=$(jq -cn --arg site "$site" --argjson saved "$saved" --argjson item "$item" '{tenant_id:"acme",site_id:$site,code:"cold-room",name:"Monitor a cold room",plan_id:$saved.plan.id,expected_plan_version:$saved.plan.version,items:[$item]}')
review=$(./openmsp call PreviewSiteOffering "$offer")
printf '%s\n' "$review" | jq -e '.review'
```

Verify the site, plan, item codes, routing and any dependencies under `after`. This first publication lists `storage.monitor` in `new_reservations`. The reservation **permanently** removes new standalone orders for this catalog key throughout the company. Another site can use the same key in its own site offer. Withdrawing the offer does not release the key.

```sh
publication=$(jq -cn --argjson offer "$offer" --argjson review "$review" '$offer + {review_token:$review.review_token,idempotency_key:"publish-clinic"}')
./openmsp call ConfigureSiteOffering "$publication"
```

Follow [Place and review a purchase](site-orders.md#place-and-review-a-purchase) with two rooms, a buyer and a different reviewer. The completed order creates one subscription. Use [included units](entitlements.md#check-availability) to confirm six visits per month and eight probes at a time.

## Change or withdraw

To edit, send the relevant `plan_id` or `offering_id`, the current `expected_version` and the changed fields through the same preview and publication pair. Include `site_id` when editing an offer. Set `available` to false to withdraw. A withdrawn or stale offer keeps its previous definition. Before making it available again, select a current plan and all current catalog forms.

This review covers plan and site offer publication. A catalog editor can still change a source form or its fulfillment route. An administrator can suspend a site. Those actions follow their own permissions. An offer with a changed source, route or plan stays unavailable to buyers until an owner publishes current terms. Suspending a site blocks its offers even if all their inputs match.

A token proves which proposal this owner reviewed. It grants no permissions. If the proposal, scope, inputs or consequences change, obtain a new preview and compare it before publishing. If the response was lost, retry the identical write with the same key. Reusing a key with different content fails.

See the [plan commands](reference/subscriptions.md#previewsubscriptionplan) and [offer commands](reference/site-orders.md#previewsiteoffering) for field definitions.
