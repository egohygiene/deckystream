# Dependency review — 2026-12-01

Review base: `14acbc67b429a50a8bedfcbd7ed6d31a6f8ff14a` (main).
This is #34's bounded maintenance proposal, not a permission to auto-merge.
Old #25/#26 were closed unmerged and superseded; use the current heads below.

| PR | Exact reviewed head | Decision and reason |
| --- | --- | --- |
| [#36](https://github.com/egohygiene/deckystream/pull/36), @types/react 19.3.0 → 19.3.3 | `48c2de4f03df3d6142c8286759941c25b83df0e8` | Integrate original ancestry into the maintenance draft. Declaration/doc corrections include optional webkitdirectory and nullable TouchList.item; no production JavaScript, peer or engine change. Existing React/React-DOM pins stay. |
| [#37](https://github.com/egohygiene/deckystream/pull/37), Rollup 4.68.7 → 4.68.9 | `2571c8c707d299da006034d4baf53394018845d9` | Integrate original ancestry into the maintenance draft. Rollup plus its 26 matching optional native packages change in lockstep; no packages added/removed or engine change. Upstream fixes include namespace initialization and source-map behavior. |
| [#35](https://github.com/egohygiene/deckystream/pull/35), @decky/ui 4.16.5 → 5.0.2 | `952f1c4eb0ea744854f3680c23e7724cfa64894c` | Defer to #29/#30 compatibility work before final freeze; leave the PR open. Upstream explicitly drops webpack-based Steam support. |

The [upstream UI breaking change](https://github.com/SteamDeckHomebrew/decky-frontend-lib/commit/63fe76046d4e46dbcc99688c6848e188604fc842)
changes Steam module discovery and component matching. Our Rollup build
externalizes @decky/ui to Decky's provided `DFL` runtime. Installing the npm major
mostly changes development declarations: neither a passing typecheck nor the
older pin proves compatibility with the actual runtime. Record the Steam
build/module format, Decky/DFL version and controller/render/component-export
observations in #29 before choosing the major. The alternative is to take the
major after that evidence, with an explicit supported-host floor and recovery.

The two patches were tested together with the pinned Node 24.19.0/npm 11.9.0:
`npm --prefix steamdeck/decky ci --ignore-scripts`, then
`python3 scripts/frontend-command.py typecheck`, `test` (162 passed) and `build`;
`npm --prefix steamdeck/decky audit` found zero vulnerabilities. The Go 1.27.4 /
govulncheck 1.9.0 scan also found none. Those focused checks do not establish
Steam Deck behavior; use the draft's exact head for hosted CI and final candidate
qualification. Bot-head CodeQL checks were neutral with five missing language
configurations, so they are not passing CodeQL evidence for the combined draft.

Original bot PRs remain open for traceability until the owner reviews and merges
the maintenance draft that contains their commits. The maintenance policy keeps
majors separately reviewable and applies weekly groups only to routine version
updates, leaving security updates independent and without a cooldown.
