# deckystream branding and publisher review

The selected **01 / aurora** design and **egohygiene/deckystream** name are
settled. This packet prepares the remaining license, attribution and production
adoption choices for [draft PR review under #32](https://github.com/egohygiene/deckystream/issues/32).
The [machine-readable proposal](../.identity/review/production-proposal.json)
records the exact sources, retained notices, options and factual limits.
Its status remains **proposed-owner-review**, with no owner approval recorded.

## Recommended choices

| Choice | Proposed default | Alternative / implication |
| --- | --- | --- |
| Code | Keep MIT and original upstream copyright/notices. | A different license for new contributions would add complexity and would not replace upstream terms. |
| Original artwork | MIT for the retained vectors and generated hero, only to the extent the owner has rights to license them. | CC0 permits reuse without an attribution condition; CC-BY-4.0 adds an artwork attribution requirement and separate license. Neither clears unavailable rights. |
| Publication | GitHub Releases in this existing repository, using an authorized publisher chosen at release review. | A different destination needs its own trust, ownership and delivery review. No new legal entity or account is inferred. |
| Preview signing | Disclosed unsigned RC, exact source/artifact hashes and limitations until a real signing identity is configured. | Use actual configured signing and verification if available. A checksum alone is not a publisher signature. |
| Support | Existing repository issues and SECURITY.md reporting route. | New contact addresses, support promises or payees require real owner facts. |

MIT is a practical default for this free plugin because it keeps modification,
redistribution and contribution familiar. The top-level MIT notice belongs to
the original CLI's **Christian Muehlhaeuser (2020)**; retaining it does not prove
ownership of new artwork. The proposal does not assert exclusive rights, human
authorship, copyright eligibility, a rights transfer or trademark clearance.

The hero's original generation record still says its license is not asserted.
The new proposal deliberately proposes MIT treatment without rewriting that
historical fact or pretending the owner already accepted it. All source records
retain their actual tool/method and historical repository names.

## Exact artwork and distribution inventory

| Retained master | Bytes / dimensions | SHA-256 |
| --- | --- | --- |
| [Main vector](../.identity/candidates/aurora/mark.svg) | 1,844 / 256-unit SVG | `f3b68d3937e49767a80415d98177f36f9d80adcd4b6cc8d0441ce0b87485a9c3` |
| [Compact vector](../.identity/candidates/aurora/mark-small.svg) | 926 / 256-unit SVG | `e53ee844953468d21e8c7255bea8e1e18f715859ffb2eead6ae5d05ca9819356` |
| [Generated hero](../.identity/candidates/aurora/hero-master.png) | 1,465,734 / 2048×768 PNG | `6b3c458e2f81b9d31435fcbc87c86e8f5c8ad7df579dfca34f578beac5e75b2c` |

The [source inventory](../.identity/candidates/aurora/inventory.json) distinguishes
separately authored Codex SVG geometry from the one preserved image-generation
output. [The generation record](../.identity/candidates/aurora/hero-generation.json)
retains its actual prompt and reference digests. Rerunning image generation is
not claimed deterministic; downstream exports use the unchanged pinned raster.

The selected [38-file kit and offline gallery](../branding/aurora/README.md)
contain masters, PNGs, avatars, headers, social preview, favicons, wordmark,
palette, review sheets, notices and both ZIP downloads. The
[manifest](../branding/aurora/aurora-manifest.json) binds each source and export.
Run the audit below for current exact bytes and digests, including both ZIPs.

The earlier mint kit, original concept boards and all palette alternatives stay
unchanged as history. Concept records include an originally cited, mutable
Mindgarden reference URL. Reference provenance describes inspiration; it is not
a license grant, source ownership proof, trademark clearance or permission to
copy third-party art.

Seven source-notice files are pinned by the proposal: original CLI MIT,
independent capture MIT, capture header notices, Decky API LGPL, QR generator
MIT, DejaVu and Identity MIT. Exact retained per-header notices are authoritative
for GStreamer/GLib/PipeWire terms; an aggregate label does not replace them.
Package builds still audit their actual complete dependency licenses and
preferred source separately. No font binary or separately installed OBS/runtime
Flatpak is relicensed here.

## Identity implementation choice

Fresh inspection on **2026-12-01** found stable **v1.0.0** at
`aaad8839104704cf57bfa846539b3b875421e03d` and prerelease **v1.0.0-rc.2**.
No newer release was published. The choice is to keep the useful optional-source
preview on the existing immutable implementation
`cfb6c29bd02589a47fc48050ab02e7e0da359719`, without waiting for a future
release and without claiming it is a released Identity toolchain.

A real command comparison on Linux/Python 3.12.14 against consumer source
`14acbc67b429a50a8bedfcbd7ed6d31a6f8ff14a` showed:

| Same-revision validator | Exact validator SHA-256 | Result |
| --- | --- | --- |
| Published v1.0.0 source | `dfe7569b9614d20c596aeaa54d24b48212b8238beeec35841934f4c9668b2d90` | **Failed**, exit 1: IDN1003 for null voice and usage paths. Its schema permits null, but its implementation still resolves them as mandatory paths. |
| Retained optional-source implementation | `aea7ba3ff1f331acb0cf2d05501c56c4d89c15ad41c8c57b4fd7448b323175f5` | **Passed**, exit 0, no diagnostics. |

The command was
`python3 VERIFIED_SAME_REVISION_VALIDATE_IDENTITY_PY --repository-root . --format json`.
All nine immutable URLs in the existing lock were freshly fetched and matched
their SHA-256 values. This checks source availability and validator behavior,
not a published binary or approved compiler output.

The stable brand ID remains **decky-stream**; current product, CLI, plugin and
repository names are **deckystream**. Empty token layers and currently empty
governance records remain honest, rather than inventing organization defaults
or human approvals. The local kit preparer is not Identity's compiler.

## Integrity checks

These commands are local and do not publish, deploy, install a plugin or start OBS:

```sh
python3 scripts/review-branding.py --format json
python3 -m unittest scripts/tests/test_branding_review.py -v
python3 scripts/generate-aurora-kit.py --raster --check
python3 scripts/generate-aurora-ui.py --check
python3 scripts/generate-product.py --check
python3 scripts/generate-brand-identity-proof.py --validator VERIFIED_PINNED_VALIDATE_IDENTITY_PY
```

The first command is an offline stdlib audit: exact master/notice pins, manifest
sources and all 38 exports, both ZIP member sets and payloads, source-derived
SVG/metadata/text, the offline gallery and PNG guide, UI/site mirrors and README
headers. It does not need Inkscape. Coordinated output/manifest/ZIP changes must
still match the source-derived vector and metadata output. The guide's bytes
now have one shared exporter constant; its contents and all image bytes remain
unchanged.

The raster check independently recreates pixels using the exact Inkscape 1.4
and DejaVu font pins. Preserve its separate outcome: the stdlib audit does not
recreate PNG pixels. The separately obtained validator must match the lock
before the proof wrapper executes it.

This batch repairs actual stale source binding from the repository migration:
the kit manifest still referenced the old identity-manifest digest. Fresh
exports replace the manifest and complete-kit ZIP; the 36 other export files,
selected geometry, raster hero and existing UI/site images remain unchanged.

## Owner review and production adoption

At PR review, approve the proposed defaults or choose alternatives, identify any
additional rights/attribution restrictions actually known to the owner, and
confirm publisher responsibility. Record the actual reviewer, time, scope and
durable decision evidence. The proposal supports a later
`accepted-owner-review` record with those facts; the audit does not require
governance to remain empty forever or authenticate a reviewer's legal authority.

Proposal acceptance and production asset adoption are separate. Adopt actual
source/rights decisions through the supported pinned Identity workflow, using
real approvals/provenance and the approved source directory. The present draft
exporter intentionally refuses production approvals; filling its arrays and
rerunning it is not a production adoption route. Keep raster hero handling
separate where the actual compiler only accepts SVG, and update the relevant
export/audit scope honestly when adopting production sources. A future actual
released-toolchain upgrade can be reviewed then; it is not a prerequisite for
this source-preview work.

Before a product release, bind the final chosen source revision, artifacts and
complete qualification evidence in the shared release packet. Actual Steam Deck
legibility/controller, provider viewing, independent adoption, publication and
any site deployment retain their own evidence and applicable approvals.
