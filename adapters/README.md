# Adapters

The reference implementation of verify-dependency is `skills/verify-dependency/`, written to the
[Agent Skills](https://agentskills.io) specification. Some agents read skills in a different format. An adapter is
another implementation of the same behavior in that format.

The behavior is defined by [`CONTRACT.md`](../CONTRACT.md), not by any one implementation. An adapter may change the
format, the tool names, the paths and the wording. It may not change the scripts, the licenses or any rule.

| Adapter | Format | Implements | Status |
|---|---|---|---|
| [`muse/`](muse/README.md) | Meta's Muse custom skills (`SKILL.md` without frontmatter, plus `skill.yaml`) | 1.5.0+muse.1 | Experimental. Scenarios run once by Muse itself on 1.4.0, not yet by a fresh session (see its README). |
| [`generic/`](generic/ADAPTING.md) | Guide for adapting to any other format | | |

## What the tests guarantee, and what they do not

`tests/test_adapters.py` checks structure: the scripts and licenses are byte-identical to the reference, the
declared version matches the contract, every rule appears in the adapter's `COVERAGE.md` and every place it names
exists, and the format's own rules are respected. It does **not** check that a section actually says what the rule
requires. That is guaranteed only by review and by running [`evals/scenarios.md`](../evals/scenarios.md) with a
fresh agent on the adapter.

## Changes

Changes flow one way: a fix to behavior is made in `skills/verify-dependency/` and `CONTRACT.md` first, then
propagated to every adapter, raising each adapter's revision (`+muse.2`, ...). A change that only fixes an adapter's
wording raises its revision without touching the contract.
