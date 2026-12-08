#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Enzo (MilesONerd)
"""Validates skills/verify-dependency and builds dist/verify-dependency.skill (a zip with one top-level folder).

Also builds dist/verify-dependency-<adapter>.zip for every adapter under adapters/ whose scripts and licenses are
byte-identical to the skill's (contract rule AD-1)."""
import hashlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "verify-dependency"
OUT = ROOT / "dist" / "verify-dependency.skill"
ADAPTERS = ROOT / "adapters"
SHARED_FILES = ("scripts/check_dep.py", "scripts/diff_lock.py", "LICENSE-APACHE", "LICENSE-MIT")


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


def zip_folder(folder, out):
    """Writes folder into out as a zip with one top-level folder, and out.sha256 beside it."""
    out.parent.mkdir(exist_ok=True)
    files = sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            # Fixed timestamp and permissions: the same sources must always produce the same bytes (and the same SHA-256).
            info = zipfile.ZipInfo((Path(folder.name) / p.relative_to(folder)).as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    print(f"built {out.relative_to(ROOT)} ({len(files)} files)")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_name(out.name + ".sha256").write_text(f"{digest}  {out.name}\n", encoding="utf-8")
    print(f"sha256 {digest}")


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
    for name, skill in adapter_skills():
        zip_folder(skill, ROOT / "dist" / f"verify-dependency-{name}.zip")


if __name__ == "__main__":
    validate()
    validate_adapters()
    build()
