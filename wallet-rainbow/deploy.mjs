import { cpSync, copyFileSync, mkdirSync, rmSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { slim } from './slim.mjs';
const root = fileURLToPath(new URL('../',import.meta.url));
const dist = resolve(root,'dist');
rmSync(dist,{recursive:true,force:true});
mkdirSync(dist,{recursive:true});
cpSync(resolve(root,'assets'),resolve(dist,'assets'),{recursive:true});
let index=await slim(readFileSync(resolve(root,'index.html'),'utf8'),dist);
// the version of this page, in the page and in /v.json: a tab left open with an older one notices (scripts/fresh.js)
const head='<meta charset="utf-8">',v=createHash('sha256').update(index).digest('hex').slice(0,12);
if(index.includes(head)){index=index.replace(head,`${head}<meta name="nx-v" content="${v}">`);writeFileSync(resolve(dist,'v.json'),JSON.stringify({v}));}
writeFileSync(resolve(dist,'index.html'),index);
pages(index);
copyFileSync(resolve(root,'og.jpg'),resolve(dist,'og.jpg'));
// MANDY FILES has real addresses (24/12/2026): /files and /files/<id> are this same page with their own card, so the link pasted on X, Telegram or
// WhatsApp shows the case. scripts/mandy_files.py writes the list; the addresses are in vercel.json. The page is one or two folders deep: what is
// written in it points to the root, and what the scripts ask for by a relative name comes through the rewrite /files/assets/*.
function pages(html){
  const esc=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
  const put=(h,rx,to)=>{if(!rx.test(h))throw new Error('pages: '+rx);return h.replace(rx,()=>to);};
  const abs=html.replace(/\b(src|href)="assets\//g,'$1="/assets/').replace(/url\((["']?)assets\//g,'url($1/assets/');
  const list=JSON.parse(readFileSync(resolve(root,'wallet-rainbow/files.json'),'utf8'));
  for(const p of list.length?list:[{path:'files'}]){
    let h=abs;
    if(p.title){
      const t=esc(p.title),d=esc(p.text),i=esc(p.image),u='https://nexorapons.app/'+p.path;
      h=put(h,/<title>[^<]*<\/title>/,`<title>${t}</title><link rel="canonical" href="${u}">`);
      h=put(h,/<meta name="description" content="[^"]*">/,`<meta name="description" content="${d}">`);
      h=put(h,/<meta property="og:title" content="[^"]*">/,`<meta property="og:title" content="${t}"><meta property="og:site_name" content="NEXORA"><meta property="og:url" content="${u}">`);
      h=put(h,/<meta property="og:description" content="[^"]*">/,`<meta property="og:description" content="${d}">`);
      h=put(h,/<meta property="og:image" content="[^"]*">/,`<meta property="og:image" content="${i}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:title" content="${t}"><meta name="twitter:description" content="${d}"><meta name="twitter:image" content="${i}">`);
    }
    mkdirSync(resolve(dist,p.path),{recursive:true});
    writeFileSync(resolve(dist,p.path,'index.html'),h);
  }
}
process.env.NEXORA_WALLET_OUT=resolve(dist,'wallet-ui');
await import('./build.mjs');
