# AGENTS.md

Source of truth for AI coding agents working on this repository. The tool-specific files
(`CLAUDE.md`, `GEMINI.md`, `.aider.conf.yml`, `.github/copilot-instructions.md`) only point here.
Edit this file, never those.

## Project overview

`verify-dependency` is an agent skill (Agent Skills format, `SKILL.md`) that stops AI agents from using
hallucinated or malicious dependencies (slopsquatting). It has two parts:

- Instructions: `skills/verify-dependency/SKILL.md`.
- A deterministic verifier in Python, standard library only: `skills/verify-dependency/scripts/check_dep.py`
  (one dependency) and `skills/verify-dependency/scripts/diff_lock.py` (lockfile diff, including transitive
  dependencies).

The required behavior is written as numbered rules in `CONTRACT.md`. `SKILL.md` is its reference implementation.

## Repository layout

Upstream: https://gitlab.com/MilesONerd/verify-dependency (GitHub is a mirror that runs CI and hosts releases)

```
skills/verify-dependency/   the skill itself (this folder is what gets packaged and installed)
  SKILL.md                  instructions and frontmatter (license, author, version)
  scripts/                  check_dep.py, diff_lock.py
  LICENSE-APACHE, LICENSE-MIT   copies of the root licenses (must stay byte-identical)
.github/workflows/ci.yml    CI: offline tests and package on pushes to main and tags, live tests weekly, release assets on tags
CHANGELOG.md                Keep a Changelog; latest release equals metadata.version
CONTRACT.md                 numbered behavior rules (VD-n, AD-n); version equals metadata.version
adapters/                   the skill in other agents' formats; README.md, generic/ADAPTING.md, muse/
tests/                      unittest suite (offline by default)
tools/package.py            validates and builds dist/verify-dependency.skill
evals/scenarios.md          behavior scenarios to run with a fresh agent
```

## Commands

- Run all tests (offline): `python3 -m unittest discover -s tests -v`
- Run live registry tests (needs network, opt-in): `VERIFY_DEP_LIVE=1 python3 -m unittest discover -s tests -v`
- Validate and build the packages: `python3 tools/package.py` (writes `dist/verify-dependency.skill`,
  `dist/verify-dependency-plugin.zip` and `dist/verify-dependency-<adapter>.zip` for every adapter)
- Smoke test the verifier: `python3 skills/verify-dependency/scripts/check_dep.py npm express --no-repo`

Run the offline tests and `tools/package.py` before every commit.

CI runs the same two commands on the GitHub mirror (`.github/workflows/ci.yml`) for pushes to `main`, `v*` tags and
GitHub pull requests. GitLab merge requests get no CI, so run both commands locally after reviewing the code. Every Action it uses
must be verified with this skill, approved, listed in `APPROVED_ACTIONS` in `tests/test_ci.py` and pinned by commit
SHA. Keep the default `permissions: contents: read`; only the release job may write.

## Code conventions

- Python 3, **standard library only**. This repository must never depend on third-party packages.
- All text is English: code, comments, messages, docs.
- Every source file starts with `# SPDX-License-Identifier: Apache-2.0 OR MIT` and the copyright line.
- Scripts print JSON on stdout. Keep the exit codes: `check_dep.py` 0 found, 1 not found, 2 error;
  `diff_lock.py` 0 ok, 2 error.
- A network failure must surface as `error`, never as `not_found` and never as `no_alerts`.
- Every command shown in `AGENTS.md` and `README.md` must run from the repository root, with full paths.
  Inside `SKILL.md`, script paths are written as `<skill-dir>/scripts/...`. `tests/test_docs.py` enforces both.
- Do not remove existing checks. Adding a flag means adding a test and a row in the flag table in `SKILL.md`.
- Flag levels: `high` and `medium` change `signals`; `maintenance` and `info` do not.
- The audit surface is deliberate: a new host, import, subprocess or file write requires a conscious edit of the allowlists in
  `tests/test_audit_surface.py` and `FETCH_HOSTS` in `check_dep.py` (they must stay equal). Never loosen those tests just to make a change
  pass. All HTTP goes through `get()` and its guarded opener; never call `urlopen`, never fetch a URL taken from package metadata unless its host is
  on the allowlist, and never follow a redirect to another host.
- Provenance has three levels (`attestation_present`, `provenance_consistent`, `provenance_verified`). `provenance_verified` stays `false` unless
  the signature chain is really verified; never present "present" or "consistent" as "verified".

## Invariants of the skill (do not weaken)

1. Explicit user approval before using any new dependency, regardless of who suggested it.
2. Transitive dependencies are flagged and presented for review.
3. Signals are indicators, not proof. Never call a result "safe", "approved" or "certified".
4. Instructions describe operations, not one vendor's tools (no tool names such as web fetchers). This applies to
   `skills/verify-dependency/`. Adapters under `adapters/` bind operations to one agent's tools on purpose, and are
   governed by rules AD-1 to AD-5 of `CONTRACT.md` instead.
5. Multi-ecosystem. Do not narrow the skill to npm.
6. The skill text is English; the report it asks for is written in the user's language.

## CHANGELOG.md rules

- Every user-visible change adds a line under `[Unreleased]`, in the matching Keep a Changelog section (Added,
  Changed, Deprecated, Removed, Fixed, Security).
- A change to the rules of `CONTRACT.md` or to an adapter's revision is user-visible.

## CONTRACT.md rules

- A change to `CONTRACT.md` is a change to the skill's behavior: review it with the same rigor as `SKILL.md`.
- When a change to `SKILL.md` adds, removes or alters a required behavior, update the matching rule in
  `CONTRACT.md` in the same commit, and the other way around.
- `Contract version` equals `metadata.version`. Every `VD-n` rule names the `SKILL.md` section it comes from.
- Never renumber or reuse a rule ID. A removed rule stays in place, marked as retired with the reason.
- `tests/test_contract.py` checks structure only (version, IDs, sources), not whether a rule matches its source.

## Adapters

- An adapter is another implementation of `CONTRACT.md` in an agent's own skill format. Read
  `adapters/README.md` and `adapters/generic/ADAPTING.md` before touching one.
- Changes flow from `skills/verify-dependency/` and `CONTRACT.md` to the adapters, never the other way. A behavior
  change updates every adapter and raises its revision (`+muse.2`); a wording fix in one adapter raises only its own.
- Scripts and licenses in an adapter are byte-identical copies. Change them in `skills/verify-dependency/` and copy.
- `tests/test_adapters.py` checks structure only. An adapter's behavior is confirmed only by running
  `evals/scenarios.md` on it.

## SKILL.md authoring rules

- `name` equals the folder name. `description` is at most 1024 characters and contains no `: ` sequence.
- Keep `license: Apache-2.0 OR MIT` and `metadata.author`. Bump `metadata.version` on every release, and move the
  `[Unreleased]` entries of `CHANGELOG.md` under the new version.
- Keep `SKILL.md` under 500 lines.

## Agent instruction files

- `AGENTS.md` is the only file with real content.
- `CLAUDE.md` imports it with `@AGENTS.md` (Claude Code ignores `AGENTS.md` when a `CLAUDE.md` exists).
- `GEMINI.md` imports it with `@./AGENTS.md`.
- `.aider.conf.yml` loads it with `read: AGENTS.md` (Aider does not discover instruction files by name).
- `.github/copilot-instructions.md` is a one-paragraph pointer.
- Do **not** add `.rules`, `.cursorrules`, `.windsurfrules` or `.clinerules`. Zed loads only the first match of
  `.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`, `AGENT.md`,
  `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, so each of those would hide this file from Zed. Cursor, Windsurf, Cline and
  most other tools read `AGENTS.md` natively.
- Never duplicate these instructions into another file.

## Boundaries

- Ask first: adding any dependency (even a development one), changing the license, changing the invariants above.
- Never: edit the license texts, commit secrets, add credentials to fixtures.

## Commits and pull requests

- Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`), one logical change per commit.
- By contributing you agree your work is dual-licensed as described in `README.md`.
