# Decision records

## UI development dependency integration — 2026-12-05

The owner requested merging all open PRs. Accept @decky/ui5's development pin
after current-source typecheck/tests and a byte-identical emitted plugin build
against UI4. Rollup externalizes the UI to host DFL, so this does not ship the
upstream v5 discovery implementation or claim a new supported host floor. This
evidence supersedes the earlier recommendation to leave the pin PR open until
device testing; actual host/controller acceptance remains #19. Integrate source
and require fresh security/functional checks before merging the RC notes last.

## Ordinary administrator authentication for protection — repair, 2026-12-05

Use public app slug/ID checks plus GitHub ruleset actor validation, not
`/user/installations`, for the owner-run helper. The reported normal gh OAuth
login has repository admin access but cannot use App-user installation APIs.
Do not require an App token or organization administration scope to compensate.
Keep the owner-selected administrator/Codex/Dependabot bypass set and explicit
extra-app selection unchanged. Server acceptance and exact readback prove the
saved policy; they do not prove an app's selected-repository installation or
grant write access. Existing differing rules, partial/mismatched responses and
uncertain writes still refuse without replacement, actor removal or retry.

## Installer presentation integration — proposal, 2026-12-04

Keep the existing installer and release reader as the operation/trust boundary;
the new shared stdlib helper owns presentation only. Fixed public stage events
enter a bounded private log; child output and authorization-bearing setup links
are not copied there. Machine inspection stays JSON-only and redirected output
stays plain. Default public exit codes remain compatible; only matching verified
bootstrap/runtime code opts into an internal result protocol for declined,
interrupted or installed-with-setup-failure outcomes.

A receipt, terminal output or renderer-finalization failure cannot change a
completed installation's classification or trigger rollback. An installed app
with a failed setup launch remains installed and receives an actionable next
step. These choices preserve explicit consent, output state, private data and
legacy recovery; they do not authorize a stream, release or deployment.

## Version and installer source defaults — proposal, 2026-12-04

Use a single plain SemVer VERSION (first proposed public test version
1.0.0-rc.1); derive v-prefixed tags and preview/stable channel. Npm manifests are
checked generated mirrors, not independent version authorities. Real package
commands reject mismatched versions. Keep source-build dev behavior and old
receipt/comparison fixtures honest. Canonical candidate audit mode must verify
the source VERSION instead of weakening historical snapshot checks.

Prepare reviewable release/version/changelog automation and manually invoked,
nonpublishing-by-default delivery. Ordinary feature/main merges cannot publish
stable or deploy. RC publication and later stable remain separately authorized
operations against qualified exact source and actual approval/device facts.
Stable assets are rebuilt with their own embedded version, never renamed RCs.

For #28, use a small stdlib presentation helper around the existing installer:
fixed stages/outcomes, restrained TTY-only colour, plain/NO_COLOR support and
bounded allowlisted private logs. Preserve stdin, explicit dependency consent,
leases/recovery and machine-readable inspect output. A failed receipt or log
write must not change the real installation outcome. These are reviewable
implementation choices; no actual release or deployment is approved here.


## Owner-requested preparation closure — 2026-12-04

The owner said, "as long as they are in repo standalone too then that's fine"
and requested closing both scopes and starting the next two. Merge the reviewed
maintenance and brand-preparation drafts, preserve standalone artwork and close
their bounded preparation issues against evidence. Continue #27 and #28 as draft
PRs. This accepts continuing with the prepared packet; it supplies no additional
legal rights, final asset-adoption, publisher or release facts. Keep those actual
approval records honest and their remaining production decisions under #1/#18.


## Selected brand review proposal — 2026-12-01

The settled deckystream name, egohygiene repository and 01/aurora direction are
retained. #32 proposes retaining MIT for code and offering MIT for original
project artwork, with preserved notices and generated-hero provenance. It does
not establish exclusive ownership, copyright eligibility, third-party rights or
trademark clearance. Actual rights and owner approvals remain proposed/null
until the owner's recorded review. CC0 or CC BY for original artwork are
alternatives described in the review packet; none is silently selected.

Retain the immutable optional Identity source pin already in the consumer lock
for this bounded source-preview scope. The published v1.0.0 validator rejects
this consumer's nullable guidance, while the exact retained source validator
accepts it. Do not pretend that source pin is a release, wait indefinitely for
an anticipated release, or change Identity from this repository. The local
draft exporter verifies source consistency, not official production adoption.
See [the source/rights/Identity review packet](docs/migration-brand-packet.md)
for the exact inspection, proposed publisher boundary and real remaining facts.

## Professional v1 maintenance proposal — 2026-12-01

The owner requested #34 and #32 first, as separate draft PRs for review. Routine
implementation choices are delegated; policy application, rights approval and
publication are not inferred from that delegation. Proposed maintenance defaults:
weekly grouped minor/patch updates, separate majors and event-driven security
updates, no auto-merge, and explicit administrator/verified-app bypass in the
existing main policy plus an optional release-tag policy. Protect existing v*
tags from updates/deletion while allowing a future publisher to create new tags.
Do not grant every bot or ordinary workflow token blanket bypass.

Integrate the reviewed React-types and Rollup patch PR heads in the #34 draft.
Defer @decky/ui 5 to #29's actual Steam/Decky host compatibility review: upstream
drops webpack Steam support, and this plugin consumes the host-provided DFL
runtime. A typecheck cannot establish that host compatibility. See the exact
[dependency assessment](docs/dependency-review.md) and
[policy review instructions](docs/main-branch-protection.md). These choices are
reviewable proposals, not an accepted new ADR or proof of live rule enforcement.

## Primary product naming — owner instruction, 2026-11-22

The owner requested replacing active `obsgod` naming with lowercase
`deckystream`, including the actual CLI/plugin/package surfaces, and simplifying
the README around the selected aurora kit. This accepts the primary naming
transition and supersedes the earlier decision to freeze those installed names.
The repository is already `egohygiene/deckystream`; the Go module follows it.

[The implementation contract](docs/product-naming.md) preserves old owned
stores and their lock inode, explicit environment aliases and historical source
facts. It does not silently copy keys, move recordings, start a broadcast or
permit two controllers. An old active managed OBS profile can be observed,
explicitly stopped and closed before the new profile is prepared. Ambiguous or
unsafe old/new layouts require repair instead of guessed ownership.

This naming instruction does not accept every part of the proposed identity ADR,
choose artwork licenses, qualify a Steam Deck or authorize release/deployment.
Keep the selected visual source and original provenance/rights records intact.

## One-command Desktop installation — 2026-11-23

Final-source qualification exposed reachable GO-2026-6278 in the existing
Gorilla WebSocket dependency. Use the upstream-reviewed fixed pseudo-version,
not a scanner dismissal. Its indirect x/net must also meet the official current
fixed floor (v0.62.0), raising the source module's Go minimum to 1.26.0 while
retaining the supported compiler pin 1.27.4. Preserve all runtime/CLI/protocol
compatibility and requalify actual compiled artifacts after integration.

The owner requested a one-command route outside the Decky Store and authorized
continuing issues #17–#19 after dismissing the three scoped test CodeQL findings.
Use a complete source/version-bound standard-library Python zipapp and the
existing fixed-publisher release reader, safe unpacker and guarded installer.
The paired runtime includes the matching standard plugin and retained Desktop
recovery files. Direct Decky installation remains the standard plugin ZIP path.
This does not authorize a new Decky API, root-filesystem changes, a silent
dependency install, OAuth, publication or deployment. Missing dependencies need
an explicit terminal decision or an existing authenticated Install action.

Prepare deterministic delivery assets, source/notices, exact hashes and an
unsigned review packet before requesting concrete publication approval. Stable
excludes previews; a version assertion must match the bootstrap's own version.
Local candidate verification precedes publication; the actual anonymous public
command must be tested after separately approved assets exist. Device/provider
acceptance and rights remain in #1, independent auth research in #8.

## Destination and owner entrypoint follow-through

On 2026-11-22, after the assistant recommended `egohygiene/deckystream` over
`incomprisllc/deckystream`, the owner instructed "ok lets do it". Use the former
as the working destination for the concrete owner-run command. Actual creation
remains an explicit command action with verified authority; the current cloud
connection's 403 on organization membership does not prove authority absent or
establish it. Preserve the existing repository and injected authentication.

Make the command usable from a terminal without requiring manual source/history
assembly: bootstrap an exact immutable source revision into a new retained
private directory, refresh the bounded public export and call the existing
guarded snapshot tool. Forward `--apply` only when explicitly supplied. Default
preparation, a source clone or a rendered plan does not publish the new repo.
The original checkout, old GitHub repository, releases and user installation
remain outside the entrypoint's removal scope.

This instruction selects the working destination and continuation, not an
artwork license, production approval, an unpublished Identity release, a target
test pass or the later destructive retirement. Record those actual facts when
provided or observed.

This practical Ego Hygiene documentation bootstrap records current choices and
separates them from owner decisions still pending. It does not claim compliance
with every evolving framework document or start a standards migration.

| Record | Status | Scope |
| --- | --- | --- |
| [0001: managed local control](docs/decisions/0001-managed-local-control.md) | Existing behavior, documented | Isolated graphical OBS, confirmed state and capture privacy |
| [0002: product identity](docs/decisions/0002-product-identity.md) | Operational name/repository accepted; artwork rights and production adoption proposed | Actual `egohygiene/deckystream`, primary naming and explicit legacy compatibility |
| [0003: core and creator](docs/decisions/0003-core-and-creator-boundary.md) | Existing separation documented; companion repository proposed | Provider-neutral core, optional orchestration |

“Existing behavior, documented” records source; it is not a new owner approval
or qualification receipt. “Accepted” needs a recorded owner/applicable authority
decision. “Proposed” remains proposed until that decision is recorded. Independent
preparation can proceed under current authorization without settling an open choice.

Record changes to durable external contracts, ownership/dependency direction,
privacy/safety, destructive recovery or support claims. Explain context, choice,
relevant alternatives, consequences and evidence. Routine fixes need no ceremonial
ADR. Update [architecture](ARCHITECTURE.md), [vocabulary](ONTOLOGY.md), feature
docs and continuity when inaccurate. Code/merge alone cannot accept a proposal.

## Runtime ownership and shutdown (#96–#100)

The owner authorized these bounded correctness repairs and the existing PR
merges. Capture changes now recheck current managed ownership/output under the
shared control lease; microphone scene policy derives from saved mixer intent.

Native qualification exposed the ten-second local test's existing long lease.
That initiating command retains recording ownership and drives the same guarded
capture helper while it waits; detached observers still yield. Short-lived tick
connections preserve the finalizer's connection at timer expiry. Fresh managed
ownership gates final/deferred Stop. This avoids releasing the lease and later
stopping a replacement recording, without weakening the native fixture.

Canonical raw recording flags prevent generated defaults from authorizing
output changes. A lost SDK response boundary invalidates the owned API
connection, including through workflow wrappers, without retrying mutations.

The supported loader's five-second termination deadline requires a four-second
best-effort adapter drain rather than serial long waits. Commands use registered
permission and kernel parent-death protection in a fresh helper, avoiding unsafe
`preexec_fn` in the threaded loader. Frozen Decky uses validated system Python
instead of its `PluginLoader` executable. Independently leased dependency workers
retain their recovery policy. Ordinary OBS is not killed as a command child;
unknown output remains unknown. See the [runtime contract](docs/runtime-correctness.md)
for limits and the actual-device gate. These source choices do not accept any
previously proposed product/identity ADR or authorize publication/migration.

## Cleanup and recovery (#101–#102)

The owner authorized the next cleanup/recovery batch after runtime completion.
Keep coordination lock inodes and minimal namespaces through deletion, rather
than creating multiple generations of one logical lease. Retained helpers use
protected ancestry and preview/held-identity checks; obsolete-app retirement
preserves the independently installed Decky plugin and shared stores.

The loaded plugin is the primary update identity. Optional Desktop versions do
not require repairing a pair. Legacy dependency recovery reuses the candidate's
verified native policy; unsafe historical installers cannot bypass it. Deliberate
replacement binds exact target/current versions, and automatic rollback needs
the verified preimage version rather than any older Desktop archive. See
[the contract](docs/cleanup-recovery.md). These choices do not authorize a new
publisher, release, transfer, deployment, paid resource or another-repository
change, and do not accept a proposed identity/companion ADR.

## Bounded settings and complete readback (#103)

The owner authorized the next bounded audit batch. Capture-mode edits use a
short Go mutation context, its existing separate status observation, and a
Python operation budget that includes preflight, spawn, cleanup and readback
under the UI timer. Backend ownership survives caller disconnect; an unreaped
command remains pending rather than becoming a completed failure with late
execution authority. Start/Stop, microphone leases and generic API behavior
retain their separate semantics.

Configuration readiness requires mandatory fields and consistent gates instead
of synthesized permission. Preserve Go's settings version in the public
projection and share plain Go-produced/malformed JSON test data across clients.
Documented legacy dimensions and presence-only nested connection observations
remain supported. There is no schema generator or new validation dependency.
Read [the contract](docs/settings-boundary.md). These repairs do not accept a
proposed identity/companion ADR or authorize publication/migration/spending.

## Selected aurora source preview (#80–#81)

The selected source preview now uses lowercase `deckystream` metadata and the
01 / aurora local artwork profile. This implements the owner's direction, not
an acceptance of the proposed organization/repository migration or a final
artwork rights/license grant. The vector mark and recorded generated raster
master remain distinct. Compact decorative gradients are bundled locally;
observed state retains its own label/badge and authorization semantics. The
current-source install path is the standard Decky ZIP with consented first-run
dependency setup and native destination entry; Desktop Setup/app remain optional.
Historical install downloads keep their exact source/checksums. Read
[selected aurora](docs/selected-aurora.md) for source/export and remaining gates.

## Native destination setup (#79)

Owner-authorized manual-key setup now uses the normal Decky panel and existing
Go configuration writer. Destination guides remain presentation only; the
actual server and private key binding determine the saved destination. Sparse
edits merge under the shared control lock so unedited advanced state is retained.
There is one canonical XDG credential store, no frontend secret readback, and no
provider OAuth or account API dependency. A changed server or explicitly changed
account/event requires a new key. Saving requires confirmed closed/idle managed
OBS; closing an idle instance is a separate explicit confirmation. This preserves
offline operation, legacy configuration and explicit broadcast authorization.
See [the contract and user journey](docs/native-configuration.md); implementation
and local evidence do not establish actual controller/provider acceptance.

## Primary build and constrained local qualification (#104)

The owner authorized this bounded next batch after merging #109/#110. The
maintained candidate must execute the documented primary builder, not infer its
health from a compatibility builder sharing helpers. Both full primary outputs
are independently inspected and compared, then their actual ZIP feeds existing
checks. Root ACT setup drops to the non-root checkout owner for primary work;
private build paths and the existing Docker socket group are explicit.

The opt-in constrained local profile measures real host/daemon capacity and
uses a fresh serial matrix session. Known resource shortfalls stop before
workflow execution. Separate private root/owner compiler caches avoid ownership
repair; only their post-consumer contents can be cleaned, with exact receipts.
Module caches, artifacts, evidence and existing presets remain intact. Failed or
interrupted attempts retain their own outcome instead of inheriting a later
pass. See [local CI](docs/local-ci.md). No product permission, proposed ADR,
release/publisher, deployment, migration or spending decision is changed.

## Explicit wipe recovery (#82-C4)

The source audit demonstrated that explicit wipe could delete settings and
rollback copies without first preserving the required recoverable export.
The owner-authorized repair creates a bounded, durable private TAR before any
plugin/data removal. Its sibling XDG data namespace intentionally survives wipe;
plan/result state that it may contain credentials. It is filesystem-private,
not encrypted, and is excluded from public support material. Copy, verification,
publication or sync failure cannot authorize removal. Existing coordination and
path identities stay authoritative; normal/reset/legacy scopes remain distinct.
This records implementation, not a device/restore/rights acceptance or a new ADR
approval. Manual recovery and separately verified reinstallation remain explicit.

## Owner sequence update 2026-11-22

The owner authorized implementing and normally merging OSS polish #117, then
preparing the selected branding and fresh-repository migration before the next
manual test. Device access is unavailable until later. This supersedes the old
active requirement to complete #86 before moving the source; it does not pass
any device, provider, lifecycle, CI, rights or adoption criterion.

The current sequence is #117 → branding/migration preparation → the owner's
concrete command for the selected `OWNER/deckystream` → one carried-forward
finalization/test checklist → local and Steam Deck fixes → concrete release
decision → old repository retirement. Keep #89 separate. Retain the original
criteria and dependencies as history with this amendment and actual new links,
not as silently completed or deleted work. No exact organization was selected
in that request: `egohygiene` and `incomprisllc` remain alternatives until answered.

The user wants a fresh Git history. Use an explicit tracked-source snapshot,
preserving source attribution, notices, the memorial and portable tracker data;
do not delete `.git` in the working checkout. Initial migration is not a product
release or deployment. Existing installed identities and safe update trust must
not change through a broad text replacement. Prepare the actual transition and
test the destination-specific source before making supported release claims.

The owner proposed deleting `szmyty/obsgod` after the finished new release and a
copy in `szmyty/archive`. That is a later destructive retirement, not part of
the creation command. A source snapshot without Git metadata does not preserve
old GitHub releases, artifact branches, tracker discussions or their URLs.
Identify those dependencies and preserve recovery evidence before retirement;
recommend read-only archival if public legacy links still depend on the source.

## OBSGod retirement and download policy — 2026-12-21

The owner replaced the intermediate archive repository with a verified
private backup and deleted the old GitHub repositories. The old publisher,
release links and module path are retired. Keep the original identifiers in
[historical records](docs/history/README.md). Do not repoint old binary URLs
at new builds or use a private backup as a distribution channel.

Only `egohygiene/deckystream` supplies current packages and update metadata.
The [read-only inspection path](docs/legacy-cleanup-kit.md) uses pinned
Deckystream source. Without a verified full runtime, preserve existing files.
This changes no local data aliases, control locks or release approvals.
