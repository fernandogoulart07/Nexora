// What the cases of MANDY FILES say, read outside of the page: the build uses it to announce them (name, title and first line in the two
// languages, mandy_files.py) and risk-intelligence/mandy-files.test.cjs to read every file whole.
//   node scripts/mandy_case_text.cjs data/nexora_mandy_files.json   → {id: {n: [en, pt], t: [en, pt], h: [en, pt]}}
const fs = require('fs'), path = require('path'), vm = require('vm');
function load(data, extra = '') {
  const src = f => fs.readFileSync(path.join(__dirname, f), 'utf8'), dv = src('dev_wallet.js'), v3 = src('wallets_v3.js'), rs = src('research_snapshot.js');
  const fn = (s, name) => { const i = s.search(new RegExp(`^(?:function ${name}\\(|const ${name} =)`, 'm')); if (i < 0) throw new Error('mandy_case_text: ' + name); const j = s.slice(i).search(/^\}|^function .*\}$|^const .*;$/m), t = s.slice(i), e = /^(function|const) .*[};]$/m.exec(t.split('\n')[0]) ? t.split('\n')[0].length : t.indexOf('\n}') + 2; return t.slice(0, e); };
  const el = {addEventListener() {}, classList: {add() {}, remove() {}, contains: () => false, toggle() {}}, querySelector: () => null, querySelectorAll: () => []};
  const box = {document: {...el, documentElement: el, body: el, getElementById: () => null, createElement: () => ({...el})}, addEventListener() {}, matchMedia: () => ({matches: false}), localStorage: {getItem: () => null, setItem() {}}, location: {hash: '', pathname: '/', search: '', origin: 'https://nexorapons.app'}, history: {}, navigator: {}, performance: {now: () => 0}, setTimeout() {}, clearTimeout() {}, setInterval() {}, clearInterval() {}, requestAnimationFrame() {}, cancelAnimationFrame() {}, console, Intl, URL, Image: class {}, IN: data, LG: 'en',
    _: s => String(s).replace(/[&<>"']/g, m => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'})[m]), nxV3: {mf: {b: [], n: 0}, rejOn: 0}, nxV3RadarList: () => [], nxV3RejList: () => [], nxDvCaseList: () => [], nxDvDebank: a => 'https://debank.com/profile/' + a, NXDVM: {}, nxDv: {}, nxDvMOn: () => false, nxDvMStop() {}, nxDvBadge: () => ''};
  box.self = box; box.window = box; box.globalThis = box;
  vm.createContext(box);
  vm.runInContext(`function nxV3T(a, b) { return LG === "pt" ? b : a; }\nfunction nxV3Num(v, d = 0) { return new Intl.NumberFormat(LG === "pt" ? "pt-BR" : "en-US", {maximumFractionDigits: d}).format(v); }\n${fn(dv, 'nxDvShort')}\nfunction nxDvDate(ts) { return new Intl.DateTimeFormat(LG === "pt" ? "pt-BR" : "en-US", {timeZone: "UTC", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", hourCycle: "h23"}).format(ts * 1000); }\n`
    + ['mandy_files_sound.js', 'mandy_files_win.js', 'mandy_files_lips.js', 'mandy_files_act.js', 'mandy_files_open.js', 'mandy_files.js', 'mandy_files_hi.js', 'mandy_files_near.js', 'mandy_files_more.js', 'mandy_files_new.js', 'mandy_files_book.js', 'mandy_files_film.js'].map(src).join('\n') + `\nnxMf.d = IN;\n` + extra, box);
  return box;
}
module.exports = {load};
if (require.main === module) {
  const box = load(JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), `
    self.OUT = {};
    for (const g of ["en", "pt"]) { LG = g; for (const c of IN.cases) { nxMf.id = c.id; const x = nxMfCase(c), o = OUT[c.id] = OUT[c.id] || {n: [], t: [], h: []}; o.n.push(x.name); o.t.push(x.title); o.h.push(x.line.replace(/&amp;/g, "&").replace(/&#39;/g, "'")); } }`);
  process.stdout.write(JSON.stringify(box.OUT));
}
