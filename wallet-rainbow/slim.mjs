// The page as it is published (21/12/2026, BETA 1.1): the repository keeps index.html readable; at deploy time
//  1. the inline scripts and styles lose comments and whitespace (names are never changed: the modules call each other);
//  2. the main script (850 KB) leaves the page and becomes assets/app.<hash>.js, loaded at the same place and in the same
//     order. The browser downloads it with the page (preload), compiles it off the main thread, keeps the compiled code, and
//     on the next visit does not download it again (/assets is cached for a year; the name changes with the content).
// Anything unexpected (a script that does not parse, a main script that is not found) publishes the page as it was.
import { createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { transform } from 'esbuild';

const BLOCK = /<(script|style)\b([^>]*)>([\s\S]*?)<\/\1>/g;
const BIG = 300_000;

// The main script is one big block { … }. esbuild rewrites functions declared inside a block (let + var pairs, renamed), so
// the block goes through it as a function body, where declarations stay as they are, and becomes a block again.
const HEAD = 'function __nx(){';
async function js(code) {
  const block = /^\{[\s\S]*\}$/.test(code.trim());
  const min = (await transform(block ? HEAD + code.trim().slice(1) : code, OPT('js'))).code.trim();
  if (!block) return min;
  if (!min.startsWith(HEAD) || !min.endsWith('}')) throw new Error('main block changed shape');
  const res = '{' + min.slice(HEAD.length);
  await transform(res, OPT('js'));  // still a valid script on its own
  return res;
}
const OPT = loader => ({ loader, charset: 'utf8', minifyWhitespace: true, legalComments: 'none', logLevel: 'silent' });

export async function slim(html, dist) {
  try {
    let out = '', last = 0, src = null;
    for (const m of html.matchAll(BLOCK)) {
      const [all, tag, attrs, code] = m;
      out += html.slice(last, m.index); last = m.index + all.length;
      if (!code.trim() || /\b(src|type)\s*=/.test(attrs)) { out += all; continue; }
      const min = tag === 'style' ? (await transform(code, OPT('css'))).code.trim() : await js(code);
      if (min.includes('</' + tag)) throw new Error('closing tag inside ' + tag);
      if (tag === 'script' && code.length > BIG) {
        if (src) throw new Error('two main scripts');
        src = '/assets/app.' + createHash('sha256').update(min).digest('hex').slice(0, 10) + '.js';
        writeFileSync(resolve(dist, '.' + src), min);
        out += `<script${attrs} src="${src}"></script>`;
      } else out += `<${tag}${attrs}>${min}</${tag}>`;
    }
    out += html.slice(last);
    if (!src) throw new Error('main script not found');
    out = out.replace('<meta charset="utf-8">', `<meta charset="utf-8"><link rel="preload" href="${src}" as="script">`);
    if (!out.includes('rel="preload" href="' + src)) throw new Error('head not found');
    console.log(`slim: index.html ${html.length >> 10} -> ${out.length >> 10} KB, ${src}`);
    return out;
  } catch (e) {
    console.warn('slim: page published as it is in the repository:', e.message);
    return html;
  }
}
