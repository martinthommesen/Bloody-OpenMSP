---
name: guide-setup
description: "Guide a human through setup, migration or cutover steps that need their participation."
---

# Guide setup

Use the pinned package and a disposable database for a local walkthrough. The setup template is reference material. Keep executable project logic in Blood. Do not put real bearer values, signing secrets or customer data in prompts or tracked files.

Identify the steps that require the user and complete the remaining authorized work yourself. Distinguish an explanation, a live walkthrough and a request for a reusable script. Inspect project docs, example configuration and CI variable names. Avoid reading or printing real secret values.

## Plan the steps

For each stage, identify the service, target account or repository, prerequisite, expected result and non-sensitive verification. Verify dashboard paths against current official documentation or the accessible UI. Keep the user informed of meaningful progress and flag irreversible steps before they occur. Reuse decisions the user has supplied.

## Codex walkthrough

Use connected tools when they can do the work within scope. Use the native question tool for choices and non-sensitive confirmations, one dependent stage at a time. Resolve facts and routine choices yourself. Wait for actual answers to material decisions. If no question tool is enabled, continue independent work and identify which step requires input. For sign-in, approval or credential entry, use the host's secure handoff or let the user enter the value directly in the intended service. Never collect secrets in a question, chat, log or screenshot.

Verify each completed step using status or presence checks. Distinguish a completed configuration from an unverified value. Do not repeat an irreversible step after a timeout without checking its state. Continue independent steps and summarize what remains if one is blocked.

## Requested terminal wizard

Use [the Bash template](template.sh) only for a requested script. Replace the example in `run_wizard`, set `TOTAL_STAGES` and tailor the instructions to the verified environment. Pass only verified public URLs to `open_url`. Keep human input in the user's terminal. Pass fixed variable names to `ask` and `ask_secret`. Use hidden entry for secrets. Confirm before an irreversible change and scope persistence to the requested destinations. Never embed real values.

Use `write_env` only for simple values in a private, ignored `.env`. Set `WIZARD_PROJECT_ROOT` to the confirmed absolute Git root or derive it from a verified project-relative script location. The wizard locks the file for each update and checks for outside edits before replacing it. If another writer is active, wait for it to finish and inspect the current file before retrying. Never break a lock automatically. Use the project's established writer for complex formats.

For requested GitHub CI updates, pass the verified `HOST/OWNER/REPO`, then name and value to `set_secret` or `set_var`. Include only required names. Invalid arguments fail immediately. End the wizard with `finish` to report the combined result. Declining an optional update leaves the required setup successful. Interrupted input, unverifiable targets and uncertain writes remain outstanding. Check remote state before retrying a submitted update.

Before delivery, remove generation notes, template instructions, placeholders and unused example code. Keep comments that explain operational constraints.

Check `bash -n`, run ShellCheck when available and exercise the script with synthetic input in an isolated directory with remote operations stubbed. Test cancellation and reruns. Link the script and give the command to run it. Distinguish validation of the script from completion of live setup. Leave publication and commits to explicit requests.
