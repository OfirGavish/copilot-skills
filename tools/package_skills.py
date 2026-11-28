"""Rebuild the installable skill ZIPs from tracked runtime files (Python 3 + Git)."""

import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".github" / "skills"
WRAPPED = {"hebrew-english-bidi", "nova-deck-designer"}
ZIP_NAMES = {
    "copilot-chat-recovery": "copilot-chat-recovery-skill",
    "cowork-copilot-chat-recovery": "cowork-copilot-chat-recovery-skill",
}


def build():
    tracked = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", ".github/skills/"]
    ).decode("utf-8").split("\0")
    files = [Path(p).relative_to(".github/skills") for p in tracked if p]
    names = sorted({f.parts[0] for f in files})
    if not names:
        raise SystemExit("No tracked skills. Stage the skill source files first.")
    out = ROOT / "packages"
    out.mkdir(exist_ok=True)
    for name in names:
        members = [f for f in files if f.parts[0] == name and f.parts[1] != "tests"]
        if Path(name, "SKILL.md") not in members:
            raise SystemExit(f"{name}: no tracked SKILL.md")
        dest = out / (ZIP_NAMES.get(name, name) + ".zip")
        with ZipFile(dest, "w") as archive:
            for f in sorted(members, key=lambda p: p.as_posix()):
                entry = ZipInfo((f if name in WRAPPED else f.relative_to(name)).as_posix())
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, (SKILLS / f).read_bytes(), ZIP_DEFLATED, compresslevel=9)
        print(f"{dest.name}: {len(members)} files")


if __name__ == "__main__":
    build()
