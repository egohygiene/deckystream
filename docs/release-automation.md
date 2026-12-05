# Reviewable release automation

`VERSION` is the maintained product release version, initially **1.0.0-rc.1**.
The tag is `v` plus that value; a SemVer prerelease belongs to `preview`, and a
version without prerelease identifiers belongs to `stable`. Neither a version
file nor a passing build is publication or device acceptance. The npm manifests
are generated mirrors; installed binaries receive their exact version/source at
build time. End-user environment variables cannot relabel a release.

## Version and changelog proposals

The [Release proposal workflow](../.github/workflows/release-proposal.yml) runs
after main changes, or by manual dispatch with an explicit next version. It
opens or updates a **draft** PR containing only VERSION, its npm mirrors and a
managed section in the existing CHANGELOG.md. Existing history and owner notes
outside the generated PR section remain intact. Public commit summaries are
proposed under user-visible, compatibility/security and internal headings;
review the categories and wording rather than treating them as verified product
or acceptance claims. The source history is bounded to 200 commits since the
highest published version; longer histories require a curated review.

The default retains an unpublished canonical version. Once that version really
is published, the proposed default advances `rc.N` to `rc.N+1`, or a stable
patch version. It never automatically promotes an RC to stable. Select a
different valid next version explicitly in the workflow or maintainer command.

The implementation is a small stdlib/`gh` helper with Release Please-style
reviewable PRs, rather than a mandatory Release Please App/token or an extra
package manager. That keeps the existing credential boundary and project tools.
An actual configured App token and upstream Release Please are alternatives if
the owner later wants conventional-commit-driven version selection; they are
not assumed to exist here.

From an ordinary maintainer checkout of the exact clean current main:

```sh
python3 scripts/release-version.py check
python3 scripts/release_proposal.py --version 1.0.0-rc.2
python3 scripts/release_proposal.py --version 1.0.0-rc.2 --apply
```

The first proposal command is a read-only plan. `--apply` writes a dedicated
generated branch with a compare-and-swap lease and opens its draft PR. A private
temporary Git index preserves the current checkout/index; it creates no extra
worktree. Repeated identical proposals reuse their head. An identical orphaned
generated branch can resume interrupted PR creation. An edited or conflicting
branch is preserved and refused rather than force-overwritten. A failed API
request does not roll back or delete a pushed branch: inspect the retained branch
and PR before an explicit retry.

Repository settings must permit the workflow token to create PRs for the
automatic path. If that setting or permission is unavailable, the same helper
can use the maintainer's existing `gh` authentication; no new App/PAT is required.
Do not paste tokens into commands or store them in the repository.

## Real qualification, not synthetic green checks

GitHub-token-generated PR events do **not** automatically start ordinary Actions
workflows. The proposal helper explicitly dispatches the six existing
nonpublishing workflows. The dispatch exception is real; requesting them is not
a passing result. Default CodeQL setup has its own source-event triggers. A
missing, pending, neutral or failed CodeQL result is not a pass. An ordinary
human/App-authenticated PR event can trigger its normal scans; after actual
human review and merge, publication always requires fresh exact-main evidence.

The [deliberate release workflow](../.github/workflows/release.yml) has three
explicit operations:

| Operation | Effect | Token scope |
| --- | --- | --- |
| `prepare` (default) | Verify current main, completed source-bound checks and actual qualified artifacts; retain a plan and blank approval template. | Contents/Actions read |
| `qualify` | Request the six existing workflows at the selected current main, for example when path-filtered documentation CI is missing. Wait for their actual results afterward. | Contents read, Actions write |
| `publish` | Prepare again, then publish only an exact separately approved plan after all guards below. | Write permission only in the publishing job |

All operations require the full current main SHA, not a branch name, abbreviated
SHA or a tree-equivalent PR merge receipt. The gate checks the six actual
workflow paths and successful critical steps, plus all five CodeQL language
analyses and its latest separate security result. Newer failed/pending reruns
cannot be hidden by older successes at the same source. Unknown/skipped native,
browser, package or audit execution cannot satisfy qualification. Existing
cache/post-job skips remain distinct. Historical snapshot auditors retain their
source-bound dev mode; the explicit canonical-candidate mode also verifies the
actual VERSION stored at the selected revision.

The generic artifact `deckystream-generic-qualified-FULL_SHA` retains the actual
20 archives, 15 packages and audits. The existing candidate artifact retains the
verified delivery. The plan downloads only exact matching unexpired artifacts,
checks bounded archive paths, then runs the maintained local source/audit tools
against their bytes; downloaded code is not executed. Publication redoes that
source audit, so a manually relabelled/rehashed plan cannot turn RC payloads into
stable artifacts. The build tools remain Go 1.27.4, Node 24.19.0/npm 11.9.0 and
Python 3.12; preparation needs the pinned Go toolchain for source audits.

From that exact clean main checkout, local preparation is also available:

```sh
python3 scripts/release_publisher.py plan --revision FULL_SHA --output /absolute/new/private/release-plan
```

`plan.json`, `plan.sha256`, the complete `assets/` inventory and
`approval-template.json` form the concrete review result. The template's actual
owner, rights, publisher and device fields remain **null**. The older delivery's
`installer-owner-packet.json` is prepared/unpublished material, not approval.
The plan also binds the actual canonical version's three-category CHANGELOG
entry and its public release notes. Merge the reviewed version/changelog PR
before preparing a publication plan; a missing entry is refused. These public
notes describe the actual RC/stable policy and unsigned status. The delivery's
original preparation notes and all audited asset bytes remain unchanged.

## Deliberate publication and recovery

Review the exact source, version, complete asset hashes, qualification, remaining
rights/attribution and publisher/contact facts before approving a plan. A real
owner approval must identify the decision/evidence, authorized publisher,
applicable rights and the intentionally unsigned policy, and bind the exact
plan SHA/version/source. Public approval metadata must contain no stream keys,
private tokens or personal setup URLs. Checksums and self-reported provenance
are not a signing identity. No approvals or legal ownership are generated here.

An RC can record that real device testing remains pending; its GitHub release
must use `prerelease=true` and `make_latest=false`. Stable additionally requires
actual source/version-bound accepted device evidence and the owner's promotion
decision. Stable's embedded version changes its bytes: rebuild and qualify the
actual stable version rather than relabel an RC archive or flip a prerelease flag.

The explicit local publishing command, only after that actual approval, is:

```sh
python3 scripts/release_publisher.py publish --plan /absolute/private/release-plan \
  --approval /absolute/private/actual-owner-approval.json \
  --confirm 'publish vVERSION FULL_SHA'
```

The manual workflow's `publish` operation accepts the same actual JSON and exact
confirmation. Its default remains `prepare`; ordinary feature/version PR merges
never publish, tag or deploy. An environment name alone is not a human approval
gate, so this implementation does not invent one. A configured environment with
real required reviewers is an optional additional owner-managed safeguard.

Publication stages a draft with an exact plan marker, checks every existing
asset's downloaded bytes and uploads only missing approved bytes. It never uses
`--clobber`, deletes assets/releases, moves tags or overwrites an unrelated draft.
An interrupted matching draft remains private and can resume after inspection.
An identical completed publication is idempotent; conflicting source, tag,
asset inventory, content or changed qualification stops for review. Source/tag
and complete asset readback are checked again before the public transition.
API failure preserves state; it is not evidence that nothing happened.

After approved publication, #18 still needs actual anonymous download/install
verification and #19 needs the real Steam Deck/provider acceptance and affected
regression loop. Local fixtures and a GitHub artifact do not supply adoption.
For a regression, stop promotion and use the existing
[guarded recovery](cleanup-recovery.md) and [maintainer playbook](maintenance-playbook.md).
No source in this issue publishes a release, deploys, registers credentials or
declares stable support merely by being prepared or merged.
