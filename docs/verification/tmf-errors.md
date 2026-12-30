# Verify TM Forum error responses

A client editing a ticket without `If-Match` receives HTTP 428, `Content-Type: application/json` and `Cache-Control: no-store`. The [TM Forum adapter](../../adapters/tmf/error.blood) returns this body.

```json
{
  "@type": "Error",
  "code": "failed_precondition",
  "reason": "Precondition Required",
  "message": "If-Match required",
  "status": "428"
}
```

Branch on the HTTP status and the OpenMSP `code`. The JSON `status` is a string. Use `reason` and `message` for display. A stale validator returns 412 with the same code. For either failure, [read the full item](../protocols.md#write-a-resource), review the current revision and use its strong `ETag` if the edit still applies.

## Check dispatch and recovery

From the checkout root, run the [HTTP scenarios](../../tests/tmf/error.blood) and the [state check](../../tests/state/tmf/error.blood) with [Blood 0.0.23](../verification.md).

```sh
blood test tests/tmf/error.blood tests/state/tmf/error.blood --engine native
```

Check that a mismatched creation key returns 400 and leaves the key available. Correct the request, then change the title under the saved key. Expect 409. Replaying the accepted request must return the original ticket without another write. The scenarios also check a missing store and distinguish TM Forum errors from SCIM, RPC, CloudEvents and object responses.

Require exhaustive `Proved` for **16 states and 144 transitions**. Each state starts with a ticket in simulated storage. Each step toggles the bearer or selects one of eight requests, including repeats. Every request without a bearer must fail first with 401.

| Authenticated request | Expected HTTP status |
| --- | --- |
| Service inventory GET with an invalid limit | 400 |
| Conditional GET of a ticket hidden from the requester | 404 |
| Ticket POST with conflicting companies | 403 |
| JSON Patch with a failed test after a replacement | 409 |
| PATCH with a stale validator | 412 |
| PATCH with unsupported media | 415 |
| PATCH without a validator | 428 |
| DELETE of an unknown ticket subscription | 404 |

Check all five strings, including the exact explanation, and reject any extra field, `ETag` or `Location`. The response must forbid caching. The encrypted company and provider records must remain unchanged. The model excludes concurrent writes, arbitrary payloads, sockets and intermediary caches.

## Contract limits

The [gateway](../../gateway/http.blood) applies this format to faults from [dispatched TM Forum resource and hub requests](../../adapters/endpoints.blood), including authentication failures. Discovery documents, unmatched routes and requests rejected before dispatch have separate handling.

The [TMF621 v5.0.1 Error schema](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L3926-L3955) requires `code` and `reason` and inherits [the type discriminator](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/main/TMF621-Trouble_Ticket-v5.0.1.oas.yaml#L1850-L1867). [TMF638 v5.0.0](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/main/TMF638-Service_Inventory_Management-v5.0.0.oas.yaml#L6684-L6713) and [TMF642 v5.0.1](https://github.com/tmforum-apis/TMF642_AlarmManagement/blob/main/TMF642_Alarm_v5.0.1.oas.yaml#L2960-L2989) share these error fields. OpenMSP supplies its own application codes. This check covers the error representation only. It does not establish conformance or certification for any API.
