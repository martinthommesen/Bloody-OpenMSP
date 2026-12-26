# Report a service problem

A shop still cannot take payments after a carrier reports recovery. A branch employee can open a private request linked to the interruption. The carrier event keeps its verified recovery time. The employee’s report has its own team, commitments and resolution.

## Ask for help

1. Select the company site. Use a client or requester account with both `VIEW` and `SUPPORT` at that site.
2. Find the affected [delivery](service-map.md). Check its current version and [support coverage](agreement-workspace.md) for the duty you need.
3. Use [RequestServiceSupport](reference/assurance.md#requestservicesupport). Supply a plain subject and the symptoms, location and business impact. Leave out passwords and personal data. A word containing `@` is redacted. Other text can still identify people.
4. Save the returned case reference. Use the same idempotency key and unchanged input if the response was lost. Use a new key for each new report or reply.

The site and connected inputs must have current [support sign-off](readiness.md). A purchased delivery must retain an active assignment with current acceptance and readiness. For a service with no purchase history the agreement can grant support directly. A restriction on automated case creation or announcements leaves a valid customer support grant intact.

## Continue the conversation

[GetServiceCase](reference/assurance.md#getservicecase) returns customer deadlines and the newest messages first. Use `page` to continue. An actor who switches roles or loses the site grant loses access, including to saved command responses. Only the reporting principal in that role and authorized provider staff can see the report.

Use [PostServiceCaseMessage](reference/assurance.md#postservicecasemessage) with the latest case version. If another participant wrote first, read the conversation again before replying. An answer to a request for information resumes the work and its applicable clocks. A supplier wait or a request for formal approval stays in effect.

Cases with origin `MONITORING` are site-wide status records for authorized support readers. To discuss one privately, open a separate report with `related_case_id`. The related case must be visible and cover the same site and service. Use the same process to follow up after resolution.

## Respond as the provider

The assigned team receives a private trouble ticket with priority 3 and major severity. Use its internal timeline for work notes. Put customer-facing updates in the case. A first reply moves work into progress and settles the first-response clock. Internal notes or assignments cannot count as that reply.

Use [ResolveReportedCase](reference/assurance.md#resolvereportedcase) with the current case and work versions. Give the reporter a clear account of the result. Record the internal reason and evidence reference separately. The conversation, resolution time, work history and customer deadlines commit together. Follow [supplier deadlines](work-deadlines.md) separately.

For a fresh evaluation use a new synthetic store. This schema records the origin on each case. A store with older case records needs a deliberate migration before use. Never reset an existing store to upgrade it.
