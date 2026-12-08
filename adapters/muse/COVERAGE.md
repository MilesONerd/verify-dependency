# Coverage of the Muse adapter

Implements: 1.4.0+muse.1

Every rule of `CONTRACT.md` and where this adapter implements it. Paths are relative to `adapters/muse/`, and
`SKILL.md § Heading` names a section of the adapter's `SKILL.md`. `tests/test_adapters.py` checks that every rule is
listed and that every path and section exists. It does not check that the section says what the rule requires:
review and `evals/scenarios.md` do.

## Rules

| Rule | Where |
|---|---|
| VD-1 | verify_dependency/SKILL.md § When to use it |
| VD-2 | verify_dependency/SKILL.md § When to use it |
| VD-3 | verify_dependency/SKILL.md § When to use it |
| VD-4 | verify_dependency/SKILL.md § Core rule |
| VD-5 | verify_dependency/SKILL.md § Core rule |
| VD-6 | verify_dependency/SKILL.md § Core rule |
| VD-7 | verify_dependency/SKILL.md § Core rule |
| VD-8 | verify_dependency/SKILL.md § Verify one dependency |
| VD-9 | verify_dependency/SKILL.md § Verify one dependency |
| VD-10 | verify_dependency/SKILL.md § Verify one dependency |
| VD-11 | verify_dependency/SKILL.md § Interpret the result |
| VD-12 | verify_dependency/SKILL.md § Interpret the result |
| VD-13 | verify_dependency/SKILL.md § Interpret the result |
| VD-14 | verify_dependency/SKILL.md § Interpret the result |
| VD-15 | verify_dependency/SKILL.md § Interpret the result |
| VD-16 | verify_dependency/SKILL.md § Interpret the result |
| VD-17 | verify_dependency/SKILL.md § Manual verification |
| VD-18 | verify_dependency/SKILL.md § Manual verification |
| VD-19 | verify_dependency/SKILL.md § Manual verification |
| VD-20 | verify_dependency/SKILL.md § Manual verification |
| VD-21 | verify_dependency/SKILL.md § Manual verification |
| VD-22 | verify_dependency/SKILL.md § Transitive dependencies |
| VD-23 | verify_dependency/SKILL.md § Transitive dependencies; verify_dependency/references/transitive-preview.md |
| VD-24 | verify_dependency/SKILL.md § Transitive dependencies; verify_dependency/references/transitive-preview.md |
| VD-25 | verify_dependency/SKILL.md § Transitive dependencies |
| VD-26 | verify_dependency/SKILL.md § Report on the transitive set |
| VD-27 | verify_dependency/SKILL.md § Report on the transitive set |
| VD-28 | verify_dependency/SKILL.md § Report to the user; verify_dependency/references/report-template.md |
| VD-29 | verify_dependency/SKILL.md § Report to the user; verify_dependency/references/report-template.md |
| VD-30 | verify_dependency/SKILL.md § What not to do |
| VD-31 | verify_dependency/SKILL.md § After approval |
| VD-32 | verify_dependency/SKILL.md § After approval |
| VD-33 | verify_dependency/SKILL.md § What the signals mean |
| VD-34 | verify_dependency/SKILL.md § What the signals mean |
| VD-35 | verify_dependency/SKILL.md § What the signals mean |
| VD-36 | verify_dependency/references/flags.md |
| VD-37 | verify_dependency/references/flags.md |
| VD-38 | verify_dependency/SKILL.md § Required operations |
| VD-39 | verify_dependency/SKILL.md § Required operations |
| VD-40 | verify_dependency/SKILL.md § What not to do |
| VD-41 | verify_dependency/SKILL.md § What not to do |
| VD-42 | verify_dependency/SKILL.md § What not to do |
| VD-43 | verify_dependency/SKILL.md § What not to do |
| AD-1 | verify_dependency/scripts/check_dep.py; verify_dependency/scripts/diff_lock.py; verify_dependency/LICENSE-APACHE; verify_dependency/LICENSE-MIT |
| AD-2 | verify_dependency/SKILL.md § Verify Dependency |
| AD-3 | COVERAGE.md |
| AD-4 | verify_dependency/SKILL.md § Core rule |
| AD-5 | verify_dependency/SKILL.md § Verify Dependency |

## What did not fit the Muse format

- The frontmatter (`name`, `description`, `license`, `compatibility`, `metadata`). Name, description and the
  always-listed choice moved to `skill.yaml`. License, author, version and repository moved to the attribution line
  at the top of `SKILL.md`. Compatibility (Python 3, tested on 3.12, git for `--git`) moved into the body.
- The name `verify-dependency`. Muse names are snake_case and must equal the folder, so the skill is
  `verify_dependency` and its title stays "Verify Dependency".
- Tables, which the Muse template forbids in `SKILL.md`. The flag table and the per-ecosystem preview commands are
  bullets in `references/`, and the report template is a code block in `references/report-template.md`, kept
  byte-identical to the upstream template.
- Numbered steps and references to them. The adapter uses named sections, and "return to step 1" became "go back to
  Verify one dependency".
- Tool-independent operations. They are bound to `muse.exec`, `browser.open`, `browser.search`, `muse.read` and
  `muse.write`, with every fallback kept as a "When ... cannot ..." condition.
- Paths relative to the skill directory. The adapter calls the scripts by their full path under
  `~/workspace/custom-skills/verify_dependency/`.
