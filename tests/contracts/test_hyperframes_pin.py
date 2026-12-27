"""Every documented HyperFrames command must name the release the code runs.

An unpinned `npx hyperframes` fetches the newest release, so a composition could
be checked with one version and rendered with another.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from tools.video.hyperframes_compose import HYPERFRAMES_VERSION

REPO_ROOT = Path(__file__).resolve().parents[2]
SUFFIXES = {".md", ".yaml", ".yml", ".html", ".js", ".mjs", ".ts", ".sh"}
# An npx call that runs the CLI: a version, or a following subcommand or flag.
COMMAND = re.compile(
    r"npx (?:--yes |--prefer-online )*hyperframes(?:@(?P<version>[\w.-]+)| +(?=[a-z<-]))"
)
# Prose that warns against the bare form.
WARNING = re.compile(r"(?:never|bare)\W+(?:run a bare\W+)?`?npx hyperframes")


def _documented_files() -> list[Path]:
    tracked = subprocess.run(
        ["git", "ls-files", "-z"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout.split("\0")
    return [
        REPO_ROOT / name
        for name in tracked
        if name
        and (Path(name).suffix in SUFFIXES or name in {"Makefile", "render_demo.py"})
        and not name.startswith("tests/")
        and (REPO_ROOT / name).is_file()
    ]


def test_documented_commands_use_the_pinned_version() -> None:
    wrong: list[str] = []
    pinned = 0
    for path in _documented_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), start=1):
            for match in COMMAND.finditer(line):
                if match.group("version") == HYPERFRAMES_VERSION:
                    pinned += 1
                elif not WARNING.search(line):
                    wrong.append(f"{path.relative_to(REPO_ROOT)}:{number}: {line.strip()[:120]}")
    assert pinned, "found no documented HyperFrames commands; the pattern is stale"
    assert not wrong, (
        f"These commands do not use hyperframes@{HYPERFRAMES_VERSION}:\n" + "\n".join(wrong)
    )
