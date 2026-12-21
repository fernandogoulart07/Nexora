"""Physics and spacing for the bubbles of the page galaxy, and zoom with the mouse wheel (owner, 19/12/2026).

"Coloca física nas bolinhas, coloca mais afastadas, elas estão muito coladas uma na outra. Quando a pessoa usar a
bolinha do mouse, o scroll, o mapa abre e fecha."

  - Spacing: every time a view is drawn (R), the overview (TOP WALLETS / TOP TOKENS) is first stretched to use the
    whole frame, then the bubbles are pushed apart until no two touch (a gap of 16 graph units in the overviews, 9 in
    the wallet and token galaxies), kept inside the frame and pulled lightly to their place, so the order stays.
    When the bubbles of an overview would fill more than about 17 % of the frame, they all shrink in the same
    proportion first. TOP TOKENS with the scored wallets (carteiras_v3) is not stretched: there each token sits on the
    ring spot of its live radar position (#1 in the middle, wallets_v3.js nxV3MapPos), and stretching a ring that is
    not full would move the #1 off the middle.
  - Names: a name that finds no free place next to its bubble hides (it shows on hover) instead of being drawn on
    top of another name; the top 3 always keep theirs.
  - Physics: the bubble under the mouse grows and its neighbours move away to make room; a bubble can be dragged
    with the mouse and pushes the others, and when it is released everything springs back with a small bounce.
    The physics only runs while something moves (the loop sleeps otherwise). "Reduce motion" and the lite mode keep
    the spacing without the motion. On touch screens the finger keeps moving the map (no bubble dragging).
  - Wheel: the mouse wheel zooms in and out under the pointer, without Ctrl. Fully zoomed out, scrolling down goes on
    to scroll the page; fully zoomed in, scrolling up does the same. Shift + wheel still moves the map sideways.

Applied by build_site.py after research_snapshot (it patches the loop and R of the base page, the wheel of
galaxy.py and the hint of galaxy_style.py). Key 'fisica_bolhas' in features.py.
"""

MARK = '/*nxphy*/'

JS = MARK + r'''document.head.insertAdjacentHTML("beforeend","<style>#g .nxlb.nxlh{display:none}#g.nxgrab,#g.nxgrab .node{cursor:grabbing}</style>");const NXPH={on:0,L:[],dg:null,cand:null,hv:null,mx:0,my:0,ox:0,oy:0,sx:0,sy:0};
function nxRelax(){if(typeof je==="undefined")return;const L=[],ov=dt(ut.view),c=ov?null:je[ut.id];NXPH.dg=NXPH.cand=null;
for(const k in je){const e=je[k];e.px=e.py=e.vx=e.vy=0;if(e.to>0)L.push(e)}NXPH.L=L;NXPH.on=0;const n=L.length;if(n<2)return;const G=ov?16:9;
if(ov){let A=0;for(const e of L){const r=e.r*e.ts+G/2;A+=Math.PI*r*r}const f=Math.min(1,Math.sqrt(.17*56e4/A));if(f<1)for(const e of L)e.ts*=f;
if(!(ut.view==="tokens"&&typeof nxV3MapPos==="function")){let x1=1e9,x2=-1e9,y1=1e9,y2=-1e9;for(const e of L){x1=Math.min(x1,e.tx);x2=Math.max(x2,e.tx);y1=Math.min(y1,e.ty);y2=Math.max(y2,e.ty)}
const cx=(x1+x2)/2,cy=(y1+y2)/2,sx=Math.max(1,Math.min(2.2,420/Math.max(1,(x2-x1)/2))),sy=Math.max(1,Math.min(2.2,224/Math.max(1,(y2-y1)/2)));
for(const e of L){e.tx=500+(e.tx-cx)*sx;e.ty=280+(e.ty-cy)*sy}}}
const x0=L.map(e=>e.tx),y0=L.map(e=>e.ty),R=L.map(e=>e.r*e.ts);
for(let it=0;it<260;it++){let hit=0;for(let i=0;i<n;i++){const a=L[i];for(let k=i+1;k<n;k++){const b=L[k],m=R[i]+R[k]+G;let dx=b.tx-a.tx,dy=b.ty-a.ty;if(dx>m||dx<-m||dy>m||dy<-m)continue;let d=Math.sqrt(dx*dx+dy*dy);if(d>=m)continue;if(d<.01){dx=Math.cos(i*7+k);dy=Math.sin(i*7+k);d=1}hit=1;const p=(m-d)/d,wa=a===c?0:b===c?1:.5,wb=1-wa;a.tx-=dx*p*wa;a.ty-=dy*p*wa;b.tx+=dx*p*wb;b.ty+=dy*p*wb}}
for(let i=0;i<n;i++){const e=L[i];if(e===c)continue;if(it<200){e.tx+=(x0[i]-e.tx)*.012;e.ty+=(y0[i]-e.ty)*.012}const r=R[i]+4;e.tx=Math.max(r,Math.min(1e3-r,e.tx));e.ty=Math.max(r+6,Math.min(554-r,e.ty))}
if(!hit&&it>2)break}}
function nxLite(){const d=document.documentElement;return j||d.classList.contains("lite")||document.body.classList.contains("lite")}
function nxPhyHov(id){const o=id&&je[id];NXPH.hv=o&&o.to>0&&!nxLite()?o:null;NXPH.on=1}
function nxPhy(n){if(!NXPH.on)return;if(j){NXPH.on=0;return}const L=NXPH.L,len=L.length,c=dt(ut.view)?null:je[ut.id],k=Math.min(2.5,n/16.7),G=c?9:16,hv=NXPH.hv,dg=NXPH.dg;let act=0;
for(const e of L){e.vx-=e.px*.05*k;e.vy-=e.py*.05*k}
for(let i=0;i<len;i++){const a=L[i],ra=a.r*a.ts*(a===hv?1.25:1),ax=a.tx+a.px,ay=a.ty+a.py,fa=a===dg||a===hv||a===c?0:1;
for(let q=i+1;q<len;q++){const b=L[q],fb=b===dg||b===hv||b===c?0:1;if(!fa&&!fb)continue;const m=ra+b.r*b.ts*(b===hv?1.25:1)+G;let dx=b.tx+b.px-ax,dy=b.ty+b.py-ay;if(dx>m||dx<-m||dy>m||dy<-m)continue;const d=Math.sqrt(dx*dx+dy*dy)||1;if(d>=m)continue;const p=(m-d)/d*.3*k/(fa+fb);a.vx-=dx*p*fa;a.vy-=dy*p*fa;b.vx+=dx*p*fb;b.vy+=dy*p*fb}}
const dm=Math.pow(.78,k);for(const e of L){if(e===dg){e.px=NXPH.mx-e.tx;e.py=NXPH.my-e.ty;e.vx=e.vy=0;continue}e.vx*=dm;e.vy*=dm;e.px+=e.vx*k;e.py+=e.vy*k;act+=Math.abs(e.vx)+Math.abs(e.vy)}
if(!dg&&act<.004*len+.02){if(!hv)for(const e of L)e.px=e.py=e.vx=e.vy=0;NXPH.on=0}}
(function nxPhyDrag(){const g=typeof X==="function"&&X("#g");if(!g)return void setTimeout(nxPhyDrag,400);
const pt=e=>{const m=g.getScreenCTM();if(!m)return null;const p=g.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(m.inverse())};
g.addEventListener("pointerdown",e=>{NXPH.cand=null;if(e.button||e.pointerType==="touch"||nxLite())return;const el=e.target.closest&&e.target.closest(".node");const o=el&&je[el.dataset.id];if(!o||o.to<=0||(!dt(ut.view)&&o.id===ut.id))return;const p=pt(e);if(!p)return;e.stopPropagation();NXmoved=0;NXPH.cand=o;NXPH.sx=e.clientX;NXPH.sy=e.clientY;NXPH.ox=p.x-(o.tx+o.px);NXPH.oy=p.y-(o.ty+o.py);NXPH.pid=e.pointerId},!0);
g.addEventListener("pointermove",e=>{const o=NXPH.cand;if(!o)return;if(!NXPH.dg){if(Math.abs(e.clientX-NXPH.sx)+Math.abs(e.clientY-NXPH.sy)<6)return;NXPH.dg=o;g.classList.add("nxgrab");typeof F==="function"&&F(null);try{g.setPointerCapture(NXPH.pid)}catch(x){}}const p=pt(e);if(!p)return;NXPH.mx=p.x-NXPH.ox;NXPH.my=p.y-NXPH.oy;NXPH.on=1;NXmoved=99},!0);
const up=()=>{if(!NXPH.cand)return;const d=NXPH.dg;NXPH.cand=NXPH.dg=null;g.classList.remove("nxgrab");if(d){NXPH.on=1;d.vx=d.px*-.08;d.vy=d.py*-.08}};
g.addEventListener("pointerup",up,!0);g.addEventListener("pointercancel",up,!0);g.addEventListener("lostpointercapture",up)})();
self.nxPhyDbg=()=>{const L=Object.values(je).filter(e=>e.to>0);let w=1e9,n=0;for(let i=0;i<L.length;i++)for(let k=i+1;k<L.length;k++){const a=L[i],b=L[k],d=Math.hypot(a.tx-b.tx,a.ty-b.ty)-a.r*a.ts-b.r*b.ts;w=Math.min(w,d);d<0&&n++}let mv=0,vis=0;const V=typeof NXvb!=="undefined"?NXvb:[0,0,1e3,560];for(const e of L){mv+=Math.abs(e.tx-e.x)+Math.abs(e.ty-e.y);e.x>V[0]-30&&e.x<V[0]+V[2]+30&&e.y>V[1]-30&&e.y<V[1]+V[3]+30&&vis++}return{nodes:L.length,minGap:+w.toFixed(1),overlaps:n,mv:+mv.toFixed(2),vis,view:ut.view,on:NXPH.on,hv:NXPH.hv&&NXPH.hv.id,dg:!!NXPH.dg,vb:typeof NXvb!=="undefined"?NXvb.slice():null}};
self.nxPhyGo=(v,id)=>v==="tokens"||v==="wallets"?B(v):P(v,id);self.nxPhyIds=()=>({w:ee.slice(0,3).map(e=>e.id),t:te.slice(0,3).map(e=>e.id)});
function nxWheel(e,g){if(e.ctrlKey||e.metaKey||e.shiftKey||!e.deltaY||Math.abs(e.deltaX)>Math.abs(e.deltaY))return 0;
const out=e.deltaY>0;if(out&&NXvb[2]>=999)return 1;if(!out&&NXvb[2]<=200.5)return 1;e.preventDefault();typeof NXusr!=="undefined"&&(NXusr=1);
const k=e.deltaMode===1?16:e.deltaMode===2?400:1;nxZoom(Math.exp(Math.max(-90,Math.min(90,e.deltaY*k))*.0035),e.clientX,e.clientY);return 1}
'''


def apply(html):
    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'galaxy_physics: ponto de inserção inválido ({n}x): {old[:80]}')
        html = html.replace(old, new)

    if MARK in html:
        return html
    once('function R(){const e=ut.view,t=ut.id,n=500,a=280;', JS + 'function R(){const e=ut.view,t=ut.id,n=500,a=280;')
    # spacing after the targets of each view are set (overview before the names are placed, focus at the end)
    once('Xe.forEach(e=>{e.top=0})', 'Xe.forEach(e=>{e.top=0}),nxRelax()')
    once('Object.values(je).forEach(e=>{s.has(e.id)||(e.tx=n+1.5*(e.d.x-n),e.ty=a+1.5*(e.d.y-a),e.ts=.5,e.to=0)}),',
         'Object.values(je).forEach(e=>{s.has(e.id)||(e.tx=n+1.5*(e.d.x-n),e.ty=a+1.5*(e.d.y-a),e.ts=.5,e.to=0)}),nxRelax(),')
    # the loop: physics step, offsets on the drawn position, full rate while it moves
    once('let o=0;for(const e of et){e.x+=(e.tx-e.x)*a,', 'let o=0;nxPhy(n);for(const e of et){e.x+=(e.tx-e.x)*a,')
    once('if(e.rx=e.x+n,e.ry=e.y+l,', 'if(e.rx=e.x+(e.px||0)+n,e.ry=e.y+(e.py||0)+l,')
    once('tt=o<.3&&!nt,', 'tt=o<.3&&!nt&&!NXPH.on,')
    once('function C(e){nxHov(e);', 'function C(e){nxHov(e);nxPhyHov(e);')
    # a name with no free place hides (it shows on hover) instead of being drawn over another name (galaxy_style.py)
    once('if(sc<best){best=sc;s=k;bb=q}if(!sc)break}B.push(bb)}',
         'if(sc<best){best=sc;s=k;bb=q}if(!sc)break}lb.o.classList.toggle("nxlh",best>0&&i>2);best>0&&i>2||B.push(bb)}')
    # the wheel zooms (galaxy.py handler): zoom first, the old Ctrl and pan paths stay for Shift / trackpad sideways
    once('g.addEventListener("wheel",e=>{if(e.ctrlKey||e.metaKey){', 'g.addEventListener("wheel",e=>{if(nxWheel(e,g))return;if(e.ctrlKey||e.metaKey){')
    if '"DRAG TO MOVE · CTRL / ⌘ + SCROLL TO ZOOM"' in html:
        once('"DRAG TO MOVE · CTRL / ⌘ + SCROLL TO ZOOM"', '"SCROLL TO ZOOM · DRAG TO MOVE"')
    once('h.textContent=t==="zoom"?"CTRL / ⌘ + SCROLL · DOUBLE-CLICK · + TO ZOOM":', 'h.textContent=t==="zoom"?"SCROLL · DOUBLE-CLICK · + TO ZOOM":')
    return html
