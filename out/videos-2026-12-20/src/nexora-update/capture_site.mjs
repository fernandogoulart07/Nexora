// Prints do site (celular, 1080 px de largura) para o vídeo da atualização: mapa TOP WALLETS, radar de tokens e casos novos da Cabals.
// uso: node capture_site.mjs URL PASTA
import fs from 'fs'; import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [,, URL, OUT] = process.argv; fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true });
const pg = await ctx.newPage(); pg.on('pageerror', e => console.log('ERR', e.message));
await pg.addInitScript(() => { try { localStorage.setItem('nx_lang', 'pt'); } catch (e) {} });
await pg.goto(URL, { waitUntil: 'load' }); await pg.waitForTimeout(1500);
await pg.mouse.click(20, 740).catch(() => {}); await pg.waitForTimeout(8000); await pg.addStyleTag({ content: '#cur{display:none!important}' }); await pg.mouse.move(2, 2);
await pg.screenshot({ path: `${OUT}/site-topo.png` });
const g = await pg.$('#g'); if (g) { await g.scrollIntoViewIfNeeded(); await pg.waitForTimeout(1500); await pg.screenshot({ path: `${OUT}/site-mapa.png` }); }
const info = await pg.evaluate(() => ({ wallets: (window.NXV3 && NXV3.W && NXV3.W.length) || null, tokens: (window.NXV3 && NXV3.T && NXV3.T.length) || null }));
fs.writeFileSync(`${OUT}/info.json`, JSON.stringify(info));
await pg.goto(URL + '#cabals', { waitUntil: 'load' }); await pg.waitForTimeout(1500); await pg.mouse.click(20, 740).catch(() => {});
await pg.waitForTimeout(6000); const sk = await pg.$('.cm-skip'); if (sk) { await sk.click(); await pg.waitForTimeout(900); } await pg.addStyleTag({ content: '#cur{display:none!important}' }); await pg.mouse.move(2, 2);
await pg.screenshot({ path: `${OUT}/cabals-topo.png` });
const side = await pg.$('.cb-side'); if (side) await side.screenshot({ path: `${OUT}/cabals-lista.png` });
// radar de tokens: tela de computador (no celular ele fica abaixo da dobra)
const dk = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 }); const dp = await dk.newPage();
await dp.addInitScript(() => { try { localStorage.setItem('nx_lang', 'pt'); } catch (e) {} });
await dp.goto(URL, { waitUntil: 'load' }); await dp.waitForTimeout(1500); await dp.mouse.click(20, 880).catch(() => {}); await dp.waitForTimeout(8000);
await dp.addStyleTag({ content: '#cur,#topr{display:none!important}' }); await dp.mouse.move(2, 2);
const sec = await (await dp.$('[data-nx-v3-radar]')).evaluateHandle(e => e.closest('.sec') || e);
await sec.asElement().scrollIntoViewIfNeeded(); await dp.waitForTimeout(800); await sec.asElement().screenshot({ path: `${OUT}/site-radar.png` });
console.log('ok', JSON.stringify(info));
await b.close();
