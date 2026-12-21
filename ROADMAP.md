# Product roadmap

Current professional v1 journey under [#1](https://github.com/egohygiene/deckystream/issues/1):

#42/#43 are merged. The owner-run main/tag protection helper is receiving a
bounded OAuth compatibility repair: ordinary gh admin authentication must not
depend on App-user installation APIs. Actual live protection readback remains
an explicit #1 operation, separate from preparing or merging that repair.

1. **#34 maintenance/protections, then #32 branding/licensing:** separate draft
   PRs with concrete defaults and alternatives for owner review. Live protection
   application and artwork rights/adoption approval remain distinct actions.
2. **#27 release/version/changelog foundations and #28 installer presentation:**
   preserve the existing #17 one-command installer and #18 verified delivery.
3. **#29 controller/UI polish and #30 recovery/edge cases:** include the deferred
   @decky/ui major's actual host compatibility decision before candidate freeze.
4. **#31 branded documentation/site preparation and #33 repository final pass.**
5. **#19 exact-candidate qualification, approved public RC and public-download
   verification under #18**, then the shared real Steam Deck/provider test/fix
   session. Local preparation and hosted artifacts are not public availability.
6. Qualify rebuilt stable bytes, review the exact assets/rights/evidence before
   publication, record adoption, and reconcile #1 last.

This order is prioritization, not new hard dependencies between unrelated work.
The owner subsequently requested merging/closing the first two preparation
scopes and implementing #27/#28 as separate drafts. Final artwork/publication
facts remain explicit under #1; no new release or deployment is implied. Independent auth research #8 is outside the
manual-key v1 critical path. The older journey below preserves original criteria.
The [delivery guide](docs/installer-delivery.md) separates local preparation,
CI artifacts and real public installation. No old criterion is pre-passed.

The owner has now approved primary naming **deckystream** across the CLI, module,
plugin and package surfaces. [PR #16](https://github.com/egohygiene/deckystream/pull/16)
qualifies that transition and README refresh before the shared device session.
Read [the naming contract](docs/product-naming.md) for legacy data/control safety.
This amends earlier frozen-primary-name guidance without changing original
acceptance dependencies, artwork rights or release gates.

Current destination: **egohygiene/deckystream** (`main`). The first snapshot
push is verified at `38464de765e913ca977f7e4cdae16dec0884d24b`.
[Finalization #1](https://github.com/egohygiene/deckystream/issues/1) carries the
remaining qualification, manual testing and release work;
[auth research #8](https://github.com/egohygiene/deckystream/issues/8) remains
independent. Historical issue numbers below refer to `szmyty/obsgod` and retain
their original criteria/dependencies. Migration alone passes no product tests.

The owner has retired OBSGod. Its download URLs are offline. Use the
[cleanup guide](docs/legacy-cleanup-kit.md) for recovery. All sequences
and original ticket links below describe the historical project.

## Active journey: polish, prepare, migrate, then test

The owner changed the order on 2026-11-22. [The decision](DECISIONS.md#owner-sequence-update-2026-11-22)
supersedes the older test-before-move instructions below; original acceptance
criteria and their unmet results remain preserved.

1. **#117 — OSS polish:** readable README routes, documentation map, clear
   current/historical guides, contributor entry points and useful issue intake.
2. **Branding and #87 preparation:** keep selected 01 / aurora, verify the actual
   released Identity contract and adoption facts, choose the exact repository,
   and prepare the complete source/trust/history packet plus owner-run command.
3. **Fresh repository:** the owner runs the reviewed command for the exact
   destination, with default `main`. No automatic release/deployment or old-repo
   deletion. Consolidate the unfinished acceptance into one real linked checklist.
4. **Finalization/test loop:** finish available #85 local evidence, #86 Deck
   tests and #79/#82/#83 observations, then actual destination #95/#88 services,
   clean installation, recovery and adoption evidence. Fix defects and repeat
   affected checks on the exact final candidate. Unavailable hosted CI stays
   separate; local results are useful evidence, not hosted service passes.
5. **Release and retirement:** prepare/approve the exact v1 tag/assets/notes,
   publish only at that step, then preserve old recovery/history before any
   retirement. Reconcile #46 last. **#89 remains separate** optional login research.

Manual testing no longer blocks migration preparation or source creation. Exact
destination, source/rights facts and safe update identity still need concrete
handling. A polished repository is not proof of a working Deck broadcast.

## Current test-ready implementation

Implementation #113 → #114 and handoff #115 are merged. The six bounded source
issues #76, #77, #78, #80, #81 and #84 closed against their
[47-clause evidence](docs/evidence/bounded-source-closure-20261120.md). All 230
original criteria/dependencies and 111 current clauses remain preserved; this
source acceptance does not pass actual device, rights or adoption requirements.

The compatible test candidate is still exact source `772230a`, with the
[immutable 430cc391 build/evidence packet](https://github.com/szmyty/obsgod/tree/430cc391cb63f080214aacc279e5c04b1092c7a5).
Its 70 passed/two unavailable command checks, three native Linux OBS harnesses
and ten browser flows are pinned to that source, not later merge or document
revisions. The [current readiness page](docs/pretest-readiness.md) records the
fresh automation refusal and remaining owner facts.

## Before manual testing

- **Prepared:** current build/checksums/rollback, source and rights inventory,
  scoped cleanup helper, current entry links, source-acceptance reconciliation,
  [step-by-step booklet](docs/testing-booklet.md), [printable PDF](docs/testing-booklet.pdf)
  and detailed regression/evidence references.
- **#85 remains gated:** a fresh `a2137bf` matrix attempt exited 3 before runner
  allocation, short 4,420,960,428 root/Docker bytes; six jobs and the probe are
  unrun. Hosted main had seven zero-step billing failures plus one skip. Use
  adequate free capacity and actual service access to finish required evidence;
  do not prune preserved work, spend or turn unavailable checks into passes.
- **#87/#88 owner facts can proceed in parallel:** exact `OWNER/deckystream`,
  administrator/creation/retirement authority, publisher/contact, artwork
  rights/license, signing/unsigned policy and site destinations. These choices
  do not prevent local manual-key testing on the current compatible installation.

The available pre-test preparation is complete; external execution and owner
facts above remain explicit. Missing CI does not become a new dependency that
prevents gathering the separate #86 manual evidence.

## Our testing session

**#86 is the next hands-on phase.** Follow the booklet one page at a time:
inspection → compatible update/setup → playable local video and audio → private
configuration and observed status → game-only/idle privacy → microphone/headsets
→ explicitly chosen provider/viewer test → later session/update/recovery/removal.
The session supplies the remaining **#79**, **#82-C1** and **#83** observations.
Actual outcomes are unrun until reported. Stop dependent steps after a failure,
repair the demonstrated defect, build a new exact candidate and repeat affected
cases. Keep ordinary OBS, shared dependencies, keys and existing media safe.

## After current-install acceptance

1. **#87 — Approved migration.** Resolve the exact destination and authority,
   prepare its source/trust/ID transition and refreshed retirement history,
   obtain the required approval, then perform the move and controlled cleanup.
2. **#95/#88 — Destination and new installation.** Verify actual Graph setting,
   Go/npm manifest ingestion and dependency-review execution on a real PR at
   that destination; download and test its canonical clean installation. Keep
   account billing, platform, review and independent-adoption evidence separate.
3. **#88/#46 — v1 and final closure.** Bind final source, version/changelog,
   artifacts, rights, responsible publishers and remaining checks. Obtain precise
   release/deployment approval, publish only after those gates, and reconcile
   parent #46 last. A source merge never closes missing original acceptance.

**#89 stays separate:** provider login/QR research is prepared for owner design
discussion. No OAuth code, app registration, broker or shared secret is added
automatically; the current manual-key stream does not wait for optional login.

## Earlier aurora review candidate

#112 merged normally at **069db4a**. Draft [#113](https://github.com/szmyty/obsgod/pull/113)
implements selected 01 / aurora assets, lowercase presentation, local native
branding with separate observed state, README/site integration and bounded setup
documentation repairs. Clean source **af7a20f** has67 passed command predicates;
the fullACT matrix remains unavailable and all6 jobs unrun. Hosted af7 jobs
executed0steps due15 billing refusals/1expected skip. No current-source platform,
provider, rights, review or adoption gate is waived.

Read the [qualified source, results and limitations](docs/aurora-integration-checkpoint.md) and
[immutable review download/owner packet](docs/aurora-owner-packet.md). All18 published review files
were downloaded and hash-verified; no release/deployment/migration occurred.
Next: review #113, complete #85 on a capable free machine, run #86 actual Deck
cases/fix loop, then approved #87 migration and #88 new-install/v1 packet with
#95 dependency graph/real PR comparison. #89 authentication stays research-only.
All230 original criteria/dependencies and104 bounded current criteria remain.
Later notes/evidence commits are not the qualified af7 package revision.

## Earlier checkpoints

## Aurora/native-panel batch #80/#81

#111 merged normally into `master` at **699fac3** and bounded #104 closed with
six criterion mappings. The owner authorized #80/#81 next, retaining selected
01 / aurora and all 230 original criteria/dependencies. Read the
[work checkpoint](docs/aurora-ui-checkpoint.md). Draft #112's functional UI
source **3943f3c** has static review only; all new repository executions remain
unrun. Selected production art/logo/lowercase exports are still pending. Machine testing is planned after
source integration, followed by actual Steam Deck validation; both stay unrun
until executed. The current Cloud executor is unavailable, so remote drafts must
not claim new build, render, browser or device passes. Hosted billing and the
full ACT capacity gate remain separate. No release/deployment/migration.

## Earlier primary-build and local resource review checkpoint

The owner authorized merging the completed drafts and proceeding. **#109** and
**#110** merged in order into actual `master`, now **cdcc668**. Their source
and criterion evidence remain revision-bound; merge alone closes no acceptance.
Independent literal-criterion reconciliation closed #101(7), #102(8), #103(6),
with target/hosted gates retained. **#104** is implemented in draft
[#111](https://github.com/szmyty/obsgod/pull/111). Exact source **0c79846** has
six locally supported criteria: complete primary builds twice, actual package
checks, constrained preflight/private cache policy and61 passing standalone
command-check predicates. Read the [checkpoint, proof and limits](docs/primary-ci-checkpoint.md).
The actual supported matrix correctly refuses insufficient root capacity; all
six ACT jobs remain unrun. Latest measured next action is at least4.6GiB more
root/Docker space, or an adequate free workspace; this is not a full matrix pass.
Source, artifacts, modules, presets, every required test and all230 original
criteria/dependencies are preserved. Next source work is selected artwork/UI
#80/#81; final #85/#86 remains separate. No release, deployment, migration or
paid execution occurred. Earlier draft-state sections below are historical.

## Earlier settings boundary draft checkpoint

Bounded **#103** is implemented in draft [#110](https://github.com/szmyty/obsgod/pull/110),
stacked on unmerged #109. Exact clean source **4eac7a4** passed all six local ACT
jobs, six real packaged settings scenarios and 106 shared contract cases, with
all six original criteria mapped. Read the [reviewed checkpoint and limits](docs/settings-boundary-checkpoint.md).
The completed-run report preserves three failed attempts; the interrupted provisional
run remains separately unverifiable. Issues/drafts remain open for review.
Selected artwork/UI/docs, #104 and final #85 preparation remain separate; all230
original criteria/dependencies and actual Deck/hosted gates remain intact.

## Cleanup/recovery draft checkpoint

The next authorized batch **#101/#102** is implemented in draft
[#109](https://github.com/szmyty/obsgod/pull/109) and locally qualified at exact
clean source **aa323f0**: all six ACT jobs, packaged transport/upgrades/removal,
native/browser/process checks and 15 criterion mappings. Read the
[reviewed evidence and limits](docs/cleanup-recovery-checkpoint.md). Both issues
remain open for review. Actual supported-loader/device/provider/hosted evidence
stays explicit; no release, deployment or migration occurred. That earlier checkpoint preceded settings #103 above;
remaining artwork/UI/resource/final-candidate work is separate.

## Runtime correctness completed; remaining audit stages separate

The authorized **#96–#100** source is merged through #106/#107. The
[criterion-level qualification](docs/runtime-correctness-checkpoint.md) records
exact source **9038e23**, all six local ACT passes, primary plugin/official CLI
comparison, native/browser/process evidence and the repaired first native
qualification failure. Missing device/provider/hosted/rights/adoption evidence
remains explicit; this intermediate checkpoint does not close parent #46 or #85.

The owner approved implementing **#96–#100** and merging the open PR stack.
[Runtime contracts](docs/runtime-correctness.md) cover effective microphone
policy, fresh capture ownership, strict recording observations, poisoned
connection disposal and bounded backend teardown. Other audit stages #101–#104
and existing artwork/UI work remain separate. The source and final qualification
record must identify the exact merged revision; older receipts are historical.

## Original proposed audit checkpoint

The owner requested a repository-wide audit at current source 12ef52f, then a
sync before implementation. [#84](https://github.com/szmyty/obsgod/issues/84)
and [the audit report](audits/final-audit-2026-11-14.md) now collect concrete
runtime/lifecycle fixes #96–#104 and refinements to existing #80–#85.
The audit changed planning records, not product code or artwork.

Proposed order: runtime/output/process correctness; cleanup and actual update
channel; async settings contracts; selected aurora/compact controller UI/current
docs; bounded refactors and primary-build CI; then #85's exact-source candidate
and #86's owner Deck test/fix loop. Hardware is unavailable now and remains an
explicit later test gate. Priority guidance does not replace original dependencies.

Migration #87 now links [#95](https://github.com/szmyty/obsgod/issues/95): verify/
enable dependency graph and real dependency review at the actual new public
destination, with billing tracked separately, then carry proof into #88. Actual
migration, publication and provider OAuth remain outside this planning pass.

## Current implementation and migration scope

The owner locked **01 / aurora** and selected future repository name
**deckystream**. The current [implementation roadmap](docs/implementation-roadmap.md)
is parent [#46](https://github.com/szmyty/obsgod/issues/46):
[#76–#85, implementation and a test-ready build](https://github.com/szmyty/obsgod/milestone/4),
then [#86–#88, Deck validation and migration](https://github.com/szmyty/obsgod/milestone/5).

Implement normal Decky packaging, recoverable in-plugin dependency setup, private
manual-key configuration, safe state/lifecycle integration and the selected
branding/UI under current **szmyty/obsgod** first. Reuse existing #73/#74/#75
work. Audit, qualify the final source and give the owner numbered Deck tests;
fix reported bugs before the actual move, then retest the new installation.

[#89](https://github.com/szmyty/obsgod/issues/89) separately researches Twitch/Kick
OAuth and phone/QR login. Discuss that design before authentication coding; it
does not block manual-key streaming. The companion remains deferred. All 230
original criteria/dependencies are preserved; earlier source receipts do not
qualify new implementation, artwork, hardware or publication.

## Historical qualified follow-up and remaining acceptance

The owner authorized merging the prepared audit and progressing the remaining
issues. #67 and follow-up source #69/#70/#71 are merged; #72 contains the final
research/evidence follow-up. Default remains `master`; exact source/merge
revisions are in the [fresh qualification record](audits/qualification-4699235.md)
and GitHub. No branch protection was changed or bypassed.

Exact source 4699235 passed both complete local ACT sequences and fresh
supplemental checks. #68 has actual absent/reused-output normal-user rebuild
proof. #51 has completed bounded [monetization/Store research](docs/research-51.md),
with recommendations and owner choices distinct from implementation, income or
Store admission. #46 retains every original criterion/dependency and all remaining
engineering/target/CI/review/rights/adoption work. Neither source merges nor
research delivery complete those gates.

The [current-source manual review download](docs/current-review-install.md)
is source 4699235/artifact eb92598f, with 19 verified public files and full 401-file
source. The older 1a/d0a review download remains unchanged. No product release,
site/environment snapshot, transfer or spending occurred. Actual Deck/provider
acceptance, full legacy CLI transport migration, NFPM/native support and selected
companion/ecosystem/identity/publisher work remain explicit. Historical planning
below preserves the earlier issue references and original scope.

## Historical campaign planning

The earlier independent completion campaign covered all open
issues except #51, including partial preparation at genuine owner/external gates.
See [the completion ledger](docs/completion-campaign.md),
[review checklist](docs/completion-review.md) and
[all 230 original criteria](docs/evidence/completion-criteria.json).
Completion PRs #62 foundation -> #63 mixer -> #64 API/creator -> #65
qualification are merged. Exact source 1a482808 passed the complete available local matrix and
both full act sequences; [install candidate 9](docs/candidate-9-install.md) and
[review the audit](audits/audit-2026-11-13.md). Intended slug:
**deckystream** (owner naming update 2026-11-14); compatibility/migration and
final branding review remain explicit.
#51 now holds two separate research journeys (monetization and Decky Store).
After source review/merges, remaining acceptance was consolidated into #46,
preserving original criteria and evidence; #68 is a newly demonstrated scoped defect.

Updated 2026-11-13. **Milestone 2 source PRs #52–#57 are merged; target/CI and
owner publication acceptance remain open. Milestone 3 features #47/#24/#48/#49/#50
were merged through PRs #58–#60 with available local checks passed. #51 remains
separate research. Device/CI/review acceptance remains open.** See the
[M3 implementation ledger](docs/milestone-3.md).
The organization, final product name, domain and payment destination remain TBD.
**Decky Stream** is the owner-selected working display name. Final identity and
name/mark review remain pending. The goal is
simple, reliable OBS streaming from Steam Deck, with a free local core and an
optional way to support its development.

## Starting point

PRs [#32](https://github.com/szmyty/obsgod/pull/32),
[#33](https://github.com/szmyty/obsgod/pull/33) and
[#34](https://github.com/szmyty/obsgod/pull/34) merged in that order. Their combined
source is on the default branch. All 22 nonprimary remote branches were archived
at their exact tips and deleted; see [the archive record](docs/branch-archive.md).
The default branch remains `master`: the integration cannot perform the requested
rename to `main` (HTTP 403). The owner can rename it on GitHub's Branches page;
the candidate workflow accepts either name. New M2 draft branches are review
checkpoints after that consolidation; see [the implementation ledger](docs/milestone-2.md).

Preview6 has substantial local qualification, including real native OBS audio
and game/fallback transitions. Actual Steam Deck audio, Flatpak/Gamescope privacy,
controller/session/performance and viewer proof remain open. Fresh GitHub jobs
ran zero steps because of the account billing lock. A merge or a cross-build
does not complete these acceptance criteria. Read the
[exact-source evidence](docs/audio-capture-upgrade.md).

## Milestone 2: supported public launch and optional funding

[Milestone 2](https://github.com/szmyty/obsgod/milestone/2) ·
[parent #23](https://github.com/szmyty/obsgod/issues/23).
This is a priority order; issue bodies retain their specific dependencies.
Independent qualification and repairs can proceed while naming is pending.

1. **Set the identity once.** Choose the tools organization, product name,
   repository ownership and durable product boundary
   ([#35](https://github.com/szmyty/obsgod/issues/35)). Prepare a compatible
   repository/plugin/updater/data transition before any transfer or rename
   ([#36](https://github.com/szmyty/obsgod/issues/36)). Preserve old commands,
   installed plugin identity, private keys, settings, recordings and rollback.
   Strict updater URL allowlists need a deliberate transition; GitHub redirects
   alone do not establish compatibility.
2. **Decide distribution feasibility early.** Check truthful source provenance,
   licensing, native-build and monetization rules with Decky's current policy
   ([#37](https://github.com/szmyty/obsgod/issues/37)). Keep a verified direct
   channel available independently of Store admission.
3. **Finish foundation acceptance.** Carry forward
   [#8](https://github.com/szmyty/obsgod/issues/8),
   [#10](https://github.com/szmyty/obsgod/issues/10) and
   [#16–#22](https://github.com/szmyty/obsgod/issues/22).
   Repair demonstrated gaps and record exact Deck/SteamOS/OBS/Decky versions,
   local clips, live viewer audio/video, capture privacy, update/recovery and
   required CI/review evidence. The earlier milestone was administratively
   closed; its outstanding issue criteria were not passed by that closure.
4. **Create one coherent brand.** Use
   [egohygiene/identity](https://github.com/egohygiene/identity) as a consumer
   framework after the name/organization decision
   ([#38](https://github.com/szmyty/obsgod/issues/38)). Keep approved SVG masters,
   rights/attribution, tokens and reproducible manifests in the product's
   `.identity/` source. Pin compatible tooling and use supported manual v1
   authoring; do not assume its current `init` produces v1. Generate approved
   assets for Decky, GitHub, docs and landing page without changing Identity.
5. **Make installation and configuration predictable.** Complete
   [#11](https://github.com/szmyty/obsgod/issues/11),
   [#19](https://github.com/szmyty/obsgod/issues/19) and
   [#20](https://github.com/szmyty/obsgod/issues/20): guided Desktop installation,
   Decky detection and an explicit dependency path, OBS 28+ with its bundled
   WebSocket, capture/audio prerequisites, idempotent upgrade, repair and
   rollback. Do not install a second WebSocket plugin. Diagnose session,
   permissions, graphics/audio, space, offline/network and cancellation failures.
   Use **flags > environment > XDG config file > defaults**, versioned profiles,
   useful CLI help and machine-readable status. Put config, data, state, cache
   and runtime files in their respective XDG locations. Keep secrets out of
   required command arguments and diagnostic output; environment support does
   not require exposing keys in process listings or shell history.
6. **Polish the controller experience.** Redesign setup, streaming status,
   audio/capture selection and actionable recovery
   ([#39](https://github.com/szmyty/obsgod/issues/39)). Preserve automatic status,
   manual refresh, readable/copyable filtered diagnostics, state-driven controls
   and accessible status beyond color. Add connection/password recovery
   ([#25](https://github.com/szmyty/obsgod/issues/25)). Basic game-only, black and
   plain-text idle acceptance stays in #21/#22; richer media is Milestone 3.
7. **Support more destinations.** Guide Kick, Twitch, YouTube and custom RTMP(S)
   setup, validate each supported path and keep keys private
   ([#40](https://github.com/szmyty/obsgod/issues/40)). Do not claim OAuth or
   simultaneous multistream support from a preset alone.
8. **Make leaving easy.** Provide uninstall, reset and explicit complete
   owned-data wipe ([#41](https://github.com/szmyty/obsgod/issues/41)). Show the
   scope, offer a separate recordings/media choice, stop owned services safely,
   and preserve ordinary OBS, other plugins and shared dependencies.
9. **Prepare a sustainable public launch.** Establish supported versions,
   release/security/support operations and exact artifact qualification
   ([#44](https://github.com/szmyty/obsgod/issues/44)); add an optional, clearly
   labelled **Support development** button at the bottom of the panel
   ([#42](https://github.com/szmyty/obsgod/issues/42)); prepare the documentation
   site and landing page with install/update/uninstall/troubleshooting/privacy
   guidance ([#43](https://github.com/szmyty/obsgod/issues/43)). The owner selects
   and verifies the recipient/account. Local operation, Stop, recovery and
   accessibility stay available without payment or a service login.
10. **Launch the qualified direct channel, then the Store if eligible.** Prepare
    concrete release artifacts, provenance, installation/adoption evidence and
    approval packets ([#45](https://github.com/szmyty/obsgod/issues/45)). Publish
    releases/sites or submit to another repository only with the applicable
    authorization. A direct-only outcome is valid; Store listing is external.

### Decky Store constraint

The [2026-11-13 official-source research](docs/store-policy-research.md) supersedes
the earlier categorical summary. The older submission guide says “any LLM based
code”; newer official template/safety text says “majority”/“excessive.” Those
published statements conflict. No majority audit or eligibility determination
exists for this AI-assisted project. Preserve truthful provenance and seek
owner-approved clarification before investing in Store submission.

Additional work includes root-layout/Store build compatibility, real native
Stable/Beta/third-party Preview testing and an approved update-channel boundary.
The panel's check-only button is distinct from the paired Desktop updater;
neither is silently declared approved or prohibited by this research. Voluntary
support-link treatment remains unclear. The [two-journey recommendation](docs/research-51.md)
is to finish the free direct product and defer paid/Store implementation pending
demand evidence and owner/channel choices. No maintainer has been contacted.

## Milestone 3: advanced streaming and validated paid offerings

[Milestone 3](https://github.com/szmyty/obsgod/milestone/3) ·
[parent #46](https://github.com/szmyty/obsgod/issues/46).
Prioritize from actual user needs after a supported launch.

- **Easy advanced profiles:** resolution, FPS, bitrate, encoder, audio and
  destination settings with understandable defaults, validation, previews and
  recovery ([#47](https://github.com/szmyty/obsgod/issues/47)).
- **Richer between-game scenes:** owner-supplied/licensed images, video and
  transitions, keeping the stream active without exposing menus or silently
  switching to whole-screen capture
  ([#24](https://github.com/szmyty/obsgod/issues/24)).
- **More resilient audio and runtime:** device changes, sleep/wake,
  reconnection, capture/session changes and bounded recovery
  ([#48](https://github.com/szmyty/obsgod/issues/48)).
- **Recording, replay and clips:** simple controls, disk limits, retention and
  export ([#49](https://github.com/szmyty/obsgod/issues/49)).
- **Useful stream health:** measured bitrate/dropped frames/audio/network and
  understandable recommendations with private diagnostics
  ([#50](https://github.com/szmyty/obsgod/issues/50)).
- **Separate monetization and Store research:** compare free/voluntary-support/
  optional offerings and direct/Store paths, distinguish real observations from
  unknown demand/capacity/rights, and prepare explicit recommendations/questions
  ([#51](https://github.com/szmyty/obsgod/issues/51)). The bounded
  [research packet](docs/research-51.md) recommends deferring paid offerings and
  Store implementation for now. A future discovery/offer experiment requires its
  own owner choice; no offer, price, provider or account is selected.
- **Preserve the broader ledgers:** architecture/governance
  [#7](https://github.com/szmyty/obsgod/issues/7), reusable API
  [#9](https://github.com/szmyty/obsgod/issues/9), production v1
  [#12](https://github.com/szmyty/obsgod/issues/12), companion boundary
  [#13](https://github.com/szmyty/obsgod/issues/13) and provider/multistream/creator
  ecosystem [#14](https://github.com/szmyty/obsgod/issues/14). Their original
  criteria remain intact; a Steam Deck launch does not complete the ecosystem.

## Revenue and completion

Start with a free useful product and voluntary support. Publish a clear promise,
make installation reliable, demonstrate real users can stream, and learn what
they will fund. Then test one paid extra with explicit costs and support terms.
There is no revenue guarantee or assumed payment provider, recipient or domain.
No tracking/telemetry is implied by success measurement; use voluntary feedback
and the owner's actual payment/support records with appropriate privacy choices.

Close issues from criterion-level source/artifact/device/review evidence. Record
failed, skipped, unavailable and unrun checks separately. Organization creation,
repository migration, creative approval, release/site publication, other-repo
submission and spending remain concrete owner decisions. This proposal performs
none of those actions.
