"""Second-judge (deepseek-reasoner) audit for the locked holdout answer report."""
from __future__ import annotations

import argparse, json, statistics
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from evidence_agent.answer_eval import judge_answer
from evidence_agent.llm import DeepSeekClient, LLMError


def cohen_kappa(a, b):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa = sum(x == 1 for x in a) / n
    pb = sum(x == 1 for x in b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return round((po - pe) / (1 - pe), 4) if pe < 1 else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', default='eval/reports/answer_deepseek_holdout_v0.json')
    ap.add_argument('--chunks', default='data/processed/chunks.jsonl')
    ap.add_argument('--stem', default='answer_deepseek_holdout_judge2_v0')
    ap.add_argument('--model', default='deepseek-reasoner')
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()

    report = json.loads(Path(args.report).read_text(encoding='utf-8'))
    chunks = {}
    with open(args.chunks, encoding='utf-8') as f:
        for line in f:
            c = json.loads(line); chunks[c['id']] = c

    rows = [r for r in report['rows'] if r.get('answerable') and r.get('answered') is True and r.get('judge') is not None]
    if args.limit: rows = rows[:args.limit]
    client = DeepSeekClient(model=args.model)
    out = []
    started = datetime.now(timezone.utc).isoformat()
    for i, r in enumerate(rows, 1):
        cits = [{'marker': m, 'excerpt': chunks[cid]['text']} for m, cid in zip(r.get('citation_markers', []), r.get('cited_chunk_ids', []))]
        try:
            j2 = judge_answer(client, r['question'], r['reference_answer'], r['answer'], cits)
            j1 = r['judge']
            out.append({
                'id': r['id'], 'question': r['question'], 'answerable': r['answerable'],
                'answered': r['answered'], 'answer': r['answer'], 'reference_answer': r['reference_answer'],
                'citation_markers': r.get('citation_markers', []), 'cited_chunk_ids': r.get('cited_chunk_ids', []),
                'judge_primary': {'correct': j1['correct'], 'citations_support': j1['citations_support'], 'rationale': j1.get('rationale','')},
                'judge_second': j2,
            })
            print(f"{i}/{len(rows)} {r['id']} primary={j1['correct']}/{j1['citations_support']} second={j2['correct']}/{j2['citations_support']}", flush=True)
        except Exception as exc:
            print(f"ERROR {r['id']} {type(exc).__name__}: {exc}", flush=True)
            out.append({'id': r['id'], 'error': f'{type(exc).__name__}: {exc}'})

    js = [x for x in out if x.get('judge_second')]
    def k1(x): return int(bool(x['judge_primary']['correct']))
    def k2(x): return int(bool(x['judge_second']['correct']))
    def c1(x): return int(bool(x['judge_primary']['citations_support']))
    def c2(x): return int(bool(x['judge_second']['citations_support']))
    a=[k1(x) for x in js]; b=[k2(x) for x in js]; ca=[c1(x) for x in js]; cb=[c2(x) for x in js]
    summary = {
        'n_judged': len(js), 'errors': len(out)-len(js), 'model': args.model,
        'correct_primary': sum(a), 'correct_second': sum(b),
        'correct_agreement': sum(x==y for x,y in zip(a,b)),
        'correct_kappa': cohen_kappa(a,b),
        'citations_support_primary': sum(ca), 'citations_support_second': sum(cb),
        'citations_support_agreement': sum(x==y for x,y in zip(ca,cb)),
        'citations_support_kappa': cohen_kappa(ca,cb),
        'disagreement_correct_ids': [x['id'] for x in js if k1(x)!=k2(x)],
        'disagreement_citations_ids': [x['id'] for x in js if c1(x)!=c2(x)],
        'second_judge_tokens': sum(int((x['judge_second'].get('usage') or {}).get('total_tokens') or 0) for x in js),
    }
    result = {'generated_at': datetime.now(timezone.utc).isoformat(), 'started_at': started,
              'dataset': report.get('dataset'), 'primary_report': args.report,
              'judge_second': {'model': args.model, 'role': 'second judge, same rubric; not human gold; same provider family'},
              'summary': summary, 'rows': out}
    outdir = Path(args.report).parent
    (outdir / (args.stem + '.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    md = ['# EvidenceAgent — second-judge audit (holdout)', '', f"generated_at: {result['generated_at']}", '', '| Metric | Value |', '|---|---:|']
    for k,v in summary.items(): md.append(f'| {k} | {v} |')
    md += ['', 'Rubric is the same as the primary LLM-as-judge; only the judge model changed (deepseek-reasoner). This is an agreement check, not human ground truth.', '']
    (outdir / (args.stem + '.md')).write_text('\n'.join(md), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print('saved', outdir / (args.stem + '.json'))

if __name__ == '__main__':
    main()
