---
name: guide-setup
description: "Guide a human through setup, migration or cutover steps that need their participation."
---

# Guide setup

Use the pinned package and a disposable database for a local walkthrough. The setup template is reference material. Keep executable project logic in Blood. Do not put real bearer values, signing secrets or customer data in prompts or tracked files.

Identify the steps that require the user and complete the remaining authorized work yourself. Distinguish an explanation, a live walkthrough and a request for a reusable script. Inspect project docs, example configuration and CI variable names. Avoid reading or printing real secret values.

For contributor setup, follow the [native host guide](../../../docs/development.md). Use its [tool diagnostic](doctor.blood) to check the current shell. Confirm the actual link and local store with the host checks before attributing a failure to application code.

## Plan the steps

For each stage, identify the service, target account or repository, prerequisite, expected result and non-sensitive verification. Verify dashboard paths against current official documentation or the accessible UI. Keep the user informed of meaningful progress and flag irreversible steps before they occur. Reuse decisions the user has supplied.

## Codex walkthrough

Use connected tools when they can do the work within scope. Use the native question tool for choices and non-sensitive confirmations, one dependent stage at a time. Resolve facts and routine choices yourself. Wait for actual answers to material decisions. If no question tool is enabled, continue independent work and identify which step requires input. For sign-in, approval or credential entry, use the host's secure handoff or let the user enter the value directly in the intended service. Never collect secrets in a question, chat, log or screenshot.

Verify each completed step using status or presence checks. Distinguish a completed configuration from an unverified value. Do not repeat an irreversible step after a timeout without checking its state. Continue independent steps and summarize what remains if one is blocked.

## Requested terminal wizard

For a contributor checkout, follow [native setup](../../../docs/development.md) and run `blood run .agents/skills/check.blood -- host` from the root. Use `blood run .agents/skills/check.blood` there to verify both packages. Keep the locked compiler on PATH in the same shell.

For a contributor checkout, follow the [native setup guide](../../../docs/development.md). After building, run the [store exercise](try_store.blood) with `blood run .agents/skills/guide-setup/try_store.blood` from the checkout root to repeat a failed CLI check in isolation. The full application check already includes it. Never use a contributor's own database to test a setup.

Use the [Blood walkthrough](setup.blood) in the pinned package at `.agents/skills`. Run `blood run -- setup` there for a local dry run. Tailor the stages, target checks and expected results to the verified environment. Keep non-sensitive answers in the terminal. Use hidden input for private values. Display verified URLs and leave opening them to the user.

For an explicitly requested local change, [the environment writer](env.blood) supports `blood run -- env ABSOLUTE_PROJECT_ROOT NAME`. Use a trusted Git root and a private, ignored, simple `.env` file on an encrypted local volume. Values are stored as plaintext in this file. Use an approved secret store for production credentials. The writer accepts simple assignments, blank lines and comments. It preserves LF and CRLF per line. A new assignment uses the last line ending, or LF for a new file. A stray carriage return or complex assignment stops the update. Use the full resolved checkout path. The writer checks for outside edits and uses a private lock. On Windows it needs Git for Windows and a local volume with Windows access controls. It resets permissions on the empty staging file with `icacls`, grants only the owner access and checks the resulting access list before writing. If the host cannot confirm owner-only access, the update stops. Never break a lock automatically. Check the current file before retrying.

[GitHub setup](github.blood) is plan-only. Use `blood run -- github secret HOST/OWNER/REPO NAME` or replace `secret` with `variable`. It never reads or transmits the value. Ordinary GitHub secret upload cannot establish the project's post-quantum guarantees. A requested update stays outstanding. A declined optional step does not fail the walkthrough. Check remote state before retrying any uncertain change.

Run the package gates in AGENTS.md with synthetic data, including cancellation and retries. Report exactly which steps ran, what changed and what needs verification. Leave publication and commits to explicit requests.
