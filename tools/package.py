#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""Validates skills/verify-dependency and builds dist/verify-dependency.skill (a zip with one top-level folder).

Also builds dist/verify-dependency-plugin.zip, the same skill packaged as an Agent Plugin
(https://agent-plugins.org, specification 1.0.0), and dist/verify-dependency-<adapter>.zip for every adapter under
adapters/ whose scripts and licenses are byte-identical to the skill's (contract rule AD-1)."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "verify-dependency"
OUT = ROOT / "dist" / "verify-dependency.skill"
ADAPTERS = ROOT / "adapters"
SHARED_FILES = ("scripts/check_dep.py", "scripts/diff_lock.py", "LICENSE-APACHE", "LICENSE-MIT")
PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def validate():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail("SKILL.md has no frontmatter")
    fm = m.group(1)
    name = re.search(r"^name: (.+)$", fm, re.M)
    desc = re.search(r"^description: (.+)$", fm, re.M)
    lic = re.search(r"^license: (.+)$", fm, re.M)
    if not name or name.group(1).strip() != SKILL.name:
        fail("frontmatter name must equal the folder name")
    if not desc or len(desc.group(1)) > 1024 or ": " in desc.group(1):
        fail("description missing, longer than 1024 characters, or contains ': '")
    if not lic or lic.group(1).strip() != "Apache-2.0 OR MIT":
        fail("license must be 'Apache-2.0 OR MIT'")
    if not re.search(r"^metadata:\n(?:  .+\n)*?  author: .+$", fm + "\n", re.M):
        fail("metadata.author is missing")
    if len(text.splitlines()) > 500:
        fail("SKILL.md is longer than 500 lines")
    for lf in ("LICENSE-APACHE", "LICENSE-MIT"):
        if (ROOT / lf).read_bytes() != (SKILL / lf).read_bytes():
            fail(f"{lf} inside the skill differs from the root copy")
    for py in (SKILL / "scripts").glob("*.py"):
        if "SPDX-License-Identifier: Apache-2.0 OR MIT" not in py.read_text(encoding="utf-8")[:300]:
            fail(f"{py.name} is missing the SPDX header")


def files_in(folder):
    return sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")


def write_zip(out, entries):
    """Writes [(archive path, bytes)] into out, and out.sha256 beside it."""
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for arcname, data in entries:
            # Fixed timestamp and permissions: the same sources must always produce the same bytes (and the same SHA-256).
            info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    print(f"built {out.relative_to(ROOT)} ({len(entries)} files)")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_name(out.name + ".sha256").write_text(f"{digest}  {out.name}\n", encoding="utf-8")
    print(f"sha256 {digest}")


def zip_folder(folder, out):
    """Writes folder into out as a zip with one top-level folder."""
    write_zip(out, [((Path(folder.name) / p.relative_to(folder)).as_posix(), p.read_bytes()) for p in files_in(folder)])


def skill_metadata():
    fm = re.match(r"---\n(.*?)\n---\n", (SKILL / "SKILL.md").read_text(encoding="utf-8"), re.S).group(1)
    get = lambda key: re.search(rf'^\s*{key}: "?([^"\n]+)"?$', fm, re.M).group(1).strip()
    return {"version": get("version"), "author": get("author"), "repository": get("repository"), "license": get("license")}


def plugin_manifest():
    """The plugin.json of the Agent Plugins package: only fields of the closed 1.0.0 manifest schema."""
    meta = skill_metadata()
    manifest = {
        "$schema": PLUGIN_SCHEMA,
        "name": SKILL.name,
        "version": meta["version"],
        "description": "Verifies that a new third-party dependency exists and shows no warning signs, including what it "
                       "brings in transitively, and asks for explicit approval before it is installed or used.",
        "author": {"name": meta["author"]},
        "homepage": meta["repository"],
        "repository": meta["repository"],
        "license": meta["license"],
        "keywords": ["dependencies", "supply-chain", "slopsquatting", "typosquatting", "security"],
    }
    return (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def plugin_entries():
    """The Agent Plugin as [(archive path, bytes)]: plugin.json and the licenses at the plugin root, the skill under
    skills/, all inside one top-level folder named like the plugin."""
    top = Path(SKILL.name)
    entries = [((top / "plugin.json").as_posix(), plugin_manifest())]
    entries += [((top / lf).as_posix(), (ROOT / lf).read_bytes()) for lf in ("LICENSE-APACHE", "LICENSE-MIT")]
    entries += [((top / "skills" / SKILL.name / p.relative_to(SKILL)).as_posix(), p.read_bytes()) for p in files_in(SKILL)]
    return entries


def adapter_skills():
    """(adapter name, skill folder) for every adapter folder that holds a skill with scripts/."""
    if not ADAPTERS.is_dir():
        return []
    out = []
    for d in sorted(p for p in ADAPTERS.iterdir() if p.is_dir()):
        out += [(d.name, s) for s in sorted(d.iterdir()) if (s / "scripts").is_dir()]
    return out


def validate_adapters():
    for name, skill in adapter_skills():
        for rel in SHARED_FILES:
            if (skill / rel).read_bytes() != (SKILL / rel).read_bytes():
                fail(f"adapters/{name}: {rel} differs from the skill's copy")


def build():
    zip_folder(SKILL, OUT)
    write_zip(ROOT / "dist" / "verify-dependency-plugin.zip", plugin_entries())
    for name, skill in adapter_skills():
        zip_folder(skill, ROOT / "dist" / f"verify-dependency-{name}.zip")


if __name__ == "__main__":
    validate()
    validate_adapters()
    build()
