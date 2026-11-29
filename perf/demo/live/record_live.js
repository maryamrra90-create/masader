// Records the live walkthrough of the running Masader stack: a real browser and a real terminal on one X display,
// captured with ffmpeg. Nothing on screen is drawn by this script: it types, clicks and waits like a presenter,
// and writes the time of every step to events.json so that titles can be added afterwards.
//
// Needs: DISPLAY (Xvfb 3840x1080), the stack started by stack.sh, DEMO_DIR/keys.json from `prepare.py init`.
// MODEL_MODE=live uses the real Anthropic API and the real feeds; MODEL_MODE=simulated is the free rehearsal.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync, spawn } = require('child_process');

const REPO = path.resolve(__dirname, '../../..');
const D = process.env.DEMO_DIR || path.join(REPO, 'perf/demo/work');
const OUT = path.join(D, 'out');
fs.mkdirSync(OUT, { recursive: true });
const BASE = 'http://127.0.0.1:8000';
const LIVE = process.env.MODEL_MODE === 'live';
const PY = process.env.PY || 'python';
const KEYS = JSON.parse(fs.readFileSync(path.join(D, 'keys.json'), 'utf8'));
const TOPICS = JSON.parse(fs.readFileSync(path.join(__dirname, 'topics.json'), 'utf8'))[LIVE ? 'live' : 'simulated'];
const FPS = +(process.env.DEMO_FPS || 30);
const W = 1920, H = 1080, DSF = 1.5;                     // one screen region per window; the browser renders at 1.5x
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sh = (cmd, args, opt = {}) => execFileSync(cmd, args, { encoding: 'utf8', ...opt });

const EVENTS = [];
const ev = (name, data = {}) => { const e = { t: Date.now() / 1000, name, ...data }; EVENTS.push(e); console.log(JSON.stringify(e)); return e; };
const saveEvents = () => fs.writeFileSync(path.join(OUT, 'events.json'), JSON.stringify(EVENTS, null, 1));

// ------------------------------------------------------------------------------------------------ pointer
let px = 960, py = 700;
async function pointer(x, y, ms = 650) {                // moves the real X pointer along an eased path
  const steps = Math.max(8, Math.round(ms / 16)); const x0 = px, y0 = py;
  for (let i = 1; i <= steps; i++) {
    const k = i / steps, e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    sh('xdotool', ['mousemove', String(Math.round(x0 + (x - x0) * e)), String(Math.round(y0 + (y - y0) * e))]);
    await sleep(ms / steps);
  }
  px = x; py = y;
}
let chromeTop = 0;                                       // height of the browser's own bars, in CSS px
const toScreen = (b) => ({ x: Math.round(b.x * DSF), y: Math.round((b.y + chromeTop) * DSF), w: Math.round(b.width * DSF), h: Math.round(b.height * DSF) });
async function hover(page, locator, opt = {}) {
  const b = await locator.boundingBox(); if (!b) return null;
  const cx = b.x + (opt.fx ?? 0.5) * b.width, cy = b.y + (opt.fy ?? 0.5) * b.height;
  await pointer(Math.round(cx * DSF), Math.round((cy + chromeTop) * DSF), opt.ms ?? 650);
  await page.mouse.move(cx, cy);
  return b;
}
async function click(page, locator, opt) { await hover(page, locator, opt); await sleep(180); await locator.click(); }
async function typeInto(page, locator, text, delay = 24) {
  await click(page, locator); await locator.press('Control+a'); await locator.press('Delete');
  await locator.pressSequentially(text, { delay });
}
async function wheel(page, dy, stepPx = 60, pause = 16) {   // smooth scroll
  const n = Math.ceil(Math.abs(dy) / stepPx);
  for (let i = 0; i < n; i++) { await page.mouse.wheel(0, Math.sign(dy) * Math.min(stepPx, Math.abs(dy) - i * stepPx)); await sleep(pause); }
}

// ------------------------------------------------------------------------------------------------ terminal
const TM = (args) => sh('tmux', args);
async function term(text, pane = 'demo:0.0', delay = 38) {
  for (const ch of text) { TM(['send-keys', '-t', pane, '-l', ch]); await sleep(delay + Math.random() * 30); }
}
const enter = (pane = 'demo:0.0') => TM(['send-keys', '-t', pane, 'Enter']);
const paneText = (pane = 'demo:0.0') => TM(['capture-pane', '-p', '-t', pane]);
async function waitPane(re, pane = 'demo:0.0', timeout = 300000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) { if (re.test(paneText(pane))) return true; await sleep(250); }
  return false;
}
async function clearPane(pane = 'demo:0.0') { TM(['send-keys', '-t', pane, 'C-l']); await sleep(300); }

async function api(method, url, key, body) {
  const r = await fetch(BASE + url, { method, headers: { 'X-API-Key': key, 'Content-Type': 'application/json', 'Idempotency-Key': 'demo-' + Date.now() + Math.random() },
    body: body ? JSON.stringify(body) : undefined });
  return { status: r.status, body: await r.json().catch(() => ({})) };
}
const iso = (d) => d.toISOString().slice(0, 10);

(async () => {
  // ---------------------------------------------------------------------------------- windows and capture
  const bashrc = path.join(D, 'bashrc');
  fs.writeFileSync(bashrc, `PS1='\\[\\e[38;5;215m\\]masader\\[\\e[0m\\] \\$ '\ncd ${REPO}\nexport PYTHONPATH=${REPO}\nalias python='${PY}'\nclear\n`);
  try { sh('tmux', ['kill-server']); } catch (e) { /* none running */ }
  const tenv = { ...process.env, REQUESTER: KEYS.requester, REVIEWER: KEYS.reviewer, TERM: 'xterm-256color' };
  sh('tmux', ['-f', '/dev/null', 'new-session', '-d', '-s', 'demo', '-x', '108', '-y', '28', `bash --rcfile ${bashrc}`], { env: tenv });
  for (const o of [['status', 'off'], ['pane-border-style', 'fg=colour238'], ['pane-active-border-style', 'fg=colour238']]) TM(['set-option', '-g', ...o]);
  const xterm = spawn('xterm', ['-geometry', `108x28+${W}+0`, '-fa', 'IBM Plex Mono', '-fs', '22', '-bg', '#0c171e', '-fg', '#e9e4d8', '-b', '26', '+sb', '-bc',
    '-e', 'tmux', 'attach', '-t', 'demo'], { env: tenv, stdio: 'ignore' });
  const browser = await chromium.launch({ headless: false, ...(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' }),
    ignoreDefaultArgs: ['--enable-automation'],
    args: ['--window-position=0,0', `--window-size=${W / DSF},${H / DSF}`, `--force-device-scale-factor=${DSF}`, '--no-first-run', '--no-default-browser-check',
      '--test-type', '--disable-infobars', '--hide-crash-restore-bubble', '--disable-features=Translate,MediaRouter', '--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: null });
  const page = await ctx.newPage();
  await page.goto(BASE + '/');
  await sleep(1500);
  const m = await page.evaluate(() => ({ ow: window.outerWidth, oh: window.outerHeight, iw: window.innerWidth, ih: window.innerHeight, dpr: window.devicePixelRatio }));
  chromeTop = m.oh - m.ih;
  ev('geometry', { ...m, chromeTop, W, H, DSF });
  const rec = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-use_wallclock_as_timestamps', '1', '-f', 'x11grab', '-framerate', String(FPS), '-video_size', `${2 * W}x${H}`,
    '-draw_mouse', '1', '-i', `${process.env.DISPLAY}.0+0,0`, '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '14', '-pix_fmt', 'yuv420p', '-copyts',
    path.join(OUT, 'capture.mkv')], { stdio: ['pipe', 'inherit', 'inherit'] });
  await sleep(2500);
  ev('recording_started', { mode: LIVE ? 'live' : 'simulated', fps: FPS });

  // ---------------------------------------------------------------------------------- 1. today's sources
  if (LIVE) {
    ev('ingest_start');
    await term(`python perf/demo/live/prepare.py ingest`); await sleep(500); enter();
    const ok = await waitPane(/Stored \d+ new items\./, 'demo:0.0', 600000);
    ev('ingest_done', { ok, text: paneText() });
    await sleep(3500);
  } else {
    ev('ingest_start');
    await term(`python -m masader.cli seed --fixtures   # rehearsal: synthetic corpus`); await sleep(400); enter();
    await sleep(6000); ev('ingest_done', { ok: true, text: paneText() });
  }

  // ---------------------------------------------------------------------------------- 2. requests in the web page
  const today = new Date(); const from = new Date(today.getTime() - 7 * 864e5);
  async function fillForm(t, question) {
    await typeInto(page, page.locator('#key'), KEYS.requester, 6);
    await typeInto(page, page.locator('#topic'), t.topic, 30);
    await typeInto(page, page.locator('#question'), question, 20);
    await click(page, page.locator('#from')); await page.locator('#from').fill(t.from || iso(from)); await sleep(350);
    await click(page, page.locator('#to')); await page.locator('#to').fill(t.to || iso(today)); await sleep(350);
    await typeInto(page, page.locator('#geo'), t.geography, 30);
  }
  async function submitAndFollow(t, name, onStages) {
    await sleep(700);
    await hover(page, page.locator('button[type=submit]')); await sleep(500);
    ev(name + '_submit', { id: t.id });
    await page.locator('button[type=submit]').click();
    const first = await Promise.race([
      page.waitForSelector('text=A few questions first', { timeout: 90000 }).then(() => 'q'),
      page.waitForSelector('#out p:has-text("Report rep_")', { timeout: 90000 }).then(() => 'p')]).catch(() => 'none');
    if (first === 'q') {
      ev(name + '_questions', { text: await page.locator('#out').innerText() });
      await page.locator('#out').scrollIntoViewIfNeeded(); await sleep(3800);
      await click(page, page.locator('text=Send answers'));
    }
    await page.waitForSelector('#out p:has-text("Report rep_")', { timeout: 90000 });
    const rid = (await page.locator('#out').innerText()).match(/rep_[A-Za-z0-9]+/)[0];
    ev(name + '_accepted', { id: t.id, report_id: rid });
    await wheel(page, 500);
    let last = '', final = null; const t0 = Date.now();
    while (Date.now() - t0 < 420000) {
      const r = await api('GET', `/v1/reports/${rid}`, KEYS.requester);
      const s = JSON.stringify((r.body.stages || []).map((x) => [x.stage, x.status, x.attempts]));
      if (s !== last) { last = s; ev(name + '_stages', { report_id: rid, status: r.body.status, stages: r.body.stages }); }
      if (onStages) await onStages(r.body, rid);
      if (['delivered', 'in_review', 'failed'].includes(r.body.status)) { final = r.body; break; }
      await sleep(150);
    }
    return { rid, final };
  }

  const PARTS = (process.env.DEMO_PARTS || 'takes,review,kill').split(',');
  const takes = [];
  for (const t of PARTS.includes('takes') ? TOPICS : []) {
    try {
      await page.goto(BASE + '/'); await sleep(900);
      ev('take_start', { id: t.id, topic: t.topic, question: t.question });
      await fillForm(t, t.question);
      const { rid, final } = await submitAndFollow(t, 'take');
      if (!final) { ev('take_timeout', { id: t.id }); continue; }
      await page.waitForSelector('iframe', { timeout: 30000 }).catch(() => null);
      ev('take_delivered', { id: t.id, report_id: rid, status: final.status, findings: (final.findings || []).length, cost_usd: final.cost_usd, duration_s: final.duration_s });
      fs.writeFileSync(path.join(OUT, `report_${t.id}.json`), JSON.stringify(final, null, 1));
      const html = await fetch(`${BASE}/v1/reports/${rid}.html`, { headers: { 'X-API-Key': KEYS.requester } }).then((r) => r.text());
      fs.writeFileSync(path.join(OUT, `brief_${t.id}.html`), html);
      await sleep(1200);
      // bring the brief into view and read down it a little; the full check happens on the published page
      const fr = page.locator('iframe');
      if (await fr.count()) {
        let b = await fr.boundingBox(); await wheel(page, b.y - 8); await sleep(600);
        b = await fr.boundingBox(); await pointer(Math.round((b.x + b.width * 0.6) * DSF), Math.round((b.y + chromeTop + 200) * DSF)); await page.mouse.move(b.x + b.width * 0.6, b.y + 200);
        ev('brief_open', { id: t.id, frame: toScreen(b), findings: (final.findings || []).length });
        await sleep(3000);
        if ((final.findings || []).length) { await wheel(page, 520, 14, 34); await sleep(2200); await wheel(page, 700, 14, 30); await sleep(1500); }
        else { ev('empty_brief', { id: t.id, notes: final.notes }); await wheel(page, 300, 12, 34); await sleep(5000); }
      }
      takes.push({ t, rid, final, findings: (final.findings || []).length });
    } catch (e) { ev('take_error', { id: t.id, error: String(e).slice(0, 400) }); }
    saveEvents();
  }

  // ---------------------------------------------------------------------------------- 3. reviewer approval
  const best = takes.filter((x) => x.final.status === 'delivered').sort((a, b) => b.findings - a.findings)[0];
  if (best && PARTS.includes('review')) {
    try {
      ev('review_start', { report_id: best.rid, id: best.t.id });
      await clearPane();
      await term(`R=${best.rid}`); enter(); await sleep(500);
      await term(`curl -sX POST localhost:8000/v1/reports/$R/publish -H "X-API-Key: $REQUESTER" | jq .error.message`); await sleep(500); enter();
      await sleep(3200); ev('review_refused', { text: paneText() });
      await term(`curl -sX POST localhost:8000/v1/reports/$R/publish -H "X-API-Key: $REVIEWER" | jq .`); await sleep(500); enter();
      await sleep(3000); ev('review_published', { text: paneText() });
      await page.goto(`${BASE}/r/${best.rid}`); ev('public_page', { url: `${BASE}/r/${best.rid}` });
      await pointer(1350, 520); await sleep(4000);
      const final = best.final, t = best.t;
      const f = (final.findings || []).find((x) => x.label === 'corroborated') || (final.findings || [])[0];
      if (f) {
        const vp = page.viewportSize() || await page.evaluate(() => ({ width: innerWidth, height: innerHeight }));
        const li = page.locator(`li:has(a[href="#${f.id}"])`).first();
        let lb = await li.boundingBox(); await wheel(page, lb.y - vp.height * 0.38, 16, 26); await sleep(500);
        lb = await li.boundingBox(); await hover(page, li, { fx: 0.2 });
        ev('finding_sentence', { id: t.id, finding: f.id, text: f.text, label: f.label, rect: toScreen(lb) }); await sleep(4500);
        const cite = li.locator(`a[href="#${f.id}"]`).first();
        await hover(page, cite); await sleep(600); ev('cite_click', { finding: f.id }); await cite.click(); await sleep(900);
        const blk = page.locator(`#${f.id}`); const kb = await blk.boundingBox(); const quotes = [];
        const qs = blk.locator('blockquote'); const nq = Math.min(await qs.count(), 4);
        for (let i = 0; i < nq; i++) { const qb = await qs.nth(i).boundingBox(); if (qb) quotes.push(toScreen(qb)); }
        const lab = await blk.locator('.label').first().boundingBox().catch(() => null);
        const why = await blk.locator('.why').first().boundingBox().catch(() => null);
        const sent = await blk.locator('p').nth(1).boundingBox().catch(() => null);
        ev('finding_evidence', { id: t.id, finding: f.id, rect: toScreen(kb), sentence: sent && toScreen(sent), quotes, label: lab && toScreen(lab), why: why && toScreen(why), sources: f.sources });
        await hover(page, qs.first(), { fx: 0.3 }); await sleep(6500);
        const link = blk.locator('a:has-text("source")').first();
        if (await link.count()) {
          const href = await link.getAttribute('href'); await hover(page, link); ev('finding_source_link', { id: t.id, href }); await sleep(1800);
          if (LIVE && /^https?:/.test(href)) {             // the publisher's own page, opened in a second tab
            try {
              const p2 = await ctx.newPage(); ev('article_open', { href });
              await p2.goto(href, { timeout: 20000, waitUntil: 'domcontentloaded' }); await sleep(6000);
              ev('article_shown', { title: await p2.title().catch(() => '') }); await sleep(2500); await p2.close(); await page.bringToFront(); await sleep(800);
            } catch (e) { ev('article_error', { error: String(e).slice(0, 200) }); for (const p of ctx.pages()) if (p !== page) await p.close().catch(() => {}); }
          }
        }
        const meth = page.locator('h2:has-text("Sources and method")');
        if (await meth.count()) { const mb = await meth.boundingBox(); await wheel(page, mb.y - 30, 110, 12); ev('method_section', { id: t.id }); await sleep(5000); }
      }
    } catch (e) { ev('review_error', { error: String(e).slice(0, 400) }); }
  }
  saveEvents();

  // ---------------------------------------------------------------------------------- 4. a worker is killed
  // One attempt per listed request, until a brief comes out delivered. Every attempt is kept in the capture and the log.
  const bt = (best || takes[0] || { t: TOPICS[0] }).t;
  const killList = PARTS.includes('takes') ? [[bt, bt.kill_question], [bt, bt.question]] : TOPICS.filter((t) => (process.env.DEMO_KILL_IDS || 'AIR,IND,SIM').split(',').includes(t.id)).map((t) => [t, t.question]);
  let killNo = 0;
  for (const [kt, kq] of PARTS.includes('kill') ? killList : []) {
  killNo += 1; let killStatus = null;
  try {
    try { TM(['kill-pane', '-a', '-t', 'demo:0.0']); } catch (e) { /* single pane */ }
    TM(['send-keys', '-t', 'demo:0.0', 'C-c']); await sleep(400);
    await clearPane();
    TM(['split-window', '-v', '-t', 'demo:0', '-l', '7', `bash --rcfile ${bashrc}`]); await sleep(900);   // pane 0 on top (status), pane 1 below (commands)
    await page.goto(BASE + '/'); await sleep(800);
    ev('kill_take_start', { id: kt.id, question: kq || kt.kill_question, attempt: killNo });
    await fillForm(kt, kq || kt.kill_question);
    await term(`pkill -9 -f "celery_app worker -Q llm"`, 'demo:0.1'); ev('kill_command_typed');
    let rid2 = null, killed = false, restarted = false, watching = false, second = false;
    const { final } = await submitAndFollow(kt, 'kill', async (rep, rid) => {
      rid2 = rid;
      if (!watching) { watching = true; TM(['send-keys', '-t', 'demo:0.0', `python perf/demo/live/watch_stages.py ${rid}`, 'Enter']); ev('watch_started', { report_id: rid }); }
      const ex = (rep.stages || []).find((s) => ['extract', 'verify', 'write', 'validate'].includes(s.stage) && (s.status === 'running' || (killed && s.attempts >= 2)));
      if (!killed && ex && ex.status === 'running') {
        await sleep(LIVE ? 400 : 900);
        const pids = sh('bash', ['-c', 'pgrep -f "celery_app worker -Q [l]lm" || true']).trim().split('\n').filter(Boolean);
        enter('demo:0.1'); killed = true; ev('worker_killed', { pids: pids.length, stage: ex.stage });
        await sleep(2200);
        await term(`perf/demo/live/stack.sh llm`, 'demo:0.1', 30); await sleep(300); enter('demo:0.1'); restarted = true; ev('worker_restarted');
      }
      if (killed && ex && ex.attempts >= 2 && !second) { second = true; ev('second_attempt', { stage: ex.stage, attempts: ex.attempts }); }
    });
    killStatus = final && final.status;
    ev('kill_take_done', { attempt: killNo, report_id: rid2, status: final && final.status, stages: final && final.stages, killed, restarted });
    if (final) fs.writeFileSync(path.join(OUT, `report_KILL${killNo}.json`), JSON.stringify(final, null, 1));
    await sleep(2500);
    await page.waitForSelector('iframe', { timeout: 15000 }).catch(() => null);
    const fr = page.locator('iframe'); if (await fr.count()) { await pointer(1800, 640); await page.mouse.move(1800 / DSF, 300); const b = await fr.boundingBox(); await wheel(page, b.y - 8); ev('kill_brief_open'); await sleep(5000); }
  } catch (e) { ev('kill_error', { error: String(e).slice(0, 400) }); }
  saveEvents();
  if (killStatus === 'delivered') break;
  await sleep(2500);
  }

  ev('recording_stopping');
  await sleep(1500);
  rec.stdin.write('q'); await new Promise((r) => rec.on('close', r));
  saveEvents();
  await browser.close(); try { sh('tmux', ['kill-server']); } catch (e) { /* gone */ } xterm.kill();
  console.log('takes', JSON.stringify(takes.map((x) => ({ id: x.t.id, rid: x.rid, findings: x.findings, status: x.final.status, cost: x.final.cost_usd }))));
})().catch((e) => { console.error(e); saveEvents(); process.exit(1); });
