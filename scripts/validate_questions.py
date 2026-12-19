from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from evidence_agent.text import normalize_for_match  # noqa: E402
from evidence_agent.corpus import load_chunks  # noqa: E402


def main() -> None:
    qpath = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'eval' / 'draft_questions.v0.jsonl'
    qs = [json.loads(l) for l in qpath.read_text(encoding='utf-8').splitlines() if l.strip()]
    raw = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'data' / 'raw' / 'fastapi-zh').glob('*.md')}
    raw_norm = {k: normalize_for_match(v) for k, v in raw.items()}
    failures = []
    for q in qs:
        if q['answerable']:
            if not q['source_files'] or not q['evidence_quotes']:
                failures.append((q['id'], 'answerable without sources/quotes'))
            for sf in q['source_files']:
                if sf not in raw: failures.append((q['id'], 'unknown source ' + sf))
            for quote in q['evidence_quotes']:
                nq = normalize_for_match(quote)
                if not any(nq and nq in raw_norm.get(sf, '') for sf in q['source_files']):
                    failures.append((q['id'], 'quote not found: ' + quote[:70].replace('\n', '\\n')))
        else:
            if q['source_files'] or q['evidence_quotes'] or q['reference_answer']:
                failures.append((q['id'], 'unanswerable has non-empty evidence/answer'))
    print('questions:', len(qs), 'failures:', len(failures))
    for f in failures[:30]: print('FAIL', f)
    chunks = load_chunks()
    cn = [normalize_for_match(c.text) for c in chunks]
    missing_chunks = []
    for q in qs:
        if not q['answerable']: continue
        gold = set()
        for quote in q['evidence_quotes']:
            nq = normalize_for_match(quote)
            hits = [c.id for c, nt in zip(chunks, cn) if nq and nq in nt]
            if hits: gold.update(hits)
            else: missing_chunks.append((q['id'], quote[:60].replace('\n', '\\n')))
        if not gold: print('NO GOLD CHUNKS', q['id'])
    print('quotes without a chunk match:', len(missing_chunks))
    for m in missing_chunks[:15]: print('MISSING CHUNK', m)
    # how many answerable q have every evidence quote mapped
    print('answerable:', sum(q['answerable'] for q in qs), 'unanswerable:', sum(not q['answerable'] for q in qs))

if __name__ == '__main__':
    main()
