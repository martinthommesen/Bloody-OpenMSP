# Report a service problem

A shop still cannot take payments after a carrier reports recovery. A branch employee can open a private request linked to the interruption. The carrier event keeps its verified recovery time. The employee’s report has its own team, commitments and resolution.

## Use the workspace

Open **Cases and notices** and choose a site. Narrow the list to the delivery you need. A site viewer can read notices and mark them as read. This changes only that reader’s inbox. With support access you can also see cases, customer deadlines and their status.

- To report a problem, choose **Report a problem**. Select the delivery and check the available support duties. Choose the duty, enter a subject and describe the symptoms. Use **Submit request** once. If the connection drops, check your cases before trying again.
- To follow up about a shared outage, open the monitored incident and choose **Report a related problem**. To follow up after a private case closes, use **Open a follow-up**. The conversation stays private in either case.
- To read a reply, open your case. The newest message appears first. **Needs your reply** shows reports waiting for your information. **Awaiting provider** shows other open reports where you sent the last message.

Provider staff can filter by **Needs a reply**. Use **Send reply** to write to the reporter and **Open internal ticket** for private provider work. Files on that ticket are visible only to provider staff. **Resolve case** separates the customer response from the internal reason and evidence.

If another update arrives while you write, choose **Open latest conversation** on the refusal page. Check the new messages and, for a resolution, the latest internal work. Your draft was not saved. If a response is still needed, enter it again. The conversation marks a message **You** only for the same author in the same role.

## Ask for help through the API

1. Select the company site. Use a client or requester account with both `VIEW` and `SUPPORT` at that site.
2. Find the affected [delivery](service-map.md). Check its current version and [support coverage](agreement-workspace.md) for the duty you need.
3. Use [RequestServiceSupport](reference/assurance.md#requestservicesupport). Supply a plain subject and the symptoms, location and business impact. Leave out passwords and personal data. A word containing `@` is redacted. Other text can still identify people. Duty names use the same lowercase slug contract as agreement publication and listing. Older out-of-contract labels remain in agreement history but are not offered or accepted for new support requests; publish a replacement or withdraw the agreement.
4. Save the returned case reference. Use the same idempotency key and unchanged input if the response was lost. Use a new key for each new report or reply.

The site and connected inputs must have current [support sign-off](readiness.md). A purchased delivery must retain an active assignment with current acceptance and readiness. For a service with no purchase history the agreement can grant support directly. A restriction on automated case creation or announcements leaves a valid customer support grant intact. On a fresh support request, the company, active site, delivery, access and support eligibility are checked before supplier-only calendar or zone files are read. A missing delivery and one outside the selected site receive the same customer-facing refusal. An admitted request still fails when an applicable customer or supplier calendar zone is unavailable. A saved reply rechecks authorization and case visibility before returning its stored result.

## Continue the conversation

[GetServiceCase](reference/assurance.md#getservicecase) returns customer deadlines and the newest messages first. Use `page` to continue. An actor who switches roles or loses the site grant loses access, including to saved command responses. Only the reporting principal in that role and authorized provider staff can see the report.

Use [PostServiceCaseMessage](reference/assurance.md#postservicecasemessage) with the latest case version. If another participant wrote first, read the conversation again before replying. An answer to a request for information resumes the work and its applicable clocks. A supplier wait or a request for formal approval stays in effect.

Cases with origin `MONITORING` are site-wide status records for authorized support readers. To discuss one privately, open a separate report with `related_case_id`. The related case must be visible and cover the same site and service. Use the same process to follow up after resolution.

## Try email and chat offline

Use synthetic data in a fresh disposable store. This exercise uses the existing authenticated requester and provider commands. The peer receives an **authenticated pointer**, not a notification, transcript, internal ticket or file. No mailbox, chat account, callback or delivery worker is involved.

| Channel | What works in this exercise | Verified external interoperability |
| --- | --- | --- |
| Workspace and command API | Same private case, message order and reader-relative attribution on loopback | Not a remote peer test |
| `OFFLINE_EMAIL` | Authenticated sender, consent, repeated deliveries, review and simulated link delivery | None. SMTP, IMAP and hosted mail are unavailable. |
| `OFFLINE_CHAT` | Same checks with an independent peer identity, consent and delivery history | None. Live chat services and bots are unavailable. |
| Other peers or weaker profiles | Refused. There is no URL, credential or downgrade option. | None. Require verified sender and recipient authentication, private audience enforcement, confidentiality and [post-quantum key exchange and authentication](transport.md) before enabling any remote channel. |

1. Open a private request in **Cases and notices** and send a follow-up. As the same reporter, call [SetCaseChannelConsent](reference/assurance.md#setcasechannelconsent) once per simulated peer. Keep each returned link separate. Do not put the token in a URL or log.
2. Submit [PostServiceCaseMessage](reference/assurance.md#postservicecasemessage) with the email link, the exact sender and private audience. Repeat the same delivery with a fresh command key. For chat, use its own link and an ambiguous sender. An identifier or subject alone never establishes who wrote a reply.
3. Refresh the portal and compare [GetServiceCase](reference/assurance.md#getservicecase) as the reporter. Expect one **Simulated email** message, no chat message and the original conversation in the same order. As provider staff, inspect [ListCaseChannelActivity](reference/assurance.md#listcasechannelactivity) for the held chat. Do not copy unverified text into a customer reply.
4. Send a provider reply. Only future provider messages and resolutions queue links. As staff, [simulate](reference/assurance.md#simulatecasedelivery) an unavailable email peer. The staff case page shows the failure and retry count. An accepted retry records only the case pointer in the local peer log. Other peers have separate queues.
5. Queue another update. As the reporter, disable email with its current channel version. A delivery attempt now records cancellation without adding to the peer log. Opening the old `channel_link` through `GetServiceCase` fails. A separate authorized portal visit still works. Revoking the site grant stops both. Restoring site access, resuming the site or granting fresh consent cannot revive the old link.

The [native exercise and finite model](verification/agreements.md#support-customers-and-deliver-notices) check the peer log and refused operations. They do not certify a remote integration.

## Respond as the provider

The assigned team receives a private trouble ticket with priority 3 and major severity. Use its internal timeline for work notes. Put customer-facing updates in the case. A first reply moves work into progress and settles the first-response clock. Internal notes or assignments cannot count as that reply.

Use [ResolveReportedCase](reference/assurance.md#resolvereportedcase) with the current case and work versions. Give the reporter a clear account of the result. Record the internal reason and evidence reference separately. The conversation, resolution time, work history and customer deadlines commit together. Follow [supplier deadlines](work-deadlines.md) separately.

For a fresh evaluation use a new synthetic store. This schema records the origin on each case. A store with older case records needs a deliberate migration before use. Never reset an existing store to upgrade it.
