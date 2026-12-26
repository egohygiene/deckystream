# Changelog

## 1.0.0-rc.1 — unreleased proposal

<!-- deckystream-release-version:1.0.0-rc.1 -->

Prepared source notes; not publication, device acceptance or a support promise. Review categories and wording before merging.

### User-visible changes

- fix: preserve migration failure diagnostics and recovery objects [skip ci] ([c1970c7](https://github.com/egohygiene/deckystream/commit/c1970c79d8531b9ad04be542224b6504a9959c0f))
- fix: qualify dependency upgrades after repository migration ([78fb053](https://github.com/egohygiene/deckystream/commit/78fb053682fd5bf024b4dbe673f48b9cab6803c8))
- fix: bind artifact provenance to the migrated source repository ([d7f4fea](https://github.com/egohygiene/deckystream/commit/d7f4fea42cad96c42c63f2b7cc71cc780d88c3c0))
- fix: preserve legacy controller recovery and qualify the naming transition ([01b6f35](https://github.com/egohygiene/deckystream/commit/01b6f35bf09862ad5af81a6e39fbbb0366c68999))
- fix: qualify renamed CLI with safe package lifecycle fixtures ([4562947](https://github.com/egohygiene/deckystream/commit/456294712e3f8c887b9cb5569496898244a58a3a))
- fix: stabilize audit fixtures and document OBS protocol security findings ([90fcae1](https://github.com/egohygiene/deckystream/commit/90fcae1e81f7e9311896dd9f64d6f2917b03b0f9))
- feat: add verified Desktop bootstrap and consented dependency setup ([34728b9](https://github.com/egohygiene/deckystream/commit/34728b9109e2dcd4b45ea6baf0548677f7e8b0d7))
- fix: repair reachable WebSocket vulnerability and reconcile readiness ([be778ad](https://github.com/egohygiene/deckystream/commit/be778adf1e7a1de860a8bfaf3f0ee9e2cfa639d4))
- fix: support ordinary gh logins in protection helper ([6eac1ec](https://github.com/egohygiene/deckystream/commit/6eac1ec24999915635f64a498c19c9eb0b55404e))

### Compatibility and security

- build(deps-dev): bump @types/react-dom in /steamdeck/decky ([e419818](https://github.com/egohygiene/deckystream/commit/e419818a518034b99c9163944bd97dd22e412c31))
- build(deps): bump actions/setup-go from 5.6.0 to 7.1.0 ([2396ebb](https://github.com/egohygiene/deckystream/commit/2396ebb1a90f4730ee3f8531a316f94f01d80bf1))
- build(deps): bump actions/setup-node from 4.4.0 to 7.1.0 ([919ebf2](https://github.com/egohygiene/deckystream/commit/919ebf2014175e1539c67fe0d0fc7c3191489e40))
- build(deps-dev): bump @types/react in /steamdeck/decky ([48c2de4](https://github.com/egohygiene/deckystream/commit/48c2de4f03df3d6142c8286759941c25b83df0e8))
- build(deps-dev): bump rollup from 4.68.7 to 4.68.9 in /steamdeck/decky ([2571c8c](https://github.com/egohygiene/deckystream/commit/2571c8c707d299da006034d4baf53394018845d9))
- build(deps-dev): bump @decky/ui from 4.16.5 to 5.0.2 in /steamdeck/decky ([b2bb1c2](https://github.com/egohygiene/deckystream/commit/b2bb1c29b65723235ba10b7c2fc29a3e0fb17820))
- build(deps-dev): bump rollup from 4.68.9 to 4.69.2 in /steamdeck/decky ([8b8ec3b](https://github.com/egohygiene/deckystream/commit/8b8ec3b881d1edeae6eb2aa5d92e3e04c3f5969a))
- build(deps): bump actions/setup-node ([3f14525](https://github.com/egohygiene/deckystream/commit/3f145253ce789bb87376172ce549535b4b5c2559))
- build(deps): bump the routine-npm group ([78979ac](https://github.com/egohygiene/deckystream/commit/78979acff513187ec8604288da66d77661f492d2))
- build(deps): bump actions/setup-node from 7.1.0 to 7.2.0 in the routine-actions group (#46) [skip ci] ([7832cd7](https://github.com/egohygiene/deckystream/commit/7832cd79e7cb551473727ecbb1bb5ad4751b00d6))
- build(deps): integrate the routine Decky dependency updates (#47) [skip ci] ([ea7598a](https://github.com/egohygiene/deckystream/commit/ea7598a33bf8010ef9e1a21b9240dbbb52bbc7d8))

### Internal work

- Initial deckystream snapshot [skip ci] ([38464de](https://github.com/egohygiene/deckystream/commit/38464de765e913ca977f7e4cdae16dec0884d24b))
- Bump actions/upload-artifact from 4.6.2 to 7.0.2 ([5256aa6](https://github.com/egohygiene/deckystream/commit/5256aa6076c932f91f722964294de1d32ce247fa))
- Bump goreleaser/goreleaser-action from 6.4.0 to 7.3.0 ([170a806](https://github.com/egohygiene/deckystream/commit/170a8067453c32b4d1d186e69d7f5406305e9417))
- Bump actions/dependency-review-action from 5.0.0 to 5.0.1 ([9c01f47](https://github.com/egohygiene/deckystream/commit/9c01f4779ba3b165c4eb68cfd6bb420a914c4ea9))
- Bump github.com/andreykaipov/goobs from 1.8.3 to 1.11.1 ([2b73c8c](https://github.com/egohygiene/deckystream/commit/2b73c8c65312fad10c301056e6a519ca7cdc7277))
- Bump actions/setup-python from 5.6.0 to 7.1.0 ([78599a9](https://github.com/egohygiene/deckystream/commit/78599a9846fad4f85210441f96d850cee130e9b5))
- Bump actions/checkout from 4.4.0 to 7.0.1 ([af45e2e](https://github.com/egohygiene/deckystream/commit/af45e2e17522bb87d5ae9acba166102df5e1f869))
- Bump typescript from 5.6.3 to 7.0.2 in /steamdeck/decky ([5a1f344](https://github.com/egohygiene/deckystream/commit/5a1f344002e6f4a2dbaffc9a742fea8567631128))
- Bump rollup from 4.68.2 to 4.68.7 in /steamdeck/decky ([fd47b5f](https://github.com/egohygiene/deckystream/commit/fd47b5f98d3d2d6f4ee5cbeee16ec7635a868278))
- Bump tslib from 2.8.1 to 2.9.1 in /steamdeck/decky ([5cc11f3](https://github.com/egohygiene/deckystream/commit/5cc11f3f5e23a1e5d6da72d90e3005ac6746e643))
- Bump @decky/ui from 4.11.0 to 4.16.5 in /steamdeck/decky ([f588824](https://github.com/egohygiene/deckystream/commit/f588824e30cddb47c9498464179fd75102224a4b))
- Bump @types/react from 19.1.1 to 19.3.0 in /steamdeck/decky ([7916e9f](https://github.com/egohygiene/deckystream/commit/7916e9f6caa5a10c9022fd1c953d727ad4bd6ecd))
- Merge pull request #14: retain migration diagnostics and recovery objects ([18d0e11](https://github.com/egohygiene/deckystream/commit/18d0e1169fe46c82f9f7336b3a7c103f66775def))
- Merge commit '9c01f4779ba3b165c4eb68cfd6bb420a914c4ea9' into work/merge-open-prs ([8df60a7](https://github.com/egohygiene/deckystream/commit/8df60a7eab6bded3a29719bcf54f3003a9e3001a))
- Merge commit '5256aa6076c932f91f722964294de1d32ce247fa' into work/merge-open-prs ([3c93dad](https://github.com/egohygiene/deckystream/commit/3c93dadbe0b823b2aeb2089ffb884588bd8d4ea9))
- Merge commit '170a8067453c32b4d1d186e69d7f5406305e9417' into work/merge-open-prs ([b8d0426](https://github.com/egohygiene/deckystream/commit/b8d042643475b9919de07eb47b6fb372c8d74a04))
- Merge commit '78599a9846fad4f85210441f96d850cee130e9b5' into work/merge-open-prs ([f323370](https://github.com/egohygiene/deckystream/commit/f32337045985eed8a9978bcdacb9ec9a09f21ff4))
- Merge commit 'af45e2e17522bb87d5ae9acba166102df5e1f869' into work/merge-open-prs ([754391b](https://github.com/egohygiene/deckystream/commit/754391b73f5eeea9401697d49420f8e2b5cb93e8))
- Merge commit '2b73c8c65312fad10c301056e6a519ca7cdc7277' into work/merge-open-prs ([103685a](https://github.com/egohygiene/deckystream/commit/103685a0ea2b6dc71c9cd8899b3c73667b919b72))
- Merge commit 'fd47b5f98d3d2d6f4ee5cbeee16ec7635a868278' into work/merge-open-prs ([0320af8](https://github.com/egohygiene/deckystream/commit/0320af8284079a6f357a4446342932cf98ef3a2c))
- Merge commit '5cc11f3f5e23a1e5d6da72d90e3005ac6746e643' into work/merge-open-prs ([6cc41ae](https://github.com/egohygiene/deckystream/commit/6cc41aed36396ea322cc3c3d6e2bf148d8181730))
- Merge commit 'f588824e30cddb47c9498464179fd75102224a4b' into work/merge-open-prs ([5b0485c](https://github.com/egohygiene/deckystream/commit/5b0485c1c5dd362d6d2868a78335bc23a3c98aa8))
- Merge commit '7916e9f6caa5a10c9022fd1c953d727ad4bd6ecd' into work/merge-open-prs ([3a9f438](https://github.com/egohygiene/deckystream/commit/3a9f43815905141016efb4abf7719e795a8e79fd))
- Merge commit '5a1f344002e6f4a2dbaffc9a742fea8567631128' into work/merge-open-prs ([3042c03](https://github.com/egohygiene/deckystream/commit/3042c03300a2e14282d44a644d04f8e9ac7b89f4))
- test: separate setup deadline and noisy-output assertions ([6defb7d](https://github.com/egohygiene/deckystream/commit/6defb7d653767537e064017777d922420868ca04))
- Merge pull request #15: integrate dependency updates and repair migration CI ([156952f](https://github.com/egohygiene/deckystream/commit/156952f3d8a3519b2aa66ca010df92ac5e1bcda9))
- docs: refresh the deckystream README and record the naming transition [skip ci] ([9adb66a](https://github.com/egohygiene/deckystream/commit/9adb66a2c19eb0bd5a39c7c4b9f2547b4caabcb4))
- refactor: rename primary product identities with explicit legacy readers [skip ci] ([26b9834](https://github.com/egohygiene/deckystream/commit/26b98343b99f1576dbcc0dd7d7b387d5232534c5))
- test: await independent observer readiness in the native recording fixture ([812b9c0](https://github.com/egohygiene/deckystream/commit/812b9c0a3700ed2a6e91bba562f8b3c8dffc0270))
- test: expose sanitized observer readiness facts on native failure ([ca0390c](https://github.com/egohygiene/deckystream/commit/ca0390cb6219b2fc50ccba8e139d28df8a8184f5))
- Merge pull request #16: adopt deckystream naming and refresh README ([c176c05](https://github.com/egohygiene/deckystream/commit/c176c05bfe7bfdbfaf6dd3bd30802a2d2d9582d5))
- Merge reviewed setup-go 7.1.0 update for combined qualification ([9f16bf2](https://github.com/egohygiene/deckystream/commit/9f16bf2ab2ce11b79cb772a3e4d47258a5228fc7))
- Merge reviewed React DOM types update for combined qualification ([8088f90](https://github.com/egohygiene/deckystream/commit/8088f900d786ffb365b10e84049f542b4d6e02af))
- Merge reviewed setup-node 7.1.0 update for combined qualification ([37cd166](https://github.com/egohygiene/deckystream/commit/37cd1663ae1f57f9fd8a3c249681aa17a8e68231))
- Merge pull request #23: verified Desktop installation and WebSocket security repair ([14acbc6](https://github.com/egohygiene/deckystream/commit/14acbc67b429a50a8bedfcbd7ed6d31a6f8ff14a))
- Merge React type patch for maintenance review ([bc0e85e](https://github.com/egohygiene/deckystream/commit/bc0e85e8e8f7ed4ef2b3589c08affbd6cbd5dae4))
- Merge Rollup patch for maintenance review ([2f3e9ba](https://github.com/egohygiene/deckystream/commit/2f3e9bae0db034a574afaf5edf5554421f884112))
- Prepare weekly maintenance and reviewed branch/tag protection ([895ee31](https://github.com/egohygiene/deckystream/commit/895ee31616365e9fab50763676221fb930e082a2))
- Checkpoint exact brand inventory and proposed rights review [skip ci] ([113578a](https://github.com/egohygiene/deckystream/commit/113578ae838bbd99001525ce27aee9105cc005cb))
- Finish branding review packet and approval-state regressions ([04c756c](https://github.com/egohygiene/deckystream/commit/04c756c5bac9a69f4757c0618ec90cb247c46cc9))
- Bind recorded owner review evidence to audited content ([86cd3dd](https://github.com/egohygiene/deckystream/commit/86cd3ddf40c127eab8aa78195a1e7792ed024621))
- Merge pull request #38 from egohygiene/work/maintenance-and-protections ([79312da](https://github.com/egohygiene/deckystream/commit/79312dadcd6e0459a4cc97836982b1634994d9f2))
- Integrate approved maintenance before branding merge ([f501b00](https://github.com/egohygiene/deckystream/commit/f501b0043727d3efc9c09c8335f653dba8fb94fc))
- Checkpoint canonical release version and candidate builds [skip ci] ([6752386](https://github.com/egohygiene/deckystream/commit/6752386c3210a6e7d89591d1a9ed4ed1a0b06449))
- Merge pull request #39 from egohygiene/work/branding-license-proposal ([225b51f](https://github.com/egohygiene/deckystream/commit/225b51f441be40bd8d2f96986b04c2607f69f87b))
- Integrate merged branding before release preparation ([b5c9e5e](https://github.com/egohygiene/deckystream/commit/b5c9e5ebac0b1971df0b3b19d7c7213cb9f210b3))
- Prepare reviewable release proposals and guarded RC publication ([bb60784](https://github.com/egohygiene/deckystream/commit/bb60784146eb98cbfaa64e8a6c60d2884f5c0d3b))
- Add truthful branded installer progress and safe private logs ([92c44c7](https://github.com/egohygiene/deckystream/commit/92c44c72fa65697405b23fb1c5e7919c0d5f16e5))
- Refresh security qualification against main ([0b02dab](https://github.com/egohygiene/deckystream/commit/0b02dabe24f6cb74dbe2631c5c961b2de8a4e49b))
- Merge pull request #42 from egohygiene/work/release-version-automation ([1c9c17e](https://github.com/egohygiene/deckystream/commit/1c9c17e0f22425eb1f28c265950bd78f2f37d19d))
- Merge pull request #43 from egohygiene/work/installer-terminal-presentation ([0a8e5d1](https://github.com/egohygiene/deckystream/commit/0a8e5d14cc6cf8293c30f067b48f9b97c6b26d95))
- Merge pull request #45 from egohygiene/fix/protection-gh-oauth ([72d83b7](https://github.com/egohygiene/deckystream/commit/72d83b7c31811fb36cbb9d4297ebd51c9ba2bc13))
- Merge pull request #41 from egohygiene/dependabot/npm_and_yarn/steamdeck/decky/rollup-4.69.2 ([125f120](https://github.com/egohygiene/deckystream/commit/125f12025207cfc3c0867dbec08bb07731f7560d))
- Merge remote-tracking branch 'origin/main' into work/ui5-integration ([7bf57cb](https://github.com/egohygiene/deckystream/commit/7bf57cba7c13e8eba9ce537a834ca71e6ec7b3fd))
- Qualify UI development update without changing shipped frontend ([0797d9c](https://github.com/egohygiene/deckystream/commit/0797d9ce667ce4db6eb63b881f0cc1ffbe3a3566))
- Merge pull request #35 from egohygiene/dependabot/npm_and_yarn/steamdeck/decky/decky/ui-5.0.2 ([e18955e](https://github.com/egohygiene/deckystream/commit/e18955e71946511f0245ca3ee283fb2352424b6a))
- docs: replace retired OBSGod recovery paths with verified Deckystream guidance ([c56a90d](https://github.com/egohygiene/deckystream/commit/c56a90dd28518976d4fd1be945f055d2c7895380))
- build: patch Go and x/net to clear the Steam Deck security check ([937f26a](https://github.com/egohygiene/deckystream/commit/937f26a110057567bfcd2effebedc6e2c62c0707))
- Merge pull request #56 from egohygiene/codex/deckystream-go-security-december ([dcd8b5e](https://github.com/egohygiene/deckystream/commit/dcd8b5e4c294dd745603ca1f7e73f1ff8440c8e4))
- Merge branch 'main' into codex/52-retire-obsgod-links ([fb27eb7](https://github.com/egohygiene/deckystream/commit/fb27eb754ecddfe88d6762d188b78cd358331258))
- Merge pull request #55 from egohygiene/codex/52-retire-obsgod-links ([157f470](https://github.com/egohygiene/deckystream/commit/157f470e6790719d996e1f0de33bdeec01630222))

<!-- deckystream-release-version:end:1.0.0-rc.1 -->

This file describes source changes. An entry does not imply a published release,
completed device qualification, successful hosted CI or production support.

## Unreleased completion preview

* Preserve a verified durable private recovery export before explicit wipe;
  keep its credential-containing archive outside removal roots and leave normal
  uninstall/reset/legacy retirement scopes intact. No automatic restore claimed.
* Accept verified GitHub numeric/cursor pagination for public history capture
  while retaining exact repository/query/redirect and230-criterion safeguards.
* Add an optional read-only destination/real-PR readiness collector with private
  authentication, explicit unavailable service/billing results and guarded
  workflow/job/step evidence. It changes no repository settings or workflows.
* Reconcile standard Decky update/removal guidance and prepare proposed provider
  OAuth/phone-login research; no login, account, migration or release is activated.

* Add an offline release auditor for actual runtime/Decky/updater bytes, source
  and preferred-source correspondence, deterministic SPDX inventory and unsigned
  provenance. Preserve explicit review/device/publisher/publication gates.
* Pin CI actions and Go/static-analysis/release tools; retain native platform
  members, race/coverage artifacts and PR dependency review. Snapshot builds keep
  publishing and signing disabled.
* Add a checksum-pinned local act launcher, digest-pinned Ubuntu runner mapping,
  verified pinned-action source cache and local evidence/artifact retention.
* Document contribution, security, support, release/rollback and local validation
  boundaries. The intended Decky Stream name remains subject to a coordinated
  product/storage/publisher migration; existing install compatibility is retained.

The complete candidate's feature changes, exact revision, qualification results
and remaining owner/device checklist are recorded in the current
[continuity notes](CONTINUITY.md) and [roadmap](ROADMAP.md). The final source and
artifact identities must be recorded there before asking for release approval.

## Candidate 8 source history

The previous reviewed source candidate was
`bf72ca4ae028f78895eadee6d3874734a1cccd05`, with review-only artifact commit
`9ad051ecbb41df92c723a54bdfb6aaaeb1097898` and follow-up evidence at
`250b29b437c14429a3049f3f0206bd6f16e0253d`. These historical receipts qualify
their recorded revisions only. The OBSGod release URLs are offline. See the
[historical records](docs/history/README.md) and the
[current build guide](docs/getting-started.md).
