const state = { stats: null, examples: [], loading: false, lastResult: null };
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const PLACEHOLDER = $('#result').innerHTML;

const MODE_LABELS = { auto: '自动', extractive: '离线抽取基线', deepseek: 'DeepSeek 生成' };
const RETRIEVAL_LABELS = { bm25: 'BM25', vector: 'TF-IDF 向量', hybrid: '混合检索 RRF', hybrid_rerank: '混合 + 特征重排' };

function renderSnapshot(report) {
  const wrap = $('#snapshotBars');
  if (!report || !report.summary) {
    wrap.innerHTML = '<p class="snapshot-note">评测报告尚未生成。</p>';
    return;
  }
  const order = ['bm25', 'vector', 'hybrid', 'hybrid_rerank'];
  wrap.innerHTML = order.map((m) => {
    const s = report.summary[m];
    const value = s ? s.mrr_at_10 : 0;
    const best = m === 'hybrid_rerank' ? ' best' : '';
    return `<div class="snapshot-row${best}"><span class="bar-label">${RETRIEVAL_LABELS[m]}</span><span class="bar-track"><span class="bar-fill" style="width:${Math.max(2, value * 100).toFixed(1)}%"></span></span><span class="bar-value">${value.toFixed(3)}</span></div>`;
  }).join('');
  const ds = report.dataset || {};
  const best = report.summary.hybrid_rerank || report.summary.hybrid || {};
  $('#snapshotMeta').textContent = `${report.split || 'dev'} · ${ds.n_answerable || 35} 道可回答题 · Hit@5 ${((best.hit_at_5 || 0) * 100).toFixed(0)}%`;
}

function renderExamples(examples) {
  const box = $('#examples');
  box.innerHTML = examples.map((e, i) => `<button type="button" class="example${e.label.includes('不可') ? ' danger' : ''}" data-i="${i}">${esc(e.label)}</button>`).join('');
  box.querySelectorAll('.example').forEach((btn) => btn.addEventListener('click', () => {
    const ex = state.examples[Number(btn.dataset.i)];
    if (ex) { $('#question').value = ex.question; $('#question').focus(); }
  }));
}

function applyStats(stats) {
  state.stats = stats;
  $('#statDocs').textContent = stats.docs;
  $('#statChunks').textContent = stats.chunks;
  if (stats.retrieval_report && stats.retrieval_report.dataset) $('#statQuestions').textContent = stats.retrieval_report.dataset.n_total || 50;
  renderSnapshot(stats.retrieval_report || null);
  const pill = $('#serviceStatus');
  const hint = $('#modeHint');
  const dsOption = $('#mode option[value="deepseek"]');
  if (stats.has_deepseek_key) {
    pill.innerHTML = '<span class="pulse"></span><span>DeepSeek 已配置</span>';
    hint.textContent = '自动模式：通过本地 .env 中的 DeepSeek API 生成；回答会校验引用编号，证据不足则拒答。';
  } else {
    pill.classList.add('offline');
    pill.innerHTML = '<span class="pulse"></span><span>离线基线 · 未配置 Key</span>';
    dsOption.disabled = true;
    dsOption.textContent = 'DeepSeek 生成（需 API Key）';
    hint.textContent = '未检测到 DEEPSEEK_API_KEY：当前用离线抽取基线演示检索与引用；配置本地 .env 后可启用 DeepSeek 生成与拒答。';
  }
}

function formatAnswer(text) {
  return esc(text).replace(/\[(E\d+)\]/g, (_, mark) => `<button type="button" class="cite-ref" data-ref="${mark}">${mark}</button>`);
}

function renderResult(r) {
  const box = $('#result');
  box.className = 'result';
  const answered = !!r.answered;
  const verdict = answered ? '<span class="verdict ok">✓ 有证据支持</span>' : '<span class="verdict refuse">! 证据不足 · 已拒答</span>';
  const meta = [MODE_LABELS[r.mode] || r.mode, RETRIEVAL_LABELS[r.retrieval_mode] || r.retrieval_mode, `${Math.round(r.latency_ms || 0)} ms`].map((x) => `<span class="meta-chip">${esc(x)}</span>`).join('');
  let html = `<div class="answer-head">${verdict}${meta}</div><p class="answer-text${answered ? '' : ' answer-refuse'}">${formatAnswer(r.answer)}</p><hr class="result-sep">`;
  const cited = new Set((r.citations || []).map((c) => c.marker));
  html += `<div class="section-title"><span>检索证据</span><span class="mono">top ${r.evidence.length} · ${esc(r.retrieval_mode)}</span></div><div class="evidence-list">`;
  r.evidence.forEach((e) => {
    const heading = (e.heading_path && e.heading_path.length > 1) ? e.heading_path.slice(1).join(' › ') : e.doc_title;
    const text = e.excerpt || '';
    const isCited = cited.has(e.marker) ? ' is-cited' : '';
    const limit = isCited ? 520 : 260;
    const preview = text.length > limit ? text.slice(0, limit).replace(/\s+/g, ' ').trim() + '…' : text;
    const more = text.length > limit ? `<details class="ev-details"><summary>展开完整片段</summary><p class="ev-text">${esc(text)}</p></details>` : '';
    html += `<article class="evidence-card${isCited}" id="ev-${e.marker}"><div class="ev-head"><span class="ev-marker">${e.marker}</span><span class="ev-source">${esc(e.source_file)}</span><span class="ev-score">score ${Number(e.score).toFixed(3)}</span><a class="ev-link" href="${esc(e.url)}" target="_blank" rel="noreferrer">原文 ↗</a></div><div class="ev-heading">${esc(heading)}</div><p class="ev-text">${esc(preview)}</p>${more}</article>`;
  });
  html += '</div>';
  if (r.trace && r.trace.length) {
    html += `<details class="trace-box"><summary>查看执行轨迹 · ${r.trace.length} 步</summary><pre>${esc(JSON.stringify(r.trace, null, 2))}</pre></details>`;
  }
  box.innerHTML = html;
}

function renderError(message) {
  const box = $('#result');
  box.className = 'result';
  box.innerHTML = `<div class="error-box"><strong>请求没有完成</strong><br>${esc(message)}</div><p class="try-again">调整问题或切换回答模式后再试。</p>`;
}

function setLoading(loading) {
  state.loading = loading;
  const btn = $('#askBtn');
  btn.disabled = loading;
  btn.querySelector('span').textContent = loading ? '正在校验…' : '校验答案';
}

function parseSseBlock(block) {
  let event = 'message';
  const dataLines = [];
  for (const raw of block.split('\n')) {
    const line = raw.replace(/\r$/, '');
    if (line.startsWith('event:')) event = line.slice(6).trim();
    else if (line.startsWith('data:')) dataLines.push(line.slice(5).trim());
  }
  if (!dataLines.length) return null;
  try { return { event, data: JSON.parse(dataLines.join('\n')) }; } catch (err) { return null; }
}

async function readSse(response, onEvent) {
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let cut;
    while ((cut = buffer.indexOf('\n\n')) >= 0) {
      const block = buffer.slice(0, cut);
      buffer = buffer.slice(cut + 2);
      const ev = parseSseBlock(block);
      if (ev) onEvent(ev);
    }
  }
  if (buffer.trim()) { const ev = parseSseBlock(buffer); if (ev) onEvent(ev); }
}

async function handleSubmit(e) {
  e.preventDefault();
  if (state.loading) return;
  const question = $('#question').value.trim();
  if (question.length < 2) { $('#question').focus(); return; }
  const payload = { question, mode: $('#mode').value, retrieval_mode: $('#retrieval').value, top_k: 5 };
  setLoading(true);
  const box = $('#result');
  box.className = 'result pending';
  box.innerHTML = `<div class="pending"><div class="pending-line"><span class="spinner"></span><span id="pendingStage">检索证据…</span></div><div class="stage">${esc(RETRIEVAL_LABELS[payload.retrieval_mode])} · ${esc(MODE_LABELS[payload.mode])}</div></div>`;
  const setStage = (s) => { const el = $('#pendingStage'); if (el) el.textContent = s; };
  let draft = { question, mode: payload.mode, retrieval_mode: payload.retrieval_mode, evidence: [], trace: [], citations: [], answered: false, answer: '', latency_ms: 0 };
  let finished = false;
  try {
    const res = await fetch('/api/ask/stream', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    if (!res.ok) {
      let detail = `HTTP ${res.status}`;
      try { const err = await res.json(); detail = err.detail || detail; } catch (_) {}
      renderError(detail); setLoading(false); return;
    }
    await readSse(res, ({ event, data }) => {
      if (event === 'status') setStage(data.label + '…');
      else if (event === 'evidence') {
        Object.assign(draft, { evidence: data.evidence || [], retrieval_mode: data.retrieval_mode, mode: data.mode });
        setStage('证据已取回，正在组织回答…');
      } else if (event === 'answer') {
        Object.assign(draft, data);
        setStage(data.answered ? '引用校验中…' : '证据不足，已拒答');
      } else if (event === 'trace') {
        draft.trace = data.trace || []; draft.latency_ms = data.latency_ms || 0;
      } else if (event === 'done') {
        draft.latency_ms = data.latency_ms || draft.latency_ms;
        renderResult(draft); state.lastResult = draft; finished = true; setLoading(false);
      } else if (event === 'error') {
        renderError(data.message || '服务返回错误'); finished = true; setLoading(false);
      }
    });
    if (!finished) { renderError('事件流提前结束，请查看后端日志。'); setLoading(false); }
  } catch (err) {
    renderError(err && err.message ? err.message : String(err));
    setLoading(false);
  }
}

async function init() {
  $('#askForm').addEventListener('submit', handleSubmit);
  $('#result').addEventListener('click', (e) => {
    const btn = e.target.closest('.cite-ref');
    if (!btn) return;
    const target = document.getElementById('ev-' + btn.dataset.ref);
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
  try {
    const [statsRes, exRes] = await Promise.all([fetch('/api/stats'), fetch('/api/examples')]);
    if (statsRes.ok) applyStats(await statsRes.json());
    if (exRes.ok) { const ex = await exRes.json(); state.examples = ex.examples || []; renderExamples(state.examples); }
    const params = new URLSearchParams(location.search);
    if (params.get('q')) {
      $('#question').value = params.get('q');
      if (params.get('mode')) $('#mode').value = params.get('mode');
      if (params.get('retrieval')) $('#retrieval').value = params.get('retrieval');
      setTimeout(() => $('#askForm').requestSubmit(), 120);
    }
  } catch (err) {
    $('#serviceStatus').innerHTML = '<span class="pulse"></span><span>无法连接后端</span>';
    $('#modeHint').textContent = '请确认已运行：python -m evidence_agent.cli serve';
  }
}

document.addEventListener('DOMContentLoaded', init);
