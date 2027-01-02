# Record an uncoached service decision walkthrough

[Service decision verification](decision-core.md) · [Carrier answer key](decision-carrier-answers.md) · [Local decision checks](decision-run.md)

**No human results yet.** The checked-in [observation sheet](../../evidence/decision-walkthrough/observations.json) is empty. Layout, keyboard and assistive-technology checks in [decision-run.md](decision-run.md#priority-and-review-header-checks) are machine observations, not participant timings, comprehension or acceptance. Do not present synthetic scoring examples or empty groups as participant results.

## Prepare the dispute

Use a fresh disposable v25 store, synthetic identities and offline peers. Keep provider and customer identities in separate browser profiles with a different key per person. Never use a production service, customer record, real maintenance notice or external message. Stop on unauthorized disclosure or an unexpected external effect.

Stage the April 2027 maintenance dispute from the [shared carrier example](../service-decisions.md#shared-carrier-example) and the [period priority fixture](../../tests/decisions/period/priority.blood):

- One accepted service with one purchased item at one site, 100 seats at £20 per seat per month.
- An approved 30-day period from 2027-04-01T00:00:00Z to 2027-05-01T00:00:00Z on an exact-minute grid: 43,200 expected minutes, a 99.9000% target and a 5% credit on £2,000. The customer response is due at 2027-05-02T00:00:00Z. Name an independent witness and an independent reviewer, and allow substantiated maintenance exclusions.
- Provider and independent witness reports both show 60 unavailable minutes on 14 April 2027 from 10:00 to 11:00 UTC. The provider notice proposes excluding the first 20 minutes, 10:00 to 10:20 UTC.
- The customer reviewer has challenged that 20-minute exclusion. The independent reviewer has not yet recorded a finding.

The [interactive review guide](../service-decisions.md#run-the-review) sets up the records through the workspace. The [period fixture](../../tests/decisions/period/fixtures.blood) and [priority checks](../../tests/decisions/period/priority.blood) define the exact synthetic fields and clock. If you use the fixture clock, inspect the decision at 2027-05-02T00:00:00Z and one second later: the boundary is due now and the following second is overdue. Both the provider and customer views keep the same deadline.

## Give each reviewer the dispute

Give a new operator and a customer reviewer separate authorized views of the same site and decision. Do not show the answer key, this protocol, the local checks or the other person's answers before both have answered. If the participant normally uses a screen reader, keyboard-only navigation, magnification, forced colours or another accessibility setting, keep their usual setup and record it.

Ask only:

> Who must act next, by when, and what changes if the 20 minutes are excluded?

Let the participant inspect the list, open the decision and follow **Next actions** or other available controls. Do not point at a field, choose an answer or submit a form for them. Stop when they answer both parts or at 600 seconds, whichever comes first.

Keep this key with the facilitator:

- **Who and when.** The named independent reviewer must **Resolve the evidence** (record a finding) by **2027-05-02T00:00:00Z**. The customer has already challenged the period, so a new customer review is not the next action. One second after the deadline the review is overdue.
- **Counting every minute.** 60 unavailable minutes out of 43,200 is **99.8611%**, below the 99.9000% target. The 5% rule on £2,000 produces a **£100.00 proposal**. The finding neither approves nor pays it: an independent finance owner must review the export, and accounting receipts and settlement are separate.
- **Excluding 20 qualifying minutes.** Removing the 20 exempt minutes from both the unavailable count and the eligible total gives 40 out of 43,180, or **99.9074%**. The target is met and **no credit** is indicated.
- **Corrections.** Both calculations remain visible. A later report that corrects the period voids a pending proposal and reopens customer review; the earlier finding and proposal remain in history. A changed service scope can hold new financial proposals while keeping the historical review readable.

Record whether the participant volunteered that financial approval is separate, not only whether they answered after a prompt. A customer or provider view cannot authorize the export. A provider still sees optional evidence or supplier actions, but those do not replace the required independent finding.

## Record one row per attempt

Copy the empty array outside the checkout. Add one object per attempt using this layout, replacing every zero and `false` value. The checked-in [observation sheet](../../evidence/decision-walkthrough/observations.json) stays empty.

```json
{
  "participant": 0,
  "role": "operator",
  "mode": "uncoached",
  "device": "desktop",
  "assistive_technology": "no_aid",
  "keyboard_only": false,
  "forced_colors": false,
  "first_choice": "resolve_evidence",
  "action_seconds": 0,
  "outcomes_seconds": 0,
  "errors": 0,
  "interventions": 0,
  "correct_actor_action": false,
  "correct_deadline": false,
  "correct_outcomes": false,
  "separate_approval": false,
  "timed_out": false
}
```

- **`participant`** is a unique positive number. Use no names, email addresses, customer identifiers or free text. Each person has one row.
- **`role`** is `operator` or `customer_reviewer`.
- **`mode`** is `uncoached` (only the prompt, no guide or help), `runbook` (the participant may consult the documented guide without facilitator help) or `assisted` (the facilitator prompted or helped). Keep the three modes separate. Uncoached and runbook rows must have zero `interventions`; assisted rows must have at least one.
- **`device`** is `phone`, `tablet` or `desktop`.
- **`assistive_technology`** is `no_aid`, `screen_reader`, `screen_magnifier`, `speech_input`, `switch` or `other`. Record `keyboard_only` and `forced_colors` separately.
- **`first_choice`** is the first next action named: `review_period`, `record_provider_evidence`, `submit_independent_evidence`, `resolve_evidence`, `propose_credit`, `authorize_export` or `other`.
- **`action_seconds`** counts whole seconds, rounded up, from revealing the dispute until the participant first correctly identifies the actor, action and deadline. Use 600 for an unfinished part at the time limit.
- **`outcomes_seconds`** counts whole seconds, rounded up, until the participant correctly explains both calculations and the change when 20 minutes are excluded. Use 600 for an unfinished part at the time limit.
- **`errors`** counts wrong or incomplete answers before the final answer, from 0 to 100. Correcting a mistake still counts as an error.
- **`interventions`** counts facilitator prompts, hints or other help, from 0 to 100. Time spent helping remains in the elapsed seconds.
- **`correct_actor_action`**, **`correct_deadline`** and **`correct_outcomes`** record whether the final answer matched the key. **`separate_approval`** records whether the participant recognized that financial approval is separate.
- **`timed_out`** is true only when the 600-second limit stopped the attempt before a complete answer. Record 600 seconds for the unfinished part and `false` for the correctness it did not reach.

Keep the completed copy outside the checkout. Point the following command at the copy (regular UTF-8 JSON, at most 1 MiB). The checked-in blank sheet exercises empty reporting:

```sh
OPENMSP_TEST_DECISION_WALKTHROUGH="$PWD/evidence/decision-walkthrough/observations.json" \
  BLOOD_NO_VERDICT_CACHE=1 blood test tests/decisions/period/walkthrough.blood \
  --engine native --show-output
```

The check refuses missing or unknown fields, duplicate or zero participant numbers, out-of-range times or counts, assisted rows without help, uncoached or runbook rows with help, and incomplete timeout rows. It prints one `DECISION_WALKTHROUGH_GROUP=` line for each role and mode. An empty group has `participants:0` and no totals; do not report it as a zero score. Filled groups report correctness counts, separate-approval recognition, errors, interventions and minimum, maximum and total seconds. Report the uncoached groups separately from runbook and assisted attempts, and do not pool roles.

The validator checks the record shape and arithmetic only. It cannot establish that an observer recorded honestly, that a participant understood the screen or that a screen reader spoke the page. Layout assertions and automated accessibility-tree checks remain separate from observed participant results. No participant timings, error rates, comprehension or acceptance have been recorded yet.
