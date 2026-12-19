from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import config
from .text import clean_heading, md_to_plain, normalize_ws

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_INCLUDE_RE = re.compile(r"\{\*\s*(\S+)[^\n]*?\*\}")


@dataclass
class Chunk:
    id: str
    source_file: str
    doc_title: str
    heading_path: list[str]
    text: str
    url: str
    char_count: int
    part: int = 1
    parts: int = 1
    extra: dict = field(default_factory=dict)

    def retrieval_text(self) -> str:
        heading = " > ".join(self.heading_path[1:]) if len(self.heading_path) > 1 else ""
        return "\n".join(x for x in [self.doc_title, heading, self.text] if x)

    def to_dict(self) -> dict:
        return asdict(self)


def expand_includes(md: str, docs_src_dir: Path | None = None) -> str:
    docs_src_dir = docs_src_dir or config.DOCS_SRC_DIR

    def repl(m: re.Match) -> str:
        raw = m.group(1)
        suffix = raw.split("docs_src/", 1)[1] if "docs_src/" in raw else raw.lstrip("./")
        f = docs_src_dir / suffix
        if f.exists():
            lang = f.suffix.lstrip(".") or "text"
            return "\n```" + lang + "\n" + f.read_text(encoding="utf-8") + "\n```\n"
        return "\n[文中引用的示例代码未收录：“" + raw + "”]\n"

    return _INCLUDE_RE.sub(repl, md)


def parse_sections(md: str) -> list[dict]:
    """Split Markdown at heading boundaries without splitting inside fenced code."""
    lines = md.splitlines()
    sections: list[dict] = []
    stack: list[tuple[int, str]] = []
    body: list[str] = []
    in_fence = False

    def flush() -> None:
        raw_body = "\n".join(body).strip()
        if stack and raw_body:
            sections.append({"heading_path": [h for _, h in stack], "level": stack[-1][0], "body": raw_body})

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            body.append(line)
            continue
        m = None if in_fence else _HEADING_RE.match(line)
        if m:
            flush()
            body = []
            level = len(m.group(1))
            heading = clean_heading(m.group(2))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, heading))
        else:
            body.append(line)
    flush()
    return sections


def split_text(text: str, max_chars: int = 1100, overlap: int = 120) -> list[str]:
    """Boundary-aware sliding windows for long sections."""
    text = text.strip()
    if len(text) <= max_chars:
        return [text] if text else []
    out: list[str] = []
    n = len(text)
    start = 0
    boundary_chars = "。！？!?；;\n"
    while start < n:
        end = min(start + max_chars, n)
        if end < n:
            window = text[start + max_chars // 2 : end]
            idx = max((window.rfind(c) for c in boundary_chars), default=-1)
            if idx >= 0:
                end = start + max_chars // 2 + idx + 1
        piece = text[start:end].strip()
        if piece:
            out.append(piece)
        if end >= n:
            break
        nxt = max(end - overlap, start + 1)
        # Don't start a new chunk in the middle of a huge unbroken token if avoidable.
        if nxt < n and not (text[nxt - 1].isspace() or text[nxt - 1] in boundary_chars):
            while nxt < n and not (text[nxt].isspace() or text[nxt] in boundary_chars):
                nxt += 1
            if nxt >= n:
                break
        start = nxt
    return out


def url_for_file(filename: str) -> str:
    stem = Path(filename).stem
    if stem == "index":
        return "https://fastapi.tiangolo.com/zh/tutorial/"
    return f"https://fastapi.tiangolo.com/zh/tutorial/{stem}/"


def build_chunks(raw_dir: Path | None = None, max_chars: int = 1100, overlap: int = 120) -> list[Chunk]:
    raw_dir = raw_dir or config.RAW_DIR
    chunks: list[Chunk] = []
    for md_path in sorted(Path(raw_dir).glob("*.md")):
        md = md_path.read_text(encoding="utf-8")
        md = expand_includes(md)
        sections = parse_sections(md)
        if not sections:
            continue
        doc_title = sections[0]["heading_path"][0]
        seq = 0
        for sec in sections:
            plain = md_to_plain(sec["body"])
            if not plain:
                continue
            parts = split_text(plain, max_chars=max_chars, overlap=overlap)
            for i, part in enumerate(parts, start=1):
                seq += 1
                chunks.append(Chunk(
                    id=f"{md_path.stem}::{seq:03d}",
                    source_file=md_path.name,
                    doc_title=doc_title,
                    heading_path=sec["heading_path"],
                    text=part,
                    url=url_for_file(md_path.name),
                    char_count=len(part),
                    part=i,
                    parts=len(parts),
                ))
    return chunks


def save_chunks(chunks: list[Chunk], path: Path | None = None) -> Path:
    path = path or config.CHUNKS_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c.to_dict(), ensure_ascii=False) + "\n")
    meta = {
        "chunk_count": len(chunks),
        "doc_count": len({c.source_file for c in chunks}),
        "max_chars": max((c.char_count for c in chunks), default=0),
        "avg_chars": round(sum(c.char_count for c in chunks) / max(len(chunks), 1), 1),
        "source_commit": "be154114d8e42cb8700f6da5e674581ee45acca0",
    }
    (path.parent / "chunks.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_chunks(path: Path | None = None) -> list[Chunk]:
    path = path or config.CHUNKS_PATH
    out: list[Chunk] = []
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(Chunk(**json.loads(line)))
    return out

