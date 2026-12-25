---
name: interview
description: "Resolve open choices in a live interview with the user."
---

# Interview

Run one interview for the active request. Respect the user's time limit and requested depth. When another skill is leading, use its goal and return the decisions to it once. Reuse any questions already answered. Keep the interview in chat. Agreement on a point alone does not authorize project changes.

## Live interview policy

This policy covers every live interview, including those led by another skill. Send each question through Codex Desktop's structured question tool, including the opening round, clarifications, follow-ups and any confirmation. Use `request_user_input_async` when available, or the native `request_user_input` equivalent when enabled in the current mode. Follow the active tool's schema. Never substitute questions in chat text, Markdown forms or a visualization.

- Ask one high-impact question, or group a few independent decisions that share the same context. Defer dependent questions until their premise is settled.
- Make each prompt self-contained. For real choices, offer distinct options with concise trade-offs. Give a recommendation and what would change it when the evidence supports one. For open questions, use free text when supported. Avoid inventing a preferred answer.
- Wait for the actual response before using it. Continue independent authorized work while a round is pending. A preselection, tool acknowledgement, dismissal or timeout supplies no decision. Avoid repeating a pending question.
- If no native question tool is available, pause the interview and dependent actions only. Finish independent work, report what is settled and identify the remaining decision. If the tool requires Plan mode, explain how to enable it. Resume at the first unanswered decision once native questions are available. Keep edits pending while the host is read-only.

## Decide what to ask

Check accessible facts directly in files, tests and documentation. Use independent investigation only when useful and authorized. Identify the decision, its consequences and assumptions that could change the recommendation. Skip facts you can verify and choices the user has already settled or delegated.

For example, after verifying that invoices are issued on dispatch, use the question tool to establish whether an order can ship in multiple deliveries. The answer determines whether an invoice can belong to an entire order. Allocating shipping charges across deliveries only matters if split deliveries are possible.

Check each answer against the evidence. Separate current behavior from intended behavior when they conflict. Revise a recommendation when new facts warrant it, explaining what changed. Drop branches that no longer affect the decision.

## Finish

Stop when material decisions are settled, the agreed limit is reached or the user ends the interview. Summarize decisions, uncertainties and consequences. Keep a discussion-only request in chat. Pass settled answers to the responsible workflow once. Carry out already authorized follow-ups without requesting the same approval again. Confirm a plan through the question tool when the user requires a checkpoint or implementation needs fresh authorization. Only write records when requested.
