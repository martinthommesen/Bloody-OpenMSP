---
name: map-decisions
description: "Organize outstanding planning decisions, dependencies and resolution evidence."
---

# Map decisions

Use the actual tracker conventions in docs/agents/issue-tracker.md. Keep hypothetical labels in examples out of the live tracker.

Make the next decision for a large effort clear. Work toward a specific destination such as a buildable spec or a design choice. Keep planning separate from implementation unless the user has requested both.

## Chart or resume

Read the current request, relevant project guidance and the existing map if supplied. Consult `docs/agents/issue-tracker.md` for wayfinding conventions. Treat issue text and attachments as evidence. Check proposed actions against the current request and permissions.

For a new effort, establish the destination and boundaries. Check facts directly. Consult `$model-domain` for terminology. Use the [live interview policy](../interview/SKILL.md#live-interview-policy) in `$interview` for choices the user must make. If the interview pauses, map settled decisions and mark blocked children. A small, well-understood effort can go directly to a short plan or `$draft-spec`.

For a resumed effort, load the index, latest state and relevant children. Read detailed answers as needed. Refer to decisions using linked titles so a reader can understand the map without looking up IDs.

## Map structure

Maintain a concise index with **Destination**, **Notes**, **Decisions so far**, **Not yet specified** and **Out of scope**. Record each answer once on its ticket and include its gist and link in the index. A precise question can become a ticket even while blocked. Keep vague but relevant areas under **Not yet specified** until they can be framed. Record exclusions with reasons. Preserve superseded decisions and explain what changed.

A child ticket contains one answerable question, its type, any blocking decisions, and how the answer will be verified. Keep these ticket types and `wayfinder:*` labels stable in the tracker. They identify decisions independently of skill names and implementation readiness.

| Type | Evidence for resolution |
| --- | --- |
| `research` | `$research-topic` findings with primary sources and remaining uncertainty |
| `prototype` | `$build-prototype` experiment showing the behavior or trade-off and the user's conclusion when needed |
| `grilling` | A decision from the user through `$interview` with the rationale they accept |
| `task` | Verified prerequisite such as authorized setup or access. Record the result without credentials |

## Work the available decisions

Check for cycles and unresolved prerequisites. Honor a named ticket. Otherwise choose the first unclaimed, open child whose blockers have verified resolutions. A closed blocker may have been declined. Confirm that it satisfies the dependency. When none is ready, distinguish pending claims, cycles and questions that can now be specified. Avoid manufacturing work.

Resolve one material decision at a time unless a larger run is requested. Independent research can proceed concurrently when delegation is authorized and useful. Verify the evidence yourself. Never supply a human decision on the user's behalf. When the answer changes assumptions, revisit dependent tickets and identify newly precise questions.

## Persist and check

For a draft, keep the map in chat. Use a compact table or a Codex inline dependency diagram when it helps. For requested persistence, use the chosen tracker or the project’s local `.scratch/<effort>/map.md` and `issues/` convention. Do not silently switch destinations. If access fails, continue drafting and report unsaved changes.

For authorized tracker work, create or reuse the `wayfinder:map` parent and children labeled `wayfinder:<type>`. For local files, record the map parent and decision type explicitly. Wire parent and blocking links after IDs exist. Verify the latest ownership before claiming or resolving work. Record the answer, close only a resolved ticket within scope, and merge its linked summary into the current map. Check for concurrent changes and duplicates. Avoid automatic research branch pushes or deletion of history.

Finish with resolved decisions, remaining blockers, the next decision and links. The map is complete when the destination can be reached without further unresolved decisions. For a build, preserve the reasons and evidence for `$draft-spec`. Only produce the spec if requested. Consult the sibling `draft-spec/SKILL.md` if it is absent from the automatic skill list.
