# Report a service problem

A shop still cannot take payments after a carrier reports recovery. A branch employee can open a private request linked to the interruption. The carrier event keeps its verified recovery time. The employee’s report has its own team, commitments and resolution.

## Use the workspace

Open **Cases and notices** and choose a site. You can filter the list by service delivery. A site viewer can read notices and mark them as read. This changes only that reader’s inbox. With support access you can also see cases, customer deadlines and their status.

- Choose **Report a problem**. If you filtered by delivery, the form uses that service. From **All services**, select the affected service and choose **Check available support**. If a duty picker appears, select a duty and choose **Check available support**. The form opens only when you can request support for that duty. If the workspace cannot check support, contact your provider. When another duty applies, use **Change duty** to check it without losing the service or related case.
- Enter a subject and describe the symptoms. Use **Submit request** once. If support becomes unavailable before submission, the request is not saved. Contact your provider for help. If the connection drops, check your cases before trying again.
- To follow up about a shared outage, open the monitored incident and choose **Report a related problem**. To follow up after a private case closes, use **Open a follow-up**. The conversation stays private in either case.
- To read a reply, open your case. The newest message appears first. **Needs your reply** shows reports waiting for your information. **Awaiting provider** shows other open reports where you sent the last message.

Provider staff can filter by **Needs a reply**. Use **Send reply** to write to the reporter and **Open internal ticket** for private provider work. Files on that ticket are visible only to provider staff. **Resolve case** separates the customer response from the internal reason and evidence. Refresh before resubmitting if the ticket or conversation has changed.

## Ask for help through the API

1. Select the company site. Use a client or requester account with both `VIEW` and `SUPPORT` at that site.
2. Find the affected [delivery](service-map.md) and its current version. Call [ListSupportDuties](reference/agreements.md#listsupportduties) for that site and delivery. Keep the duty label exactly as published, including spaces and capitalization.
3. Call [GetSupportCoverage](reference/agreements.md#getsupportcoverage) with `site_id`, `service_id`, `service_version`, `duty` and `check_intake` set to `true`. Continue only when `coverage.report_available` is true. Contact your provider if the result is false or the check reports a missing time zone.
4. Use [RequestServiceSupport](reference/assurance.md#requestservicesupport) with the same site, delivery, version and duty. Omit `check_intake`. Supply a plain subject and the symptoms, location and business impact. Leave out passwords and personal data. A word containing `@` is redacted. Other text can still identify people.
5. Save the returned case reference. Use the same idempotency key and unchanged input if the response was lost. Use a new key for each new report or reply.

The site and connected inputs must have current [support sign-off](readiness.md). Once a delivery has an accepted purchase assignment, support requires an active assignment with current sign-off. If no assignment was ever accepted, the [support agreement](agreement-workspace.md) can grant support directly. A restriction on automated case creation or announcements leaves a valid customer support grant intact. See [how to verify availability](verification/support-availability.md).

## Continue the conversation

[GetServiceCase](reference/assurance.md#getservicecase) returns customer deadlines and the newest messages first. Use `page` to continue. An actor who switches roles or loses the site grant loses access, including to saved command responses. Only the reporting principal in that role and authorized provider staff can see the report.

Use [PostServiceCaseMessage](reference/assurance.md#postservicecasemessage) with the latest case version. If another participant wrote first, read the conversation again before replying. An answer to a request for information resumes the work and its applicable clocks. A supplier wait or a request for formal approval stays in effect.

Cases with origin `MONITORING` are site-wide status records for authorized support readers. To discuss one privately, open a separate report with `related_case_id`. The related case must be visible and cover the same site and service. Use the same process to follow up after resolution.

## Respond as the provider

The assigned team receives a private trouble ticket with priority 3 and major severity. Use its internal timeline for work notes. Put customer-facing updates in the case. A first reply moves work into progress and settles the first-response clock. Internal notes or assignments cannot count as that reply.

Use [ResolveReportedCase](reference/assurance.md#resolvereportedcase) with the current case and work versions. Give the reporter a clear account of the result. Record the internal reason and evidence reference separately. The conversation, resolution time, work history and customer deadlines commit together. Follow [supplier deadlines](work-deadlines.md) separately.

For a fresh evaluation use a new synthetic store. This schema records the origin on each case. A store with older case records needs a deliberate migration before use. Never reset an existing store to upgrade it.
