# Verify Dependency

Muse adapter of verify-dependency at https://gitlab.com/MilesONerd/verify-dependency, version 1.5.0+muse.1, by Enzo (MilesONerd), licensed Apache-2.0 OR MIT. It implements the behavior contract in CONTRACT.md of that repository. Changes go upstream first and reach this adapter from there.

Language models sometimes invent package names, and the invention repeats. Attackers register those names with malicious code and wait for someone to install them. A name from a model's memory is not trustworthy until verified, and the fact that a name exists in a registry proves nothing on its own. Every new dependency also brings transitive dependencies that nobody asked for.

## When to use it

- Use this skill whenever you suggest, add, install, import or update a third-party dependency in any ecosystem, in code, manifests, lockfiles, Dockerfiles or commands such as npm install, pip install, cargo add, go get or yay -S.

- Use it even when the user names the package, and even when the user says install package X.

- Use it when reviewing code with unfamiliar imports and when asked which library to use.

- Do not use it for a dependency that is already present and unchanged in the project's manifest or lockfile, or for the language's standard library. Confirm that a standard library module and function really exist in the version in use, because hallucination happens with the standard library too.

- When the project is unfamiliar, read its manifest before proposing anything.

## Core rule

- Verify every new dependency, present the findings to the user including the repository link, and wait for explicit approval, in that order.

- Before approval, install nothing, run no install command, write nothing into the real manifest or lockfile, and write no code that uses the dependency as if it were approved.

- Work that does not depend on it may continue.

- Resolving the transitive set in a temporary copy, without installing and without running scripts, is part of verification and may happen before asking.

- For huge, unambiguous packages such as react, serde or requests, the report can be compact, but the question is still mandatory.

- Keep every rule and both scripts of this skill as they are during skill improvement. A change to them is made upstream and arrives with a new version of this adapter.

## Verify one dependency

- Check whether the standard library or something the project already uses solves the problem before proposing a dependency. Fewer dependencies means a smaller attack surface.

- Beware of built-in module names such as path, fs, os or json. Installing a package with one of those names brings in an unrelated third-party package, not the language's module.

- Find the correct install name, because the import name often differs from it. Import bs4 installs as beautifulsoup4, import PIL installs as pillow, import yaml installs as pyyaml and import dotenv installs as python-dotenv.

- Run the verifier by its full path, from any directory. The command below names the script by its full path, so there is no need to change into the skill directory first.

```bash
python3 ~/workspace/custom-skills/verify_dependency/scripts/check_dep.py <ecosystem> <name>
```

- The verifier accepts npm, pypi, crates, gem, nuget, go, packagist, aur, hex, pub and maven, with maven names in group:artifact form. Aliases such as pip, cargo, composer and dotnet work. Check one candidate per run.

- The verifier uses only the Python standard library and needs Python 3 (tested on 3.12) and outbound network access to the public registries.

- Set GITHUB_TOKEN in the environment to raise the GitHub API rate limit, because the anonymous limit is 60 requests per hour and is easy to exhaust.

- Pass --no-repo to skip the repository check when checking many dependencies at once.

- Pass --version X to judge the release timing of version X instead of the latest one.

- The verifier returns JSON with status, signals, registry and repository data, and flags. Its exit code is 0 when found, 1 when the name does not exist and 2 on error or when the result is inconclusive.

### Interpret the result

- When the result is not_found, say plainly that the package does not exist and was probably a hallucination. Do not try name variations blindly and never suggest registering the name. Look for real alternatives through web search, official documentation or the registry_search_hits field in the JSON, and run each candidate through the same process, because search results are not verified.

- When the result is error, a network failure means neither that the package does not exist nor that it is fine. Try another route by opening the registry page and the repository page with `browser.open`. If that also fails, report that verification was not possible and do not proceed as if it had been verified.

- When the result is found, the registry confirms existence, which is only the beginning. Continue with manual verification.

- When the repository manifest check reads inconclusive (manifest unreadable, monorepo, setup.py project) or not_supported, the package name was not compared with the repository. Report that as not checked, never as matching. The automated comparison covers npm, crates.io and PyPI only.

- When the repository reads limited, the GitHub API was unavailable or rate-limited, and the script fell back to the repository page on github.com. It confirmed that the repository exists and, when possible, compared the name in its manifest. Stars, activity, fork and archived status, and the repository's license and creation date were not verified. Open the repository to complete the check, or declare the gap in the report.

- When the repository reads error, the repository page could not be reached either. Report the repository as not checked, never as nonexistent.

- For gitlab.com repositories, report every field listed in not_verified as not checked. The last_activity_at value is project activity, not the last push. Without GITLAB_TOKEN, GitLab may not return archived, so an archived project is not detected. An API failure reads error, with no page fallback. GITLAB_TOKEN is optional and is sent to gitlab.com only.
- When the repository reads unverified_host, the declared repository is not on GitHub or gitlab.com, is not public, or its URL was not recognized, and nothing about it was checked automatically. Open it and verify it manually, or declare the gap in the report.

## Manual verification

- Open the repository and confirm it is the project you think it is, that the README describes what you need, and that there is recent activity and more than one contributor.

- Check the API you will use in the official documentation, because hallucination also invents functions, classes and flags. Confirm they exist in the current version before writing code.

- When a high or medium flag is present, search the web for the package name together with malware, vulnerability or advisory.

- For ecosystems the script does not fully cover, consult the official pages. For apt use the distribution's package pages, for the official pacman repositories use archlinux.org/packages, for Homebrew use formulae.brew.sh, for Docker images use Docker Hub and look for the verified publisher badge, and for GitHub Actions use the Action's page. For Actions and images, recommend pinning by SHA or digest.

- For AUR, remember it is unreviewed user-submitted content. Check whether the package exists in the official repositories first, and read the PKGBUILD and the .install file before recommending it.

## Transitive dependencies

- Adding or updating a package changes the whole lockfile. Asking for one dependency can bring dozens, and in testing npm install express brought 65 packages.

- Whenever an addition or an update (npm update, cargo update, pip install -U, a version change in a manifest) may introduce new packages, flag them and present the changes for review.

- Generate the preview without installing and without running scripts, in a temporary copy of the project. Copy the manifest and lockfile into the copy and do not touch the real ones. Read the per-ecosystem commands in [transitive preview](references/transitive-preview.md).

- Compare the old and new lockfiles with the diff script.

```bash
python3 ~/workspace/custom-skills/verify_dependency/scripts/diff_lock.py --git <lockfile> --verify
python3 ~/workspace/custom-skills/verify_dependency/scripts/diff_lock.py old.lock new.lock --verify
python3 ~/workspace/custom-skills/verify_dependency/scripts/diff_lock.py old.txt new.json --verify
python3 ~/workspace/custom-skills/verify_dependency/scripts/diff_lock.py go-list-old.txt go-list-new.txt
```

- The diff script reads package-lock.json, yarn.lock, pnpm-lock.yaml (best effort), Cargo.lock, poetry.lock, uv.lock, requirements files and pip freeze output, go.sum, go list -m all output, composer.lock, Gemfile.lock and pip reports. It lists added, changed and removed packages, annotates sources outside the registry and install scripts, and with --verify queries the registry for every added package without the repository check, so it fits in bulk.

- For Go, compare go list -m all output, not go.sum, because go.sum records only what the build needed and can omit transitive modules. Save that output in a file whose name starts with go-list, or the diff script will not recognize it. The local_replacements key in the output lists modules that a replace directive points to a local directory. Their code does not come from a registry, so they are not verified and the directory must be reviewed. A remote replace is recorded under the replacement's path and version, which is what is actually built, with a note.

- In --git mode the lockfile may live in any subdirectory. That mode needs git installed. Use --base with a ref to compare against something other than HEAD. An unknown ref, a directory outside a git repository or an unreadable file is reported as an error, never as everything added.

- A parse_warning in the output means a non-empty lockfile produced zero packages, possibly an unsupported format version. Say so instead of reporting that nothing changed.

- When the parser does not recognize the lockfile, or the output is empty for no apparent reason, say so instead of assuming nothing changed.

### Report on the transitive set

- Report the counts of added, changed and removed packages, and the list of added packages, compact when there are many.

- Give individual detail only for packages in needs_attention or not_found, packages carrying notes such as a source outside the registry or install scripts, and packages with a verification error.

- State explicitly that transitive packages were checked in the registry only, not in their repositories, and offer to go deeper on the flagged ones.

- Changed versions are checked too. The --verify run looks at the publication date and publisher of every new version of a package already in the lockfile. The changed_needs_attention list holds packages whose new version looks like a dormant package that suddenly published or like a publisher never seen before. The changed_not_date_checked list holds packages whose registry API gives no per-version dates (NuGet, Go, Maven, AUR), which were therefore not checked and must be reported as such.

- A flag here is a reason to look at who published and why, not proof of a compromise. Real maintainers do revive old packages, and a move to trusted publishing (publisher GitHub Actions with a consistent build attestation) is normal.

## Report to the user

- Write the report in the user's language and keep it concise.

- Fill the template in [report template](references/report-template.md) exactly, in its order. It covers the proposed dependency, the registry, adoption, license and maintainers, the repository, the cross-check, the transitive set, what was left unverified, the signals, their reading and alternatives.

- The automated manifest comparison covers npm, crates.io and PyPI only, so write not checked in the cross-check for the rest.

- Always end with the closing lines of the template and the approval question, and stop there.

## After approval

- Use the verified version, recommend pinning the version in the lockfile and using a hash where the ecosystem supports it, and only then actually install.

- If the user declines or asks for another option, go back to Verify one dependency with the alternative, starting by checking whether the standard library or something the project already uses solves the problem.

## What the signals mean

- Stars, downloads, activity, age and maintainer reputation are indicators. Legitimate packages can have few downloads and malicious ones can have many, through compromised accounts, bought stars or hijacked old projects.

- Build provenance has three levels, and the report must name the right one. Attestation present means the registry says an attestation exists, which is a claim. Provenance consistent means what can be checked without cryptography agrees, namely the attestation digest equals the published tarball and its source repository equals the declared one. Provenance verified means the signature chain was verified. This tool cannot verify signatures with the standard library, so provenance verified is always false. Say attestation present and consistent, signature not verified, and never say provenance verified.

- npm audit signatures verifies signatures, but only after installation, so it belongs after the user's approval.

- Even a verified attestation proves where a build ran, not that the code is benign. A compromised repository or workflow produces valid provenance too.

- A compromised maintainer account that publishes a new version of an actively maintained package is not detectable by these signals. The dormant-revival and new-publisher checks catch only two patterns of it.

- Never present the result as a certification, a safe package or an approval. What may be said is that no automatic alerts were found, or that these signals were found.

- Read the full flag list in [flags](references/flags.md). Maintenance flags and verification-limit flags do not change the signals summary, but they must appear in the report.

## Required operations

- Run local commands with `muse.exec` to run check_dep.py and diff_lock.py and to generate the lockfile preview. When commands cannot be run, ask the user to run the command and paste the JSON output, and otherwise state that nothing was verified.

- Read the content of a URL with `browser.open` to open the registry page, the repository, the README, the documentation or the PKGBUILD. When URLs cannot be read, use only what the script returned and state what was left unverified.

- Search the web with `browser.search` to find real alternatives and security advisories. When search is unavailable, ask the user for alternatives or candidate names and verify them with the script.

- Read and write local files with `muse.read` and `muse.write` for manifests, lockfiles and the temporary copy of the project. When files are unavailable, ask the user for the manifest or lockfile contents.

- The scripts depend only on Python 3 and outbound network access to the public registries, to api.github.com for repository metadata, to raw.githubusercontent.com for the repository manifest, and to github.com for the fallback check of the repository page when the API is unavailable, and to gitlab.com for GitLab projects. They refuse to contact any host outside a fixed allowlist, require https and refuse to follow a redirect to another host, because URLs inside package metadata are attacker-controlled. In restricted-network environments some registries may be blocked, and that shows up as error, never as does not exist.

## What not to do

- Do not fix a nonexistent name by guessing a similar one.

- Do not treat appearing on npm or PyPI as proof of legitimacy.

- Do not skip verification because the dependency seems obvious, because the user named it or because of time pressure.

- Do not ignore transitive dependencies. The package that was asked for is the smallest part of what will be installed.

- Do not hide what was not verified. Saying so explicitly is part of the report.

- Do not run an install just to test whether a package exists. Installation can execute code.

- Do not call the result safe, approved or certified.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [npm](https://www.npmjs.com/) for JavaScript and TypeScript packages. Open the package page to confirm the version, the repository link and the install scripts.

- [PyPI](https://pypi.org/) for Python packages. Open the project page to confirm the version, the repository link and the release history.

- [crates.io](https://crates.io/) for Rust crates. Open the crate page to confirm the version, the repository link and the download counts.

- [RubyGems](https://rubygems.org/) for Ruby gems, [NuGet](https://www.nuget.org/) for .NET packages, [Packagist](https://packagist.org/) for PHP packages, [Maven Central](https://central.sonatype.com/) for Java artifacts, [Hex](https://hex.pm/) for Elixir packages and [pub.dev](https://pub.dev/) for Dart and Flutter packages. Each one confirms existence, version and repository for its ecosystem.

- [AUR](https://aur.archlinux.org/) for Arch user packages. Open the package page and read the PKGBUILD before recommending anything from it.
