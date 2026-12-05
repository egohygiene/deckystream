# Prepare main and release-tag protection

The repository contains a proposed policy; merging it does not apply settings.
Run this from the reviewed checkout using your ordinary administrator GitHub CLI
login. Existing injected or stored authentication is used; the script does not
ask you to supply a token or print credentials.

```sh
python3 scripts/protect-main.py --include-release-tags
```

This is a **read-only preview**, including repository/admin and selected app
identity checks. Review the displayed policy and existing rules in
[repository settings](https://github.com/egohygiene/deckystream/settings/rules).
After owner review, the concrete command to create missing policies and read
each one back is:

```sh
python3 scripts/protect-main.py --include-release-tags --apply
```

It targets only `egohygiene/deckystream`, repository ID `1467389697`, with these
separately named policies:

| Policy | Scope | Required behavior |
| --- | --- | --- |
| `deckystream-main-owner-and-bots` | `refs/heads/main` | Prevent deletion, force pushes and direct writes without a pull request; zero approving reviews and no required CI contexts. |
| `deckystream-release-tags-owner-and-bots` | `refs/tags/v*`, including RC tags | Prevent deletion and movement of an existing tag; permit creation of a new tag by an actor with repository write permission. |

The original `python3 scripts/protect-main.py` and `--apply` commands still
select **main only**. No status check is invented or bypassed by this helper.
Required checks and review policy can be tightened after their actual names and
publication behavior are reviewed.

Both policies deliberately allow repository administrators (repository role ID
`5`), ChatGPT Codex Connector (verified app ID `1144995`) and Dependabot (verified
app ID `29110`) to bypass them at any time, including deletion or moving refs.
This is the requested owner/selected-bot access, so these policies do not promise
absolute tag immutability. The assistant acts through its existing user or app
credential. **Bypass never grants repository write permission.** Public app
slugs and the pinned default app IDs are verified. GitHub validates actor
eligibility when saving a ruleset; the exact response and independent readback
must retain every selected actor. This verifies the saved policy, not an app's
installation selection or actual repository access. Dependabot is built in.

An ordinary administrator `gh auth login` is supported. The helper does not
enumerate `/user/installations`: that endpoint requires authentication authorized
to a GitHub App and returns HTTP 403 for an ordinary GitHub CLI OAuth login,
even when the account has repository admin access. No App token or broader
organization-administration scope is needed for this helper. GitHub documents
the [App-specific endpoint](https://docs.github.com/en/rest/apps/installations#list-app-installations-accessible-to-the-user-access-token)
separately from [repository ruleset creation](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset).

Future release automation can create a fresh `v*` tag using its own reviewed
`contents: write` permission without inheriting the Codex app's bypass. No
`github-actions` or generic bot bypass is added. Moving a published release tag
is not a rollback strategy: publish a new corrected version instead. The tag
policy includes `update` as well as deletion/force-push restrictions: even moving
an existing tag to a descendant commit is blocked without bypass. It deliberately
omits the separate `creation` restriction, so fresh tags remain possible. GitHub
documents these as [separate ref rules](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset).

Other installed GitHub Apps can be explicitly included:

```sh
python3 scripts/protect-main.py --include-release-tags --app exact-installed-app-slug
```

Add `--apply` only after reviewing the expanded bypass. Include additional apps
when first creating the selected policies. There is no all-bots or future-bots
bypass. Current artifact-building workflows do not push to main, publish a
release, deploy, or change repository settings.

Existing unrelated policies are preserved. Identical selected policies are
no-ops; inherited, duplicate or differently configured selected names are
refused before any creation. The script never updates or deletes a rule. Inspect
and deliberately edit an existing policy in GitHub when a change is intended.
GitHub does not make creation of two policies atomic: if a later request fails,
an earlier verified policy remains saved. Inspect current settings after any
ambiguous response rather than blindly retrying. Do not run concurrent applies.

A repository admin role is necessary but the active credential must also be
allowed to use the repository Administration API. Failures identify a fixed
endpoint category and HTTP status when available, without echoing raw API
diagnostics or credentials. A refused creation or failed readback is not proof
of applied protection. Inspect the current rules before another apply: a failed
response may follow a successful first creation. The helper does not refresh
credentials, retry or drop rejected actors to get past a refusal. A successful
**preview** proves reads, app identities and the prepared policy; it does not
test write permission or prove app installation/access. Only a successful
`--apply` with the reported readback links proves those named policies were
saved. Review effective inherited rules separately. No live application was
performed by the implementation of #34.

Dependency review depends on the separate **Dependency Graph** setting at
<https://github.com/egohygiene/deckystream/settings/security_analysis> and actual
PR checks. Keep it enabled. The protection command does not change it or other
security settings, and a saved rule does not claim any checks passed.

See [the maintenance playbook](maintenance-playbook.md) for dependency triage,
release review and rollback boundaries.
