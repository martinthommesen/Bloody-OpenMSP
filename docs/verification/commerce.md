# Subscriptions and site orders

Check customer offers, revisions, installation controls and included units.

[Run the checks](../verification.md) · [Browse all areas](../verification.md#what-the-proofs-cover) · [Add a state check](../verification.md#adding-a-state-check)

Check how current terms and revisions affect retries and expiry. Run this command from the checkout root.

```sh
blood test tests/state/subscription_lifecycle.blood --engine native
```

## Publish subscription terms and administer entitlements

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Subscription terms](../../tests/state/subscription_lifecycle.blood) | Replay, expiry and effective access to service, including a lapsed suspension. | Arbitrary sequences of concurrent amendments |
| [Publication identity](../../tests/state/publication/review.blood) | Creating and editing plans and offers: the review must match the actor and proposal; rejection leaves the tenant and directory partitions unchanged; after reload, an exact retry with the original key returns the same result without another write. | Every possible request and identity |
| [Publication impact](../../tests/state/publication/impact.blood) | Plan and offer edits with pending orders and concurrent events; unrelated writes preserve the preview; a suspended site cannot show an available offer badge. | Simultaneous combinations of events |
| [Publication workspace](../../tests/state/publication/desk.blood) | Roles and scopes across both editors, direct POST and active or suspended sites. | Actual browser rendering |
| [Signed publication forms](../../tests/state/publication/forms.blood) | Confirmation and exact replay write once; changing the site, owner, session, purpose or key blocks publication; revision restores the draft without writing. | Networks and browser behavior |
| [Included units](../../tests/state/subscriptions/allowance_rules.blood) | Invalid kinds, duplicate codes, the 32-rule boundary, fixed durations and integer overflow. | Every duration and label |
| [Future capacity](../../tests/state/subscriptions/future_capacity.blood) | Available units equal the lowest effective capacity from the read through second 117 minus existing holds, including changes at one instant, a one-second reduction and cancellation without holds. A positive request for that amount succeeds; one more unit returns 409. | Plan switches and concurrent writes |
| [Entitlement use](../../tests/state/subscriptions/benefit_ledger.blood) | 72 states and 1,008 edges cross four operations, nine timing or scope conditions and retries. Check active terms, UTC rollover, stale revisions and resets, repeated stale/reset refusals, return of held capacity, unchanged bill previews and unchanged balances on rejection. | Arbitrary concurrent provider reports |
| [Subscription requests](../../tests/state/subscriptions/amendment_review.blood) | Reauthorization, deadlines, withdrawal, rejection, approval, renewal gaps, same-second conflicts and schedule revocation. | Arbitrary sequences of later owner changes |
| [Amendment limits](../../tests/state/subscriptions/amendment_capacity.blood) | Approval and revocation with restart at the signed limit; a concurrent sale can push the earlier decision over that limit. | Arbitrary combinations of independent postings |
| [Requester authority](../../tests/state/subscriptions/subscription_grant.blood) | Proposal visibility, usage access and provider-only writes. | External identity provider changes |
| [Entitlement pages](../../tests/state/subscriptions/entitlement_desk.blood) | HTTP controls, direct access to subscription changes and usage, and the active site on authorized previews across active or suspended sites. | Screen reader output and browser rendering |

## Order and install a service

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Commercial workspace](../../tests/state/service_workspace/access.blood) | Direct reads, pending and completed order filters, links, price visibility, independent decisions, cancellation and unchanged records through real HTTP at active and suspended sites. | Every combination of overlapping grants |
| [Service order pages](../../tests/state/service_workspace/destinations.blood) | The provider owner can reach the appropriate editor or pending list; ambiguous navigation returns 400; every read leaves the company records unchanged. | Every editor field and combination of permissions |
| [Order submissions](../../tests/state/service_workspace/placement.blood) | Reject changed intent, preserve the original acknowledgement and field labels after repricing or withdrawal and compare reopened encrypted state on a new request and a retry. A separate [allocation check](../../tests/form_ownership.blood) reverses two items in an offer. Rejecting the same request must allocate the same number of bytes whether the first invalid boolean is one byte or 4,096 bytes long. | Unbounded form shapes, browser engines and elapsed time |
| [Installation controls](../../tests/state/service_workspace/installations.blood) | 1, 8 or 128 items with 1, 8, 9, 128, 256, 501 or 4,096 services; check escaped labels, the 1,024-option sharing threshold, exact selections and missing controls. | Native browser presentation of a shared list |
| [Installation terms](../../tests/state/service_workspace/basis.blood) | Before and after proposing an activation: the exact subscription revision, effective term and quantity, including scheduled restoration of the original quantity. | Every possible billing history |
| [Subscription controls](../../tests/state/service_workspace/subscriptions.blood) | Provider owner with a customer across contract windows: active, suspended, cancelled, expired, pending, fixed and scheduled terms through rendered controls, direct submissions and retries. | Every currency and plan combination |
| [Bundle forms](../../tests/state/service_workspace/envelope.blood) | Only the commercial form accepts all 128 items with 128 controls each, including the two extra fields for a replacement; also check duplicate names and Unicode decoding. | Every encoded byte sequence and browser limit |
| [Commercial amounts](../../tests/state/service_workspace/amounts.blood) | Currency scale choices against zero, one minor unit, a credit and both signed 64-bit limits. | Every currency convention and locale |
| [Site purchases](../../tests/state/site_orders/authority.blood) | 112 states and 1,232 edges check seven principal profiles with and without order, approval and price rights at active and suspended sites. Buyer recovery and replay require the original actor, role and tenant. The same actor cannot approve the order even under another role. [Authenticated HTTP](../../tests/site_orders/http.blood) covers typed forms, denied actions and receipt replay across reopened encrypted storage. | External account provisioning and browser rendering |
| [Site order forms](../../tests/state/site_orders/desk.blood) | Rendered controls and posted cancellation across signed-in profiles, active or paused sites and current or stale purchase versions; replayed forms must preserve the stored result. | Browser engines and network failures |

## Revise and fulfill purchases

[Review identity](../../tests/review_identity.blood) checks shared offers, credit approvals and order and subscription rights after a role change. Actor IDs are exact strings: the original actor cannot review their own proposal under another role, and surrounding spaces are not stripped when deciding who acted. A saved response belongs to the original tenant, actor, role, operation and request key.

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Bundle limits](../../tests/state/site_orders/size.blood) | Publication and standalone order admission for 0, 1, 128 and 129 items; reject cycles and preserve execution order of reverse chains. | Every possible graph and memory exhaustion |
| [Catalog reservations](../../tests/state/site_orders/reservations.blood) | Key or revision selectors and staff or requester access across order actions and publication states; new site-only additions cannot use generic orders; existing standalone targets remain serviceable. | Arbitrary service histories and external provider state |
| [Offer changes](../../tests/state/site_orders/changes.blood) | Catalog, price and offer conditions before placement or decision; old receipts replay; stale terms clear `can_approve` and block new work; a reviewer can still reject a stale proposal. | Concurrent provider updates and every possible form layout |
| [Orders by offer edition](../../tests/state/site_orders/editions.blood) | Visible IDs, totals, price access, rejection and unchanged storage. [Purchase scenarios](../../tests/site_orders/editions.blood) cover one-row pages, withdrawal, signed and proposed assignments, encrypted reopen and receipt replay. | Concurrent changes between pages and arbitrary publication histories |
| [Purchase replacement](../../tests/state/site_orders/revision.blood) | 52 states and 1,404 edges check 26 order, offer, review and retry conditions with and without price visibility. A failed replacement preserves both partitions; accepted replacement and replay leave the provider directory unchanged. | Concurrent inputs beyond these serialized cases |
| [Purchase history](../../tests/state/site_orders/history.blood) | Buyer, reviewer, grant and provider assignment conditions for initial replacement and replay; check both historical reads, receipts and scoped price visibility. | External identity management |
| [Replacement forms](../../tests/state/service_workspace/replacement.blood) | 32 states and 544 edges check 16 signed form, grant and order outcomes with and without prices. Confirm, revise or cancel without duplicating work. Compare both partitions through accepted replacement and replay. | Browser rendering and packet loss |
| [Carried answers](../../tests/state/service_workspace/reuse.blood) | Item changes with boolean values; check exact integers, Unicode text and omitted multiline inputs. [Generated bundles](../../tests/workspace/order_revision_generated.blood) vary the order of items and which forms change. | Arbitrary dependency graphs |
| [Order reasons](../../tests/state/site_orders/reasons.blood) | Cancellations and decisions: multiline Unicode text, the 750-byte boundary and rejection of blank or malformed evidence. | Every Unicode code point |
| [Purchase fulfillment](../../tests/state/site_orders/provider.blood) | Provider outcomes, cancellation timings, a local prerequisite and site suspension; reopen recorded evidence; only completed orders start billing and no site purchase enters a company-wide callback. | Provider behavior outside the worker protocol and real equipment state |

## Control access and billing

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Commercial access](../../tests/state/commercial_access.blood) | Provider actions, reads, keyed retries and both export formats. [Public HTTP and encrypted storage](../../tests/subscriptions/storage.blood) check revocation across requests. | Remote providers, payment credentials and transport security |
| [Subscription starts](../../tests/state/subscription_origin.blood) | Current, pending, omitted and historical starts with provider and customer authority; a later retry cannot change the start. | External order approval |
| [Plan offers](../../tests/state/subscription_plans.blood) | Alternatives within the subscription’s site and exclusion of totals outside the billing range; check withdrawal, repricing, invalid edits and unchanged offers against duplicate references and stale prices. | External order delivery |
| [Order billing checks](../../tests/state/billing_capacity/orders.blood) | Approval, first dispatch, a dependent step and an outstanding provider observation; cover exact fit, one unit too many, cancellation, reversal, publication and reopening. | Real provider availability and concurrently changing calendars |
