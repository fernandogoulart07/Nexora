import {build} from 'esbuild';
import {mkdirSync, rmSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const out = process.env.NEXORA_WALLET_OUT || fileURLToPath(new URL('./bundle/',import.meta.url));
rmSync(out,{recursive:true,force:true});
mkdirSync(out,{recursive:true});
const result = await build({entryPoints:{wallet:fileURLToPath(new URL('./entry.jsx',import.meta.url))},bundle:true,splitting:true,
  format:'esm',platform:'browser',target:['es2022','safari16'],outdir:out,minify:true,legalComments:'inline',
  entryNames:'[name]',chunkNames:'c-[hash]',assetNames:'a-[hash]',define:{'process.env.NODE_ENV':'"production"','global':'globalThis'},
  metafile:true,logLevel:'info'});
console.log('RainbowKit bundle:',Object.keys(result.metafile.outputs).length,'files');
