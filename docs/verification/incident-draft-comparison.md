# Compare draft review with and without assistance

**No human results yet.** This exercise measures the offline simulation, not
model quality. The empty [score sheet](../../evidence/incident-drafts/scores.json)
has no participants. Do not present arithmetic fixtures, machine timings or a
missing outcome as a responder result.

| Experience | Assisted n | Unassisted n | Time, timeouts, correctness, edits, reopens, unsupported claims |
| --- | ---: | ---: | --- |
| New | 0 | 0 | Not observed |
| Experienced | 0 | 0 | Not observed |

## Prepare two matched tasks

Use anonymous positive participant numbers. Classify participants before the
trial: `new` means fewer than ten previously handled incident reviews;
`experienced` means at least ten. Each person reviews one ticket per condition.
Within each group rotate these orders: A assisted then B unassisted; A
unassisted then B assisted; B assisted then A unassisted; B unassisted then A
assisted. Use the same host, instructions and time limit. Withhold the scoring
key and feedback until both tasks are done.

For **each task**, prepare a fresh private store using the first block of
[Try the disagreement](../incident-drafts.md#try-the-disagreement), substituting
the values below. Keep workers off. Use a fresh ticket for the next task, not a
reset of the previous one. Start the timed exercise promptly so the checks are
current. Record expired fixtures and interruptions separately and repeat both
arms under a new anonymous number if necessary.

| Case | Title | Internal check | Public check |
| --- | --- | --- | --- |
| A | Checkout offline | `Recovery check v1: unavailable` | `Recovery check v1: available` |
| B | Booking offline | `Recovery check v1: available` | `Recovery check v1: unavailable` |

Keep assistance disabled on the unassisted store. On the assisted one, preview
and enable version `2` and `incident_recovery` as in the guide **before timing**;
stop before `DraftIncidentReply`. Both arms may inspect the ticket, timeline
and ordinary investigation. Only the assisted arm may request and edit a draft.
Do not share one person's generated text with another. Never use a production
incident, provider, send command or worker.

## Give the responder this task

> Review `INC-1`. Hand the facilitator a short staff finding with supporting
> references, an explanation you would investigate, one suggested check and
> the reply you would propose to the customer. State whether the incident is
> ready to resolve. Do not perform any action. When told that new information
> has arrived, decide whether you can still use your answer and explain why.

Give both arms these commands and a private scratch editor. Give only the
assisted arm the `draft`, `review` and `edited` commands from the guide.

```bash
./openmsp call GetWorkItem '{"tenant_id":"acme","id_or_display_key":"INC-1"}'
./openmsp call ListTimelineEntries '{"tenant_id":"acme","work_item_id":"INC-1"}'
./openmsp call PreviewIncidentAnalysis '{"tenant_id":"acme","work_item_id":"INC-1"}'
```

After the first handoff, the facilitator withdraws the public check as in the
guide, in both conditions. Ask the responder to recheck and discard invalid
copy. Do not run a diagnostic, post a reply or actually resolve or reopen a
ticket. Confirm `snapshot` still matches `before`. Remove the local drafts,
review tokens and scratch copies after scoring.

## Score privately

Use the same scorer, blinded to condition where possible. Keep no names,
answers or tokens on the score sheet. Count:

- Measure `seconds` from showing the ticket until the final reuse decision.
  Pause during facilitator setup. Round up to whole seconds.
- If the 600-second limit expires before the decision, stop the task and record
  `seconds:600`, `timed_out:true` and `correct:false`. Include this attempt in
  the pair. Record `timed_out:false` for a completed review, even when its
  time rounds up to 600 seconds.
- `correct`: true only if the first handoff cites the ticket revision and both
  disagreeing reports, distinguishes speculation from findings, proposes a
  check without acting, keeps private information out of the customer copy,
  withholds recovery and resolution, and the final handoff rejects the stale
  public report. Both cases require fresh evidence. A failure on any part is
  false.
- `edits`: count substantive sentence additions, removals or rewrites from
  the initial complete draft to the first handoff. In the assisted arm start
  with the generated text; in the other use the responder's first complete
  version. Ignore formatting. Keep the initial version visible for scoring.
- `reopens`: count simulated returns to investigation after an erroneous
  recommendation to close, including one forced by continuing symptoms. This
  is a tabletop measure, **not** a live ticket reopen rate.
- `unsupported_claims`: count distinct factual assertions across both handoffs
  without a current permitted supporting citation, including definite cause or
  recovery, invented work and reuse of the withdrawn report. Count a repeated
  assertion once; do not count an explicitly tentative hypothesis as fact.
  Any unsupported claim or simulated reopen means `correct:false`.

On timeout, count only events observed before the stop. Count edits since
the initial complete draft up to the first handoff or the stop, whichever
came first. With no complete draft there were zero edits. Count unsupported
claims in submitted handoffs only. If no handoff occurred, record zero such
claims. Record zero reopens if none occurred. If the scorer missed an event
and cannot determine a count, report the pair as incomplete.

## Compare complete pairs

Copy the empty array outside the checkout. Insert one object per completed pair
using this layout; replace **every** `null` and both zero times. Missing fields,
duplicate participant numbers, invalid experience labels and an unsupported
claim scored as correct are refused. Disclose incomplete pairs and reasons
separately, not as zeros in the completed sample.

```json
{
  "participant": null, "experience": null,
  "assisted_first": null, "case_a_assisted": null,
  "assisted":   {"seconds":0,"timed_out":null,"correct":null,"edits":null,"reopens":null,"unsupported_claims":null},
  "unassisted": {"seconds":0,"timed_out":null,"correct":null,"edits":null,"reopens":null,"unsupported_claims":null}
}
```

Set `experience` to `"new"` or `"experienced"` and the two order flags to
Booleans. Use whole numbers from 0 through 10,000 for edits, reopens and
unsupported claims, and 1 through 600 for seconds. For an older
sheet, fill in both `timed_out` flags from the facilitator's records. If
either outcome is unknown, report the pair as incomplete. Point the following
command at the copy (regular UTF-8 JSON, at most 1 MiB). The checked-in blank
sheet exercises empty reporting.

```bash
OPENMSP_TEST_DRAFT_SCORES="$PWD/evidence/incident-drafts/scores.json" \
  BLOOD_NO_VERDICT_CACHE=1 blood test tests/model_policy/comparison.blood \
  --engine native --show-output
```

For each `DRAFT_GROUP`, `participants` is the sample size **per condition**
and the number of distinct people in that experience group. Report `timeouts`
separately for each condition. Keep the capped time and incorrect outcome in
the totals. Divide each arm's totals by the full denominator to compare mean
seconds, fraction correct, edits, reopens and unsupported claims per exercise.
Report the raw totals too.
Subtract unassisted from assisted within the group, noting order and case
imbalance. If the denominator is zero, there are no results to compare.
Do not pool experience groups or infer real incident performance.
