from __future__ import annotations

from evidence_agent.text import md_to_plain, tokenize


def test_ascii_tokens_are_not_double_counted():
    toks = tokenize("FastAPI 查询 FastAPI 参数")
    assert toks.count("fastapi") == 2


def test_markdown_emphasis_removed():
    out = md_to_plain("这是*路径操作函数*的说明。")
    assert "路径操作函数" in out and "*" not in out

