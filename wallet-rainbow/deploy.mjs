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
// the same page at /mandyfiles and /mandyfiles/001 (vercel.json), with its own name and picture for who shares the link
const files=[['<title>',/<title>[^<]*<\/title>/,'<title>Mandy Files · NEXORA</title>'],
  ['description',/(<meta name="description" content=")[^"]*/,'$1Real cases of the chain, closed by Mandy the detective: follow the money, play the scene, read the proofs.'],
  ['og:title',/(<meta property="og:title" content=")[^"]*/,'$1Mandy Files · NEXORA'],
  ['og:description',/(<meta property="og:description" content=")[^"]*/,'$1Real cases, read on-chain. You are the detective.'],
  ['og:image',/(<meta property="og:image" content=")[^"]*/,'$1https://nexorapons.app/og-mandyfiles.jpg']];
let page=index;
page=page.replace(head,`${head}<meta name="nx-t" content="${index.match(/<title>([^<]*)/)[1]}">`);
for(const [name,from,to] of files){if(!from.test(page))throw new Error('mandyfiles: '+name+' not found');page=page.replace(from,to);}
mkdirSync(resolve(dist,'mandyfiles'),{recursive:true});
writeFileSync(resolve(dist,'mandyfiles/index.html'),page);
// and one page for each case, with its name, first line and picture (wallet-rainbow/files.json, written by scripts/mandy_files.py): the link of
// a case shows the case. A folder comes before the rewrites of vercel.json: a number without a page still opens the office.
const esc=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
for(const c of JSON.parse(readFileSync(resolve(root,'wallet-rainbow/files.json'),'utf8'))){
  const t=esc(c.title),d=esc(c.text),u='https://nexorapons.app/mandyfiles/'+c.id,set={'<title>':`<title>${t}</title><link rel="canonical" href="${u}">`,description:'$1'+d.replace(/\$/g,'$$$$'),'og:title':'$1'+t.replace(/\$/g,'$$$$'),
    'og:description':'$1'+d.replace(/\$/g,'$$$$'),'og:image':'$1'+c.image};
  let one=page;
  for(const [name,from] of files)one=one.replace(from,set[name].startsWith('<')?()=>set[name]:set[name]);
  one=one.replace('<meta name="twitter:card"',()=>`<meta property="og:url" content="${u}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card"`);
  mkdirSync(resolve(dist,'mandyfiles',c.id),{recursive:true});
  writeFileSync(resolve(dist,'mandyfiles',c.id,'index.html'),one);
}
copyFileSync(resolve(root,'og-mandyfiles.jpg'),resolve(dist,'og-mandyfiles.jpg'));
copyFileSync(resolve(root,'og.jpg'),resolve(dist,'og.jpg'));
process.env.NEXORA_WALLET_OUT=resolve(dist,'wallet-ui');
await import('./build.mjs');
