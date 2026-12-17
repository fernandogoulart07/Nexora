import { cpSync, copyFileSync, mkdirSync, rmSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
const root = fileURLToPath(new URL('../',import.meta.url));
const dist = resolve(root,'dist');
rmSync(dist,{recursive:true,force:true});
mkdirSync(dist,{recursive:true});
cpSync(resolve(root,'assets'),resolve(dist,'assets'),{recursive:true});
let index=readFileSync(resolve(root,'index.html'),'utf8');
function once(a,b){if(index.split(a).length!==2)throw new Error('Radar anchor changed: '+a);index=index.replace(a,b);}
once('</ul></nav></header><div id="mandy"','<li><a class="mi" href="/radar.html" style="text-decoration:none" data-noi18n><span class="bul"></span>LIVE RADAR</a></li></ul></nav></header><div id="mandy"');
once('<p class="note" data-nx-top-empty>${nxResearchNoTokens()}</p>','<p class="note" data-nx-top-empty>${nxResearchNoTokens()}</p><p><a href="/radar.html" style="color:#a7b9ff" data-noi18n>LIVE RADAR · WATCHLIST →</a></p>');
once('<p class="cb-foot"></p></aside>','<p class="cb-foot"></p><p><a href="/radar.html#cabals" style="color:#e7d9ff" data-noi18n>CABALS · REVIEW QUEUE →</a></p></aside>');
writeFileSync(resolve(dist,'index.html'),index);
for(const file of ['radar.html','radar.css','radar.js'])copyFileSync(resolve(root,file),resolve(dist,file));
copyFileSync(resolve(root,'og.jpg'),resolve(dist,'og.jpg'));
process.env.NEXORA_WALLET_OUT=resolve(dist,'wallet-ui');
await import('./build.mjs');
