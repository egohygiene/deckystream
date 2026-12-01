# Maintainer playbook

deckystream is a free, best-effort project. GitHub issues and private
[security reporting](../SECURITY.md) are the contact paths; there is no promised
response time, perpetual compatibility window or paid support entitlement.
The repository owner decides publication and supported versions. Contributors
prepare reviewable changes and exact evidence; neither a donation nor an AI
assistant becomes an independent publisher or grants maintenance authority.

## Review dependencies and security reports

Dependabot checks npm, Go modules and pinned GitHub Actions every Monday.
Routine **minor and patch version updates** are grouped by ecosystem; major
updates remain separate PRs for compatibility review. Security updates are
separate, event-driven updates when GitHub detects an eligible vulnerable
dependency, independent of the weekly version-update schedule. The groups do
not apply to security updates, introduce a cooldown or enable auto-merge.
Dependency Graph, security alerts and Dependabot security updates must remain
enabled in repository settings for that service to work; saved YAML alone is
not evidence of those settings or a prompt human response.

For an update, inspect the exact diff/advisory and the affected runtime or build
surface. Prefer an upstream fixed version, preserve pinned tools and existing
network/package-manager presets, and run checks appropriate to that change.
Keep incompatible majors open with the reason and next action. A familiar API
name, scanner dismissal or green older revision cannot substitute for testing
the selected source. Follow private reporting for exploitable findings; never
paste credentials or raw private profiles into a public issue.

## Check, review, then make a candidate

1. Commit the complete source, record its full revision and review compatibility
   and workflow side effects. Ordinary merges currently build review artifacts;
   they do not publish a release or site. Prepare/apply protection only through
   the separately reviewed [rules helper](main-branch-protection.md).
2. Run the applicable checks while implementing, then the complete required
   available matrix for the final source using [pinned tools](steam-deck-building.md).
   Record commands, platforms, versions, hashes and **passed / failed / skipped /
   unavailable / unrun** outcomes. Actual hosted dependency review, target Deck
   behavior and a separate provider viewer remain distinct from local fixtures.
3. Use [local CI](local-ci.md) only when its genuine disk/Docker preflight permits.
   A capacity refusal is **unavailable**, never a passing workflow. Preserve
   existing caches/work and use available free checks; no spending or reduced
   checks to manufacture a result.
4. Prepare matching reproducible plugin/bootstrap/runtime artifacts, source,
   notices, checksums, SBOM and the unsigned provenance/audit packet described
   in [release engineering](release-engineering.md). Checksums establish byte
   integrity, not a signature or independent publisher identity.
5. Present the exact version/revision/artifacts, rights and compatibility choices,
   qualification, limitations and owner actions for review. The intended first
   public test version is `v1.0.0-rc.1`, explicitly a prerelease and not the latest
   stable release. Publication remains a separate owner-reviewed action. Release
   automation/version/changelog work belongs to [#27](https://github.com/egohygiene/deckystream/issues/27);
   this playbook does not implement or claim it is running.

## Install, recover and promote deliberately

After an approved RC exists, verify its anonymous public downloads against the
approved bytes. Use an explicit preview channel; the default stable installer
must exclude prereleases. Collect the owner's actual Steam Deck install,
configure, audible local clip, separate-viewer, update/repair and removal
journey. Fix and requalify an `rc.N` when results require a change.

For a regression, stop promotion and preserve settings, keys, recordings and
the shared control lease. Follow [bounded recovery](cleanup-recovery.md) with a
known qualified artifact and fresh observed output state. Do not silently stop
a stream, overwrite ordinary OBS, uninstall shared dependencies, move release
tags or wipe private data. Verify installed version, connection, capture and
audio after recovery; a download alone is not successful rollback. Communicate
the affected version and bounded workaround without exposing private logs.

Stable `1.0.0` contains its own embedded version, so rebuild and qualify those
exact bytes rather than relabel the RC files or merely clear GitHub's prerelease
flag. Obtain the required owner review/device acceptance and publication
decision, publish deliberately, then smoke-test stable install/update/docs and
record actual adoption. No stable support promise, release, deployment or
Decky Store submission follows merely from merging this policy.
