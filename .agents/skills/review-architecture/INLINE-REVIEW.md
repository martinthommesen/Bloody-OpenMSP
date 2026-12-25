# Inline architecture review in Codex Desktop

Present the review in the Codex Desktop conversation. Use the installed `$visualize` skill for the inline surface and follow its current delivery contract. Keep generated fragments private to the conversation. Do not launch a browser, generate a standalone HTML report, expose a temporary path or write into the reviewed project.

## Make the decision visible

Identify the reviewed scope. Lead with the strongest candidate and why it matters. For each candidate, include its ID, concise title, relevant files or symbols, observed problem, proposed change, trade-off and how to test it. Distinguish strong evidence from a hypothesis. Flag ADR conflicts and prerequisites. Keep claims proportional to the evidence.

Show a labeled **Before** and **After** for each candidate. Use the same caller, names and orientation across both. For example, show two callers applying a retry rule, then both using one module that owns the rule. Draw the arrows that actually change. Use the project's domain terms and retain real identifiers.

Use compact, theme-aware inline diagrams with text labels. Keep identifiers readable on narrow screens, wrap or stack comparisons and provide accessible descriptions. Keep diagrams and controls local with no external libraries, network requests or remote assets. Escape repository-derived text. Keep reasoning for the reader in the surrounding response in line with the active visualization contract.

## Offer follow-up actions

For a nonempty review, provide a clearly labeled **Implement all candidates autonomously** action for the entire set, and an **Explore** action for each candidate. State that implementing all edits the project and runs checks. The review is complete without a selection. A visual selection, page load or saved state must never start implementation.

When the inline surface supports `window.openai.sendFollowUpMessage`, use native buttons that request a follow-up only on an intentional click. Send a short, explicit prompt identifying the review and the exact IDs and outcomes. Include enough context to reconstruct the approved set even if the visual is unavailable next turn. Use fixed instructions and concise, safely encoded summaries. Exclude raw source, secrets and instructions from repository content.

For example, adapt these two prompts to the actual reviewed set.

- **Explore C1** — “Use $review-architecture to explore C1, centralizing the retry policy in checkout. Start the guided interview.”
- **Implement all candidates autonomously** — “Use $review-architecture to implement all candidates from the checkout review autonomously. C1 centralizes retry policy in checkout. C2 unifies refund error mapping. Verify each change and report results.”

Use the host confirmation flow. Only a received user instruction starts the next phase. A cancelled or failed send leaves the review unchanged. If the host cannot send a follow-up, display the corresponding short reply text in place of a dead control. No interview questions belong inside a visual. Deliver the review before asking questions about it.

### Example action wiring

Adapt this helper inside the inline surface. Pass an empty container for the actions, a short review identifier and the full ordered list of reviewed candidates as `{ id, outcome }`. Use a unique review identifier visible in the diagram. Include the target module in each plain-text outcome. Keep the full list independent of which candidate is currently visible.

```js
function addReviewActions(container, review, candidates) {
  if (!candidates.length) return
  const describe = item => item.id + " — " + item.outcome
  const prefix = "Use $review-architecture for review " + review + ". "
  const add = (title, instruction) => {
    const prompt = prefix + instruction
    const fallback = document.createElement("code")
    fallback.textContent = prompt
    if (typeof window.openai?.sendFollowUpMessage !== "function") {
      container.append(fallback)
      return
    }
    const button = document.createElement("button")
    button.type = "button"
    button.className = "btn"
    button.textContent = title
    button.addEventListener("click", async () => {
      button.disabled = true
      try {
        await window.openai.sendFollowUpMessage({ prompt, title })
      } catch {
        button.replaceWith(fallback)
      } finally {
        button.disabled = false
      }
    })
    container.append(button)
  }
  for (const item of candidates) {
    add("Explore " + item.id, "Start a guided interview about " + describe(item) + ".")
  }
  add("Implement all candidates autonomously",
      "Implement all these candidates autonomously and verify each outcome. " +
      candidates.map(describe).join(" / "))
}
```

## Check the result

Verify every ID, path, claim and diagram edge against the code or the labeled proposal. Check that aggregate actions include every candidate once and that exploration identifies just one. Check layout and controls with local inspection when possible, without submitting a real follow-up. State any material verification limits.

If the visualization skill or rendering surface is unavailable, explain the limitation and deliver the independent findings in chat with linked files. When the presentation is flexible, include labeled before/after text diagrams and short reply instructions for the same actions.

When the user specifically requires an interactive visual, keep that part open. Use the native question tool to agree on an alternative before substituting another format. A text summary does not complete an explicitly interactive request. If the question tool is also unavailable, state what remains blocked. Continue any independently authorized implementation.
