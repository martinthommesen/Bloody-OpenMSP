# Try Blood Web on the requester’s queue

The original workspace remains the default. Blood Web is an opt-in trial for Casey’s **My requests** list and **New request** form in the synthetic demo. Work item detail and failed submissions still use the original renderer. No wider cutover has been approved.

[Route and command matrix](blood-web-routes.md) · [Design and component map](blood-web-design.md) · [Acceptance and recovery](blood-web-acceptance.md)

## Compare the two views

Use the [native development setup](development.md) with Blood 0.0.23, Clang 16+ and threaded OpenSSL 3.5+ in the 3.x series. Start at the repository root with an unused loopback port. On Windows use `openmsp.exe` for the executable.

```sh
blood pkg fetch
blood pkg fetch --offline
blood build --dev -o openmsp
./openmsp demo 3000
```

1. Open `http://127.0.0.1:3000/`. Choose **Casey Liu** and open **My requests**. Keep this original queue for comparison.
2. In a second tab on that same origin, open `/app/queue?tenant=northstar&renderer=blood-web`. Inspect the work list for `data-renderer="blood-web"`. Compare both records, order, state, assignee and deadline. Search for `VPN`, filter to P1 and sort by deadline. Choose **Clear filters**, then **Clear search** to see both requests again. The selected view survives each operation.
3. Follow **New request**. The form carries the same marker. Check the P3 selection, cancel, then reopen it. Submit a synthetic ticket **once**. The native POST to `/app/new?tenant=northstar` and the 303 to its detail page use the ordinary path. Refresh both lists and find the same new key.
4. Remove `renderer=blood-web` or follow an ordinary link out of these screens to leave the trial. Detail keeps the seven queue return fields. Appearance changes and detail returns resume the default renderer. No cookie selects Blood Web. No store rollback or resubmission is needed. Stopping the demo discards all sample changes.

The fresh demo shows Casey two requests, so there is no **Next** link. To check paging, use a separate demo with at least 26 requests visible to Casey in the same tab after filtering. The [queue](../workspace/components/queue.blood) shows 25 per page. Follow **Next**, then **Previous**, and check that the selected renderer and filters persist.

The [selector](../workspace/navigation/renderer.blood) takes effect after session, page and tenant checks. It accepts a demo requester’s GET on the ordinary New screen or on Queue with the default, Open or Closed tab. Other roles, private workspaces, special tabs and POSTs keep their normal dispatch. An invalid tenant or duplicate selector still fails at the existing boundary. The selector grants no access.

## Reproduce the dependency decision

| Input | Pinned source and check |
| --- | --- |
| Application | [6ce6a3490ba50269d2caabe71659f22bf1528ca5](https://github.com/martinthommesen/Bloody-OpenMSP/commit/6ce6a3490ba50269d2caabe71659f22bf1528ca5), tree `4097fdbcbae82bce43a5368182080f3df2de9d3b`. Use this base for the first comparison. |
| Blood | [0.0.23](https://github.com/anomalyco/blood/commit/f3fc22cb0beab5bef698feaf274a7d472deb61af) for the app and the contributor package. Disable automatic toolchain switching. Verify the [Linux archive](toolchain.md) or [native platform inputs](development.md) first. |
| Blood Web | [328759dad33720f41270fd8295c7d2e09df8872e](https://github.com/anomalyco/blood-web/tree/328759dad33720f41270fd8295c7d2e09df8872e), repository tree `3ce6c52b9e47b4a6ffc04543f6b0b473336a5992`, [pkg/web](https://github.com/anomalyco/blood-web/tree/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web) tree `4b65f36a22d38d290688edc8092697d864124a36`. Early upstream, no release promise. |
| Resolver | [Git dependency](../package.blood) `web`, subpath `pkg/web`. [Generated lock](../package.lock) has `blake3:53e27c0902fb708c9263f3c9939fb7fd80e4aa408cb8288c3b37c3e34953d6e0`. Version `0.1.0` is the resolver default for the unversioned manifest. The commit and hash select the source. |
| Capability and license | No transitive packages, host or test capabilities, FFI or callbacks for `web`. Keep the existing 15 dependencies, grants, tools lock and application [MIT notice](../LICENSE). The upstream notice is outside the package path. Retain the [Anomaly MIT notice](licenses/blood-web.txt) with distributed copies and builds. Its SHA-256 is `b1fe69afe2f6fe0884efc8936dab69bbdf3a319b3828a965ee1304fbd6a60021`. |

For a dependency audit, start with a fresh private `BLOOD_CACHE_DIR`. Fetch the checked-in lock, run `blood pkg lock --offline` in an isolated copy and require an identical `package.lock`. Repeat the offline fetch and check. A failed acquisition or hash check stops the build. Preserve verified inputs privately. Do not follow a moving branch or run upstream setup scripts.

## How it fits

| Capability | Decision for this migration |
| --- | --- |
| Typed native server rendering | Use [one static view](../workspace/components/blood_web.blood) per authorized response body. [Queue](../workspace/components/blood_web/queue.blood) projects the same `ListWorkItems` result. [Filters](../workspace/components/blood_web/filters.blood) and [New request](../workspace/components/blood_web/request.blood) use native controls. Keep the [shared document](../workspace/components/layout.blood) and its appearance attributes, CSS digest, session and headers. |
| Routing and forms | Keep the existing [HTTP handler](../workspace/http.blood), URL builders, strict form decoder, Origin and CSRF checks. Keep the named controls, submitter, version, review and retry protocol, multipart profiles and real `CreateWorkItem` handler. No second HTTP host, router or reducer. |
| Static generation | Exclude private, changing records. Revisit only for genuinely public static content. The separate upstream builder is outside this dependency. |
| Progressive enhancement and islands | Prefer native disclosures and links. An optional local interaction would need evidence of a user benefit, a complete no-script alternative and a separately approved policy. No JS runtime, WASM build, island state or hydration markers in this trial. |
| Streaming and live updates | Defer. The handler returns one response. Swaps need a client. Live updates also need permission rechecks, bounded queues, cancellation, reconnection and a new transport review. Retain explicit refresh and the existing content security policy. |
| SPA | No current workflow requires a client router or another copy of command state. Preserve ordinary history, refresh, downloads and POST redirects. |

Blood Web’s document defaults include inline transitions and omit the theme, density and accent attributes. Keep the current shell. The private adapter accepts a completed static view and rejects raw nodes, client bindings, islands and holes. The two serializers use different quotes. Check [form-scoped hidden controls](../tests/workspace/blood_web_forms.blood), decoded values, selected options, labels and actual native submissions. The upstream generic form helpers and bound submit events do not preserve this application’s decoding, submitter and file rules.

## Review before expanding

Run [targeted HTTP and state checks](blood-web-acceptance.md#check-the-boundary) and the [full project gates](development.md#build-and-test) on disposable data. Treat the implementation and the evidence separately. A successful build alone leaves accessibility, performance and recovery open.

1. **This review** covers the two requester views. Require ordinary entry, paired rendered output, unchanged store on reads and refusals, a real write with once-only retry, and an immediate return to the original UI. Stop here for independent review.
2. **Next bounded review** can cover shared document primitives, sign-in and errors, then work detail and failed staff edits. Prove current values and unsent draft preservation after 400 and 409, changed authority and replay. Include actual browser recovery before exposing additional roles.
3. **Subsequent reviews** group related screen families in [dependency order](blood-web-routes.md#review-order). Move the corresponding POST documents, signed reviews, files and exports with each workflow. At the pinned base, 49 calls to `workspace_document` span 37 files. Check standalone sign-in and failure responses separately.
4. **Before changing the default** require the complete route and role matrix, service journeys, browser and accessibility coverage, matched performance, platform installation and restoration. Rehearse reverting to the previous executable, stylesheet, zone data, path and key on the same verified store. Both builds must support its [format](store-formats.md). Reauthenticate and check pending work before any retry. Never rewind accepted changes to reverse a UI deployment.

## Reconcile changes after merge

The comparison base stays fixed. Refresh each affected row at its accepted merge SHA before converting the workflow. Preserve separate ownership and review for work in progress.

| Change | Acceptance contract |
| --- | --- |
| [Private installation, #483](https://github.com/martinthommesen/Bloody-OpenMSP/pull/483) merged at [70e97ff6](https://github.com/martinthommesen/Bloody-OpenMSP/commit/70e97ff6ed38bbde270e464f4d26111fb856036d) | Carry the [first-ticket walkthrough](https://github.com/martinthommesen/Bloody-OpenMSP/blob/70e97ff6ed38bbde270e464f4d26111fb856036d/docs/private-install.md) into the private workspace gate. Verify a requester ticket and admin reply after a fresh shell and a separately verified restore with the original key. Check assignment and acknowledgement as distinct actions. |
| [Provider coverage, #484](https://github.com/martinthommesen/Bloody-OpenMSP/pull/484) | After acceptance, update Organizations → Service operations for checked, unavailable and off-page companies, including a later empty page. Keep eight companies per page, urgency within that page, and First page with the same filters. |
| Requester portal and UX changes | On acceptance, refresh navigation, role-specific wording, visibility, filters, responsive states, focus and screenshot baselines at the merged revision. Rerun this pair of views against that revision. |
| Asset purchase and inventory changes | On acceptance, trace the changed commands, receipts, stock and inventory evidence and review controls through Assets, Inventory checks and their linked orders. Add exact accepted failure and recovery cases before migrating those rows. |
