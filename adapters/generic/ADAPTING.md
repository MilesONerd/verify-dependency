# Adapting verify-dependency to another skill format

This guide is for anyone, person or AI agent, who adapts verify-dependency to an agent whose skill format differs
from the [Agent Skills](https://agentskills.io) specification. Read it whole before you start. The Muse adapter in
`adapters/muse/` is a worked example.

The adaptation of this skill to Muse lost about twenty details over two rounds and every loss was caught by an
outside review, none by the adaptation itself. Almost all of them were details inside long sentences, tables and
conditions, not whole sections. This guide exists so that the next adaptation does not depend on that review.

## 1. What you must not change

- Copy `scripts/check_dep.py`, `scripts/diff_lock.py`, `LICENSE-APACHE` and `LICENSE-MIT` byte for byte. Do not
  edit, reformat or "improve" them. Check them with `sha256sum` against `skills/verify-dependency/`.
- Keep the SPDX headers in the scripts. Credit the author and the upstream version in the adapter's text, never
  inside the license files.
- Cover every rule in [`CONTRACT.md`](../../CONTRACT.md). You may reword a rule to fit the format, but not weaken,
  merge away or drop it.

## 2. What you may change

- Where the metadata lives (frontmatter, a separate descriptor file, a registry entry) and the name's form
  (hyphens, snake_case). Whatever the format, the metadata must carry a name, a one-sentence description that tells
  the agent when to use the skill, the license and the contract version.
- Tool names. Bind each operation in the reference implementation's "Required operations" to the agent's tools.
- Paths. Call the scripts however the format requires (relative to the skill or by full path).
- Layout. Move long, conditional detail (the flag table, the per-ecosystem preview commands, the report template)
  into reference files when the format asks for it.
- Wording and style, to follow the format's rules.

## 3. Where details get lost

Two kinds of difference cause losses. Know which one you face.

**Format differences** are imposed by the target agent:

- No frontmatter, or different fields. License, compatibility and version have nowhere obvious to go. Put them in
  the text, and keep the version visible.
- A different routing model. If the agent can list a skill in every conversation instead of matching its
  description, use that: this skill must apply before every dependency, not only when its description happens to
  match.
- Mandatory sections (such as Muse's "Available connectors"). Add them as the format requires.
- Forbidden constructs (such as tables). Move the content, do not drop it.
- Rules that tell the author to leave out what the system prompt already covers, or what could not be verified,
  and mechanisms that let the agent rewrite its own skills. None of them may remove a contract rule.

**Style friction** comes from how the reference `SKILL.md` is written, and is where most losses happened:

- **Conditions inside sentences.** "If unavailable, use only what the script returned" lost its "if" and became a
  general instruction that cancelled manual verification. Every fallback must stay a condition: "When URLs cannot be
  read, ...".
- **References by number.** "Return to step 1" pointed at nothing once steps became named sections. Rewrite every
  cross-reference by name.
- **Details at the end of long sentences.** The `go-list` file-name prefix, `registry_search_hits`, the list of
  registries without per-version dates and the causes of `limited` and `parse_warning` were all clauses that a
  rewrite dropped. Check each clause, not each paragraph.
- **Precedence.** "attention when any medium flag is present" is wrong when a high flag is also present. Keep the
  order: high first, then medium with no high.
- **Templates.** The report format is a literal template. Keep it literal (a code block in a reference file works),
  not a list of things to mention.
- **Contradictions you introduce.** Changing a path convention left "run from the skill directory" next to an
  absolute command. Reread every sentence that mentions what you changed.

## 4. Procedure

1. Read `CONTRACT.md` and the reference `SKILL.md` in full.
2. Copy the scripts and licenses and check their hashes.
3. Write the adapter, section by section, against the reference.
4. Fill `COVERAGE.md` from [`COVERAGE.template.md`](COVERAGE.template.md): every rule, and where it lives.
5. Reread the adapter once per item of section 3 above.
6. Run [`evals/scenarios.md`](../../evals/scenarios.md) with a fresh agent on the adapter, and record the result.
7. Declare the version as `<contract version>+<adapter>.<revision>`, starting at revision 1.

## 5. What to deliver

- The adapted skill, with the scripts and licenses unchanged.
- `COVERAGE.md`, mapping every `VD-n` and `AD-n` rule to a place in the adapter, and listing what did not fit the
  format and where it went instead.
- The hashes of the copied files.
- The scenario results, or a plain statement that the scenarios were not run.

Adapters added to this repository also need a test in `tests/test_adapters.py` for the rules of their format, and a
row in `adapters/README.md`.
