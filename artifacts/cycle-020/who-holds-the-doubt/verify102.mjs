// Reading 102 -- read every figure of state 5 from the rendered page at two widths and recount it, independently of
// reading102.py: the counts from the conductor's codes (codes102.json) with reporters and open evaluations from
// results101.json, the days from reading101.json, the predictions under PREDICTIONS102.md; compares the recount with
// results102.json. With the texts (texts102.json, not committed) it also finds every quote again.
// Usage: node verify102.mjs [<dir holding texts102.json>] [--shot]   (needs playwright; reads index.html from this
// folder; --shot writes process/5.png, 1100 px wide, full page)
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const here = dirname(fileURLToPath(import.meta.url));
const J = f => JSON.parse(readFileSync(join(here, f), 'utf8'));
const C = J('codes102.json'), RES = J('results102.json'), R101 = J('results101.json');
const ROWS = Object.fromEntries(J('reading101.json').rows.map(r => [String(r.n), r]));
const textsDir = process.argv.slice(2).find(a => !a.startsWith('--'));
const T = textsDir && existsSync(join(textsDir, 'texts102.json')) ? JSON.parse(readFileSync(join(textsDir, 'texts102.json'), 'utf8')) : null;
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const days = (a, b) => Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 864e5);
const iso8 = s => s.slice(0, 4) + '-' + s.slice(4, 6) + '-' + s.slice(6, 8);
const norm = s => (s || '').replace(/\s+/g, ' ').trim();

// ---- the recount
const IDS = Object.keys(ROWS).sort();
ok(IDS.length === 22 && IDS.every(e => C.events[e]), 'the conductor coded the 22 events of reading 101');
const rep = e => R101.final[e].reporter;
const OPEN = R101.interim.map(i => String(i.n));
const isNamed = (e, v) => C.events[e][v] === 'named';
const sup = IDS.filter(e => rep(e) === 'supplier'), lic = IDS.filter(e => rep(e) === 'licensee');
const later = IDS.filter(e => !isNamed(e, 'plant_first') && isNamed(e, 'plant_last'));
const never = IDS.filter(e => !isNamed(e, 'plant_first') && !isNamed(e, 'plant_last'));
const posted = e => { const d = C.events[e].plant_day.replace(/-/g, ''); return iso8(ROWS[e].days.find(x => x >= d)); };
const abb = '58330', abbClose = R101.interim.find(i => String(i.n) === abb).closed_update;
const E = {
  's5.events': IDS.length,
  's5.named_first': IDS.filter(e => isNamed(e, 'plant_first')).length,
  's5.named_first_b': IDS.filter(e => isNamed(e, 'plant_first')).length,
  's5.open': OPEN.length,
  's5.open_named_first': OPEN.filter(e => isNamed(e, 'plant_first')).length,
  's5.open_named_first_b': OPEN.filter(e => isNamed(e, 'plant_first')).length,
  's5.open_named_last': OPEN.filter(e => isNamed(e, 'plant_last')).length,
  's5.sup': sup.length,
  's5.sup_named_first': sup.filter(e => isNamed(e, 'plant_first')).length,
  's5.sup_named_first_b': sup.filter(e => isNamed(e, 'plant_first')).length,
  's5.lic_named_first': lic.filter(e => isNamed(e, 'plant_first')).length,
  's5.named_last': IDS.filter(e => isNamed(e, 'plant_last')).length,
  's5.later': later.length,
  's5.never': never.length,
  's5.d58321': days(ROWS['58321'].nd, C.events['58321'].plant_day),
  's5.d58330': days(ROWS[abb].nd, C.events[abb].plant_day),
  's5.abb_days': days(ROWS[abb].nd, C.events[abb].plant_day),
  's5.abb_after_final': days(abbClose, C.events[abb].plant_day),
  's5.abb_days_public': days(iso8(ROWS[abb].days[0]), posted(abb)),
  's5.sites': RES.reactor_list.sites,
  's5.agree_first': RES.agreement.plant_first.agree,
  's5.agree_last': RES.agreement.plant_last.agree,
};
const p182 = E['s5.sup_named_first'] <= sup.length / 2, p183 = E['s5.open_named_first'] <= 1;
Object.assign(E, { 'P182.out': p182 ? 'held' : 'failed', 'P182.named': E['s5.sup_named_first'], 'P182.n': sup.length,
  'P183.out': p183 ? 'held' : 'failed', 'P183.named': E['s5.open_named_first'] });
ok(later.length === 2 && later.join() === '58321,58330', `named later: ${later}`);
ok(C.events[abb].plant_last_q === 'Palo Verde is the only US unit affected.', 'the Studio case: Palo Verde named in the last update');

// ---- against results102.json
ok(RES.supplier.n === sup.length && RES.supplier.named_first === E['s5.sup_named_first'] && RES.supplier.named_last === sup.filter(e => isNamed(e, 'plant_last')).length, 'results102.json: suppliers');
ok(RES.licensee.named_first === E['s5.lic_named_first'] && RES.open.named_first === E['s5.open_named_first'] && RES.open.named_last === E['s5.open_named_last'], 'results102.json: licensees and open evaluations');
ok(RES.predictions.P182 === E['P182.out'] && RES.predictions.P183 === E['P183.out'], 'results102.json: predictions');
const dis = RES.rows.flatMap(r => ['first', 'last'].filter(v => r['plant_' + v] !== r['mech_' + v]).map(v => r.n + '.plant_' + v));
ok(dis.length === 22 * 2 - RES.agreement.plant_first.agree - RES.agreement.plant_last.agree && dis.every(k => C.rulings[k]), `every disagreement ruled (${dis.length})`);
ok(RES.rows.every(r => r.plant_first === C.events[r.n].plant_first && r.plant_last === C.events[r.n].plant_last), 'results102.json carries the conductor codes');

// ---- quotes
if (T) {
  let n = 0, found = 0;
  for (const e of IDS) for (const [k, src] of [['plant_first_q', 'first'], ['plant_last_q', 'last']]) {
    const q = C.events[e][k]; if (!q) continue; n++;
    if (norm(T[e][src]).includes(norm(q))) found++; else console.log('missing', e, k);
  }
  ok(found === n, `${found} of ${n} quotes found in the texts`);
  ok(T[abb].last.includes('This is the final notification report.') && T[abb].last.includes('This is an amended final notification report.'), 'EN 58330: the final report and its amendment are in the text');
}

// ---- the page
const browser = await chromium.launch();
for (const width of [1100, 390]) {
  const page = await browser.newPage({ viewport: { width, height: 900 }, deviceScaleFactor: 1, colorScheme: width === 390 ? 'dark' : 'light' });
  const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + join(here, 'index.html'));
  await page.waitForTimeout(400);
  const seen = (await page.$$eval('[data-k]', els => els.map(e => [e.dataset.k, e.textContent.trim()]))).filter(([k]) => /^(s5\.|P18[23]\.)/.test(k));
  const keys = new Set();
  for (const [k, v] of seen) { keys.add(k); ok(k in E, `${width}px: unknown key ${k}`); if (k in E) ok(String(E[k]) === v, `${width}px: ${k} shows ${v}, recount ${E[k]}`); }
  for (const k in E) ok(keys.has(k), `${width}px: key ${k} not on the page`);
  { const kk = await page.textContent('.kicker'); ok(kk.includes('State 5') || kk.includes('State 6'), `${width}px: the kicker names state 5 or, after reading 103, state 6`); }
  const rows = await page.$$eval('#where5 .row', gs => gs.map(g => g.dataset.n));
  ok(rows.length === 22 && IDS.every(e => rows.includes(e)), `${width}px: ${rows.length} rows drawn`);
  const marks = await page.$eval('#where5', s => ({ placed: s.querySelectorAll('circle.placed').length, final: s.querySelectorAll('circle.final').length,
    unknown: s.querySelectorAll('line.unknown').length, none: s.querySelectorAll('line.none').length, known: s.querySelectorAll('line.known').length }));
  ok(marks.placed === later.length && marks.final === 1 && marks.unknown === IDS.filter(e => C.events[e].plant_first === 'unknown').length &&
     marks.none === IDS.filter(e => C.events[e].plant_first === 'none').length && marks.known === E['s5.named_first'] + later.length, `${width}px: marks ${JSON.stringify(marks)}`);
  const nr = await page.$$eval('#rulings5 tbody tr', t => t.length);
  ok(nr === dis.length, `${width}px: ${nr} rulings shown`);
  await page.click(`#where5 .row[data-n="${abb}"]`);
  const det = await page.textContent('#d5detail');
  ok(det.includes('Palo Verde is the only US unit affected.') && det.includes('116 days after the report') && det.includes('called itself final'), `${width}px: EN 58330 detail`);
  ok(!errs.length, `${width}px: page errors ${errs.join(' | ')}`);
  const sw = await page.evaluate(() => document.documentElement.scrollWidth);
  ok(sw <= width, `${width}px: page scrolls sideways (${sw})`);
  if (process.argv.includes('--shot') && width === 1100) {
    await page.reload(); await page.waitForTimeout(400);
    await page.screenshot({ path: join(here, 'process', '5.png'), fullPage: true });
  }
  await page.close();
}
await browser.close();
console.log(`verify102: ${pass} checks passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
