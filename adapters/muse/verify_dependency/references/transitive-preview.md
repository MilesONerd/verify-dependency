# Transitive preview

Run these commands in a temporary copy of the project, never in the real one. Copy the manifest and the lockfile into the copy first. None of them installs packages or runs install scripts.

## Tested

- For npm, run `npm install <pkg> --package-lock-only --ignore-scripts`. Tested.

- For PyPI, run `pip freeze > old.txt` and then `pip install --dry-run --ignore-installed --only-binary=:all: --report new.json <pkg>`. Tested.

- The `--only-binary=:all:` flag prevents resolving source distributions, whose resolution can execute build code. If resolution fails for lack of a wheel, report that as a finding. Do not work around it.

- For Cargo, run `cargo add <crate>`. It resolves, edits Cargo.toml and updates Cargo.lock without compiling or running build scripts, and needs no `cargo fetch`. It needs cargo 1.62 or later. Tested with cargo 1.75.

- For Go, run `go list -m all > go-list-old.txt`, then `go get <module>@<version>`, then `go list -m all > go-list-new.txt`. This downloads modules but does not compile. Compare the two files, not go.sum, because go.sum records only what the build needed and can omit transitive modules. Keep the go-list prefix in both file names, or the diff script will not recognize them. Tested with Go 1.22 and `GOPROXY=direct`.

- For pnpm, run `pnpm add <pkg> --lockfile-only --ignore-scripts`. It creates no node_modules. Tested with pnpm 12 and lockfile v9.

- For uv, run `uv add <pkg> --no-sync`. It edits pyproject.toml and uv.lock and creates no .venv. Tested with uv 0.11.

- For Poetry, run `poetry add <pkg> --lock`. It updates poetry.lock and installs no packages, though it may create an empty virtualenv. Tested with Poetry 2.5.

## Not tested

- For yarn classic and berry, composer and bundler, use the package manager's lockfile-only, no-scripts option after confirming it in its documentation. Yarn classic has no lockfile-only mode.
