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
copyFileSync(resolve(root,'og.jpg'),resolve(dist,'og.jpg'));
process.env.NEXORA_WALLET_OUT=resolve(dist,'wallet-ui');
await import('./build.mjs');
