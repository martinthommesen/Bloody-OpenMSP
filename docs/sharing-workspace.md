# Share one service signal

Two companies can coordinate a failure without exchanging access to their service maps. A utility offers the condition of one power feed. A grocer connects that feed to a local resource in its freezer service. The grocer decides whether backup power keeps the freezer available.

**Shared supply** is available to provider owners and company administrators at `/app/sharing?tenant=acme`. Open it in the company whose part of the agreement you are handling. Customers check their own delivery health in **Services**.

## Send an invitation

1. In the supplying company, open **Shared supply** as a provider owner. Choose **Offer a signal**.
2. Select a site, then the measured resource. Search by name, code or category. The list includes only directly measured resources with current bindings and no dependencies. Check [the service map](service-map.md) and monitor profile if an entry is missing.
3. Select a different active company. Choose a public label that identifies the agreement to the recipient without naming a private host, a customer, equipment or a location.
4. Set the end of access in UTC. Explain the offer in the private reason field. Check your selection and send it.

Use a label such as **Standby power**. Both companies see `[redacted]` in place of email addresses and subject links, including on earlier invitations. Check the remaining words yourself. A name or serial number can still identify someone or their equipment. The private reason can link a contact in your own directory.

One pending or active offer can exist per resource and recipient. Sending an invitation shares no readings. The supplier can withdraw a pending invitation. A later change to the source definition or monitor supersedes affected invitations and connections.

## Decide in the receiving company

Open **Incoming** as the receiving administrator. Verify the label and deadline against an independent agreement. If the label is ambiguous, resolve it through your normal contact before approving. The software cannot verify a human description.

- A different administrator must decide if you proposed this offer. Each reviewer opens the invitation in their own session. A forwarded review token cannot substitute for the recipient's own review.
- To decline, record a reason and an evidence reference. No local resource is required. The receiving administrator can also close a pending invitation for an administrative reason, for example when an agreement has ended. This records a withdrawal without a decision.
- To accept, choose **Connect a resource**. Select your own site and an empty resource there. It must have no monitor, equipment, dependency or current supply. Temporary supplier downtime does not release an occupied resource. Check the local revision, record the reason and evidence reference and confirm.
- To resolve a stale decision, reopen the invitation, check both revisions and choose again. An expired or superseded invitation needs a new offer.

## Coordinate an interruption

**Outages** belongs to the provider owner operating in the supplying company. Filter by outcome. Each row reports the supplier's detection time, observed failure, worst condition and any escalation, recovery or end. Times use UTC. Follow **Current recipients** for the companies with accepted connections to that resource now. Membership can change after detection. A shared interruption alone does not establish customer impact. Check each delivery and its alternatives separately.

A new connection needs a fresh reading after acceptance. **Unknown** means there is no usable current reading. Missing or stale evidence cannot recover an outage. **Recovered** requires later healthy evidence. **Ended** means monitoring of that episode stopped without establishing recovery. [Shared infrastructure](sharing.md) explains the clocks and lifecycle.

Either side can disconnect an accepted supply with a reason. The company keeps its local resource. Its dependent services lose that source of evidence. Restarting supply requires a new invitation, approval and reading. Review the support plan before relying on the replacement signal.

### Record an accountable response

1. Choose **Coordinate outage**. The left column includes one row per connection that could receive an impaired or failed signal during this interruption. The time is the first such observation for that connection. This list can grow after detection. Disconnecting does not erase it.
2. Claim responsibility with a reason and evidence reference. A new coordinator can take over from the current revision. **History** shows both operators' records. An update stays in the supplier company.
3. Choose **Compare current impacts** to check up to eight connections per page. OpenMSP checks each receiving company independently. The most urgent results on this page appear first. Unavailable rows have no counts or links. Two connections can support the same service, so avoid adding their counts. The first exposure time comes from the supplier. Each separate check has its own time.
4. Choose **Review current services** to enter a connected company. OpenMSP checks access to that company separately. An expired grant, a disconnected signal or a suspended receiving site blocks the review. A recipient may already have recovered or have a working backup. Compare fresh health with the time of the recorded impact, then follow links to customer cases and notices.
5. Record an escalation or monitoring update. Close coordination only after the supplier outage recovers or ends. If measurement ended without verified recovery, retain a separate follow-up and cite it in the closing entry. Customer work and clocks continue independently.

For example, a provider selling two paths may see one outage in the carrier company, a site operating on its backup path and a separate site with no remaining connectivity. Use the [impact review queue](impacts.md#use-the-review-queue) for the first site. Check the [customer action decision](assurance.md) for the second.

## Verify a change

- [Command selection](../domains/service_map_commands.blood) enforces access, filters and signal freshness. [Service queries](../domains/service_map_queries.blood) apply sharing eligibility before counts and paging.
- [Workspace](../workspace/components/sharing/sharing_model.blood) routes the forms. [Two-company HTTP tests](../tests/workspace/sharing/) cover decisions, isolation and recovery.
- Run `blood test tests/coordination tests/state/coordination tests/shared tests/state/shared tests/workspace/sharing tests/state/sharing_ui --engine native`. The [finite scopes](verification.md) cover command and form transitions with synthetic data. They do not certify a physical connection or a third party's claims.
