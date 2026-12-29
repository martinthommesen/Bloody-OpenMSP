---
name: guide-setup
description: "Guide a human through setup, migration or cutover steps that need their participation."
---

# Guide setup

Use the pinned package and a disposable database for a local walkthrough. The setup template is reference material. Keep executable project logic in Blood. Do not put real bearer values, signing secrets or customer data in prompts or tracked files.

Identify the steps that require the user and complete the remaining authorized work yourself. Distinguish an explanation, a live walkthrough and a request for a reusable script. Inspect project docs, example configuration and CI variable names. Avoid reading or printing real secret values.

## Set up a contributor checkout

Follow the [native host guide](../../../docs/development.md) or [select an existing installation](../../../docs/development.md#use-an-existing-installation). Keep the pinned compiler on PATH in the same shell. From the checkout root, run the [tool diagnostic](doctor.blood) with `blood run .agents/skills/guide-setup/doctor.blood`, then `blood run .agents/skills/check.blood -- host` to check linking and local storage.

Run `blood run .agents/skills/check.blood` for both packages. The application build includes the [disposable store exercise](try_store.blood). To repeat that step after building, run `blood run .agents/skills/guide-setup/try_store.blood`. Never use a contributor's own database for setup checks.

## Plan the steps

For each stage, identify the service, target account or repository, prerequisite, expected result and non-sensitive verification. Verify dashboard paths against current official documentation or the accessible UI. Keep the user informed of meaningful progress and flag irreversible steps before they occur. Reuse decisions the user has supplied.

## Codex walkthrough

Use connected tools when they can do the work within scope. Use the native question tool for choices and non-sensitive confirmations, one dependent stage at a time. Resolve facts and routine choices yourself. Wait for actual answers to material decisions. If no question tool is enabled, continue independent work and identify which step requires input. For sign-in, approval or credential entry, use the host's secure handoff or let the user enter the value directly in the intended service. Never collect secrets in a question, chat, log or screenshot.

Verify each completed step using status or presence checks. Distinguish a completed configuration from an unverified value. Do not repeat an irreversible step after a timeout without checking its state. Continue independent steps and summarize what remains if one is blocked.

## Requested terminal wizard

Use the [Blood walkthrough](setup.blood) in the pinned package at `.agents/skills`. Run `blood run -- setup` there for a local dry run. Tailor the stages, target checks and expected results to the verified environment. Keep non-sensitive answers in the terminal. Use hidden input for private values. Display verified URLs and leave opening them to the user.

For an explicitly requested local change, run `blood run -- env ABSOLUTE_PROJECT_ROOT NAME` with the full resolved path to a trusted Git checkout. Use a private, ignored `.env` file on an encrypted local volume. The [environment writer](env.blood) saves plaintext. Use an approved secret store for production credentials.

The writer accepts simple assignments, blank lines and comments. It preserves LF and CRLF per line. A new assignment uses the last line ending, or LF for a new file. A stray carriage return or complex assignment stops the update. The original file and the proposed replacement must each fit in 1 MiB (1,048,576 bytes), including any added line ending. If the edit exceeds that limit, the file stays unchanged.

The writer checks for outside edits and uses a private lock. On Windows it needs Git for Windows and a local volume with Windows access controls. It resets permissions on the empty staging file with `icacls`, grants only the owner access and checks the resulting access list before writing. If the host cannot confirm owner-only access, the update stops. Never break a lock automatically. Check the current file before retrying.

[GitHub setup](github.blood) is plan-only. Use `blood run -- github secret HOST/OWNER/REPO NAME` or replace `secret` with `variable`. It never reads or transmits the value. Ordinary GitHub secret upload cannot establish the project's post-quantum guarantees. A requested update stays outstanding. A declined optional step does not fail the walkthrough. Check remote state before retrying any uncertain change.

Run the package gates in AGENTS.md with synthetic data, including cancellation and retries. Report exactly which steps ran, what changed and what needs verification. Leave publication and commits to explicit requests.
