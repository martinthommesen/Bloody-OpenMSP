# Send service notices to a customer system

A store manager wants their operations system to receive an interruption and its confirmed recovery. First check that the [service action policy and agreements](assurance.md) permit the notice. The site inbox works without an external route. The external route needs a separate, time-limited company decision. It has no access to cases, internal work, agreement details, topology or another service at that site.

## Set up delivery in the workspace

Open the delivered service and choose **Response settings**, then **Notice destinations**. The provider owner selects **Propose a destination**, enters the receiving system and consent deadline and sends the request for approval. In **Delivery settings**, adjust the lease and retry limits if needed.

A different company administrator opens the same destination. Check the site and service, exact HTTPS address, worker account and signing key reference. Under **Company review**, approve or reject the terms with a reason. After approval, use the destination ID and revision on the page to [configure the worker](worker.md#approve-a-destination).

Open the destination again to inspect **Deliveries**. Use **Retry delivery** only after checking the receiver for an earlier receipt. **Stop this destination** cancels queued work. It cannot recall a request already sent.

## Agree on the destination through the API

1. A provider owner calls [ProposeServiceNoticeRoute](reference/assurance.md#proposeservicenoticeroute). Replace the selectors below with an active service and an approved HTTPS destination. Use a future deadline. The optional signing reference belongs to this company. Keep the key on the worker.
2. A company administrator reads [GetServiceNoticeRoute](reference/assurance.md#getservicenoticeroute) with the site, service and route IDs. Check the service revision, exact URL, worker account, consent deadline, delivery policy and maximum age. The reviewer must be different from both the proposer and the worker.
3. Send the returned token and version to [DecideServiceNoticeRoute](reference/assurance.md#decideservicenoticeroute). Choose `APPROVE` or `REJECT` with a reason. A changed proposal or another administrator's token fails. No earlier notices are sent.
4. Pin the approved ID, version, destination and optional signing reference in a [worker event peer](worker.md#approve-a-destination). Use the approved actor and the receiver's exact name, numeric address and post-quantum trust material. A subscription ID on its own cannot claim a service notice.

```json
{
  "tenant_id": "acme",
  "site_id": "site-id",
  "service_id": "service-id",
  "service_version": 1,
  "callback_url": "https://customer.example.test/notices",
  "worker_actor": "customer-relay",
  "hmac_secret_ref_uri": "openbao://tenants/acme/notices",
  "max_age_seconds": 600,
  "ends_at": "2030-12-31T00:00:00Z",
  "reason": "Forward notices to the branch operations desk",
  "idempotency_key": "desk-routing-1"
}
```

An active service may reserve up to 16 distinct destinations across active and proposed routes. The optional `delivery_policy` uses the [webhook retry settings](worker.md#event-contract). The proposal and review show the effective lease. Entering 31 seconds requests a 32-second lease. Set `max_age_seconds` above that length and no higher than 86,400. Consent must extend strictly past that lease at proposal, approval and each claim. A proposed change to the service revision, worker, terms or receiver needs a new route. Use [RevokeServiceNoticeRoute](reference/assurance.md#revokeservicenoticeroute) to stop an old route. Either the company administrator or provider owner can stop it. Changing a site's address preserves consent. Suspending and resuming the site invalidates it.

A destination that records a shorter lease than the worker now requires shows `CHANGED`. The worker stops new attempts under that consent. Review and approve a new proposal with the effective lease. A previously issued attempt keeps its original deadline.

Every notice reason, including proposal, company decision, revocation and delivery retry, is visible to both companies. OpenMSP replaces each token delimited by ASCII controls (bytes 0 to 32) or Unicode White_Space and containing `@` or a case-insensitive marker from `[subject:`, `{{subject:`, `[pii:` or `{{pii:` with `[redacted]` before saving and when projecting stored reasons or saved replies, independent of the directory; the original delimiter bytes and ordinary punctuation or multibyte text outside those tokens are preserved. Actor fields stay visible to authorized administrators. A rejected edit leaves the previous reason and delivery state unchanged.

## Receive the event

The worker sends a structured [CloudEvents 1.0](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/formats/json-format.md) envelope with `Content-Type: application/cloudevents+json` over [mutually authenticated TLS](transport.md). Validate the [worker headers](worker.md#event-contract) including the optional signature against the original body. Record the event ID with its source before returning a 2xx response. Repeat delivery after a lost reply is possible. Use the delivery ID to deduplicate retries to a single destination.

```json
{
  "specversion": "1.0",
  "source": "urn:openmsp:tenant:acme",
  "type": "io.openmsp.service.notice.v1",
  "id": "notice-id",
  "time": "2026-10-02T11:42:00Z",
  "datacontenttype": "application/json",
  "data": {
    "id": "notice-id",
    "site_id": "site-id",
    "service_id": "service-id",
    "service_name": "Cold room monitoring",
    "kind": "OUTAGE",
    "created_at": "2026-10-02T11:42:00Z"
  }
}
```

The notice kind is `OUTAGE`, `IMPAIRED` or `RESTORED`. A newer notice replaces unsent copies of earlier notices for the same route. The site inbox retains the history. A receiver may see recovery first or receive an older request already in flight. Use the notice time as evidence of publication. Read current service health before acting on late or conflicting events.

## Resolve a failed delivery

Open [GetServiceNoticeRoute](reference/assurance.md#getservicenoticeroute) to inspect the newest attempts. A 2xx records receipt by the system. A person's acknowledgement is separate.

- **Pending** means the worker can consider the next attempt at `next_attempt_at`. Check its assignment, pinned destination, credentials and trust material.
- **Sending** means the named worker holds a lease. A report after expiry cannot complete a later attempt.
- **Dead letter** means the current attempt budget is exhausted. A current delivery shows `may_retry`. If false, `retry_block` explains why. Check the receiver for an earlier successful effect; a zero `last_http_status` after a timeout or malformed/out-of-range reply does not prove the receiver made no change. Deduplicate by delivery ID before retrying to avoid duplicate effects. Use [RetryServiceNoticeDelivery](reference/assurance.md#retryservicenoticedelivery) on the exact delivery version after correction. A retry keeps both identifiers.
- **Cancelled** ends further attempts. Check `cancellation_reason`. A cancelled in-flight attempt keeps its actual response evidence and clears terminal lease metadata; a late completion cannot rewrite it. A worker needs a full lease inside the consent and age limits. Each claim rechecks the current outage or verified recovery, subscription, policy, support readiness and agreements. When permission or evidence changes, check the service before taking further action. Stopping delivery cannot recall a request already sent.

## Verify locally

Use `blood test tests/notice_delivery tests/state/notice_delivery.blood --engine native`. The [loopback check](../tests/notice_delivery/network.blood) reopens an encrypted store and verifies the signature and customer projection with a synthetic receiver. The [state model](../tests/state/notice_delivery.blood) checks route changes before the first attempt and after a temporary failure. [Workspace checks](../tests/workspace/impacts/destinations.blood) cover decisions, receipt visibility and retries. The [screen model](../tests/state/assurance/notice_workspace.blood) checks cross-company activation. No test contacts a live customer system.
