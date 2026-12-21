# Inspect or retire old Desktop files

**For ordinary plugin updates or removal, use Decky's plugin controls.**
Keep the existing settings, media and last verified working plugin ZIP.
[Update and recovery](steam-deck.md#updates-and-recovery) covers replacement
and rollback. An old Desktop installer cannot stand in for a plugin backup.

The OBSGod repository has been deleted. Its review packet, runtime TAR and
checksums are unavailable. There is no published Deckystream replacement
runtime yet. You can still **inspect** an installation offline. If you lack a
verified full runtime, leave the old files in place after inspection.

## Inspect without installing anything

Download the [Deckystream source ZIP](https://github.com/egohygiene/deckystream/archive/ea7598a33bf8010ef9e1a21b9240dbbb52bbc7d8.zip)
for [revision `ea7598a`](https://github.com/egohygiene/deckystream/commit/ea7598a33bf8010ef9e1a21b9240dbbb52bbc7d8).
Extract it into an empty private directory. Keep the source and `LICENSE`
together. From the extracted project root in Desktop Mode, as your normal
Deck user, check the four files used by this preview and run the inventory.
For a nonstandard Decky root, set `DECKY_HOME` to its verified location first.

```sh
sha256sum --check - <<'SUMS' && python3 -B steamdeck/uninstall.py --legacy-app-only --dry-run
db0bcb619f653b8154cfc42fb00a20c704269a31bc7c36d0db8a6141fd25647a  steamdeck/bridge.py
dc04cec92435a2978f58b669c56a84e19282fd677665968934d5072f1133d32b  steamdeck/paths.py
21fe01a9114db3fe5b89c817375bb7b35cbc5a1a7460f6f8e0c6219fc44c9e11  steamdeck/product.py
c9dff02a30a164d19905d7f1c179e8a76cf7153b7753ace293e5a742a2233f01  steamdeck/uninstall.py
SUMS
```

The preview lists paths without changing files or contacting OBS or Decky.
Keep the output private. Stop on any mismatch, permission error, ambiguous
store or unexpected path. **Keep `--dry-run` on the source command.** This
source snapshot lacks the packaged observer needed for a real removal.

## Before changing files

Use only a complete, reviewed [Deckystream delivery](installer-delivery.md)
for the exact candidate selected in [#1](https://github.com/egohygiene/deckystream/issues/1).
[Candidate workflow](https://github.com/egohygiene/deckystream/actions/workflows/steam-deck.yml)
artifacts can expire and may require sign-in. If the approved bundle is
missing, stop and wait for a verified delivery. Never substitute an
unverified mirror, an older launcher or the plugin ZIP.

1. Match the reviewed publisher `egohygiene/deckystream`, clean revision,
   version, platform and bootstrap hash against the candidate record.
   Preserve `LICENSE`, `THIRD_PARTY_NOTICES.md` and the source archive.
2. In the complete delivery directory, check all files. For a reviewed
   **preview**, use the matching verified bootstrap in offline verification
   mode. This stages private verification files without launching the
   installer. Continue only if both checks succeed.

   ```sh
   sha256sum --check INSTALLER-SHA256SUMS &&
     python3 deckystream-install.pyz --delivery "$PWD" --channel preview --verify-only
   ```

3. Extract the verified `deckystream-deck_VERSION_linux_amd64.tar.gz` into a
   new private directory. Keep its `manifest.json`, observer and sibling
   modules together. From inside `deckystream-VERSION/`, repeat the preview
   with `python3 -B uninstall.py --legacy-app-only --dry-run` and review
   the inventory again. Do not run `install.py` to inspect files.

The [historical checkpoint](pre-migration-qualified-checkpoint.md) identifies
source `772230a32a8fdb237a58b8a637947b31671ad509` and artifact
`430cc391cb63f080214aacc279e5c04b1092c7a5`. Those identifiers record the
former build only. Matching its version does not establish compatibility.

## Deliberate legacy retirement later

Only from the verified full runtime, after testing the replacement plugin,
stop streaming, recording and replay. Confirm fresh idle and explicitly close
managed OBS through Decky. Keep the prior verified install artifact and
a private backup of settings and media. Confirm the fresh preview still
matches your intended scope. Run the following command only to remove
the listed Desktop files.

```sh
python3 -B uninstall.py --legacy-app-only
```

It prompts for the displayed scope, preserves the Decky plugin, canonical
settings/secrets/state/cache/media, backups, ordinary OBS/shared Flatpaks and other
plugins, and refuses running/unknown managed state. It does not restart OBS or
remove the plugin. No actual retirement is performed during development tests.

## Reset and wipe are separate

Neither is part of ordinary legacy retirement. `--reset` retains the app/plugin
and uses its existing explicit owned-settings scope. `--wipe` first creates a
verified durable private recovery TAR outside removal roots. `--export PATH`
selects a new target in a dedicated private folder. The credential-containing
TAR intentionally survives wipe. Existing/unsafe targets or export failure stop
before the first removal. See the [exact wipe/export commands and recovery
limits](steam-deck.md#private-recovery-export-before-wipe).

Verify the export, stage it in a new private directory,
inspect `RECOVERY.json`, reinstall a separately verified package and recover only
selected owned data while output is stopped. Never extract over HOME or infer an
automatic restore. Keep exports out of public support material and dispose of
the exact archive deliberately when it is no longer needed. Device permissions,
loader lifecycle and real upgrade and restore tests remain open under
[#50](https://github.com/egohygiene/deckystream/issues/50).
