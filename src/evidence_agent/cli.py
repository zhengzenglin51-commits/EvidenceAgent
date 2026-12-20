from __future__ import annotations

import argparse
import json
import os
import sys

from . import config


def _retriever():
    from .corpus import load_chunks
    from .retrieval import Retriever
    chunks = load_chunks()
    if not chunks:
        raise SystemExit("chunks 不存在：先运行 python -m evidence_agent.cli build")
    return chunks, Retriever(chunks)


def cmd_build(args: argparse.Namespace) -> int:
    from .corpus import build_chunks, save_chunks, load_chunks
    chunks = build_chunks()
    path = save_chunks(chunks)
    print(f"built {len(chunks)} chunks from {len({c.source_file for c in chunks})} docs -> {path}")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    from .corpus import load_chunks
    chunks = load_chunks()
    if not chunks:
        print("no chunks; run build")
        return 1
    print(json.dumps({
        "chunks": len(chunks),
        "docs": len({c.source_file for c in chunks}),
        "max_chars": max(c.char_count for c in chunks),
        "avg_chars": round(sum(c.char_count for c in chunks) / len(chunks), 1),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_ask(args: argparse.Namespace) -> int:
    from .answer import EvidenceAgent
    chunks, retriever = _retriever()
    mode = args.mode if args.mode and args.mode != "auto" else config.default_answer_mode()
    if args.tool_loop and mode != "deepseek":
        raise SystemExit("--tool-loop 仅支持 deepseek 模式（需要本机 DEEPSEEK_API_KEY）")
    agent = EvidenceAgent(retriever, mode=mode, retrieval_mode=args.retrieval, top_k=args.top_k, tool_loop=args.tool_loop)
    result = agent.answer(args.question)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print("\nQ:", args.question)
    print("A:", result["answer"])
    print("answered:", result["answered"], "| mode:", result["mode"], "| retrieval:", result["retrieval_mode"], "| latency_ms:", result["latency_ms"])
    if result["citations"]:
        print("\n引用：")
        for c in result["citations"]:
            print(f"  [{c['marker']}] {c['source_file']} · {' > '.join(c['heading_path'])} · {c['url']}")
    print("\n候选证据：")
    for e in result["evidence"][:3]:
        print(f"  [{e['marker']}] {e['chunk_id']} score={e['score']:.4f} {e['heading_path'][-1]}")
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    from .evaluation import load_questions, build_retrieval_report, render_report_md, save_report
    from pathlib import Path
    chunks, retriever = _retriever()
    qpath = Path(args.questions).resolve() if args.questions else None
    questions = load_questions(qpath)
    report = build_retrieval_report(questions, chunks, retriever, qpath)
    md = render_report_md(report)
    jp, mp = save_report(report, md, stem=args.stem)
    for mode, m in report["metrics"].items():
        s = m["summary"]
        print(f"{mode:14s} Hit@1={s['hit_at_1']:.3f} Hit@5={s['hit_at_5']:.3f} Recall@5={s['recall_at_5']:.3f} MRR@10={s['mrr_at_10']:.3f} nDCG@10={s['ndcg_at_10']:.3f}")
    print("saved:", jp, mp)
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    import uvicorn
    uvicorn.run("evidence_agent.api:app", host=args.host, port=args.port, reload=args.reload)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="evidence-agent", description="EvidenceAgent CLI")
    sub = p.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="build chunk JSONL from the pinned corpus")
    b.set_defaults(func=cmd_build)
    s = sub.add_parser("stats", help="show chunk stats")
    s.set_defaults(func=cmd_stats)
    a = sub.add_parser("ask", help="ask a grounded question")
    a.add_argument("question")
    a.add_argument("--mode", choices=["auto", "extractive", "deepseek"], default="auto")
    a.add_argument("--retrieval", choices=["bm25", "vector", "hybrid", "hybrid_rerank"], default="hybrid_rerank")
    a.add_argument("--top-k", type=int, default=5)
    a.add_argument("--json", action="store_true")
    a.add_argument("--tool-loop", action="store_true", help="opt-in v0.4 bounded search_docs loop (deepseek only, max 2 rounds)")
    a.set_defaults(func=cmd_ask)
    e = sub.add_parser("eval", help="run retrieval eval and render report")
    e.add_argument("--questions", default=None, help="question JSONL (default: eval/questions.jsonl)")
    e.add_argument("--stem", default="retrieval_v0", help="output report prefix")
    e.set_defaults(func=cmd_eval)
    sv = sub.add_parser("serve", help="start the local FastAPI UI/API")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8000)
    sv.add_argument("--reload", action="store_true")
    sv.set_defaults(func=cmd_serve)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args) or 0)


if __name__ == "__main__":
    raise SystemExit(main())
