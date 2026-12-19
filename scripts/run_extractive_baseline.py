"""Diagnostic for the offline extractive baseline (gate behavior only, not answer accuracy)."""
from __future__ import annotations

import json
import math
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from evidence_agent.answer import EvidenceAgent  # noqa: E402
from evidence_agent.corpus import load_chunks  # noqa: E402
from evidence_agent.evaluation import load_questions  # noqa: E402
from evidence_agent.retrieval import Retriever  # noqa: E402


def quantile(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, int(math.ceil(q * len(xs))) - 1))]


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--questions', default=None)
    ap.add_argument('--stem', default='extractive_baseline_v0')
    ap.add_argument('--evaluation-set', choices=['dev', 'holdout'], default='dev')
    args = ap.parse_args()
    chunks = load_chunks()
    retriever = Retriever(chunks)
    agent = EvidenceAgent(retriever, mode='extractive')  # default min_coverage=0.40
    questions = load_questions(Path(args.questions) if args.questions else None)
    rows = []
    for q in questions:
        r = agent.answer(q['question'])
        markers = set(re.findall(r'\[(E\d+)\]', r['answer']))
        citation_markers = {c['marker'] for c in r['citations']}
        rows.append({
            'id': q['id'], 'answerable': q['answerable'], 'type': q.get('question_type'),
            'answered': r['answered'], 'latency_ms': r['latency_ms'],
            'citation_valid': (bool(citation_markers) and markers <= citation_markers) if r['answered'] else True,
            'question': q['question'],
        })
    ans = [x for x in rows if x['answerable']]
    unans = [x for x in rows if not x['answerable']]
    metrics = {
        'n_total': len(rows), 'n_answerable': len(ans), 'n_unanswerable': len(unans),
        'answerable_answered': sum(x['answered'] for x in ans),
        'answerable_coverage': round(sum(x['answered'] for x in ans) / len(ans), 4),
        'unanswerable_refused': sum(not x['answered'] for x in unans),
        'unanswerable_refusal_rate': round(sum(not x['answered'] for x in unans) / len(unans), 4),
        'gate_accuracy': round((sum(x['answered'] for x in ans) + sum(not x['answered'] for x in unans)) / len(rows), 4),
        'latency_p50_ms': round(statistics.median([x['latency_ms'] for x in rows]), 1),
        'latency_p95_ms': round(quantile([x['latency_ms'] for x in rows], 0.95), 1),
    }
    report = {
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'evaluation_set': args.evaluation_set,
        'mode': 'extractive',
        'note': ('Gate behavior diagnostic on the locked holdout set. The 0.40 gate was fixed on dev before this set; not answer semantic accuracy. ' if args.evaluation_set == 'holdout' else 'Gate behavior diagnostic only. The 0.40 coverage gate was chosen after inspecting this same draft set; not a held-out evaluation and not answer semantic accuracy. ') + 'Extractive citation markers are derived from the same used-evidence list by construction, so they are not an independent citation-support metric.',
        'metrics': metrics,
        'false_negatives': [x['id'] + ' · ' + x['question'] for x in ans if not x['answered']],
        'false_positives': [x['id'] + ' · ' + x['question'] for x in unans if x['answered']],
        'rows': rows,
    }
    out = ROOT / 'eval' / 'reports'
    out.mkdir(parents=True, exist_ok=True)
    (out / f'{args.stem}.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    md = []
    md.append('# EvidenceAgent — Extractive Baseline Diagnostic v0')
    md.append('')
    md.append('Offline extractive mode. **Gate behavior only; not answer accuracy and not a held-out result.**' if args.evaluation_set == 'dev' else 'Offline extractive mode. **Gate behavior diagnostic on the locked holdout set; not answer semantic accuracy.**')
    md.append('')
    md.append('| Metric | Value |')
    md.append('|---|---:|')
    for k, v in metrics.items():
        md.append(f'| {k} | {v} |')
    md.append('')
    md.append('The 0.40 evidence-coverage gate was chosen after inspecting the dev set. Holdout diagnostic only; not answer semantic accuracy.' if args.evaluation_set == 'holdout' else 'The 0.40 evidence-coverage gate was chosen after inspecting this same 50-question draft set. Treat as diagnostic; need a separate dev/test split later.')
    md.append('')
    md.append('Extractive citation markers are derived from the same used-evidence list by construction; citation consistency is not an independent quality metric. No semantic answer accuracy was judged here.')
    md.append('')
    md.append('False negatives (answerable but refused):')
    for x in report['false_negatives']: md.append('- ' + x)
    md.append('')
    md.append('False positives (unanswerable but not refused):')
    for x in report['false_positives']: md.append('- ' + x)
    (out / f'{args.stem}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    print('saved eval/reports/' + args.stem + '.{json,md}')


if __name__ == '__main__':
    main()
