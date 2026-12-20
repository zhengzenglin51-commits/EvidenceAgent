import json, statistics, glob, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
labels={
  'answer_deepseek_holdout_v0.json':'deepseek_default_holdout',
  'answer_deepseek_v0.json':'deepseek_default_dev',
  'answer_deepseek_tool_loop_holdout_v0.json':'deepseek_tool_loop_holdout',
  'answer_deepseek_tool_loop_dev_v0.json':'deepseek_tool_loop_dev',
  'answer_extractive_holdout_v0.json':'extractive_baseline_holdout',
}
out={'note':'Token accounting only; no monetary price conversion. Derived from stored answer_eval reports.', 'reports':{}}
for fn,label in labels.items():
    d=json.load(open('eval/reports/'+fn,encoding='utf-8')); m=d['metrics']; rows=d['rows']
    us=[r.get('model_usage') or {} for r in rows]
    tt=[u.get('total_tokens',0) or 0 for u in us]
    out['reports'][label]={
      'file':'eval/reports/'+fn,
      'n_total':m['n_total'],'n_answerable':m['n_answerable'],'n_judged':m['judged_count'],
      'answer_tokens':{'total':m['total_answer_tokens'],'prompt':sum(u.get('prompt_tokens',0) or 0 for u in us),'completion':sum(u.get('completion_tokens',0) or 0 for u in us),'cache_hit':sum(u.get('prompt_cache_hit_tokens',0) or 0 for u in us),'cache_miss':sum(u.get('prompt_cache_miss_tokens',0) or 0 for u in us),'per_question_mean':round(statistics.mean(tt),1),'per_question_median':statistics.median(tt),'per_question_max':max(tt),'per_answered_mean':round(m['total_answer_tokens']/m['answerable_answered'],1) if m.get('answerable_answered') else None},
      'judge_tokens':{'total':m['total_judge_tokens'],'per_judged':round(m['total_judge_tokens']/m['judged_count'],1) if m['judged_count'] else None},
      'latency_ms':{'p50':m['latency_p50_ms'],'p95':m['latency_p95_ms'],'mean':round(statistics.mean([r['latency_ms'] for r in rows]),1),'max':max(r['latency_ms'] for r in rows)},
    }
for fn,label in [('answer_deepseek_holdout_judge2_v0.json','deepseek_default_holdout_judge2'),('answer_deepseek_tool_loop_holdout_judge2_v0.json','deepseek_tool_loop_holdout_judge2')]:
    d=json.load(open('eval/reports/'+fn,encoding='utf-8')); s=d['summary']
    out['reports'][label]={'file':'eval/reports/'+fn,'n_judged':s['n_judged'],'second_judge_tokens':s['second_judge_tokens'],'per_judged':round(s['second_judge_tokens']/s['n_judged'],1) if s['n_judged'] else None}
out['retrieval_latency_from_report']={}
rr=json.load(open('eval/reports/retrieval_holdout_v0.json',encoding='utf-8'))
for mode in ['bm25','vector','hybrid','hybrid_rerank']:
    s=rr['metrics'][mode]['summary']; out['retrieval_latency_from_report'][mode]={'p50':s['latency_p50_ms'],'p95':s['latency_p95_ms']}
Path('eval/reports/cost_latency_v0.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=1))