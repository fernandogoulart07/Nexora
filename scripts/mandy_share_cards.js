// The card of each link of MANDY FILES (24/12/2026; owner: "não apareceu /files, como vou compartilhar isso"): what X, Telegram and WhatsApp show
// when nexorapons.app/files or /files/009 is pasted. 1200 × 630, in English (the language of the posts), the picture of the case and its name.
//   python3 scripts/mandy_share_cards.py [office 009 …]      (it calls this one: IN.json with the texts → FOLDER/<id>.png)
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [, , list, out] = process.argv, root = path.join(__dirname, '..');
const b64 = (f, t) => `data:${t};base64,${fs.readFileSync(path.join(root, f)).toString('base64')}`;
const one = (d, rx) => path.join(d, fs.readdirSync(path.join(root, d)).find(x => rx.test(x)));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const F = {lime: b64(one('assets/noir', /^lime\./), 'font/woff2'), elite: b64(one('assets/noir', /^elite\./), 'font/woff2'), num: b64(one('assets', /^pm400\./), 'font/woff2')};
const page = c => `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:Lime;src:url(${F.lime})}@font-face{font-family:Elite;src:url(${F.elite})}@font-face{font-family:Num;src:url(${F.num});unicode-range:U+30-39}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;background:#070403;color:#f6e8c6;font-family:Num,Elite,serif;position:relative}
.bl{position:absolute;inset:0;background:radial-gradient(ellipse 60% 80% at 100% 20%,rgba(190,24,40,.5),transparent 70%),repeating-linear-gradient(-7deg,rgba(255,220,160,.09) 0 22px,transparent 22px 44px)}
.im{position:absolute;top:0;height:630px;left:${c.x}px;-webkit-mask:linear-gradient(90deg,transparent 0,#000 ${c.f}%);mask:linear-gradient(90deg,transparent 0,#000 ${c.f}%)}
.sh{position:absolute;inset:0;background:linear-gradient(90deg,#070403 0,rgba(7,4,3,.93) 28%,rgba(7,4,3,.62) 46%,transparent 66%),linear-gradient(0deg,rgba(7,4,3,.7),transparent 30%)}
.tx{position:absolute;left:64px;top:0;bottom:0;width:620px;display:flex;flex-direction:column;justify-content:center;gap:24px}
.k{display:flex;align-items:center;gap:18px;font-size:26px;letter-spacing:.06em;color:#e0b25a}
h1{font:400 ${c.s}px/1.02 Lime,serif;letter-spacing:.005em;text-shadow:0 4px 0 rgba(0,0,0,.55)}p{font-size:${c.name === 'Mandy Files' ? 33 : 30}px;line-height:1.42;color:#eadbb8}
.u{position:absolute;left:64px;bottom:40px;font-size:24px;letter-spacing:.04em;color:#c9b083}.r{position:absolute;left:0;top:0;bottom:0;width:12px;background:#b01d2a}</style>
<i class="bl"></i><img class="im" src="${b64(c.img, 'image/webp')}"><i class="sh"></i><i class="r"></i>
<div class="tx"><div class="k"><span>${esc(c.top)}</span></div><h1>${esc(c.name)}</h1><p>${esc(c.line)}</p></div><div class="u">${c.url}</div>`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1200, height: 630}, deviceScaleFactor: 1});
  for (const c of JSON.parse(fs.readFileSync(list, 'utf8'))) {
    let s = 104;
    for (;; s -= 4) {      // the biggest size that keeps the name in the column and everything above the address
      await p.setContent(page({...c, s})); await p.evaluate(() => document.fonts.ready);
      if (s <= 56 || await p.evaluate(s => { const h = document.querySelector('h1'), P = document.querySelector('p').getBoundingClientRect(), k = document.querySelector('.k').getBoundingClientRect(); return h.scrollWidth <= h.clientWidth && P.bottom < 540 && k.top > 46 && h.offsetHeight < s * 2.2; }, s)) break;
    }
    await p.screenshot({path: path.join(out, c.id + '.png')});
  }
  await b.close();
})();
