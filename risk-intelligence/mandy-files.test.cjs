'use strict';
// MANDY FILES: the written case of every file, in both languages (scripts/mandy_files_book.js), built from the real data.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const ROOT = path.join(__dirname, '..');
const { load } = require(path.join(ROOT, 'scripts/mandy_case_text.cjs'));
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/nexora_mandy_files.json'), 'utf8'));
const { OUT } = load(DATA, `self.OUT = {}; for (const g of ["en", "pt"]) { LG = g; for (const c of IN.cases) { nxMf.id = c.id; OUT[c.id + g] = [nxMfBookPlain(c), nxMfDossier(c)]; } }`);
const TX = /0x[0-9a-f]{64}/g;

test('every case has its whole file, in both languages, with no hole in the text', () => {
  for (const c of DATA.cases) for (const g of ['en', 'pt']) {
    const [text, html] = OUT[c.id + g];
    assert.ok(text.length > 3000, `${c.id} ${g}: the text is too short (${text.length})`);
    for (const s of [text, html]) assert.doesNotMatch(s, /undefined|NaN|\[object|\bnull\b/, `${c.id} ${g}`);
  }
});

test('every case shows pictures, links and hashes, and every hash of the text is in the data', () => {
  const raw = JSON.stringify(DATA);
  for (const c of DATA.cases) for (const g of ['en', 'pt']) {
    const [text, html] = OUT[c.id + g], tx = new Set((text + html).match(TX) || []);
    assert.ok(tx.size >= 5, `${c.id} ${g}: ${tx.size} hashes`);
    assert.ok((html.match(/<svg/g) || []).length >= 3, `${c.id} ${g}: pictures`);
    assert.ok((html.match(/href="https:\/\//g) || []).length >= 5, `${c.id} ${g}: links`);
    for (const h of tx) assert.ok(raw.includes(h), `${c.id} ${g}: hash that is not in the data: ${h}`);
  }
});

test('the references of a text are numbered in reading order', () => {
  for (const [k, [text]] of Object.entries(OUT)) {
    const seen = [];
    for (const m of text.matchAll(/\[(\d+)\]/g)) if (!seen.includes(+m[1])) seen.push(+m[1]);
    assert.deepEqual(seen, seen.map((_, i) => i + 1), k);
  }
});
