# Check the affected service on a request

[Verification guide](../verification.md) · [Portal services](../reference/context.md#listportalservices) · [Create an incident](../reference/workspace.md#createworkitem)

On **New request**, choose **Affected service (optional)** before typing a report. Both forms should focus that selector when it appears and **Title** when it is absent. Check the same focus order after a rejected submission. The list shows up to 25 services at a time. Compare the service URIs when names match. **Next services** and **Previous services** load another page and clear the form. Leave the choice blank if you are unsure. The form omits this field when the company has no eligible services.

Each [renderer](../../workspace/components/work.blood) uses the [same choices](../../workspace/components/work/request_service.blood). The [Blood Web trial](../../workspace/components/blood_web/request.blood) keeps its renderer selection on page links. Both submit to the [ordinary incident handler](../../workspace/work.blood). A selection supplies one exact URI in `impacted_cfs_uris`. Direct callers of `CreateWorkItem` can still supply several URIs. This action creates an incident and does not open a linked support case.

## Verify the request and retry

Run from the checkout root with Blood 0.0.23.

```sh
blood test tests/workspace/request_service.blood tests/state/workspace/request_service.blood --engine native
blood test tests/workspace/blood_web.blood tests/workspace/blood_web_forms.blood tests/state/blood_web.blood tests/orders/projection.blood tests/topology.blood --engine native
```

The [route scenarios](../../tests/workspace/request_service.blood) use two synthetic companies. Each renderer reaches the second page of 27 identically named services and submits a different incident. Filtering by `impacted_cfs_uri` must return the exact incident for that requester. Check that a changed retry conflicts, a denied selection leaves the database unchanged and a corrected request can reuse the rejected key. A separate query layer refuses unpaged reads and offsets outside the requested page. It exercises the first, last and past-end pages.

The [finite check](../../tests/state/workspace/request_service.blood) requires an exhaustive `Proved` result with 20 states and 220 edges. It can switch renderers or select any of ten submission scenarios. Each state exercises the HTTP route and a fresh disposable store with simulated time, randomness and files.

| Scenario | Required result |
| --- | --- |
| No eligible service, omitted choice or blank choice | Create one incident without an impact list. |
| Current service | Store exactly that URI. An authorized repeat after the subscription ends still returns the saved incident. |
| Withdrawn subscription, foreign service, unsubscribed node or padded URI | Deny creation. The withdrawal and foreign-service checks also verify a fresh form retains the draft without reoffering the rejected service. |
| Duplicate form field or wrong company | Reject the submission before creating work. |

Every rejected scenario checks unchanged store bytes and a successful correction. Each success must redirect an identical retry to the same incident with no store change.

## Limits

The model uses zero or one eligible local service, one foreign service and one requester. It checks independent scenarios, without concurrent writes, real browser interaction or timing guarantees. The [eligibility check](../../domains/topology.blood) runs in the creation transaction. An independent provisioned order can still grant access after a subscription ends, as covered by the [order projection scenarios](../../tests/orders/projection.blood). The [receipt check](../../application/receipts.blood) requires current access to the saved work item.

The direct `ListPortalServices` check compares two one-item pages with an unpaged read. It requires 400 and unchanged tenant and directory state for a boolean `page` or numeric `page_token`, then follows the returned string token. The [pagination model](../../tests/state/pagination.blood) covers the shared input rules.

Paging bounds the number of services returned to the workspace. The server still projects the company graph and collects eligible services before slicing each page. Changes between reads can shift offsets.
