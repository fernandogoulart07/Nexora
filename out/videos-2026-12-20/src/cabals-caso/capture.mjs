// Telas de verdade da NEXORA CABALS para o vídeo (site local, em português).
// uso: node capture.mjs URL CASO PASTA [desk|mob]
import fs from 'fs';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');

const [,, URL, CASE, OUT, MODE = 'desk'] = process.argv;
fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch();
const ctx = MODE === 'mob'
  ? await b.newContext({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true })
  : await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
const pg = await ctx.newPage();
pg.on('pageerror', e => console.log('ERR', e.message));
await pg.addInitScript(() => { try { localStorage.setItem('nx_lang', 'pt'); localStorage.setItem('nx_cmv', '0'); } catch (e) {} });
await pg.goto(URL + '#cabals/' + CASE, { waitUntil: 'load' });
const shot = async (name, sel) => {
  await pg.waitForTimeout(700);
  if (sel) await (await pg.$(sel)).screenshot({ path: `${OUT}/${name}.png` });
  else await pg.screenshot({ path: `${OUT}/${name}.png` });
  console.log('shot', name);
};
// intro BETA → clique para iniciar
await pg.waitForTimeout(1500);
await pg.mouse.click(20, 780).catch(() => {}); await pg.addStyleTag({ content: '#cur{display:none!important}' }).catch(() => {});
await pg.waitForFunction(() => document.querySelector('#nxcab') && document.documentElement.classList.contains('cab-on'), null, { timeout: 30000 }).catch(() => console.log('cabals not open'));
await pg.waitForTimeout(2500);
// a Mandy da página (aviso de teste): foto dela e depois PULAR
await shot('00-mandy-aviso');
const skip = await pg.$('.cm-skip');
if (skip) { await skip.click(); await pg.waitForTimeout(900); }
await pg.evaluate(c => { location.hash = '#cabals/' + c; }, CASE);
await pg.waitForTimeout(1500);
await shot('01-caso');
await shot('02-lista', '.cb-side');
await shot('03-quadro', '.cb-board');
const tl = await pg.$('.cb-tl');
if (tl) await tl.screenshot({ path: `${OUT}/04-linha-do-tempo.png` });
const DSF = MODE === 'mob' ? 2.5 : 2;
const boxes = await pg.evaluate(dsf => {
  const tl = document.querySelector('.cb-tl'), o = tl.getBoundingClientRect();
  const R = e => { const r = e.getBoundingClientRect(); return [r.x - o.x, r.y - o.y, r.width, r.height].map(v => Math.round(v * dsf)); };
  const vis = b => b[0] + b[2] > 0 && b[1] + b[3] > 0 && b[0] < o.width * dsf && b[1] < o.height * dsf;
  return { w: Math.round(o.width * dsf), h: Math.round(o.height * dsf),
    rows: [...tl.querySelectorAll('svg.bd g.row')].map(R).filter(vis).slice(0, 40),
    lanes: [...tl.querySelectorAll('.lhd')].map(R).filter(vis),
    band: [...tl.querySelectorAll('.band')].map(R).filter(vis) };
}, DSF);
fs.writeFileSync(`${OUT}/boxes.json`, JSON.stringify(boxes));
// pistas: aba + MOSTRAR na primeira pista
await pg.click('.cb-tabs button[data-t="clues"]').catch(() => {});
await shot('05-pistas', '.cb-ev');
const show = await pg.$('.cb-cl button[data-h]');
if (show) { await show.click(); await pg.waitForTimeout(600); await shot('06-pista-destacada'); if (tl) await tl.screenshot({ path: `${OUT}/07-linha-pista.png` }); await pg.click(".cb-cl button[data-h]").catch(()=>{}); }
// carteira: a principal
await pg.click('.cb-tabs button[data-t="wallet"]').catch(() => {});
const row = await pg.$('.cb-tl .row');
if (row) await row.click().catch(() => {});
await shot('08-carteira', '.cb-ev');
// veredito
await pg.click('.cb-tabs button[data-t="verdict"]').catch(() => {});
await shot('09-veredito', '.cb-ev');
await pg.click('.cb-vd button.suspect').catch(() => {});
await shot('10-veredito-suspeito', '.cb-ev');
await shot('11-tela-final');
await b.close();
