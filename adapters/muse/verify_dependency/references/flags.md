# Flags

The flags the verifier returns, grouped by level. High and medium flags change the signals summary. Maintenance flags and info flags do not change it, but they must appear in the report.

- The signals summary reads strong_alerts when any high flag is present, attention when a medium flag is present and no high flag is, and no_alerts when no automatic alerts were found.

## High

- `NOT_FOUND` means the name does not exist in the registry. Do not use it.

- `SECURITY_HOLDING` means the registry replaced the package with a security placeholder after removing a malicious package with this name. Do not use it.

- `REPO_NOT_FOUND` means the registry points to a repository that does not exist. Very suspicious.

- `PROVENANCE_DIGEST_MISMATCH` means the npm build attestation does not describe the published tarball, because its digest differs. Do not use it.

## Medium

- `NEW_PACKAGE`, `NO_REPO` and `LOW_ADOPTION` together form the classic profile of a package registered to catch hallucinations. Do not use a package with this profile without strong confirmation.

- `STDLIB_NAME_COLLISION` means the name is that of a built-in language module such as path, fs or os. You probably need to install nothing, and the third-party package with the same name is not the built-in module. Use the standard library.

- `LOOKALIKE_OF_POPULAR` means the name differs from a popular package only by separators or look-alike characters such as rn and m, vv and w, 0 and o, 1 and l. On npm body_parser and body-parser are different packages. Treat it as typosquatting until proven otherwise.

- `SIMILAR_TO_POPULAR` means the name is close to a popular package by edit distance. Confirm the name is exactly the official project's. The check uses a small built-in list of popular names, so the absence of this flag and of `LOOKALIKE_OF_POPULAR` does not mean the name is not a typosquat.

- `NON_ASCII_NAME` means the name has non-ASCII characters, which suggests a homoglyph attack.

- `RECENT_RELEASE_ON_MATURE_PKG` means the version was published in the last 30 days after more than 2 years without any release. That is a classic account-takeover pattern, but it is also what a returning maintainer looks like. Read the publisher and provenance in the message, then the changelog.

- `NEW_PUBLISHER` means the version was published in the last 90 days by someone who published none of the earlier releases, and it has no build attestation that is consistent with the tarball and repository. A maintainer handover or a stolen token looks like this. It is only available where the registry reports the publisher, namely npm and crates.io.

- `PROVENANCE_REPO_MISMATCH` means the build attestation names a different source repository than the package declares. It could be a moved repository or a forged claim.

- `INSTALL_SCRIPTS` means the package runs code at install time on npm. Read the script first.

- `REPO_MANIFEST_MISMATCH` means the declared repository carries a different name in its manifest. It could be a monorepo or a front.

- `REPO_IS_FORK` means the declared repository is a fork. Confirm it is the original project and not a tampered copy.

- `ORPHAN` applies to AUR and means the package has no maintainer, so anyone can adopt it. Read the PKGBUILD with extra care.

## Maintenance

- `STALE`, `FEW_VERSIONS`, `REPO_INACTIVE`, `REPO_ARCHIVED` and `DEPRECATED` describe maintenance risk, not necessarily malware. Old, stable packages are common. Report them and, where relevant, suggest a maintained alternative. Abandoned projects can also be hijacked, so read them together with the other signals.

## Info

- `REPO_UNVERIFIED`, `MANIFEST_NOT_CHECKED`, `RELEASE_HISTORY_UNAVAILABLE`, `PROVENANCE_NOT_SIGNATURE_VERIFIED`, `PROVENANCE_UNCHECKED`, `ADOPTION_UNAVAILABLE` and `FEW_STARS` describe limits of the check or weak data. State them in the report.
