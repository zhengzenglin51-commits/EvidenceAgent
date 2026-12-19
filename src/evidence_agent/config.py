from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw" / "fastapi-zh"
DOCS_SRC_DIR = DATA_DIR / "raw" / "fastapi-docs-src"
PROCESSED_DIR = DATA_DIR / "processed"
CHUNKS_PATH = PROCESSED_DIR / "chunks.jsonl"
EVAL_DIR = ROOT / "eval"
QUESTIONS_PATH = EVAL_DIR / "questions.jsonl"
REPORTS_DIR = EVAL_DIR / "reports"
WEB_DIR = ROOT / "web"
SOURCE_MANIFEST = DATA_DIR / "raw" / "source_manifest.json"


def env_flag(name: str, default: str = "auto") -> str:
    return os.getenv(name, default).strip().lower()


def has_deepseek_key() -> bool:
    return bool(os.getenv("DEEPSEEK_API_KEY", "").strip())


def deepseek_settings() -> dict[str, str]:
    return {
        "api_key": os.getenv("DEEPSEEK_API_KEY", "").strip(),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/"),
        "model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip(),
    }


def default_answer_mode() -> str:
    requested = env_flag("EVIDENCE_AGENT_MODE", "auto")
    if requested in {"deepseek", "extractive"}:
        return requested
    return "deepseek" if has_deepseek_key() else "extractive"

