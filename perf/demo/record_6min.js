// Records the six-minute demo of the running Masader stack. Narration clips are mixed in afterwards
// at the times written to narr/timeline.json.
const { chromium } = require('playwright');
const fs = require('fs');
const { execSync, spawn } = require('child_process');
const path = require('path');
// Work folder for the raw capture and narration clips. Not the shared temp dir: a private folder next to this script by default.
const S = process.env.DEMO_DIR || path.resolve(__dirname, 'work');
const REPO = process.env.REPO_DIR || path.resolve(__dirname, '../..');
const BASE = 'http://127.0.0.1:8000';
// Keys of the local demo database, passed in the environment (never read from or written to a file here).
const KEY = process.env.DEMO_ADMIN_KEY;
const REV = process.env.DEMO_REVIEWER_KEY;
if (!KEY || !REV) { console.error('set DEMO_ADMIN_KEY and DEMO_REVIEWER_KEY'); process.exit(2); }
const ARCH = 'data:image/png;base64,' + fs.readFileSync(`${REPO}/docs/architecture.png`).toString('base64');
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const css = `body{margin:0;font-family:Carlito,Calibri,Arial,sans-serif;background:#0f2742;color:#fff;display:flex;
 align-items:center;justify-content:center;height:100vh} .c{width:1120px;padding:30px 40px 90px} h1{font-size:54px;margin:0 0 12px}
 h2{font-size:30px;font-weight:400;margin:0 0 22px;color:#cfe0f5} p{font-size:23px;line-height:1.45;color:#e8eef7}
 .tag{display:inline-block;background:#f5b041;color:#1b1b1b;padding:6px 14px;border-radius:6px;font-weight:700;font-size:19px}
 table{border-collapse:collapse;font-size:21px;width:100%} td,th{padding:8px 12px;border-bottom:1px solid #35557a;text-align:left;vertical-align:top}
 th{color:#9fc0e8;font-weight:400} .ok{color:#7ee2a8} .miss{color:#f5b041} .bad{color:#ff8a80}
 .cols{display:flex;gap:26px} .col{flex:1;background:#16365a;border-radius:10px;padding:18px 22px} .col h3{margin:0 0 10px;font-size:19px;color:#9fc0e8;font-weight:400;text-transform:uppercase;letter-spacing:1px}
 .col p{font-size:22px;margin:0 0 10px} .meta{font-size:17px !important;color:#b9cde6 !important} mark{background:#f5b041;color:#111;padding:0 3px;border-radius:3px}
 pre{font:15px/1.5 "DejaVu Sans Mono",monospace;background:#0a1b30;padding:16px 18px;border-radius:8px;white-space:pre-wrap;margin:0} .hl{background:#5a4a12;color:#ffe9a8}
 .log{font:17px/1.5 "DejaVu Sans Mono",monospace;background:#0a1b30;padding:12px 16px;border-radius:8px;margin-top:16px;min-height:118px}`;
const card = (inner) => `<html><head><style>${css}</style></head><body><div class="c">${inner}</div></body></html>`;
async function caption(page, text) {
  await page.evaluate((t) => { let d = document.getElementById('__cap');
    if (!d) { d = document.createElement('div'); d.id = '__cap';
      d.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:18px;width:1120px;z-index:99999;box-sizing:border-box;' +
        'background:rgba(10,20,35,.92);color:#fff;font:21px/1.35 Carlito,Arial,sans-serif;padding:11px 20px;border-radius:8px;text-align:center;pointer-events:none';
      document.body.appendChild(d); }
    d.textContent = t; }, text);
}
const DUR = JSON.parse(fs.readFileSync(`${S}/narr/dur.json`, 'utf8'));
const TIMELINE = []; let T0 = 0;
function narrate(key) { const start = Date.now(); TIMELINE.push({ key, t: (start - T0) / 1000 });
  return { done: (pad = 1500) => new Promise(r => setTimeout(r, Math.max(0, start + DUR[key] * 1000 + pad - Date.now()))) }; }
async function api(method, url, body) {
  const r = await fetch(BASE + url, { method, headers: { 'X-API-Key': KEY, 'Content-Type': 'application/json', 'Idempotency-Key': 'demo-' + Date.now() },
    body: body ? JSON.stringify(body) : undefined }); return r.json(); }

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, recordVideo: { dir: `${S}/raw`, size: { width: 1280, height: 720 } } });
  const page = await ctx.newPage(); T0 = Date.now();
  const wait = (ms) => page.waitForTimeout(ms);
  let n;

  // 1. Title and what is real
  await page.setContent(card(`<h1>Masader</h1><h2>Evidence-labelled research briefs · implementation demo</h2>
    <p>Mariam Alshamsi · MAAI7102 Software Engineering and Programming · Fall 2026</p>
    <p><span class="tag">NARRATION: AI-GENERATED VOICE</span></p>
    <p style="font-size:20px;color:#b9cde6">Screen capture of the running system, recorded 29 November 2026.</p>`));
  await wait(700); n = narrate('s1'); await n.done();
  await page.setContent(card(`<h2>What is real in this recording</h2><table>
    <tr><th>Part</th><th>In this recording</th></tr>
    <tr><td>API, Celery workers, scheduler, PostgreSQL, Redis</td><td class="ok">real processes, running now</td></tr>
    <tr><td>Evidence rules, validator, leases, recovery</td><td class="ok">real code paths</td></tr>
    <tr><td>Model calls in the live part</td><td class="miss">labelled simulator (no API key on this machine)</td></tr>
    <tr><td>Articles in the live part</td><td class="miss">synthetic 37-item corpus</td></tr>
    <tr><td>Briefs shown from 3:40 onward</td><td class="ok">saved output of real Claude models on real news (GitHub Actions run 46256994852)</td></tr></table>`));
  n = narrate('s1b'); await n.done();

  // 2. Architecture
  await page.setContent(`<html><body style="margin:0;background:#fff;display:flex;justify-content:center;align-items:flex-start;height:100vh">
    <img id="arch" src="${ARCH}" style="max-width:100%;max-height:640px;transition:transform 9s ease;transform-origin:45% 40%"></body></html>`);
  await caption(page, 'The system as implemented: FastAPI, eight Celery stages on two worker pools, PostgreSQL with pgvector, Redis.');
  n = narrate('s2'); await wait(5000);
  await page.evaluate(() => { document.getElementById('arch').style.transform = 'scale(1.9)'; });
  await n.done();

  // 3. Request in the web form
  await page.goto(BASE + '/');
  await caption(page, 'The web form of the running API at http://127.0.0.1:8000');
  n = narrate('s3'); await wait(1200);
  await page.fill('#key', KEY);
  await page.fill('#question', '');
  await page.type('#question', 'What happened to commercial shipping in the last 7 days, and how did Gulf and Indian officials respond?', { delay: 22 });
  await n.done(400);
  await page.click('button[type=submit]');
  const first = await Promise.race([
    page.waitForSelector('text=A few questions first', { timeout: 60000 }).then(() => 'q'),
    page.waitForSelector('iframe', { timeout: 60000 }).then(() => 'f')]);
  if (first === 'q') {
    await caption(page, 'The planner asks at most three questions before any model stage is paid for.');
    n = narrate('s4'); await n.done(300);
    await page.click('text=Send answers');
  }
  await caption(page, 'The report is running: the counter shows stages done out of eight (model latency is simulated).');
  n = narrate('s5');
  await page.waitForSelector('iframe', { timeout: 240000 }); await n.done();
  const reportId = (await page.textContent('#out')).match(/rep_[A-Za-z0-9]+/)[0];
  const iframe = page.locator('iframe'); await iframe.scrollIntoViewIfNeeded();
  await caption(page, 'Delivered. The brief opens in a sandboxed frame with its "simulated" banner and evidence labels.');
  n = narrate('s6');
  const box = await iframe.boundingBox(); await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await wait(4500);
  for (let i = 0; i < 14; i++) { await page.mouse.wheel(0, 110); await wait(800); }
  await n.done();
  await caption(page, 'The method section at the end of the brief: counts, dropped claims, prompt and rule versions.');
  n = narrate('s6b');
  for (let i = 0; i < 30; i++) { await page.mouse.wheel(0, 400); await wait(120); }
  await n.done();

  // 4. One sentence against its source
  const rep = await api('GET', `/v1/reports/${reportId}`);
  const f = rep.findings.find(x => x.label === 'corroborated' && /18 percent/.test(x.text)) || rep.findings.find(x => x.label === 'corroborated');
  const wire = f.sources.find(s => /Wire/.test(s.outlet)) || f.sources[0];
  const other = f.sources.find(s => s.origin_group !== wire.origin_group);
  const hl = (t) => esc(t).replace(/(18 percent)/g, '<mark>$1</mark>').replace(/(week to 15 October)/g, '<mark>$1</mark>');
  await page.setContent(card(`<h2>One sentence against its source · GET /v1/reports/${reportId} · finding ${f.id}</h2>
   <div class="cols"><div class="col"><h3>Sentence in the brief</h3><p>${hl(f.text)}</p>
     <p class="meta">Label: <b>${f.label}</b> · ${esc(f.reliability.reason)}</p></div>
   <div class="col"><h3>Passage it cites</h3><p>${hl(wire.passage)}</p>
     <p class="meta">${esc(wire.outlet)} · tier ${wire.tier} · published ${wire.published.slice(0, 10)} · origin group ${wire.origin_group}</p>
     ${other ? `<p style="font-size:19px;margin-top:14px">${hl(other.passage)}</p><p class="meta">${esc(other.outlet)} · tier ${other.tier} · published ${other.published.slice(0, 10)} · origin group ${other.origin_group}</p>` : ''}</div></div>`));
  await caption(page, 'Text taken from the report\'s own JSON record. "(fixture)" marks the synthetic corpus.');
  n = narrate('s7'); await n.done(1200);

  // 4b. Reviewer approval and publication
  const pubRes = await fetch(BASE + `/v1/reports/${reportId}/publish`, { method: 'POST', headers: { 'X-API-Key': REV, 'Idempotency-Key': 'pub-' + Date.now() } });
  const pub = await pubRes.json();
  await page.setContent(card(`<h2>Reviewer approval · POST /v1/reports/${reportId}/publish (reviewer key)</h2>
    <pre>HTTP ${pubRes.status}\n${esc(JSON.stringify(pub, null, 1)).slice(0, 500)}</pre>
    <p style="font-size:21px;margin-top:16px">Only a key with the reviewer or admin role may publish. The decision is written to the audit log.</p>`));
  await caption(page, 'The reviewer publishes the delivered brief.');
  n = narrate('s7b'); await wait(5200);
  await page.goto(`${BASE}/r/${reportId}`);
  await caption(page, `Public page of the published brief: ${BASE}/r/${reportId} (no key needed).`);
  await wait(1200); for (let i = 0; i < 4; i++) { await page.mouse.wheel(0, 160); await wait(700); }
  await n.done(900);

  // 5. Worker failure
  const board = (rows, log, head) => card(`<h2>${head}</h2><table><tr><th>Stage</th><th>Status</th><th>Attempts</th></tr>${rows}</table><div class="log">${log}</div>`);
  const LOG = []; let rid2 = null, head = 'Worker failure · live status from GET /v1/reports/…';
  const order = ['collect', 'dedup', 'extract', 'verify', 'label', 'write', 'validate', 'render'];
  const t5 = Date.now(); const stamp = () => ((Date.now() - t5) / 1000).toFixed(1).padStart(5) + ' s  ';
  async function refresh() {
    const d = rid2 ? await api('GET', `/v1/reports/${rid2}`) : { status: '-', stages: [] };
    const by = Object.fromEntries((d.stages || []).map(s => [s.stage, s]));
    const rows = order.map(s => { const x = by[s] || { status: 'pending', attempts: 0 };
      const cls = x.status === 'done' ? 'ok' : x.status === 'running' ? 'miss' : '';
      return `<tr><td>${s}</td><td class="${cls}">${x.status}</td><td class="${x.attempts > 1 ? 'miss' : ''}">${x.attempts}</td></tr>`; }).join('');
    const html = `<h2>${head}${rid2 ? ' · report status: ' + d.status : ''}</h2><table><tr><th>Stage</th><th>Status</th><th>Attempts</th></tr>${rows}</table><div class="log">${LOG.slice(-4).map(esc).join('<br>')}</div>`;
    await page.evaluate((h) => { document.querySelector('.c').innerHTML = h; }, html);
    return { d, by };
  }
  await page.setContent(card('')); await refresh();
  await caption(page, 'A second request; the table below is refreshed from the API every 300 ms.');
  n = narrate('s8');
  await n.done(-1500);
  const r2 = await api('POST', '/v1/requests', { topic: 'Commercial shipping through the Strait of Hormuz',
    questions: ['What did insurers and port authorities report about shipping through the strait this week?'],
    from: '2026-10-12', to: '2026-10-19', geography: ['OMN', 'ARE', 'IND'], sources: { prefer: ['official'] } });
  rid2 = r2.report_id; head = `Worker failure · live status of ${rid2}`; LOG.push(stamp() + `POST /v1/requests -> ${rid2} (${r2.status})`);
  let killed = false, s9 = null, s10 = null, final = null;
  for (let i = 0; i < 400; i++) {
    const { d, by } = await refresh();
    if (!killed && by.extract && by.extract.status === 'running') {
      await wait(700);
      const pids = execSync('pgrep -f "celery_app worker -Q [l]lm" || true').toString().trim().split('\n').filter(Boolean);
      execSync('pkill -9 -f "celery_app worker -Q [l]lm" || true'); killed = true;
      LOG.push(stamp() + `SIGKILL sent to worker-llm (${pids.length} processes: ${pids.slice(0, 5).join(', ')})`);
      await caption(page, 'The model worker was killed with SIGKILL while extract was running. Lease: 18 s (shortened for the demo).');
      s9 = narrate('s9');
      setTimeout(() => { spawn(process.env.DEMO_START_LLM || `${S}/stack.sh`, ['llm'], { detached: true, stdio: 'ignore' }).unref(); LOG.push(stamp() + 'a new worker-llm process was started'); }, 2500);
    }
    if (killed && !s10 && by.extract && by.extract.attempts >= 2) {
      LOG.push(stamp() + 'lease expired -> extract claimed again (attempt 2)');
      await refresh(); await s9.done(300); s10 = narrate('s10');
      await caption(page, 'Extract ran a second time; every other stage ran once.');
    }
    if (['delivered', 'in_review', 'failed'].includes(d.status)) { final = d.status; LOG.push(stamp() + 'report ' + d.status); await refresh(); break; }
    await wait(300);
  }
  if (s10) await s10.done(1500); else if (s9) await s9.done();
  console.log('kill scene final', final);

  // 6. Why the retry cannot commit twice
  const src = fs.readFileSync(`${REPO}/masader/pipeline/kit.py`, 'utf8').split('\n');
  const a = src.findIndex(l => l.startsWith('def commit('));
  const code = src.slice(a, a + 9).map((l, i) => { const t = esc(l.length > 104 ? l.slice(0, 104) + ' …' : l);
    return /status='running' AND lease_owner|if n != 1|return False/.test(l) ? `<span class="hl">${String(a + 1 + i).padStart(3)}  ${t}</span>` : `${String(a + 1 + i).padStart(3)}  ${t}`; }).join('\n');
  await page.setContent(card(`<h2>masader/pipeline/kit.py · the fenced commit</h2><pre>${code}</pre>
    <p style="font-size:21px;margin-top:18px">A stage's rows and its <b>done</b> status are written in one transaction, and only if
    <b>status = 'running' AND lease_owner = this worker</b>. A worker that lost its lease updates 0 rows and returns False.</p>`));
  await caption(page, 'The actual source file, lines ' + (a + 1) + ' to ' + (a + 9) + '.');
  n = narrate('s11'); await n.done(1200);

  // 7. A real quality miss (saved output of the real models)
  await page.goto('file://' + REPO + '/eval/results/live_reserve/brief_SD01.html');
  await caption(page, 'Saved brief from the held-out run with real Claude models and real news (eval/results/live_reserve/brief_SD01.html).');
  n = narrate('s12'); await wait(6000);
  for (let i = 0; i < 9; i++) { await page.mouse.wheel(0, 90); await wait(1100); }
  const rows = JSON.parse(fs.readFileSync(`${REPO}/eval/results/live_reserve/judge_rows.json`, 'utf8')).delivered.filter(r => r.report === 'SD01');
  await n.done(600);
  await page.setContent(card(`<h2>Request SD01: "Security of commercial shipping in the Red Sea and Bab el-Mandeb"</h2><table>
    <tr><th>Sentence in the delivered brief</th><th>Judge: supported?</th><th>Judge: answers the question?</th></tr>
    ${rows.map(r => `<tr><td>${esc(r.text || r.assertion)}</td><td class="ok">${esc(r.label)}</td><td class="bad">${String(r.relevant) === 'True' || r.relevant === true ? 'yes' : 'no'}</td></tr>`).join('')}</table>
    <p style="font-size:20px;margin-top:16px">Source: eval/results/live_reserve/judge_rows.json · judge: Claude Opus 5.5, a model the pipeline does not use.</p>`));
  await caption(page, 'True to the source, but not useful: supported 3 of 3, relevant 0 of 3.');
  n = narrate('s13'); await n.done(1200);

  // 8. Results
  await page.setContent(card(`<h2>Measured with real Claude models on real news (automated judge, not yet people)</h2><table>
    <tr><th>Real requests</th><th>First final test · 10 requests</th><th>Stricter candidate · 6 unseen requests, one run</th></tr>
    <tr><td>Sentences fully supported (target 90%)</td><td class="miss">103 of 138 = 74.6%</td><td>16 of 16 (too few to prove the target)</td></tr>
    <tr><td>Sentences that answer the question</td><td class="miss">54 of 138 = 39%</td><td class="miss">10 of 16</td></tr>
    <tr><td>Useful sentences per brief</td><td>4.0</td><td class="miss">1.67 · 3 of 6 briefs empty</td></tr>
    <tr><td>Invented citations</td><td class="ok">0</td><td class="ok">0</td></tr>
    <tr><td>Release gate</td><td>released as v1.0.0</td><td class="bad">not passed (10 of 12 checks) · not released</td></tr></table>
    <p style="font-size:20px;margin-top:16px">All numbers and run ids: docs/review_round_results.md</p>`));
  n = narrate('s14'); await n.done(1200);

  // 9. Close
  await page.setContent(card(`<h2>Where it stands</h2><table>
    <tr><td class="ok">Tested</td><td>173 automated tests, 0 failed, 0 skipped, on real PostgreSQL, Redis and workers · 12 of 12 failure drills</td></tr>
    <tr><td class="ok">Works</td><td>Request to brief end to end · reviewer publication · recovery from a killed worker</td></tr>
    <tr><td class="miss">Not met</td><td>90% supported-sentence target · human scoring · cloud deployment</td></tr>
    <tr><td>Next</td><td>Wider retrieval so briefs are not empty · loosen two over-blocking rules · two people score the results</td></tr></table>
    <p style="margin-top:26px"><span class="tag">Thank you</span></p>
    <p style="font-size:18px;color:#b9cde6">Narration: AI-generated voice (Kokoro text-to-speech) reading a script written with Claude. Screen: the running system; live part in simulated model mode.</p>`));
  n = narrate('s14b'); await n.done(600);
  n = narrate('s15'); await n.done(2500);

  const vid = page.video(); await ctx.close(); await browser.close();
  fs.writeFileSync(`${S}/raw_path.txt`, await vid.path()); fs.writeFileSync(`${S}/narr/timeline.json`, JSON.stringify(TIMELINE));
  console.log('report', reportId, 'timeline', JSON.stringify(TIMELINE));
})().catch((e) => { console.error(e); process.exit(1); });
