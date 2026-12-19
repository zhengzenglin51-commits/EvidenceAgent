from __future__ import annotations

import html
import logging
import re

import jieba

jieba.setLogLevel(logging.WARNING)

_HEADING_ID_RE = re.compile(r"\s*\{\s*#[^}]+\s*\}\s*$")
_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\([^)]+\)")
_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_ASCII_WORD_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_./:-]*|[0-9]+(?:\.[0-9]+)?")
_SPACE_RE = re.compile(r"\s+")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？!?；;])|\n+")

# Small stopword list only for Chinese query/token noise; not linguistic perfection.
STOPWORDS = {
    "的", "了", "和", "是", "在", "有", "与", "及", "中", "对", "为", "到", "而", "或",
    "一个", "一种", "这个", "那个", "我们", "你们", "他们", "如何", "怎么", "怎样", "什么",
    "可以", "请", "吗", "呢", "吧", "啊", "被", "将", "把", "就", "也", "都", "还",
    "但", "并", "以及", "如果", "需要", "使用", "进行", "通过", "时", "后", "前",
}


def clean_heading(raw: str) -> str:
    raw = _HEADING_ID_RE.sub("", raw.strip())
    raw = _IMAGE_RE.sub(r"\1", raw)
    raw = _LINK_RE.sub(r"\1", raw)
    raw = _HTML_TAG_RE.sub("", raw)
    return raw.replace("`", "").strip()


def md_to_plain(md: str) -> str:
    """Lightweight Markdown -> readable plain text, good enough for retrieval/display."""
    md = html.unescape(md or "")
    out: list[str] = []
    in_fence = False
    for line in md.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if not in_fence:
            if stripped.startswith("///") or stripped.startswith("!!!"):
                # admonition marker: keep only a short human-readable label
                if "|" in stripped:
                    out.append(stripped.split("|", 1)[1].strip())
                continue
            line = _IMAGE_RE.sub(r"\1", line)
            line = _LINK_RE.sub(r"\1", line)
            line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
            line = re.sub(r"__(.*?)__", r"\1", line)
            line = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", line)
            line = re.sub(r"^\s*[-*+]\s+", "", line)
        line = _HTML_TAG_RE.sub("", line)
        line = line.replace("`", "")
        line = line.replace("\u00a0", " ")
        out.append(line.rstrip())
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_ws(text: str) -> str:
    return _SPACE_RE.sub(" ", (text or "").replace("\u00a0", " ")).strip()


def normalize_for_match(text: str) -> str:
    """Whitespace/format-insensitive text for quote matching."""
    return normalize_ws(md_to_plain(text)).lower()


def tokenize(text: str) -> list[str]:
    """English tokens + jieba Chinese tokens. Deterministic and cheap."""
    text = html.unescape(text or "")
    tokens: list[str] = []
    for m in _ASCII_WORD_RE.finditer(text):
        tok = m.group(0).lower().strip("./:-_")
        if len(tok) >= 2 and tok not in STOPWORDS:
            tokens.append(tok)
    for tok in jieba.cut(text):
        t = tok.strip().lower()
        if not t or t in STOPWORDS:
            continue
        # ASCII terms were already added above; only add Chinese segments here.
        if re.fullmatch(r"[\u4e00-\u9fff]+", t):
            if len(t) >= 2 or t not in STOPWORDS:
                tokens.append(t)
    return tokens


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENTENCE_SPLIT_RE.split(text or "") if p and p.strip()]
    return parts


def truncate(text: str, n: int = 180) -> str:
    text = normalize_ws(text)
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"

