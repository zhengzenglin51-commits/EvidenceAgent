from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BINARY_SUFFIXES = {".pdf", ".mp4", ".png", ".jpg", ".jpeg", ".webp"}
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----")


def _git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def test_env_files_are_ignored_and_not_tracked():
    tracked = _git("ls-files", "-z").decode("utf-8").split("\0")
    assert ".env" not in tracked
    assert not any(p.startswith(".venv/") for p in tracked)
    for path in (".env", ".venv/x"):
        assert subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode == 0


def test_no_common_secret_patterns_in_tracked_text_files():
    files = _git("ls-files", "-z").decode("utf-8").split("\0")
    hits = []
    for name in files:
        if not name:
            continue
        p = ROOT / name
        if p.suffix.lower() in BINARY_SUFFIXES or p.stat().st_size > 2_000_000:
            continue
        if SECRET_RE.search(p.read_bytes().decode("utf-8", "ignore")):
            hits.append(name)
    assert hits == []
