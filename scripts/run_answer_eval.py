"""Run the answer-level evaluation once DEEPSEEK_API_KEY is configured."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from evidence_agent import config  # noqa: E402
from evidence_agent.answer import EvidenceAgent  # noqa: E402
from evidence_agent.answer_eval import build_answer_report, evaluate_answers, save_answer_report  # noqa: E402
from evidence_agent.corpus import load_chunks  # noqa: E402
from evidence_agent.evaluation import load_questions  # noqa: E402
from evidence_agent.llm import DeepSeekClient  # noqa: E402
from evidence_agent.retrieval import Retriever  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--questions', default=str(ROOT / 'eval' / 'questions.jsonl'))
    ap.add_argument('--stem', default='answer_deepseek_v0')
    ap.add_argument('--mode', choices=['deepseek', 'extractive'], default='deepseek')
    ap.add_argument('--limit', type=int, default=0, help='debug only: first N questions')
    ap.add_argument('--no-judge', action='store_true')
    ap.add_argument('--tool-loop', action='store_true', help='opt-in v0.4 bounded search_docs loop (deepseek only, max 2 rounds)')
    args = ap.parse_args()
    if args.mode == 'deepseek' and not config.has_deepseek_key():
        print('DEEPSEEK_API_KEY is empty in .env. Set it locally and rerun.', file=sys.stderr)
        return 2
    questions = load_questions(Path(args.questions))
    if args.limit: questions = questions[:args.limit]
    retriever = Retriever(load_chunks())
    agent = EvidenceAgent(retriever, mode=args.mode, retrieval_mode='hybrid_rerank', top_k=5, tool_loop=args.tool_loop)
    judge_client = None if args.no_judge else DeepSeekClient()
    rows = evaluate_answers(agent, questions, judge_client=judge_client)
    report = build_answer_report(rows, Path(args.questions), mode=args.mode, judge=(judge_client is not None), judge_model=config.deepseek_settings()['model'] if judge_client else None)
    jp, mp = save_answer_report(report, stem=args.stem)
    print(json.dumps(report['metrics'], ensure_ascii=False, indent=2))
    print('saved', jp, mp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
