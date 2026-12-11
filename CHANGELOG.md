# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). The version is `metadata.version` in
`skills/verify-dependency/SKILL.md`, and `CONTRACT.md` always carries the same one. Adapters declare the version they
implement plus their own revision, such as `1.4.0+muse.1`.

This changelog starts at 1.4.0. For earlier versions, see the git history.

## [Unreleased]

## [1.5.0] - 2026-12-10

### Added

- Repository check for public projects on `gitlab.com`, including subgroups, with an optional `GITLAB_TOKEN`.
  A rejected token is named in the result. Without a token, `archived` may not be returned.
- `tools/package.py` also builds `dist/verify-dependency-plugin.zip`, the reference skill packaged unchanged as an
  [Agent Plugin](https://agent-plugins.org) (specification 1.0.0), with a generated `plugin.json` whose version and
  license follow `SKILL.md`. `tests/test_agent_plugin.py` checks it against the specification: closed manifest,
  required fields, name constraints, field types, the skill as an immediate child of `skills/`, and one plugin root.
- `README.md` explains how the behavior contract and package standards such as Agent Plugins relate.

### Changed

- The project moved to GitLab. GitHub remains as a mirror that runs CI and hosts the releases.
- The Muse adapter's status records its first scenario run (2026-12-08, by Muse itself): 13 pass, 1 pass with a
  caveat, 1 blocked, 0 fail, and what such a run does and does not show. It stays experimental until a fresh
  session runs the scenarios.

### Fixed

- A redirect from one allowed host to another is now refused. Before, it was followed with the request headers,
  including the `Authorization` header built from `GITHUB_TOKEN`.
- The `FEW_STARS` message is in English and names the host.
- Scenario 6 in `evals/scenarios.md` no longer gives fixed package counts as verified: they depend on the versions
  published on the day of the run.

## [1.4.0] - 2026-12-08

The behavior of the skill does not change in this release. It adds a written contract for that behavior and the
first adapter for an agent with a different skill format.

### Added

- `CONTRACT.md`, the required behavior of the skill as numbered rules: VD-1 to VD-43 for the skill, each naming the
  `SKILL.md` section it comes from, and AD-1 to AD-5 for adapters. `SKILL.md` is its reference implementation.
- `adapters/`, for agents whose skill format differs from the Agent Skills specification:
  - `adapters/muse/`, the skill for Meta's Muse as `1.4.0+muse.1`, with a `COVERAGE.md` that maps every contract rule
    to the adapter. Experimental: its scenarios have not been run yet.
  - `adapters/generic/ADAPTING.md`, a guide for adapting the skill to any other format, with what must not change
    and where details get lost, plus `COVERAGE.template.md`.
- Scenarios 9 to 15 in `evals/scenarios.md` (approval, refusal, Go update, GitHub API unavailable, medium flag, no
  URL reading or search, repository outside GitHub), and a column naming the contract rules each scenario exercises.
  The scenarios are now the conformance suite for every adapter.
- `tests/test_contract.py`, which ties `CONTRACT.md` to `SKILL.md`: same version, contiguous rule IDs, and every
  rule citing an existing section.
- `tests/test_adapters.py`, which checks every adapter's structure (byte-identical scripts and licenses, declared
  version, complete coverage) and the rules of the Muse skill template.
- `tests/test_changelog.py`, which checks that the latest released version here equals `metadata.version`.
- `tools/package.py` also builds `dist/verify-dependency-<adapter>.zip` for every adapter, reproducibly, with its
  SHA-256.
- This changelog.
- CI in `.github/workflows/ci.yml`: the offline suite and `tools/package.py` on every push and pull request, the
  live registry tests weekly, and on a `v*` tag a release with the packages, their SHA-256 and the notes from this
  changelog. Its only third-party Action, `actions/checkout` v7.0.1, is pinned by commit SHA and does not persist
  credentials. `tests/test_ci.py` rejects any Action that is not approved or not pinned by SHA.

### Changed

- The project moved to GitLab. GitHub remains as a mirror that runs CI and hosts the releases.
- `SKILL.md` explains the `limited` repository status: the GitHub API was unavailable or rate-limited and the script
  fell back to the repository page on `github.com`. It now lists everything that fallback leaves unverified,
  including the repository's license and creation date, and states that a repository `error` means "not checked".
- `SKILL.md` names `github.com` among the hosts the scripts contact, with the role of each GitHub host. The scripts
  already contacted it, and the README already listed it.
- `README.md` lists Muse in the table of how each agent gets this repository's instructions: it is the only one
  that discovers no instruction file in a repository.
- `AGENTS.md` scopes the "operations, not one vendor's tools" invariant to `skills/verify-dependency/`, since adapters
  bind operations to one agent's tools on purpose, and adds rules for `CONTRACT.md`, adapters and this changelog.

### Fixed

- `SKILL.md` now documents the `unverified_host` repository status, which was only visible through the
  `REPO_UNVERIFIED` flag.
- `README.md` no longer gives an outdated length for `SKILL.md` or count of scenarios.

[Unreleased]: https://gitlab.com/MilesONerd/verify-dependency/-/compare/v1.5.0...main
[1.5.0]: https://github.com/MilesONerd/verify-dependency/releases/tag/v1.5.0
[1.4.0]: https://github.com/MilesONerd/verify-dependency/releases/tag/v1.4.0
