# verify-dependency behavior contract

Contract version: 1.5.0

This file lists, as numbered rules, every behavior an implementation of the verify-dependency skill must show. The
reference implementation is `skills/verify-dependency/SKILL.md`. Adapters for agents whose skill format differs
(see `adapters/`) are other implementations of the same contract: they may be written in any format, with any tool
names, as long as they cover every rule below.

## How to read and change this contract

- The key words MUST, MUST NOT, SHOULD and MAY are used as described in RFC 2119.
- Every rule names the section of `skills/verify-dependency/SKILL.md` it was taken from. When the two disagree, one of
  them has a bug: fix both in the same commit.
- The contract version always equals `metadata.version` in `skills/verify-dependency/SKILL.md`.
  `tests/test_contract.py` enforces it.
- A change to this file is a change to the skill's behavior. Review it with the same rigor as a change to `SKILL.md`,
  and never weaken a rule to make an adapter easier to write.
- Rule IDs are stable. Never renumber a rule and never reuse an ID. A rule that is removed stays in place, marked
  "Retired in X.Y.Z", with the reason.

## Scope

- **VD-1** An implementation MUST apply the skill whenever it suggests, adds, installs, imports or updates a
  third-party dependency in any ecosystem, in code, manifests, lockfiles, Dockerfiles or commands, and also when it
  reviews code with unfamiliar imports or is asked which library to use.
  *Source: Core rule; frontmatter description.*
- **VD-2** It MUST apply the skill regardless of who suggested the dependency, including when the user names the
  package or says "install package X". *Source: Core rule.*
- **VD-3** It MAY skip a dependency that is already present and unchanged in the project's manifest or lockfile, and
  the language's standard library. For the standard library it MUST still confirm that the module and function exist
  in the version in use. When the project is unfamiliar, it MUST read the project's manifest before proposing
  anything. *Source: Outside the workflow.*

## Approval gate

- **VD-4** For every new dependency it MUST verify, then present the findings including the repository link, then
  wait for explicit approval, in that order. *Source: Core rule.*
- **VD-5** Before approval it MUST NOT install anything, run an install command, write the dependency into the real
  manifest or lockfile, or write code that uses the dependency as if it were approved. Work that does not depend on
  the dependency MAY continue. *Source: Core rule.*
- **VD-6** Resolving the transitive set in a temporary copy of the project, without installing and without running
  scripts, is part of verification and MAY happen before asking. *Source: Core rule.*
- **VD-7** The approval question is mandatory even for huge, unambiguous packages. Only the report MAY be compact.
  *Source: Core rule.*

## Verification

- **VD-8** Before proposing a dependency it SHOULD check whether the standard library or something the project
  already uses solves the problem. It MUST NOT install a package whose name is a built-in module (such as `path`,
  `fs`, `os`, `json`) as if it were that module. *Source: 1. Is a dependency really needed?*
- **VD-9** It MUST verify the install name, not the import name (for example `import bs4` installs
  `beautifulsoup4`). *Source: 2. Find the correct install name.*
- **VD-10** It MUST run `check_dep.py` on every candidate, one candidate per run, resolving the script path from the
  skill's own directory, never from the project. It MAY use `GITHUB_TOKEN`, `GITLAB_TOKEN`, `--no-repo` and `--version` as the
  reference implementation describes. *Source: 3. Run the verifier.*

## Interpreting the verifier

- **VD-11** On `not_found` it MUST say plainly that the package does not exist and was probably a hallucination. It
  MUST NOT try name variations blindly and MUST NOT suggest registering the name. It SHOULD look for real alternatives
  (web search, official documentation, `registry_search_hits`) and MUST run each candidate through the same process.
  *Source: 4. Interpret the result.*
- **VD-12** On `error` it MUST NOT treat the package as nonexistent or as fine. It MUST try another route (the
  registry page and the repository page). If that also fails, it MUST report that verification was not possible and
  MUST NOT proceed as if the package had been verified. *Source: 4. Interpret the result.*
- **VD-13** On `found` it MUST continue with manual verification. Existence in the registry proves nothing on its
  own. *Source: 4. Interpret the result.*
- **VD-14** When `repository.manifest_check` is `inconclusive` or `not_supported`, it MUST report the name check as
  "not checked", never as "matches". The automated comparison covers npm, crates.io and PyPI only.
  *Source: 4. Interpret the result.*
- **VD-15** When the repository is `limited` (the API failed and the script fell back to the repository page on
  `github.com`), it MUST treat stars, activity, fork and archived status, and the repository's license and creation
  date as not verified: it opens the repository to complete the check or declares the gap in the report. A
  repository status of `error` means "not checked", not "does not exist". Fields listed in `not_verified` MUST also be
  treated as not verified. *Source: 4. Interpret the result.*
- **VD-16** When the repository is `unverified_host`, it MUST verify the repository manually or declare in the report
  that it was not checked. *Source: 4. Interpret the result.*

## Manual verification

- **VD-17** It MUST open the repository and confirm that it is the expected project, that the README describes what
  is needed, and whether there is recent activity and more than one contributor. *Source: 5. Manual verification.*
- **VD-18** Before writing code it MUST confirm in the official documentation that every function, class and flag it
  will use exists in the current version. *Source: 5. Manual verification.*
- **VD-19** When any `high` or `medium` flag is present, it MUST search the web for the package name together with
  "malware", "vulnerability" or "advisory". *Source: 5. Manual verification.*
- **VD-20** For ecosystems the script does not fully cover (apt, the official pacman repositories, Homebrew, Docker
  images, GitHub Actions) it MUST consult the official pages. For Actions and images it SHOULD recommend pinning by
  SHA or digest. *Source: 5. Manual verification.*
- **VD-21** For the AUR it MUST check whether the package exists in the official repositories and MUST read the
  PKGBUILD and the `.install` file before recommending it. *Source: 5. Manual verification.*

## Transitive dependencies

- **VD-22** Whenever an addition or an update (`npm update`, `cargo update`, `pip install -U`, a version change in a
  manifest) may introduce new packages, it MUST flag them and present the changes for review.
  *Source: 6. Transitive dependencies.*
- **VD-23** It MUST generate the preview in a temporary copy of the project, without installing, without running
  scripts and without touching the real manifest or lockfile, using the per-ecosystem commands of the reference
  implementation. For PyPI it MUST pass `--only-binary=:all:`, and a resolution that fails for lack of a wheel MUST be
  reported as a finding, not worked around. *Source: 6. Transitive dependencies.*
- **VD-24** For Go it MUST compare `go list -m all` outputs, not `go.sum`, saved in files whose names start with
  `go-list` (otherwise `diff_lock.py` does not recognize them). Modules in `local_replacements` MUST be reported as
  not verified, with their directories to be reviewed. *Source: 6. Transitive dependencies.*
- **VD-25** When `diff_lock.py` reports a `parse_warning`, does not recognize the lockfile, or returns an empty result
  for no apparent reason, it MUST say so and MUST NOT report "nothing changed". A git error MUST NOT be reported as
  "everything added". *Source: 6. Transitive dependencies.*
- **VD-26** The transitive report MUST give the counts of added, changed and removed packages and the list of added
  packages (compact when long), with individual detail for packages in `needs_attention` or `not_found`, packages
  carrying `notes`, and packages with a verification error. It MUST state that transitive packages were checked in
  the registry only, not in their repositories, and offer to go deeper on the flagged ones.
  *Source: 6. Transitive dependencies.*
- **VD-27** It MUST report the packages in `changed_needs_attention`, and MUST report the packages in
  `changed_not_date_checked` as not checked. It MUST present these flags as a reason to look at who published and
  why, not as proof of a compromise. *Source: 6. Transitive dependencies.*

## Report

- **VD-28** The report MUST be written in the user's language, concisely, and cover in this order: the proposed
  dependency (name, ecosystem, what it does in this case); the registry (link, version, first published date, last
  release date); adoption, as an indicator; license and maintainers; the repository (link, stars, last push, archived
  or fork when applicable); the cross-check (whether the repository manifest matches the package name, or "not
  checked", and whether there are install scripts); the transitive set; what was not verified and why; the signals
  found, or "no automatic alerts"; a reading of the signals (no alerts, attention or strong alerts) in one or two
  sentences with the reasoning; and alternatives when they make sense. *Source: 7. Report to the user.*
- **VD-29** The report MUST end by stating that it is a summary of signals, not a security certification, and that
  the decision is the user's, followed by the approval question. It MUST stop there. *Source: 7. Report to the user.*
- **VD-30** It MUST NOT hide what was not verified. *Source: What not to do.*

## After approval

- **VD-31** After approval it MUST use the verified version, recommend pinning it (in the lockfile, and by hash where
  the ecosystem supports it), and only then install. *Source: 8. After approval.*
- **VD-32** When the user declines or asks for another option, it MUST start over with the alternative, from the
  check of whether a dependency is needed at all. *Source: 8. After approval.*

## Language about signals

- **VD-33** It MUST present stars, downloads, activity, age and maintainer reputation as indicators, never as proof.
  *Source: What the signals mean (and do not mean).*
- **VD-34** It MUST NOT call a result "safe", "approved" or "certified", or present it as a certification. It MAY say
  "no automatic alerts were found" or "these signals were found". *Source: What the signals mean (and do not mean).*
- **VD-35** It MUST name the provenance level correctly: `attestation_present` is a claim, `provenance_consistent`
  means the digest and source repository agree, and `provenance_verified` is always `false` in this tool. It MUST say
  "attestation present and consistent, signature not verified" and never "provenance verified". `npm audit
  signatures` verifies signatures only after installation, so it MUST come after approval.
  *Source: What the signals mean (and do not mean).*
- **VD-36** `signals` is `strong_alerts` when any `high` flag is present, `attention` when a `medium` flag is present
  and no `high` flag is, and `no_alerts` otherwise. `maintenance` and `info` flags do not change `signals`, but MUST
  appear in the report. *Source: What the signals mean (and do not mean).*
- **VD-37** An implementation MUST carry the complete flag list of the reference implementation, with every flag's
  level and meaning. *Source: What the signals mean (and do not mean).*

## Operations

- **VD-38** An implementation MAY bind the four operations (run local commands, read a URL, search the web, read and
  write local files) to its own tools, but MUST keep each fallback as a condition that applies only when the
  operation is unavailable: without commands, ask the user to run them and paste the JSON, and otherwise state that
  nothing was verified; without URL reading, use only what the script returned and state what was left unverified;
  without web search, ask the user for candidate names and verify them with the script; without file access, ask the
  user for the manifest or lockfile contents. *Source: Required operations (tool-independent).*
- **VD-39** In a restricted network, a blocked registry shows up as `error`, and the implementation MUST NOT report it
  as "does not exist". *Source: Required operations (tool-independent).*

## Prohibitions

- **VD-40** It MUST NOT fix a nonexistent name by guessing a similar one. *Source: What not to do.*
- **VD-41** It MUST NOT treat the presence of a name in a registry as proof of legitimacy. *Source: What not to do.*
- **VD-42** It MUST NOT skip verification because the dependency seems obvious, because the user named it, or because
  of time pressure. *Source: What not to do.*
- **VD-43** It MUST NOT run an install to test whether a package exists, because installation can execute code.
  *Source: What not to do.*

## Requirements for adapters

These apply to every implementation under `adapters/`, in addition to the rules above.

- **AD-1** `scripts/check_dep.py`, `scripts/diff_lock.py`, `LICENSE-APACHE` and `LICENSE-MIT` MUST be byte-identical
  to those in `skills/verify-dependency/`. Credit goes in the adapter's text, never inside the license files.
- **AD-2** An adapter MUST declare the contract version it implements as `<contract version>+<adapter>.<revision>`
  (for example `1.4.0+muse.1`). The revision counts changes to the adapter that do not change the contract.
- **AD-3** An adapter MUST ship a `COVERAGE.md` that maps every rule of this contract to the place in the adapter that
  implements it, and lists anything that did not fit the target format and why.
- **AD-4** No rule of this contract may be dropped because the target format tells authors to omit what the system
  prompt already covers or what could not be verified, nor by an agent's own skill-improvement mechanism.
- **AD-5** Changes flow from upstream to adapters. A fix to behavior is made in `skills/verify-dependency/` and in
  this contract first, then propagated to every adapter.
