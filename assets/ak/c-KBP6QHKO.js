import{K as g,L as M,M as j,N as d,O as u}from"./c-ASEGP32A.js";import{a as V,b as Y}from"./c-TXDEKUPN.js";import{a as e,e as H,g as F}from"./c-7BKVAF7I.js";import{b as m,e as c,h as L,k as h}from"./c-PJHBESGR.js";var X=m`
  :host {
    display: flex;
    width: inherit;
    height: inherit;
  }
`;var f=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},p=class extends h{render(){return this.style.cssText=`
      flex-direction: ${this.flexDirection};
      flex-wrap: ${this.flexWrap};
      flex-basis: ${this.flexBasis};
      flex-grow: ${this.flexGrow};
      flex-shrink: ${this.flexShrink};
      align-items: ${this.alignItems};
      justify-content: ${this.justifyContent};
      column-gap: ${this.columnGap&&`var(--wui-spacing-${this.columnGap})`};
      row-gap: ${this.rowGap&&`var(--wui-spacing-${this.rowGap})`};
      gap: ${this.gap&&`var(--wui-spacing-${this.gap})`};
      padding-top: ${this.padding&&d.getSpacingStyles(this.padding,0)};
      padding-right: ${this.padding&&d.getSpacingStyles(this.padding,1)};
      padding-bottom: ${this.padding&&d.getSpacingStyles(this.padding,2)};
      padding-left: ${this.padding&&d.getSpacingStyles(this.padding,3)};
      margin-top: ${this.margin&&d.getSpacingStyles(this.margin,0)};
      margin-right: ${this.margin&&d.getSpacingStyles(this.margin,1)};
      margin-bottom: ${this.margin&&d.getSpacingStyles(this.margin,2)};
      margin-left: ${this.margin&&d.getSpacingStyles(this.margin,3)};
    `,c`<slot></slot>`}};p.styles=[g,X];f([e()],p.prototype,"flexDirection",void 0);f([e()],p.prototype,"flexWrap",void 0);f([e()],p.prototype,"flexBasis",void 0);f([e()],p.prototype,"flexGrow",void 0);f([e()],p.prototype,"flexShrink",void 0);f([e()],p.prototype,"alignItems",void 0);f([e()],p.prototype,"justifyContent",void 0);f([e()],p.prototype,"columnGap",void 0);f([e()],p.prototype,"rowGap",void 0);f([e()],p.prototype,"gap",void 0);f([e()],p.prototype,"padding",void 0);f([e()],p.prototype,"margin",void 0);p=f([u("wui-flex")],p);var q=m`
  :host {
    display: inline-flex !important;
  }

  slot {
    width: 100%;
    display: inline-block;
    font-style: normal;
    font-family: var(--wui-font-family);
    font-feature-settings:
      'tnum' on,
      'lnum' on,
      'case' on;
    line-height: 130%;
    font-weight: var(--wui-font-weight-regular);
    overflow: inherit;
    text-overflow: inherit;
    text-align: var(--local-align);
    color: var(--local-color);
  }

  .wui-line-clamp-1 {
    overflow: hidden;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 1;
  }

  .wui-line-clamp-2 {
    overflow: hidden;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
  }

  .wui-font-medium-400 {
    font-size: var(--wui-font-size-medium);
    font-weight: var(--wui-font-weight-light);
    letter-spacing: var(--wui-letter-spacing-medium);
  }

  .wui-font-medium-600 {
    font-size: var(--wui-font-size-medium);
    letter-spacing: var(--wui-letter-spacing-medium);
  }

  .wui-font-title-600 {
    font-size: var(--wui-font-size-title);
    letter-spacing: var(--wui-letter-spacing-title);
  }

  .wui-font-title-6-600 {
    font-size: var(--wui-font-size-title-6);
    letter-spacing: var(--wui-letter-spacing-title-6);
  }

  .wui-font-mini-700 {
    font-size: var(--wui-font-size-mini);
    letter-spacing: var(--wui-letter-spacing-mini);
    text-transform: uppercase;
  }

  .wui-font-large-500,
  .wui-font-large-600,
  .wui-font-large-700 {
    font-size: var(--wui-font-size-large);
    letter-spacing: var(--wui-letter-spacing-large);
  }

  .wui-font-2xl-500,
  .wui-font-2xl-600,
  .wui-font-2xl-700 {
    font-size: var(--wui-font-size-2xl);
    letter-spacing: var(--wui-letter-spacing-2xl);
  }

  .wui-font-paragraph-400,
  .wui-font-paragraph-500,
  .wui-font-paragraph-600,
  .wui-font-paragraph-700 {
    font-size: var(--wui-font-size-paragraph);
    letter-spacing: var(--wui-letter-spacing-paragraph);
  }

  .wui-font-small-400,
  .wui-font-small-500,
  .wui-font-small-600 {
    font-size: var(--wui-font-size-small);
    letter-spacing: var(--wui-letter-spacing-small);
  }

  .wui-font-tiny-400,
  .wui-font-tiny-500,
  .wui-font-tiny-600 {
    font-size: var(--wui-font-size-tiny);
    letter-spacing: var(--wui-letter-spacing-tiny);
  }

  .wui-font-micro-700,
  .wui-font-micro-600 {
    font-size: var(--wui-font-size-micro);
    letter-spacing: var(--wui-letter-spacing-micro);
    text-transform: uppercase;
  }

  .wui-font-tiny-400,
  .wui-font-small-400,
  .wui-font-medium-400,
  .wui-font-paragraph-400 {
    font-weight: var(--wui-font-weight-light);
  }

  .wui-font-large-700,
  .wui-font-paragraph-700,
  .wui-font-micro-700,
  .wui-font-mini-700 {
    font-weight: var(--wui-font-weight-bold);
  }

  .wui-font-medium-600,
  .wui-font-medium-title-600,
  .wui-font-title-6-600,
  .wui-font-large-600,
  .wui-font-paragraph-600,
  .wui-font-small-600,
  .wui-font-tiny-600,
  .wui-font-micro-600 {
    font-weight: var(--wui-font-weight-medium);
  }

  :host([disabled]) {
    opacity: 0.4;
  }
`;var C=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},b=class extends h{constructor(){super(...arguments),this.variant="paragraph-500",this.color="fg-300",this.align="left",this.lineClamp=void 0}render(){let t={[`wui-font-${this.variant}`]:!0,[`wui-color-${this.color}`]:!0,[`wui-line-clamp-${this.lineClamp}`]:!!this.lineClamp};return this.style.cssText=`
      --local-align: ${this.align};
      --local-color: var(--wui-color-${this.color});
    `,c`<slot class=${F(t)}></slot>`}};b.styles=[g,q];C([e()],b.prototype,"variant",void 0);C([e()],b.prototype,"color",void 0);C([e()],b.prototype,"align",void 0);C([e()],b.prototype,"lineClamp",void 0);b=C([u("wui-text")],b);var P=class{constructor(t){this.G=t}disconnect(){this.G=void 0}reconnect(t){this.G=t}deref(){return this.G}},O=class{constructor(){this.Y=void 0,this.Z=void 0}get(){return this.Y}pause(){this.Y??(this.Y=new Promise(t=>this.Z=t))}resume(){this.Z?.(),this.Y=this.Z=void 0}};var K=r=>!V(r)&&typeof r.then=="function",Z=1073741823,T=class extends Y{constructor(){super(...arguments),this._$Cwt=Z,this._$Cbt=[],this._$CK=new P(this),this._$CX=new O}render(...t){return t.find(o=>!K(o))??L}update(t,o){let n=this._$Cbt,l=n.length;this._$Cbt=o;let i=this._$CK,a=this._$CX;this.isConnected||this.disconnected();for(let s=0;s<o.length&&!(s>this._$Cwt);s++){let y=o[s];if(!K(y))return this._$Cwt=s,y;s<l&&y===n[s]||(this._$Cwt=Z,l=0,Promise.resolve(y).then(async z=>{for(;a.get();)await a.get();let $=i.deref();if($!==void 0){let E=$._$Cbt.indexOf(y);E>-1&&E<$._$Cwt&&($._$Cwt=E,$.setValue(z))}}))}return L}disconnected(){this._$CK.disconnect(),this._$CX.pause()}reconnected(){this._$CK.reconnect(this),this._$CX.resume()}},A=H(T);var I=class{constructor(){this.cache=new Map}set(t,o){this.cache.set(t,o)}get(t){return this.cache.get(t)}has(t){return this.cache.has(t)}delete(t){this.cache.delete(t)}clear(){this.cache.clear()}},B=new I;var U=m`
  :host {
    display: flex;
    aspect-ratio: var(--local-aspect-ratio);
    color: var(--local-color);
    width: var(--local-width);
  }

  svg {
    width: inherit;
    height: inherit;
    object-fit: contain;
    object-position: center;
  }

  .fallback {
    width: var(--local-width);
    height: var(--local-height);
  }
`;var _=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},N={add:async()=>(await import("./c-734RWAMN.js")).addSvg,allWallets:async()=>(await import("./c-6FIELLP7.js")).allWalletsSvg,arrowBottomCircle:async()=>(await import("./c-3ZCAMXUI.js")).arrowBottomCircleSvg,appStore:async()=>(await import("./c-EKKG5KYN.js")).appStoreSvg,apple:async()=>(await import("./c-ZS2SGUTN.js")).appleSvg,arrowBottom:async()=>(await import("./c-KN6JVZAI.js")).arrowBottomSvg,arrowLeft:async()=>(await import("./c-HYNF3PXH.js")).arrowLeftSvg,arrowRight:async()=>(await import("./c-25JIWP3G.js")).arrowRightSvg,arrowTop:async()=>(await import("./c-FAJJ5LMG.js")).arrowTopSvg,bank:async()=>(await import("./c-4KUYXN54.js")).bankSvg,browser:async()=>(await import("./c-CKVNGDYX.js")).browserSvg,card:async()=>(await import("./c-GVCPNHJX.js")).cardSvg,checkmark:async()=>(await import("./c-XVBDFOVB.js")).checkmarkSvg,checkmarkBold:async()=>(await import("./c-Y5TBD22O.js")).checkmarkBoldSvg,chevronBottom:async()=>(await import("./c-F4IQPTLG.js")).chevronBottomSvg,chevronLeft:async()=>(await import("./c-3R3QIOF4.js")).chevronLeftSvg,chevronRight:async()=>(await import("./c-7BZO6UYG.js")).chevronRightSvg,chevronTop:async()=>(await import("./c-4GLXSI4Z.js")).chevronTopSvg,chromeStore:async()=>(await import("./c-G3APGFRN.js")).chromeStoreSvg,clock:async()=>(await import("./c-CMQSYJXD.js")).clockSvg,close:async()=>(await import("./c-ZEGA7FEA.js")).closeSvg,compass:async()=>(await import("./c-XKQEJ6YJ.js")).compassSvg,coinPlaceholder:async()=>(await import("./c-OBAB7B3R.js")).coinPlaceholderSvg,copy:async()=>(await import("./c-TLSSIBAU.js")).copySvg,cursor:async()=>(await import("./c-2LW6KVXH.js")).cursorSvg,cursorTransparent:async()=>(await import("./c-F5BULSBG.js")).cursorTransparentSvg,desktop:async()=>(await import("./c-R6T5SSXR.js")).desktopSvg,disconnect:async()=>(await import("./c-SATEMIZB.js")).disconnectSvg,discord:async()=>(await import("./c-WEBGX67C.js")).discordSvg,etherscan:async()=>(await import("./c-6I5OJBUK.js")).etherscanSvg,extension:async()=>(await import("./c-X3ZNBOVG.js")).extensionSvg,externalLink:async()=>(await import("./c-UISO4IHR.js")).externalLinkSvg,facebook:async()=>(await import("./c-EDT7TBWO.js")).facebookSvg,farcaster:async()=>(await import("./c-K5J6MNDV.js")).farcasterSvg,filters:async()=>(await import("./c-YI6SKLFL.js")).filtersSvg,github:async()=>(await import("./c-BJCKE35F.js")).githubSvg,google:async()=>(await import("./c-S6ZZXLZ2.js")).googleSvg,helpCircle:async()=>(await import("./c-EEMGURY6.js")).helpCircleSvg,image:async()=>(await import("./c-AV2PVTST.js")).imageSvg,id:async()=>(await import("./c-4JTTQSNG.js")).idSvg,infoCircle:async()=>(await import("./c-Y5CYD3FF.js")).infoCircleSvg,lightbulb:async()=>(await import("./c-636MNORX.js")).lightbulbSvg,mail:async()=>(await import("./c-4VCQMQOE.js")).mailSvg,mobile:async()=>(await import("./c-AE5SEUJT.js")).mobileSvg,more:async()=>(await import("./c-7WPSDKMK.js")).moreSvg,networkPlaceholder:async()=>(await import("./c-7OA7P6U7.js")).networkPlaceholderSvg,nftPlaceholder:async()=>(await import("./c-AZA37PQJ.js")).nftPlaceholderSvg,off:async()=>(await import("./c-QLI6WQBK.js")).offSvg,playStore:async()=>(await import("./c-U67C42NZ.js")).playStoreSvg,plus:async()=>(await import("./c-ZZFN3O5Y.js")).plusSvg,qrCode:async()=>(await import("./c-CCZNUTBQ.js")).qrCodeIcon,recycleHorizontal:async()=>(await import("./c-SJRII5QN.js")).recycleHorizontalSvg,refresh:async()=>(await import("./c-RRRJH6ED.js")).refreshSvg,search:async()=>(await import("./c-XGM22WRB.js")).searchSvg,send:async()=>(await import("./c-GINMPEZZ.js")).sendSvg,swapHorizontal:async()=>(await import("./c-I3TF3L6B.js")).swapHorizontalSvg,swapHorizontalMedium:async()=>(await import("./c-6VKHAVHC.js")).swapHorizontalMediumSvg,swapHorizontalBold:async()=>(await import("./c-6BBA2A7Q.js")).swapHorizontalBoldSvg,swapHorizontalRoundedBold:async()=>(await import("./c-SA6A4Q7Z.js")).swapHorizontalRoundedBoldSvg,swapVertical:async()=>(await import("./c-HMAZTQ2J.js")).swapVerticalSvg,telegram:async()=>(await import("./c-OO73OTJH.js")).telegramSvg,threeDots:async()=>(await import("./c-QPXOROCE.js")).threeDotsSvg,twitch:async()=>(await import("./c-LDWGSZLY.js")).twitchSvg,twitter:async()=>(await import("./c-HU4ARUSO.js")).xSvg,twitterIcon:async()=>(await import("./c-UQ4T5ODE.js")).twitterIconSvg,verify:async()=>(await import("./c-6CJQUFYV.js")).verifySvg,verifyFilled:async()=>(await import("./c-NPYJTH3G.js")).verifyFilledSvg,wallet:async()=>(await import("./c-XCHG42MW.js")).walletSvg,walletConnect:async()=>(await import("./c-ASHOVYKE.js")).walletConnectSvg,walletConnectLightBrown:async()=>(await import("./c-ASHOVYKE.js")).walletConnectLightBrownSvg,walletConnectBrown:async()=>(await import("./c-ASHOVYKE.js")).walletConnectBrownSvg,walletPlaceholder:async()=>(await import("./c-YSZFJERJ.js")).walletPlaceholderSvg,warningCircle:async()=>(await import("./c-URCAOFAO.js")).warningCircleSvg,x:async()=>(await import("./c-HU4ARUSO.js")).xSvg,info:async()=>(await import("./c-RZ2EDQEW.js")).infoSvg,exclamationTriangle:async()=>(await import("./c-JQ3DSKS7.js")).exclamationTriangleSvg,reown:async()=>(await import("./c-3NOUPX4Q.js")).reownSvg};async function ot(r){if(B.has(r))return B.get(r);let o=(N[r]??N.copy)();return B.set(r,o),o}var x=class extends h{constructor(){super(...arguments),this.size="md",this.name="copy",this.color="fg-300",this.aspectRatio="1 / 1"}render(){return this.style.cssText=`
      --local-color: ${`var(--wui-color-${this.color});`}
      --local-width: ${`var(--wui-icon-size-${this.size});`}
      --local-aspect-ratio: ${this.aspectRatio}
    `,c`${A(ot(this.name),c`<div class="fallback"></div>`)}`}};x.styles=[g,j,U];_([e()],x.prototype,"size",void 0);_([e()],x.prototype,"name",void 0);_([e()],x.prototype,"color",void 0);_([e()],x.prototype,"aspectRatio",void 0);x=_([u("wui-icon")],x);var J=m`
  :host {
    display: inline-flex;
    justify-content: center;
    align-items: center;
    position: relative;
    overflow: hidden;
    background-color: var(--wui-color-gray-glass-020);
    border-radius: var(--local-border-radius);
    border: var(--local-border);
    box-sizing: content-box;
    width: var(--local-size);
    height: var(--local-size);
    min-height: var(--local-size);
    min-width: var(--local-size);
  }

  @supports (background: color-mix(in srgb, white 50%, black)) {
    :host {
      background-color: color-mix(in srgb, var(--local-bg-value) var(--local-bg-mix), transparent);
    }
  }
`;var v=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},w=class extends h{constructor(){super(...arguments),this.size="md",this.backgroundColor="accent-100",this.iconColor="accent-100",this.background="transparent",this.border=!1,this.borderColor="wui-color-bg-125",this.icon="copy"}render(){let t=this.iconSize||this.size,o=this.size==="lg",n=this.size==="xl",l=o?"12%":"16%",i=o?"xxs":n?"s":"3xl",a=this.background==="gray",s=this.background==="opaque",y=this.backgroundColor==="accent-100"&&s||this.backgroundColor==="success-100"&&s||this.backgroundColor==="error-100"&&s||this.backgroundColor==="inverse-100"&&s,z=`var(--wui-color-${this.backgroundColor})`;return y?z=`var(--wui-icon-box-bg-${this.backgroundColor})`:a&&(z=`var(--wui-color-gray-${this.backgroundColor})`),this.style.cssText=`
       --local-bg-value: ${z};
       --local-bg-mix: ${y||a?"100%":l};
       --local-border-radius: var(--wui-border-radius-${i});
       --local-size: var(--wui-icon-box-size-${this.size});
       --local-border: ${this.borderColor==="wui-color-bg-125"?"2px":"1px"} solid ${this.border?`var(--${this.borderColor})`:"transparent"}
   `,c` <wui-icon color=${this.iconColor} size=${t} name=${this.icon}></wui-icon> `}};w.styles=[g,M,J];v([e()],w.prototype,"size",void 0);v([e()],w.prototype,"backgroundColor",void 0);v([e()],w.prototype,"iconColor",void 0);v([e()],w.prototype,"iconSize",void 0);v([e()],w.prototype,"background",void 0);v([e({type:Boolean})],w.prototype,"border",void 0);v([e()],w.prototype,"borderColor",void 0);v([e()],w.prototype,"icon",void 0);w=v([u("wui-icon-box")],w);var Q=m`
  :host {
    display: block;
    width: var(--local-width);
    height: var(--local-height);
  }

  img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center center;
    border-radius: inherit;
  }
`;var W=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},S=class extends h{constructor(){super(...arguments),this.src="./path/to/image.jpg",this.alt="Image",this.size=void 0}render(){return this.style.cssText=`
      --local-width: ${this.size?`var(--wui-icon-size-${this.size});`:"100%"};
      --local-height: ${this.size?`var(--wui-icon-size-${this.size});`:"100%"};
      `,c`<img src=${this.src} alt=${this.alt} @error=${this.handleImageError} />`}handleImageError(){this.dispatchEvent(new CustomEvent("onLoadError",{bubbles:!0,composed:!0}))}};S.styles=[g,j,Q];W([e()],S.prototype,"src",void 0);W([e()],S.prototype,"alt",void 0);W([e()],S.prototype,"size",void 0);S=W([u("wui-image")],S);var tt=m`
  :host {
    display: flex;
    justify-content: center;
    align-items: center;
    height: var(--wui-spacing-m);
    padding: 0 var(--wui-spacing-3xs) !important;
    border-radius: var(--wui-border-radius-5xs);
    transition:
      border-radius var(--wui-duration-lg) var(--wui-ease-out-power-1),
      background-color var(--wui-duration-lg) var(--wui-ease-out-power-1);
    will-change: border-radius, background-color;
  }

  :host > wui-text {
    transform: translateY(5%);
  }

  :host([data-variant='main']) {
    background-color: var(--wui-color-accent-glass-015);
    color: var(--wui-color-accent-100);
  }

  :host([data-variant='shade']) {
    background-color: var(--wui-color-gray-glass-010);
    color: var(--wui-color-fg-200);
  }

  :host([data-variant='success']) {
    background-color: var(--wui-icon-box-bg-success-100);
    color: var(--wui-color-success-100);
  }

  :host([data-variant='error']) {
    background-color: var(--wui-icon-box-bg-error-100);
    color: var(--wui-color-error-100);
  }

  :host([data-size='lg']) {
    padding: 11px 5px !important;
  }

  :host([data-size='lg']) > wui-text {
    transform: translateY(2%);
  }
`;var D=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},k=class extends h{constructor(){super(...arguments),this.variant="main",this.size="lg"}render(){this.dataset.variant=this.variant,this.dataset.size=this.size;let t=this.size==="md"?"mini-700":"micro-700";return c`
      <wui-text data-variant=${this.variant} variant=${t} color="inherit">
        <slot></slot>
      </wui-text>
    `}};k.styles=[g,tt];D([e()],k.prototype,"variant",void 0);D([e()],k.prototype,"size",void 0);k=D([u("wui-tag")],k);var it=m`
  :host {
    display: flex;
  }

  :host([data-size='sm']) > svg {
    width: 12px;
    height: 12px;
  }

  :host([data-size='md']) > svg {
    width: 16px;
    height: 16px;
  }

  :host([data-size='lg']) > svg {
    width: 24px;
    height: 24px;
  }

  :host([data-size='xl']) > svg {
    width: 32px;
    height: 32px;
  }

  svg {
    animation: rotate 2s linear infinite;
  }

  circle {
    fill: none;
    stroke: var(--local-color);
    stroke-width: 4px;
    stroke-dasharray: 1, 124;
    stroke-dashoffset: 0;
    stroke-linecap: round;
    animation: dash 1.5s ease-in-out infinite;
  }

  :host([data-size='md']) > svg > circle {
    stroke-width: 6px;
  }

  :host([data-size='sm']) > svg > circle {
    stroke-width: 8px;
  }

  @keyframes rotate {
    100% {
      transform: rotate(360deg);
    }
  }

  @keyframes dash {
    0% {
      stroke-dasharray: 1, 124;
      stroke-dashoffset: 0;
    }

    50% {
      stroke-dasharray: 90, 124;
      stroke-dashoffset: -35;
    }

    100% {
      stroke-dashoffset: -125;
    }
  }
`;var G=function(r,t,o,n){var l=arguments.length,i=l<3?t:n===null?n=Object.getOwnPropertyDescriptor(t,o):n,a;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")i=Reflect.decorate(r,t,o,n);else for(var s=r.length-1;s>=0;s--)(a=r[s])&&(i=(l<3?a(i):l>3?a(t,o,i):a(t,o))||i);return l>3&&i&&Object.defineProperty(t,o,i),i},R=class extends h{constructor(){super(...arguments),this.color="accent-100",this.size="lg"}render(){return this.style.cssText=`--local-color: ${this.color==="inherit"?"inherit":`var(--wui-color-${this.color})`}`,this.dataset.size=this.size,c`<svg viewBox="25 25 50 50">
      <circle r="20" cy="50" cx="50"></circle>
    </svg>`}};R.styles=[g,it];G([e()],R.prototype,"color",void 0);G([e()],R.prototype,"size",void 0);R=G([u("wui-loading-spinner")],R);
