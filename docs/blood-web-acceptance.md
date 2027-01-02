# Compare the two requester views

Start the [demo comparison](blood-web.md#compare-the-two-views) with fresh data. Casey should see the VPN incident and analytics request at Northstar. Payroll stays private. Open and Closed are the only work tabs. Sign out between roles.

| Exercise | Expected result |
| --- | --- |
| Alex Kim opens **Work queue** before any changes | Open, Mine and Unassigned show 8, 3 and 2. |
| Casey searches for `VPN`, filters to P1, sorts by deadline, opens `INC-1` and returns | Selection and page survive. A changed search starts on page one. |
| **New request**, then **Cancel**, then reopen from the queue | Cancel and an empty required title create nothing. The priority defaults to P3. No assignment or SLA picker appears. |
| Enter `Printer <A> & 東京`, submit once, then refresh | One incident with the literal title appears under the same key in both queues. |
| Alex opens the same incident, then **Provider staff only**, then **Reply to requester** | Casey sees only the reply. Alex sees both. |

If a browser returns to sign-in, [check its loopback support](workspace.md#retry-a-private-sign-in) at the exact printed origin. To leave the trial, reopen the queue without the selector and verify the company and ticket before retrying any write.

## Check the boundary

[HTTP scenarios](../tests/workspace/blood_web.blood) · [Form comparison](../tests/workspace/blood_web_forms.blood) · [Renderer model](../tests/state/blood_web.blood) · [Workspace coverage](verification/workspace.md)

The trial covers two demo views. Browser accessibility, performance on larger queues and [private recovery](store-recovery.md) remain separate questions.
