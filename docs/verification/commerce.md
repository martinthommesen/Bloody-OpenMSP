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
| [Subscription terms](../../tests/state/subscription_lifecycle.blood) | 60 states and 720 edges. Five actions and two revision checks across six effective states, including a lapsed suspension. Checks replay, expiry and effective access to service. | Arbitrary sequences of concurrent amendments |
| [Publication identity](../../tests/state/publication/review.blood) | 72 states and 864 edges cover creating and editing plans and offers. The review must match the actor and proposal. Rejection leaves the tenant and directory partitions unchanged. After reload, an exact retry with the original key returns the same result without another write. | Every possible request and identity |
| [Publication impact](../../tests/state/publication/impact.blood) | 36 states and 396 edges cross plan and offer edits with pending orders and nine concurrent events. Unrelated writes preserve the preview. A suspended site cannot show an available offer badge. | Simultaneous combinations of events |
| [Publication workspace](../../tests/state/publication/desk.blood) | 40 states and 480 edges exercise ten roles and scopes across both editors, direct POST and active or suspended sites. | Actual browser rendering |
| [Signed publication forms](../../tests/state/publication/forms.blood) | 18 states and 180 edges send both reviews through nine actions. Confirmation and exact replay write once. Changing the site, owner, session, purpose or key blocks publication. Revision restores the draft without writing. | Networks and browser behavior |
| [Included units](../../tests/state/subscriptions/allowance_rules.blood) | 22 states and 264 edges cross eleven plan shapes with one or two purchased units. Check invalid kinds, duplicate codes, the 32-rule boundary, fixed durations and integer overflow. | Every duration and label |
| [Future capacity](../../tests/state/subscriptions/future_capacity.blood) | 48 states and 372 edges cover up to three changes at one instant, a one-second reduction, three read times, three amounts held and cancellation without holds. Available units equal the lowest effective capacity from the read through second 117 minus existing holds. A positive request for that amount succeeds. One more unit returns 409. | Plan switches and concurrent writes |
| [Entitlement use](../../tests/state/subscriptions/benefit_ledger.blood) | 64 states and 832 edges cross four operations, eight timing or scope conditions and retries. Check active terms, UTC rollover, stale revisions, return of held capacity, unchanged bill previews and unchanged balances on rejection. | Arbitrary concurrent provider reports |
| [Subscription requests](../../tests/state/subscriptions/amendment_review.blood) | 44 states and 660 edges cross four changes with eleven outcomes. Check reauthorization, deadlines, withdrawal, rejection, approval, renewal gaps, same-second conflicts and schedule revocation. | Arbitrary sequences of later owner changes |
| [Amendment limits](../../tests/state/subscriptions/amendment_capacity.blood) | 12 states and 60 edges cross approval and revocation with restart and three totals around the signed limit. A concurrent sale can push the earlier decision over that limit. | Arbitrary combinations of independent postings |
| [Requester authority](../../tests/state/subscriptions/subscription_grant.blood) | 45 states and 630 edges cross nine subjects with five scope or access conditions. Check proposal visibility, usage access and provider-only writes. | External identity provider changes |
| [Entitlement pages](../../tests/state/subscriptions/entitlement_desk.blood) | 12 states and 84 edges compare six viewers across active and suspended sites. Check HTTP controls, direct access to subscription changes and usage, and the active site on authorized previews. | Screen reader output and browser rendering |

## Order and install a service

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Commercial workspace](../../tests/state/service_workspace/access.blood) | 20 states and 220 edges cross ten permission profiles with active and suspended sites. Check direct reads, pending and completed order filters, links, price visibility, independent decisions, cancellation and unchanged records through real HTTP. | Every combination of overlapping grants |
| [Service order pages](../../tests/state/service_workspace/destinations.blood) | 77 states and 847 edges cover all seven tabs and eleven query forms. The provider owner can reach the appropriate editor or pending list. Ambiguous navigation returns 400. Every read leaves the company records unchanged. | Every editor field and combination of permissions |
| [Order submissions](../../tests/state/service_workspace/placement.blood) | 34 states and 612 edges exercise seventeen form, authority and offer choices on a new request and a retry. Reject changed intent, preserve the original acknowledgement and field labels after repricing or withdrawal and compare reopened encrypted state. A separate [allocation check](../../tests/form_ownership.blood) reverses two items in an offer. Rejecting the same request must allocate the same number of bytes whether the first invalid boolean is one byte or 4,096 bytes long. | Unbounded form shapes, browser engines and elapsed time |
| [Installation controls](../../tests/state/service_workspace/installations.blood) | 21 states and 210 edges combine one, eight or 128 items with one, eight, nine, 128, 256, 501 or 4,096 services. Check escaped labels, the 1,024-option sharing threshold, exact selections and missing controls. | Native browser presentation of a shared list |
| [Installation terms](../../tests/state/service_workspace/basis.blood) | 20 states and 220 edges compare ten purchase changes before and after proposing an activation. Check the exact subscription revision, effective term and quantity, including scheduled restoration of the original quantity. | Every possible billing history |
| [Subscription controls](../../tests/state/service_workspace/subscriptions.blood) | 14 states and 112 edges compare the provider owner with a customer across seven contract windows. Check active, suspended, cancelled, expired, pending, fixed and scheduled terms through rendered controls, direct submissions and retries. | Every currency and plan combination |
| [Bundle forms](../../tests/state/service_workspace/envelope.blood) | 32 states and 384 edges exercise eight field sets on four destinations. Only the commercial form accepts all 128 items with 128 controls each, including the two extra fields for a replacement. Also check duplicate names and Unicode decoding. | Every encoded byte sequence and browser limit |
| [Commercial amounts](../../tests/state/service_workspace/amounts.blood) | 20 states and 180 edges check four currency scale choices against zero, one minor unit, a credit and both signed 64-bit limits. | Every currency convention and locale |
| [Site purchases](../../tests/state/site_orders/authority.blood) | 112 states and 1,232 edges check seven principal profiles with and without order, approval and price rights at active and suspended sites. Buyer recovery and replay require the original actor, role and tenant. The same actor cannot approve the order even under another role. [Authenticated HTTP](../../tests/site_orders/http.blood) covers typed forms, denied actions and receipt replay across reopened encrypted storage. | External account provisioning and browser rendering |
| [Site order forms](../../tests/state/site_orders/desk.blood) | 16 states and 96 edges check the rendered controls and posted cancellation across four signed-in profiles, active or paused sites and current or stale purchase versions. Replayed forms must preserve the stored result. | Browser engines and network failures |

## Revise and fulfill purchases

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Bundle limits](../../tests/state/site_orders/size.blood) | 16 states and 96 edges compare publication and standalone order admission for 0, 1, 128 and 129 items. Verify rejection of cycles and the execution order of reverse chains. | Every possible graph and memory exhaustion |
| [Catalog reservations](../../tests/state/site_orders/reservations.blood) | 80 states and 880 edges compare key or revision selectors and staff or requester access for four order actions across five publication states. New site-only additions cannot use generic orders. Existing standalone targets remain serviceable. | Arbitrary service histories and external provider state |
| [Offer changes](../../tests/state/site_orders/changes.blood) | 32 states and 320 edges check eight catalog, price and offer conditions before placement or decision. Old receipts replay. Stale terms clear `can_approve` and block new work. A reviewer can still reject a stale proposal. | Concurrent provider updates and every possible form layout |
| [Orders by offer edition](../../tests/state/site_orders/editions.blood) | 24 states and 192 edges cross six edition queries, two readers and two status filters. Check visible IDs, totals, price access, rejection and unchanged storage. [Purchase scenarios](../../tests/site_orders/editions.blood) cover one-row pages, withdrawal, signed and proposed assignments, encrypted reopen and receipt replay. | Concurrent changes between pages and arbitrary publication histories |
| [Purchase replacement](../../tests/state/site_orders/revision.blood) | 52 states and 1,404 edges check 26 order, offer, review and retry conditions with and without price visibility. A failed replacement preserves both partitions. | Concurrent inputs beyond these serialized cases |
| [Purchase history](../../tests/state/site_orders/history.blood) | 32 states and 544 edges check 16 buyer, reviewer, grant and provider assignment conditions for initial replacement and replay. Check both historical reads, receipts and scoped price visibility. | External identity management |
| [Replacement forms](../../tests/state/service_workspace/replacement.blood) | 32 states and 544 edges check 16 signed form, grant and order outcomes with and without prices. Confirm, revise or cancel without duplicating work. | Browser rendering and packet loss |
| [Carried answers](../../tests/state/service_workspace/reuse.blood) | 12 states and 84 edges check six item changes with both boolean values. Check exact integers, Unicode text and omitted multiline inputs. [Generated bundles](../../tests/workspace/order_revision_generated.blood) vary the order of items and which forms change. | Arbitrary dependency graphs |
| [Order reasons](../../tests/state/site_orders/reasons.blood) | 18 states and 180 edges exercise nine reasons on cancellations and decisions. Check multiline Unicode text, the 750-byte boundary and rejection of blank or malformed evidence. | Every Unicode code point |
| [Purchase fulfillment](../../tests/state/site_orders/provider.blood) | 60 states and 600 edges cross five provider outcomes, three cancellation timings, a local prerequisite and site suspension. Reopen recorded evidence. Check that only completed orders start billing and no site purchase enters a company-wide callback. | Provider behavior outside the worker protocol and real equipment state |

## Control access and billing

| Model | Finite scope and invariant | Outside this proof |
| --- | --- | --- |
| [Commercial access](../../tests/state/commercial_access.blood) | 40 states and 520 edges. Eight roles or grants and five authorization changes, covering provider actions, reads, keyed retries and both export formats. [Public HTTP and encrypted storage](../../tests/subscriptions/storage.blood) check revocation across requests. | Remote providers, payment credentials and transport security |
| [Subscription starts](../../tests/state/subscription_origin.blood) | 16 states and 96 transitions cover current, pending, omitted and historical starts with provider and customer authority. A later retry cannot change the start. | External order approval |
| [Plan offers](../../tests/state/subscription_plans.blood) | 16 states and 96 edges. Compare alternatives within the subscription’s site and exclude totals outside the billing range. Check withdrawal, repricing, invalid edits and unchanged offers against duplicate references and stale prices. | External order delivery |
| [Order billing checks](../../tests/state/billing_capacity/orders.blood) | 16 states and 96 edges at approval, first dispatch, a dependent step and an outstanding provider observation. Cover exact fit, one unit too many, cancellation, reversal, publication and reopening. | Real provider availability and concurrently changing calendars |
