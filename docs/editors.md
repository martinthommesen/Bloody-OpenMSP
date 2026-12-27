# Edit and debug OpenMSP

Start your editor from the [shell you used for setup](development.md). It needs the same Blood, Clang and OpenSSL paths as the terminal. On Windows that includes the x64 developer environment. Open the checkout root for the application. For work on skills, open [`.agents/skills`](../.agents/skills/) as a separate package. Launch workspace tasks from the application root.

## Run the checks in VS Code

In the configured Bash or PowerShell terminal, run this command from the checkout root. On macOS, install the `code` shell command from the Command Palette first.

```sh
code OpenMSP.code-workspace
```

The first VS Code process can [supply its environment to later windows](https://code.visualstudio.com/docs/configure/command-line). If a task selects a different compiler from your terminal, save your work, quit VS Code and launch it from the configured shell.

Choose **Terminal → Run Build Task** in the [OpenMSP workspace](../OpenMSP.code-workspace). Each task starts Blood directly from the checkout root. No task runs automatically. You can also use the [equivalent terminal commands](development.md#build-and-test) in any editor.

| Task | When to run it |
| --- | --- |
| Check this computer | After installing tools or changing system libraries. Exercises native TLS, clocks, storage and release checks. |
| Check the application | After an application change. Includes the state models, the full suite, a development build and a [store exercise](development.md#verify-the-local-binary). |
| Check contributor tools and guides | After editing a skill, a link or a guide. |
| Run all checks | Before submission. Runs the application and contributor packages in order. |

Read the first failing command in the task terminal. Retry it in the directory shown in brackets. A task builds the same files as the terminal command, so finish one build before starting another. On Windows stop a running development binary before replacing it.

## Run tests for the file you’re editing

Save the Blood file. Choose **Terminal → Run Task** and select **Run tests for active Blood file**. Try the [order model](../tests/state/orders/decision.blood) and then the [editor task check](../.agents/skills/tests/editor.blood). Both should pass. In any editor, run the same checks from the checkout root in Bash or PowerShell.

```sh
blood run .agents/skills/check.blood -- file tests/state/orders/decision.blood
blood run .agents/skills/check.blood -- file .agents/skills/tests/editor.blood
```

Use a checkout-relative path. The [runner](../.agents/skills/check.blood) starts Blood in the package that owns the file so tests can read their fixtures. The file task runs `blood test` with automatic engine selection. It leaves dependency fetching to the [initial setup](development.md#build-and-test).

Check which tests ran. A source file can select tests that call it. If Blood refuses a large selection, [pick a related test file](development.md#choose-tests-while-editing). Run the full checks before submission.

## Add language support

The [pinned Blood source](https://github.com/anomalyco/blood/tree/v0.0.23/editors) contains these optional editor integrations. The installation paths in the upstream instructions are relative to a separate checkout of **Blood** at `v0.0.23`.

| Editor | What to install |
| --- | --- |
| VS Code, VSCodium, Cursor, Windsurf | The [TextMate extension](https://github.com/anomalyco/blood/blob/v0.0.23/editors/textmate/README.md#install) adds highlighting, comments and indentation. It does not start the language server. The build tasks work without the extension. |
| Neovim 0.11+ | The [filetype plugin, parser and language server configuration](https://github.com/anomalyco/blood/blob/v0.0.23/editors/nvim/README.md) enable highlighting and navigation. |
| Zed | Use **Install Dev Extension** with [the Zed directory](https://github.com/anomalyco/blood/tree/v0.0.23/editors/zed) for highlighting and an outline. |
| Sublime Text | Copy the [syntax file](https://github.com/anomalyco/blood/blob/v0.0.23/editors/sublime/README.md#install) to the user package directory. |

## Find a definition or caller

Configure your editor to start `blood lsp` over standard input and output. Set its root to the directory with the nearest `package.blood`. Try **Go to Definition** on `field` in [billing_context](../workspace/finance.blood). It should take you to [the document helper](../kernel/document.blood). The same function declares `needs { WorkspaceQueries }`. Follow the [session query layer](../workspace/commands.blood) to see which actor can read a bill. The first request can take time while the compiler loads the package.

Blood 0.0.23 supports diagnostics, folding, symbols, definition lookup and hover. Some local variables have no hover result. It has no completion, rename, formatting or find-references request. To inspect a signature or trace calls from the application root, run these commands.

```sh
blood map --outline --sig workspace/finance.blood
blood show --sig openmsp.billing_context
blood show --callers openmsp.billing_context
```

For a larger change, [trace a request](commands.md) from its public command through authorization, execution and replay.

## Debug a failing test

Rerun the command Blood prints on failure, in the same package and with the same engine. Preserve the seed or tape for generated failures. Use [the proof guides](verification.md) to find a related state model. Work with disposable data and keep credentials and private records out of logs.

For Linux or Apple Silicon, see [Blood’s CodeLLDB setup and limitations](https://github.com/anomalyco/blood/blob/v0.0.23/editors/textmate/README.md#debug-a-program). Use a development build with `--symbols`. The upstream guide reports limited variable display and no source-line debugging on Windows. A temporary `dbg` call on a synthetic value with `std.Show` can help in a development build. Remove it before committing.
