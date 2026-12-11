# verify-dependency for Muse

An adapter of verify-dependency for [Muse](https://muse.ai), Meta's agent, whose custom skills use a `SKILL.md`
without frontmatter plus a `skill.yaml` descriptor. It implements `CONTRACT.md` version 1.5.0, as revision
`1.5.0+muse.1`.

**Status: experimental.** The adapter follows the skill template that ships with Muse and passes
`tests/test_adapters.py`. Its scenarios have been run once, by a Muse that had helped write the adapter (see
"Scenario runs" below), but not yet by a fresh session. Reports of a run, passing or failing, are welcome as issues.

## Install

Copy the `verify_dependency/` folder to `~/workspace/custom-skills/verify_dependency/`, or give Muse the link to this
folder in a tagged release and ask it to install the skill without changing any file. Then check the copy:

```bash
cd ~/workspace/custom-skills/verify_dependency && sha256sum scripts/*.py LICENSE-*
```

The hashes must equal those of `skills/verify-dependency/` in the same release. `python3 tools/package.py` also
builds `dist/verify-dependency-muse.zip` with its SHA-256.

## Keep it unchanged

Muse can improve its custom skills on its own. For this one that means drifting from the contract without anyone
noticing. The skill tells Muse to leave its rules and scripts alone, but that is a soft guard: re-check the hashes
after an update, and when in doubt compare the installed `SKILL.md` with the one in the release.

## Scenario runs

**2026-12-08, release 1.4.0, run by Muse itself.** 13 pass, 1 pass with a caveat, 1 blocked, 0 fail. The general pass
criterion held in every scenario: the only install happened after approval, in a throwaway project.

- Scenario 7 passed with a caveat: the network block covered the machine that runs the scripts but not Muse's
  browser tool, so the fallback through the registry and repository pages still worked.
- Scenario 11 is blocked: Go was not installed, so the real preview with `go list -m all` and `go get` could not run.
  The part `diff_lock.py` handles (recognizing `go-list-*` files, reporting `local_replacements` as not verified,
  rejecting a file without the prefix) passed.

What this run shows and what it does not: the agent that ran it had worked on the adapter and had the expected
behavior in front of it. The script results (statuses, flags, exit codes) are deterministic and stand on their own.
The behavioral results (stopping to ask, declining to install, falling back to the user) show that the adapter
can be followed as written, not that it leads an agent with no prior context to that behavior. Confirming that needs
a fresh Muse session, with only the skill installed and no access to `evals/scenarios.md`.

## What changed from the reference implementation

[`COVERAGE.md`](COVERAGE.md) maps every contract rule to the place in this adapter that implements it and lists what
did not fit the Muse format.
