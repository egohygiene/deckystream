# Desktop installer progress and private diagnostics

The version-bound Desktop bootstrap and retained installer share one small
terminal presentation. Installation still uses the existing guarded engine;
this adds no installer, release publisher, credential store or dependency.

A compact lowercase ASCII wordmark and restrained cyan/violet accents appear in
capable terminals. Every status also has a word label. Redirected output is plain;
`NO_COLOR`, `TERM=dumb` and `--plain` disable colour. There is no animated spinner
or carriage-return flood in saved output.

## Read the actual result

- **Already ready:** that prerequisite was observed compatible; no reinstall was
  needed. **Skip:** that step was not requested or does not apply to app-only repair.
- **Verified:** the complete candidate passed integrity checks. This is not an
  installation, a running stream or a target-device acceptance result.
- **Declined / interrupted:** setup did not finish all requested steps. Follow
  the displayed retry action and keep existing settings, keys and recordings.
- **Installed:** app/plugin installation completed. Configure the destination and
  perform the separate local-media/provider tests before explicitly starting a stream.
- **Setup failed after installation:** the installed app is retained; reopen
  Applications > Multimedia > deckystream Setup and follow the terminal reason.
- **Older installer stopped:** some app/plugin changes may already be applied.
  The bootstrap does not invent a more specific result from an old exit code.

Normal `install.py` automation keeps its existing zero-success / nonzero-failure
behaviour. A matching verified bootstrap can negotiate internal progress result
codes; that reporting option grants no dependency consent or recovery permission.

## Plain and detailed output

Use the exact version/channel/delivery command from the prepared review packet.
For a complete locally prepared preview delivery, presentation flags look like:

```sh
python3 deckystream-install.pyz --delivery /absolute/path/to/delivery \
  --channel preview --plain --no-launch
```

The path above is a maintainer template, not a published download. `--verbose`
adds a few fixed public details; it never enables raw process/configuration logs.
`--inspect` remains one JSON object without a banner, prompts or installation.
The bootstrap preserves terminal stdin for the existing dependency prompt.
Desktop launchers retain errors until Enter; direct CLI automation adds no pause.

## Retained private records

The terminal prints the exact private attempt/log location. Bootstrap downloads,
`progress.json` and `installer-events.jsonl` stay in its existing cache sibling;
direct installer progress uses a separate private cache sibling outside both
legacy/current runtime stores. These records never choose a control namespace,
move recordings or create a second controller.

The event log contains only fixed stage/outcome codes and verified version,
channel and source identifiers. It is mode 0600 under a private attempt directory,
is bounded to 128 events / 64 KiB, and refuses links or existing files. Raw child
stdout/stderr, environment values, destination keys and setup authorization
URLs are not copied into it. The local setup URL can still appear in its own
terminal so it can be opened on the Deck; keep that authorization link private.

A log or receipt failure produces a reporting note. It cannot undo a completed
installation or relabel it as never started. Use the actual terminal outcome and
retained candidate to verify/repair; do not wipe settings to fix missing logging.

## Presentation previews

These are explicitly labelled fixtures, not real installations or release proof:
[plain success](evidence/installer-terminal/plain-success.txt),
[missing Decky](evidence/installer-terminal/plain-missing-decky.txt),
[declined setup](evidence/installer-terminal/plain-declined.txt),
[interrupted setup](evidence/installer-terminal/plain-interrupted.txt) and
[ANSI terminal sample](evidence/installer-terminal/tty-success.ans).

Rendered fixtures are available as ordinary images:
[completed installation](evidence/installer-terminal/tty-success.png) and
[missing Decky](evidence/installer-terminal/missing-decky.png). Their matching
self-contained HTML files sit beside them. They render the checked-in output
with stock fonts; they are not Steam Deck screenshots or installation evidence.

Actual public-command, SteamOS/Flatpak/controller and provider-viewer acceptance
remain separate tests under the final qualification journey.
