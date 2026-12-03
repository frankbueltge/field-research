// Reading 103 -- read every figure of state 6 from the rendered page at two widths and recount it, independently of
// reading103.py's totals: the counts from the per-notification rows of results103.json and the conductor's codes
// (codes103.json), the agreement recomputed, the predictions under PREDICTIONS103.md. With the cached daily reports
// (pages103.json gives their hashes) it also reads every page a second way, with a reader written for this check: each
// event's text taken from the page with its markup struck, and a pair counted as rewritten when the earlier posting's
// words are not, in order, among the later posting's words (a subsequence test, not reading103.py's word diff). It
// finds every quoted passage in the posting it is quoted from, and a passage said to be taken out gone from the next.
// Usage: node verify103.mjs [<cache directory of the daily reports>] [--shot]   (needs playwright; --shot writes
// process/6.png, 1100 px wide, full page)
import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const here = dirname(fileURLToPath(import.meta.url));
const J = f => JSON.parse(readFileSync(join(here, f), 'utf8'));
const RES = J('results103.json'), C = J('codes103.json'), PG = J('pages103.json'), R102 = J('results102.json');
const cache = process.argv.slice(2).find(a => !a.startsWith('--'));
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };

// ---- the recount from the rows
const rows = RES.rows;
const multi = rows.length;
const changed = rows.filter(r => r.pairs.some(p => p.kind === 'changed'));
const pairs = rows.flatMap(r => r.pairs);
const kindN = k => rows.filter(r => r.kind === k).length, kindC = k => changed.filter(r => r.kind === k).length;
const coded = C.events, ids = Object.keys(coded);
const has = (k) => ids.filter(n => coded[n].what.includes(k)).length;
const only = (k) => ids.filter(n => coded[n].what.length === 1 && coded[n].what[0] === k).length;
const subst = ids.filter(n => coded[n].what.includes('d'));
function kappa(a, b) {
  const n = a.length, cats = [...new Set([...a, ...b])];
  const po = a.filter((x, i) => x === b[i]).length / n;
  const pe = cats.reduce((s, c) => s + (a.filter(x => x === c).length / n) * (b.filter(x => x === c).length / n), 0);
  return pe === 1 ? null : Math.round(((po - pe) / (1 - pe)) * 100) / 100;
}
const sw = Object.fromEntries(rows.map(r => [String(r.n), r.script_what]));
const ag = {};
for (const k of ['a', 'b', 'c', 'd']) {
  const a = ids.map(n => coded[n].what.includes(k) ? 'y' : 'n'), s = ids.map(n => sw[n].includes(k) ? 'y' : 'n');
  ag[k] = { agree: a.filter((x, i) => x === s[i]).length, kappa: kappa(a, s), c: a.filter(x => x === 'y').length, s: s.filter(x => x === 'y').length };
}
// the 22 Part 21 events at every posting
const P = C.plants, p21 = Object.keys(P);
const seq = n => Object.keys(P[n]).sort().map(d => P[n][d]);
const firstNamed = n => Object.keys(P[n]).sort().find(d => P[n][d] === 'named') || null;
const was102 = Object.fromEntries(R102.rows.map(r => [String(r.n), r.plant_first === 'named' ? r.first_day : r.plant_last === 'named' ? r.plant_posted.replace(/-/g, '') : null]));
const moved = p21.filter(n => firstNamed(n) !== was102[n]);
const dropped = p21.filter(n => seq(n).some((v, i, s) => i && s[i - 1] === 'named' && v !== 'named'));
const posts21 = p21.reduce((s, n) => s + Object.keys(P[n]).length, 0);
const pa = [], pm = [];
for (const n of p21.sort()) for (const d of Object.keys(P[n]).sort()) { pa.push(P[n][d]); pm.push(RES.plants[n].mech[d]); }
const atl = RES.atelier.pairs;
const E = {
  's6.multi': multi, 's6.multi_b': multi, 's6.changed': changed.length, 's6.changed_b': changed.length,
  's6.share': (Math.round(changed.length / multi * 1000) / 10).toFixed(1),
  's6.subst': subst.length, 's6.formonly': only('a'), 's6.idonly': only('b'), 's6.conly': only('c'),
  's6.pairs_changed': pairs.filter(p => p.kind === 'changed').length, 's6.marked': C.marked.pairs.length, 's6.marked_b': C.marked.pairs.length,
  's6.atelier_agree': atl.filter(x => x.atelier === x.field).length, 's6.atelier_n': atl.length,
  's6.atelier_agree_b': atl.filter(x => x.atelier === x.field).length, 's6.atelier_n_b': atl.length,
  's6.t101': RES.texts_101_unchanged.same,
  's6.pages': PG.pages.length, 's6.events': RES.events, 's6.pairs': pairs.length,
  's6.p_u': pairs.filter(p => p.kind === 'unchanged').length, 's6.p_a': pairs.filter(p => p.kind === 'appended').length,
  's6.p_x': pairs.filter(p => p.kind === 'changed').length,
  's6.k_as': kindC('Agreement State'), 's6.k_as_n': kindN('Agreement State'), 's6.k_pr': kindC('Power Reactor'), 's6.k_pr_n': kindN('Power Reactor'),
  's6.k_nas': kindC('Non-Agreement State'), 's6.k_nas_n': kindN('Non-Agreement State'), 's6.k_p21': kindC('Part 21'), 's6.k_p21_n': kindN('Part 21'),
  's6.w_a': has('a'), 's6.w_b': has('b'), 's6.w_c': has('c'), 's6.w_d': has('d'),
  's6.p21_posts': posts21, 's6.p21_first': p21.filter(n => P[n][Object.keys(P[n]).sort()[0]] === 'named').length,
  's6.p21_last': p21.filter(n => seq(n).at(-1) === 'named').length,
  's6.p21_agree': pa.filter((x, i) => x === pm[i]).length, 's6.p21_kappa': kappa(pa, pm).toFixed(2),
  's6.sites': RES.reactor_list.sites,
  'P184.out': changed.length / multi <= 0.10 ? 'held' : 'failed', 'P184.n': changed.length, 'P184.of': multi,
  'P185.out': !moved.length && !dropped.length ? 'held' : 'failed', 'P185.moved': moved.length, 'P185.dropped': dropped.length,
  'P186.out': subst.length <= 1 ? 'held' : 'failed', 'P186.n': subst.length,
};
for (const k of ['a', 'b', 'c', 'd']) Object.assign(E, { [`s6.ag_${k}`]: ag[k].agree, [`s6.ag_${k}_k`]: ag[k].kappa.toFixed(2).replace(/^(-?)0\./, '$10.'),
  [`s6.ag_${k}_c`]: ag[k].c, [`s6.ag_${k}_s`]: ag[k].s });

// ---- against results103.json's own totals
ok(RES.multi === multi && RES.changed_in_place === changed.length, 'results103.json: multi and changed');
ok(RES.pairs.changed === E['s6.p_x'] && RES.pairs.unchanged === E['s6.p_u'] && RES.pairs.appended === E['s6.p_a'], 'results103.json: pairs');
ok(JSON.stringify(RES.substance_events.map(String)) === JSON.stringify(subst.sort()), 'results103.json: substance events');
ok(RES.predictions.P184 === E['P184.out'] && RES.predictions.P185 === E['P185.out'] && RES.predictions.P186 === E['P186.out'], 'results103.json: predictions');
ok(JSON.stringify(changed.map(r => String(r.n)).sort()) === JSON.stringify(ids.sort()), 'the conductor coded exactly the rewritten notifications');

// ---- a second reader of the pages
if (cache && existsSync(join(cache, PG.pages[0].day + '.html'))) {
  const norm = s => s.replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/[–—]/g, '-').replace(/ /g, ' ');
  const ent = s => s.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#0?39;/g, "'")
    .replace(/&#(\d+);/g, (_, d) => String.fromCharCode(+d)).replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCharCode(parseInt(h, 16)));
  const texts = {};
  let hashes = 0;
  for (const pg of PG.pages) {
    const buf = readFileSync(join(cache, pg.day + '.html'));
    if (createHash('sha256').update(buf).digest('hex') === pg.sha256) hashes++;
    const t = buf.toString('utf8');
    const parts = t.split(/<div class="grid border" id="en(\d+)">/);
    for (let i = 1; i < parts.length; i += 2) {
      const n = parts[i]; let body = parts[i + 1];
      const e = body.indexOf('<b>Event Text</b>'); if (e < 0) continue;
      body = body.slice(e + 17);
      const stop = body.search(/<div class="grid border" id="en\d+">|<\/main>/); if (stop > 0) body = body.slice(0, stop);
      let s = norm(ent(body.replace(/<br\s*\??\s*\/?>/gi, '\n').replace(/<[^>]+>/g, ' ')));
      s = s.split('\n').map(x => x.replace(/[ \t]+/g, ' ').trim()).filter(x => x && !/^(Last Update Date:|EN Revision Imported Date:)/.test(x))
        .map(x => x.replace(/^EN Revision Text: ?/, '')).join(' ');
      (texts[n] ||= []).push([pg.day, s.split(/\s+/).filter(Boolean)]);
    }
  }
  ok(hashes === PG.pages.length, `${hashes} of ${PG.pages.length} cached pages match their hashes`);
  const isSub = (a, b) => { let j = 0; for (const w of b) { if (j < a.length && w === a[j]) j++; } return j === a.length; };
  const second = Object.entries(texts).filter(([, ps]) => ps.length > 1 && ps.some((p, i) => i && !isSub(ps[i - 1][1], p[1]))).map(([n]) => n).sort();
  ok(Object.values(texts).filter(ps => ps.length > 1).length === multi, `second reader: ${Object.values(texts).filter(ps => ps.length > 1).length} notifications posted more than once`);
  const a = new Set(second), b = new Set(changed.map(r => String(r.n)));
  ok(second.length === changed.length && [...a].every(x => b.has(x)), `second reader: ${second.length} rewritten (${[...a].filter(x => !b.has(x))} only here, ${[...b].filter(x => !a.has(x))} only in reading103.py)`);
  for (const n of ids) {
    const c = coded[n], ps = Object.fromEntries(texts[n].map(([d, w]) => [d, w.join(' ')]));
    ok(ps[c.from] && ps[c.from].includes(c.before), `EN ${n}: the passage before stands in ${c.from}`);
    ok(c.after == null ? !ps[c.to].includes(c.before) : ps[c.to].includes(c.after), `EN ${n}: the passage after (or its absence) in ${c.to}`);
  }
}

// ---- the page
const browser = await chromium.launch();
for (const width of [1100, 390]) {
  const page = await browser.newPage({ viewport: { width, height: 900 }, deviceScaleFactor: 1, colorScheme: width === 390 ? 'dark' : 'light' });
  const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + join(here, 'index.html'));
  await page.waitForTimeout(400);
  const seen = (await page.$$eval('[data-k]', els => els.map(e => [e.dataset.k, e.textContent.trim()]))).filter(([k]) => /^(s6\.|P18[456]\.)/.test(k));
  const keys = new Set();
  for (const [k, v] of seen) { keys.add(k); ok(k in E, `${width}px: unknown key ${k}`); if (k in E) ok(String(E[k]) === v, `${width}px: ${k} shows ${v}, recount ${E[k]}`); }
  for (const k in E) ok(keys.has(k), `${width}px: key ${k} not on the page`);
  ok((await page.textContent('.kicker')).includes('State 6'), `${width}px: the kicker names state 6`);
  const cells = await page.$eval('#rewrote6', s => ({ all: s.querySelectorAll('rect.c').length, x: s.querySelectorAll('rect.x').length, d: s.querySelectorAll('rect.d').length }));
  ok(cells.all === multi && cells.x + cells.d === changed.length && cells.d === subst.length, `${width}px: squares ${JSON.stringify(cells)}`);
  const sr = await page.$$eval('#subst6 tbody tr', t => t.length);
  ok(sr === subst.length, `${width}px: ${sr} rows of substance`);
  await page.click('#rewrote6 rect.c[data-n="58150"]');
  const det = await page.textContent('#d6detail');
  ok(det.includes('On January 1, 2026, Cook Nuclear Plant completed a Part 21 evaluation') && det.includes('On January 26, 2026'), `${width}px: EN 58150 detail`);
  ok(!errs.length, `${width}px: page errors ${errs.join(' | ')}`);
  const w = await page.evaluate(() => document.documentElement.scrollWidth);
  ok(w <= width, `${width}px: page scrolls sideways (${w})`);
  if (process.argv.includes('--shot') && width === 1100) {
    await page.reload(); await page.waitForTimeout(400);
    await page.screenshot({ path: join(here, 'process', '6.png'), fullPage: true });
  }
  await page.close();
}
await browser.close();
console.log(`verify103: ${pass} checks passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
