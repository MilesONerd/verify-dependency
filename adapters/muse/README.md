# verify-dependency for Muse

An adapter of verify-dependency for [Muse](https://muse.ai), Meta's agent, whose custom skills use a `SKILL.md`
without frontmatter plus a `skill.yaml` descriptor. It implements `CONTRACT.md` version 1.4.0, as revision
`1.4.0+muse.1`.

**Status: experimental.** The adapter follows the skill template that ships with Muse and passes
`tests/test_adapters.py`, but the maintainer does not run Muse, so its behavior has not been confirmed with
`evals/scenarios.md`. Reports of a run, passing or failing, are welcome as issues.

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

## What changed from the reference implementation

[`COVERAGE.md`](COVERAGE.md) maps every contract rule to the place in this adapter that implements it and lists what
did not fit the Muse format.
