import"./c-KBP6QHKO.js";import{h as rt,i as Y}from"./c-2ILFTDWT.js";import{A as Ut,K as b,L as C,M as $e,N as q,O as u,a as Ce,h as Dt,i as it,j as h,k as O,l as ae,m as R,o as I,p as y,q as x,r as _t,s as w,t as lt,u as g,x as Et}from"./c-ASEGP32A.js";import"./c-WVH4YD3F.js";import{a as wt,b as gt}from"./c-7T4EBRGO.js";import"./c-TXDEKUPN.js";import{a as vo}from"./c-MIO4LARQ.js";import{a as c,b as m,c as d,g as ye}from"./c-7BKVAF7I.js";import"./c-Y7OBYBJS.js";import{b as f,e as l,f as ot,k as p}from"./c-PJHBESGR.js";import"./c-GS4EVHHI.js";import"./c-OAQ6VBKT.js";import"./c-EBOELOYS.js";import"./c-DKMUS337.js";import"./c-NUDHAIIM.js";import"./c-AB6OSBXJ.js";import"./c-ZXHWKIEH.js";import{g as bo}from"./c-W57IC5BR.js";var We=f`
  :host {
    position: relative;
    background-color: var(--wui-color-gray-glass-002);
    display: flex;
    justify-content: center;
    align-items: center;
    width: var(--local-size);
    height: var(--local-size);
    border-radius: inherit;
    border-radius: var(--local-border-radius);
  }

  :host > wui-flex {
    overflow: hidden;
    border-radius: inherit;
    border-radius: var(--local-border-radius);
  }

  :host::after {
    content: '';
    position: absolute;
    top: 0;
    bottom: 0;
    left: 0;
    right: 0;
    border-radius: inherit;
    border: 1px solid var(--wui-color-gray-glass-010);
    pointer-events: none;
  }

  :host([name='Extension'])::after {
    border: 1px solid var(--wui-color-accent-glass-010);
  }

  :host([data-wallet-icon='allWallets']) {
    background-color: var(--wui-all-wallets-bg-100);
  }

  :host([data-wallet-icon='allWallets'])::after {
    border: 1px solid var(--wui-color-accent-glass-010);
  }

  wui-icon[data-parent-size='inherit'] {
    width: 75%;
    height: 75%;
    align-items: center;
  }

  wui-icon[data-parent-size='sm'] {
    width: 18px;
    height: 18px;
  }

  wui-icon[data-parent-size='md'] {
    width: 24px;
    height: 24px;
  }

  wui-icon[data-parent-size='lg'] {
    width: 42px;
    height: 42px;
  }

  wui-icon[data-parent-size='full'] {
    width: 100%;
    height: 100%;
  }

  :host > wui-icon-box {
    position: absolute;
    overflow: hidden;
    right: -1px;
    bottom: -2px;
    z-index: 1;
    border: 2px solid var(--wui-color-bg-150, #1e1f1f);
    padding: 1px;
  }
`;var ct=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Z=class extends p{constructor(){super(...arguments),this.size="md",this.name="",this.installed=!1,this.badgeSize="xs"}render(){let t="xxs";return this.size==="lg"?t="m":this.size==="md"?t="xs":t="xxs",this.style.cssText=`
       --local-border-radius: var(--wui-border-radius-${t});
       --local-size: var(--wui-wallet-image-size-${this.size});
   `,this.walletIcon&&(this.dataset.walletIcon=this.walletIcon),l`
      <wui-flex justifyContent="center" alignItems="center"> ${this.templateVisual()} </wui-flex>
    `}templateVisual(){return this.imageSrc?l`<wui-image src=${this.imageSrc} alt=${this.name}></wui-image>`:this.walletIcon?l`<wui-icon
        data-parent-size="md"
        size="md"
        color="inherit"
        name=${this.walletIcon}
      ></wui-icon>`:l`<wui-icon
      data-parent-size=${this.size}
      size="inherit"
      color="inherit"
      name="walletPlaceholder"
    ></wui-icon>`}};Z.styles=[C,b,We];ct([c()],Z.prototype,"size",void 0);ct([c()],Z.prototype,"name",void 0);ct([c()],Z.prototype,"imageSrc",void 0);ct([c()],Z.prototype,"walletIcon",void 0);ct([c({type:Boolean})],Z.prototype,"installed",void 0);ct([c()],Z.prototype,"badgeSize",void 0);Z=ct([u("wui-wallet-image")],Z);var Re=f`
  :host {
    position: relative;
    border-radius: var(--wui-border-radius-xxs);
    width: 40px;
    height: 40px;
    overflow: hidden;
    background: var(--wui-color-gray-glass-002);
    display: flex;
    justify-content: center;
    align-items: center;
    flex-wrap: wrap;
    gap: var(--wui-spacing-4xs);
    padding: 3.75px !important;
  }

  :host::after {
    content: '';
    position: absolute;
    top: 0;
    bottom: 0;
    left: 0;
    right: 0;
    border-radius: inherit;
    border: 1px solid var(--wui-color-gray-glass-010);
    pointer-events: none;
  }

  :host > wui-wallet-image {
    width: 14px;
    height: 14px;
    border-radius: var(--wui-border-radius-5xs);
  }

  :host > wui-flex {
    padding: 2px;
    position: fixed;
    overflow: hidden;
    left: 34px;
    bottom: 8px;
    background: var(--dark-background-150, #1e1f1f);
    border-radius: 50%;
    z-index: 2;
    display: flex;
  }
`;var _e=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},se=4,At=class extends p{constructor(){super(...arguments),this.walletImages=[]}render(){let t=this.walletImages.length<se;return l`${this.walletImages.slice(0,se).map(({src:o,walletName:i})=>l`
            <wui-wallet-image
              size="inherit"
              imageSrc=${o}
              name=${d(i)}
            ></wui-wallet-image>
          `)}
      ${t?[...Array(se-this.walletImages.length)].map(()=>l` <wui-wallet-image size="inherit" name=""></wui-wallet-image>`):null}
      <wui-flex>
        <wui-icon-box
          size="xxs"
          iconSize="xxs"
          iconcolor="success-100"
          backgroundcolor="success-100"
          icon="checkmark"
          background="opaque"
        ></wui-icon-box>
      </wui-flex>`}};At.styles=[b,Re];_e([c({type:Array})],At.prototype,"walletImages",void 0);At=_e([u("wui-all-wallets-image")],At);var Ee=f`
  button {
    column-gap: var(--wui-spacing-s);
    padding: 7px var(--wui-spacing-l) 7px var(--wui-spacing-xs);
    width: 100%;
    background-color: var(--wui-color-gray-glass-002);
    border-radius: var(--wui-border-radius-xs);
    color: var(--wui-color-fg-100);
  }

  button > wui-text:nth-child(2) {
    display: flex;
    flex: 1;
  }

  button:disabled {
    background-color: var(--wui-color-gray-glass-015);
    color: var(--wui-color-gray-glass-015);
  }

  button:disabled > wui-tag {
    background-color: var(--wui-color-gray-glass-010);
    color: var(--wui-color-fg-300);
  }

  wui-icon {
    color: var(--wui-color-fg-200) !important;
  }
`;var P=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},j=class extends p{constructor(){super(...arguments),this.walletImages=[],this.imageSrc="",this.name="",this.tabIdx=void 0,this.installed=!1,this.disabled=!1,this.showAllWallets=!1,this.loading=!1,this.loadingSpinnerColor="accent-100"}render(){return l`
      <button ?disabled=${this.disabled} tabindex=${d(this.tabIdx)}>
        ${this.templateAllWallets()} ${this.templateWalletImage()}
        <wui-text variant="paragraph-500" color="inherit">${this.name}</wui-text>
        ${this.templateStatus()}
      </button>
    `}templateAllWallets(){return this.showAllWallets&&this.imageSrc?l` <wui-all-wallets-image .imageeSrc=${this.imageSrc}> </wui-all-wallets-image> `:this.showAllWallets&&this.walletIcon?l` <wui-wallet-image .walletIcon=${this.walletIcon} size="sm"> </wui-wallet-image> `:null}templateWalletImage(){return!this.showAllWallets&&this.imageSrc?l`<wui-wallet-image
        size="sm"
        imageSrc=${this.imageSrc}
        name=${this.name}
        .installed=${this.installed}
      ></wui-wallet-image>`:!this.showAllWallets&&!this.imageSrc?l`<wui-wallet-image size="sm" name=${this.name}></wui-wallet-image>`:null}templateStatus(){return this.loading?l`<wui-loading-spinner
        size="lg"
        color=${this.loadingSpinnerColor}
      ></wui-loading-spinner>`:this.tagLabel&&this.tagVariant?l`<wui-tag variant=${this.tagVariant}>${this.tagLabel}</wui-tag>`:this.icon?l`<wui-icon color="inherit" size="sm" name=${this.icon}></wui-icon>`:null}};j.styles=[b,C,Ee];P([c({type:Array})],j.prototype,"walletImages",void 0);P([c()],j.prototype,"imageSrc",void 0);P([c()],j.prototype,"name",void 0);P([c()],j.prototype,"tagLabel",void 0);P([c()],j.prototype,"tagVariant",void 0);P([c()],j.prototype,"icon",void 0);P([c()],j.prototype,"walletIcon",void 0);P([c()],j.prototype,"tabIdx",void 0);P([c({type:Boolean})],j.prototype,"installed",void 0);P([c({type:Boolean})],j.prototype,"disabled",void 0);P([c({type:Boolean})],j.prototype,"showAllWallets",void 0);P([c({type:Boolean})],j.prototype,"loading",void 0);P([c({type:String})],j.prototype,"loadingSpinnerColor",void 0);j=P([u("wui-list-wallet")],j);var bt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ut=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.count=y.state.count,this.filteredCount=y.state.filteredWallets.length,this.isFetchingRecommendedWallets=y.state.isFetchingRecommendedWallets,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t),y.subscribeKey("count",t=>this.count=t),y.subscribeKey("filteredWallets",t=>this.filteredCount=t.length),y.subscribeKey("isFetchingRecommendedWallets",t=>this.isFetchingRecommendedWallets=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){let t=this.connectors.find(v=>v.id==="walletConnect"),{allWallets:o}=O.state;if(!t||o==="HIDE"||o==="ONLY_MOBILE"&&!h.isMobile())return null;let i=y.state.featured.length,r=this.count+i,e=r<10?r:Math.floor(r/10)*10,n=this.filteredCount>0?this.filteredCount:e,s=`${n}`;return this.filteredCount>0?s=`${this.filteredCount}`:n<r&&(s=`${n}+`),l`
      <wui-list-wallet
        name="All Wallets"
        walletIcon="allWallets"
        showAllWallets
        @click=${this.onAllWallets.bind(this)}
        tagLabel=${s}
        tagVariant="shade"
        data-testid="all-wallets"
        tabIdx=${d(this.tabIdx)}
        .loading=${this.isFetchingRecommendedWallets}
        loadingSpinnerColor=${this.isFetchingRecommendedWallets?"fg-300":"accent-100"}
      ></wui-list-wallet>
    `}onAllWallets(){I.sendEvent({type:"track",event:"CLICK_ALL_WALLETS"}),x.push("AllWallets")}};bt([c()],ut.prototype,"tabIdx",void 0);bt([m()],ut.prototype,"connectors",void 0);bt([m()],ut.prototype,"count",void 0);bt([m()],ut.prototype,"filteredCount",void 0);bt([m()],ut.prototype,"isFetchingRecommendedWallets",void 0);ut=bt([u("w3m-all-wallets-widget")],ut);var le=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Bt=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){let t=this.connectors.filter(o=>o.type==="ANNOUNCED");return t?.length?l`
      <wui-flex flexDirection="column" gap="xs">
        ${t.filter(Y.showConnector).map(o=>l`
              <wui-list-wallet
                imageSrc=${d(R.getConnectorImage(o))}
                name=${o.name??"Unknown"}
                @click=${()=>this.onConnector(o)}
                tagVariant="success"
                tagLabel="installed"
                data-testid=${`wallet-selector-${o.id}`}
                .installed=${!0}
                tabIdx=${d(this.tabIdx)}
              >
              </wui-list-wallet>
            `)}
      </wui-flex>
    `:(this.style.cssText="display: none",null)}onConnector(t){t.id==="walletConnect"?h.isMobile()?x.push("AllWallets"):x.push("ConnectingWalletConnect"):x.push("ConnectingExternal",{connector:t})}};le([c()],Bt.prototype,"tabIdx",void 0);le([m()],Bt.prototype,"connectors",void 0);Bt=le([u("w3m-connect-announced-widget")],Bt);var Nt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},St=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.loading=!1,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t)),h.isTelegram()&&h.isIos()&&(this.loading=!g.state.wcUri,this.unsubscribe.push(g.subscribeKey("wcUri",t=>this.loading=!t)))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){let{customWallets:t}=O.state;if(!t?.length)return this.style.cssText="display: none",null;let o=this.filterOutDuplicateWallets(t);return l`<wui-flex flexDirection="column" gap="xs">
      ${o.map(i=>l`
          <wui-list-wallet
            imageSrc=${d(R.getWalletImage(i))}
            name=${i.name??"Unknown"}
            @click=${()=>this.onConnectWallet(i)}
            data-testid=${`wallet-selector-${i.id}`}
            tabIdx=${d(this.tabIdx)}
            ?loading=${this.loading}
          >
          </wui-list-wallet>
        `)}
    </wui-flex>`}filterOutDuplicateWallets(t){let o=it.getRecentWallets(),i=this.connectors.map(s=>s.info?.rdns).filter(Boolean),r=o.map(s=>s.rdns).filter(Boolean),e=i.concat(r);if(e.includes("io.metamask.mobile")&&h.isMobile()){let s=e.indexOf("io.metamask.mobile");e[s]="io.metamask"}return t.filter(s=>!e.includes(String(s?.rdns)))}onConnectWallet(t){this.loading||x.push("ConnectingWalletConnect",{wallet:t})}};Nt([c()],St.prototype,"tabIdx",void 0);Nt([m()],St.prototype,"connectors",void 0);Nt([m()],St.prototype,"loading",void 0);St=Nt([u("w3m-connect-custom-widget")],St);var ce=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},qt=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){let i=this.connectors.filter(r=>r.type==="EXTERNAL").filter(Y.showConnector).filter(r=>r.id!==Ce.CONNECTOR_ID.COINBASE_SDK);return i?.length?l`
      <wui-flex flexDirection="column" gap="xs">
        ${i.map(r=>l`
            <wui-list-wallet
              imageSrc=${d(R.getConnectorImage(r))}
              .installed=${!0}
              name=${r.name??"Unknown"}
              data-testid=${`wallet-selector-external-${r.id}`}
              @click=${()=>this.onConnector(r)}
              tabIdx=${d(this.tabIdx)}
            >
            </wui-list-wallet>
          `)}
      </wui-flex>
    `:(this.style.cssText="display: none",null)}onConnector(t){x.push("ConnectingExternal",{connector:t})}};ce([c()],qt.prototype,"tabIdx",void 0);ce([m()],qt.prototype,"connectors",void 0);qt=ce([u("w3m-connect-external-widget")],qt);var ue=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Mt=class extends p{constructor(){super(...arguments),this.tabIdx=void 0,this.wallets=[]}render(){return this.wallets.length?l`
      <wui-flex flexDirection="column" gap="xs">
        ${this.wallets.map(t=>l`
            <wui-list-wallet
              data-testid=${`wallet-selector-featured-${t.id}`}
              imageSrc=${d(R.getWalletImage(t))}
              name=${t.name??"Unknown"}
              @click=${()=>this.onConnectWallet(t)}
              tabIdx=${d(this.tabIdx)}
            >
            </wui-list-wallet>
          `)}
      </wui-flex>
    `:(this.style.cssText="display: none",null)}onConnectWallet(t){w.selectWalletConnector(t)}};ue([c()],Mt.prototype,"tabIdx",void 0);ue([c()],Mt.prototype,"wallets",void 0);Mt=ue([u("w3m-connect-featured-widget")],Mt);var pe=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Vt=class extends p{constructor(){super(...arguments),this.tabIdx=void 0,this.connectors=[]}render(){let t=this.connectors.filter(Y.showConnector);return t.length===0?(this.style.cssText="display: none",null):l`
      <wui-flex flexDirection="column" gap="xs">
        ${t.map(o=>l`
            <wui-list-wallet
              imageSrc=${d(R.getConnectorImage(o))}
              .installed=${!0}
              name=${o.name??"Unknown"}
              tagVariant="success"
              tagLabel="installed"
              data-testid=${`wallet-selector-${o.id}`}
              @click=${()=>this.onConnector(o)}
              tabIdx=${d(this.tabIdx)}
            >
            </wui-list-wallet>
          `)}
      </wui-flex>
    `}onConnector(t){w.setActiveConnector(t),x.push("ConnectingExternal",{connector:t})}};pe([c()],Vt.prototype,"tabIdx",void 0);pe([c()],Vt.prototype,"connectors",void 0);Vt=pe([u("w3m-connect-injected-widget")],Vt);var de=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Ht=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){let t=this.connectors.filter(o=>o.type==="MULTI_CHAIN"&&o.name!=="WalletConnect");return t?.length?l`
      <wui-flex flexDirection="column" gap="xs">
        ${t.map(o=>l`
            <wui-list-wallet
              imageSrc=${d(R.getConnectorImage(o))}
              .installed=${!0}
              name=${o.name??"Unknown"}
              tagVariant="shade"
              tagLabel="multichain"
              data-testid=${`wallet-selector-${o.id}`}
              @click=${()=>this.onConnector(o)}
              tabIdx=${d(this.tabIdx)}
            >
            </wui-list-wallet>
          `)}
      </wui-flex>
    `:(this.style.cssText="display: none",null)}onConnector(t){w.setActiveConnector(t),x.push("ConnectingMultiChain")}};de([c()],Ht.prototype,"tabIdx",void 0);de([m()],Ht.prototype,"connectors",void 0);Ht=de([u("w3m-connect-multi-chain-widget")],Ht);var Kt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},It=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.loading=!1,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t)),h.isTelegram()&&h.isIos()&&(this.loading=!g.state.wcUri,this.unsubscribe.push(g.subscribeKey("wcUri",t=>this.loading=!t)))}render(){let o=it.getRecentWallets().filter(i=>!rt.isExcluded(i)).filter(i=>!this.hasWalletConnector(i)).filter(i=>this.isWalletCompatibleWithCurrentChain(i));return o.length?l`
      <wui-flex flexDirection="column" gap="xs">
        ${o.map(i=>l`
            <wui-list-wallet
              imageSrc=${d(R.getWalletImage(i))}
              name=${i.name??"Unknown"}
              @click=${()=>this.onConnectWallet(i)}
              tagLabel="recent"
              tagVariant="shade"
              tabIdx=${d(this.tabIdx)}
              ?loading=${this.loading}
            >
            </wui-list-wallet>
          `)}
      </wui-flex>
    `:(this.style.cssText="display: none",null)}onConnectWallet(t){this.loading||w.selectWalletConnector(t)}hasWalletConnector(t){return this.connectors.some(o=>o.id===t.id||o.name===t.name)}isWalletCompatibleWithCurrentChain(t){let o=Et.state.activeChain;return o&&t.chains?t.chains.some(i=>{let r=i.split(":")[0];return o===r}):!0}};Kt([c()],It.prototype,"tabIdx",void 0);Kt([m()],It.prototype,"connectors",void 0);Kt([m()],It.prototype,"loading",void 0);It=Kt([u("w3m-connect-recent-widget")],It);var Ft=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Ot=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.wallets=[],this.loading=!1,h.isTelegram()&&h.isIos()&&(this.loading=!g.state.wcUri,this.unsubscribe.push(g.subscribeKey("wcUri",t=>this.loading=!t)))}render(){let{connectors:t}=w.state,{customWallets:o,featuredWalletIds:i}=O.state,r=it.getRecentWallets(),e=t.find(L=>L.id==="walletConnect"),s=t.filter(L=>L.type==="INJECTED"||L.type==="ANNOUNCED"||L.type==="MULTI_CHAIN").filter(L=>L.name!=="Browser Wallet");if(!e)return null;if(i||o||!this.wallets.length)return this.style.cssText="display: none",null;let v=s.length+r.length,H=Math.max(0,2-v),T=rt.filterOutDuplicateWallets(this.wallets).slice(0,H);return T.length?l`
      <wui-flex flexDirection="column" gap="xs">
        ${T.map(L=>l`
            <wui-list-wallet
              imageSrc=${d(R.getWalletImage(L))}
              name=${L?.name??"Unknown"}
              @click=${()=>this.onConnectWallet(L)}
              tabIdx=${d(this.tabIdx)}
              ?loading=${this.loading}
            >
            </wui-list-wallet>
          `)}
      </wui-flex>
    `:(this.style.cssText="display: none",null)}onConnectWallet(t){if(this.loading)return;let o=w.getConnector(t.id,t.rdns);o?x.push("ConnectingExternal",{connector:o}):x.push("ConnectingWalletConnect",{wallet:t})}};Ft([c()],Ot.prototype,"tabIdx",void 0);Ft([c()],Ot.prototype,"wallets",void 0);Ft([m()],Ot.prototype,"loading",void 0);Ot=Ft([u("w3m-connect-recommended-widget")],Ot);var Gt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Lt=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.connectorImages=ae.state.connectorImages,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t),ae.subscribeKey("connectorImages",t=>this.connectorImages=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){if(h.isMobile())return this.style.cssText="display: none",null;let t=this.connectors.find(i=>i.id==="walletConnect");if(!t)return this.style.cssText="display: none",null;let o=t.imageUrl||this.connectorImages[t?.imageId??""];return l`
      <wui-list-wallet
        imageSrc=${d(o)}
        name=${t.name??"Unknown"}
        @click=${()=>this.onConnector(t)}
        tagLabel="qr code"
        tagVariant="main"
        tabIdx=${d(this.tabIdx)}
        data-testid="wallet-selector-walletconnect"
      >
      </wui-list-wallet>
    `}onConnector(t){w.setActiveConnector(t),x.push("ConnectingWalletConnect")}};Gt([c()],Lt.prototype,"tabIdx",void 0);Gt([m()],Lt.prototype,"connectors",void 0);Gt([m()],Lt.prototype,"connectorImages",void 0);Lt=Gt([u("w3m-connect-walletconnect-widget")],Lt);var Se=f`
  :host {
    margin-top: var(--wui-spacing-3xs);
  }
  wui-separator {
    margin: var(--wui-spacing-m) calc(var(--wui-spacing-m) * -1) var(--wui-spacing-xs)
      calc(var(--wui-spacing-m) * -1);
    width: calc(100% + var(--wui-spacing-s) * 2);
  }
`;var jt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},pt=class extends p{constructor(){super(),this.unsubscribe=[],this.tabIdx=void 0,this.connectors=w.state.connectors,this.recommended=y.state.recommended,this.featured=y.state.featured,this.unsubscribe.push(w.subscribeKey("connectors",t=>this.connectors=t),y.subscribeKey("recommended",t=>this.recommended=t),y.subscribeKey("featured",t=>this.featured=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){return l`
      <wui-flex flexDirection="column" gap="xs"> ${this.connectorListTemplate()} </wui-flex>
    `}connectorListTemplate(){let{custom:t,recent:o,announced:i,injected:r,multiChain:e,recommended:n,featured:s,external:v}=Y.getConnectorsByType(this.connectors,this.recommended,this.featured);return Y.getConnectorTypeOrder({custom:t,recent:o,announced:i,injected:r,multiChain:e,recommended:n,featured:s,external:v}).map(T=>{switch(T){case"injected":return l`
            ${e.length?l`<w3m-connect-multi-chain-widget
                  tabIdx=${d(this.tabIdx)}
                ></w3m-connect-multi-chain-widget>`:null}
            ${i.length?l`<w3m-connect-announced-widget
                  tabIdx=${d(this.tabIdx)}
                ></w3m-connect-announced-widget>`:null}
            ${r.length?l`<w3m-connect-injected-widget
                  .connectors=${r}
                  tabIdx=${d(this.tabIdx)}
                ></w3m-connect-injected-widget>`:null}
          `;case"walletConnect":return l`<w3m-connect-walletconnect-widget
            tabIdx=${d(this.tabIdx)}
          ></w3m-connect-walletconnect-widget>`;case"recent":return l`<w3m-connect-recent-widget
            tabIdx=${d(this.tabIdx)}
          ></w3m-connect-recent-widget>`;case"featured":return l`<w3m-connect-featured-widget
            .wallets=${s}
            tabIdx=${d(this.tabIdx)}
          ></w3m-connect-featured-widget>`;case"custom":return l`<w3m-connect-custom-widget
            tabIdx=${d(this.tabIdx)}
          ></w3m-connect-custom-widget>`;case"external":return l`<w3m-connect-external-widget
            tabIdx=${d(this.tabIdx)}
          ></w3m-connect-external-widget>`;case"recommended":return l`<w3m-connect-recommended-widget
            .wallets=${n}
            tabIdx=${d(this.tabIdx)}
          ></w3m-connect-recommended-widget>`;default:return console.warn(`Unknown connector type: ${T}`),null}})}};pt.styles=Se;jt([c()],pt.prototype,"tabIdx",void 0);jt([m()],pt.prototype,"connectors",void 0);jt([m()],pt.prototype,"recommended",void 0);jt([m()],pt.prototype,"featured",void 0);pt=jt([u("w3m-connector-list")],pt);var Ie=f`
  :host {
    display: inline-flex;
    background-color: var(--wui-color-gray-glass-002);
    border-radius: var(--wui-border-radius-3xl);
    padding: var(--wui-spacing-3xs);
    position: relative;
    height: 36px;
    min-height: 36px;
    overflow: hidden;
  }

  :host::before {
    content: '';
    position: absolute;
    pointer-events: none;
    top: 4px;
    left: 4px;
    display: block;
    width: var(--local-tab-width);
    height: 28px;
    border-radius: var(--wui-border-radius-3xl);
    background-color: var(--wui-color-gray-glass-002);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-002);
    transform: translateX(calc(var(--local-tab) * var(--local-tab-width)));
    transition: transform var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: background-color, opacity;
  }

  :host([data-type='flex'])::before {
    left: 3px;
    transform: translateX(calc((var(--local-tab) * 34px) + (var(--local-tab) * 4px)));
  }

  :host([data-type='flex']) {
    display: flex;
    padding: 0px 0px 0px 12px;
    gap: 4px;
  }

  :host([data-type='flex']) > button > wui-text {
    position: absolute;
    left: 18px;
    opacity: 0;
  }

  button[data-active='true'] > wui-icon,
  button[data-active='true'] > wui-text {
    color: var(--wui-color-fg-100);
  }

  button[data-active='false'] > wui-icon,
  button[data-active='false'] > wui-text {
    color: var(--wui-color-fg-200);
  }

  button[data-active='true']:disabled,
  button[data-active='false']:disabled {
    background-color: transparent;
    opacity: 0.5;
    cursor: not-allowed;
  }

  button[data-active='true']:disabled > wui-text {
    color: var(--wui-color-fg-200);
  }

  button[data-active='false']:disabled > wui-text {
    color: var(--wui-color-fg-300);
  }

  button > wui-icon,
  button > wui-text {
    pointer-events: none;
    transition: color var(--wui-e ase-out-power-1) var(--wui-duration-md);
    will-change: color;
  }

  button {
    width: var(--local-tab-width);
    transition: background-color var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: background-color;
  }

  :host([data-type='flex']) > button {
    width: 34px;
    position: relative;
    display: flex;
    justify-content: flex-start;
  }

  button:hover:enabled,
  button:active:enabled {
    background-color: transparent !important;
  }

  button:hover:enabled > wui-icon,
  button:active:enabled > wui-icon {
    transition: all var(--wui-ease-out-power-1) var(--wui-duration-lg);
    color: var(--wui-color-fg-125);
  }

  button:hover:enabled > wui-text,
  button:active:enabled > wui-text {
    transition: all var(--wui-ease-out-power-1) var(--wui-duration-lg);
    color: var(--wui-color-fg-125);
  }

  button {
    border-radius: var(--wui-border-radius-3xl);
  }
`;var nt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},F=class extends p{constructor(){super(...arguments),this.tabs=[],this.onTabChange=()=>null,this.buttons=[],this.disabled=!1,this.localTabWidth="100px",this.activeTab=0,this.isDense=!1}render(){return this.isDense=this.tabs.length>3,this.style.cssText=`
      --local-tab: ${this.activeTab};
      --local-tab-width: ${this.localTabWidth};
    `,this.dataset.type=this.isDense?"flex":"block",this.tabs.map((t,o)=>{let i=o===this.activeTab;return l`
        <button
          ?disabled=${this.disabled}
          @click=${()=>this.onTabClick(o)}
          data-active=${i}
          data-testid="tab-${t.label?.toLowerCase()}"
        >
          ${this.iconTemplate(t)}
          <wui-text variant="small-600" color="inherit"> ${t.label} </wui-text>
        </button>
      `})}firstUpdated(){this.shadowRoot&&this.isDense&&(this.buttons=[...this.shadowRoot.querySelectorAll("button")],setTimeout(()=>{this.animateTabs(0,!0)},0))}iconTemplate(t){return t.icon?l`<wui-icon size="xs" color="inherit" name=${t.icon}></wui-icon>`:null}onTabClick(t){this.buttons&&this.animateTabs(t,!1),this.activeTab=t,this.onTabChange(t)}animateTabs(t,o){let i=this.buttons[this.activeTab],r=this.buttons[t],e=i?.querySelector("wui-text"),n=r?.querySelector("wui-text"),s=r?.getBoundingClientRect(),v=n?.getBoundingClientRect();i&&e&&!o&&t!==this.activeTab&&(e.animate([{opacity:0}],{duration:50,easing:"ease",fill:"forwards"}),i.animate([{width:"34px"}],{duration:500,easing:"ease",fill:"forwards"})),r&&s&&v&&n&&(t!==this.activeTab||o)&&(this.localTabWidth=`${Math.round(s.width+v.width)+6}px`,r.animate([{width:`${s.width+v.width}px`}],{duration:o?0:500,fill:"forwards",easing:"ease"}),n.animate([{opacity:1}],{duration:o?0:125,delay:o?0:200,fill:"forwards",easing:"ease"}))}};F.styles=[b,C,Ie];nt([c({type:Array})],F.prototype,"tabs",void 0);nt([c()],F.prototype,"onTabChange",void 0);nt([c({type:Array})],F.prototype,"buttons",void 0);nt([c({type:Boolean})],F.prototype,"disabled",void 0);nt([c()],F.prototype,"localTabWidth",void 0);nt([m()],F.prototype,"activeTab",void 0);nt([m()],F.prototype,"isDense",void 0);F=nt([u("wui-tabs")],F);var me=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Qt=class extends p{constructor(){super(...arguments),this.platformTabs=[],this.unsubscribe=[],this.platforms=[],this.onSelectPlatfrom=void 0}disconnectCallback(){this.unsubscribe.forEach(t=>t())}render(){let t=this.generateTabs();return l`
      <wui-flex justifyContent="center" .padding=${["0","0","l","0"]}>
        <wui-tabs .tabs=${t} .onTabChange=${this.onTabChange.bind(this)}></wui-tabs>
      </wui-flex>
    `}generateTabs(){let t=this.platforms.map(o=>o==="browser"?{label:"Browser",icon:"extension",platform:"browser"}:o==="mobile"?{label:"Mobile",icon:"mobile",platform:"mobile"}:o==="qrcode"?{label:"Mobile",icon:"mobile",platform:"qrcode"}:o==="web"?{label:"Webapp",icon:"browser",platform:"web"}:o==="desktop"?{label:"Desktop",icon:"desktop",platform:"desktop"}:{label:"Browser",icon:"extension",platform:"unsupported"});return this.platformTabs=t.map(({platform:o})=>o),t}onTabChange(t){let o=this.platformTabs[t];o&&this.onSelectPlatfrom?.(o)}};me([c({type:Array})],Qt.prototype,"platforms",void 0);me([c()],Qt.prototype,"onSelectPlatfrom",void 0);Qt=me([u("w3m-connecting-header")],Qt);var Oe=f`
  :host {
    width: var(--local-width);
    position: relative;
  }

  button {
    border: none;
    border-radius: var(--local-border-radius);
    width: var(--local-width);
    white-space: nowrap;
  }

  /* -- Sizes --------------------------------------------------- */
  button[data-size='md'] {
    padding: 8.2px var(--wui-spacing-l) 9px var(--wui-spacing-l);
    height: 36px;
  }

  button[data-size='md'][data-icon-left='true'][data-icon-right='false'] {
    padding: 8.2px var(--wui-spacing-l) 9px var(--wui-spacing-s);
  }

  button[data-size='md'][data-icon-right='true'][data-icon-left='false'] {
    padding: 8.2px var(--wui-spacing-s) 9px var(--wui-spacing-l);
  }

  button[data-size='lg'] {
    padding: var(--wui-spacing-m) var(--wui-spacing-2l);
    height: 48px;
  }

  /* -- Variants --------------------------------------------------------- */
  button[data-variant='main'] {
    background-color: var(--wui-color-accent-100);
    color: var(--wui-color-inverse-100);
    border: none;
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-010);
  }

  button[data-variant='inverse'] {
    background-color: var(--wui-color-inverse-100);
    color: var(--wui-color-inverse-000);
    border: none;
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-010);
  }

  button[data-variant='accent'] {
    background-color: var(--wui-color-accent-glass-010);
    color: var(--wui-color-accent-100);
    border: none;
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-005);
  }

  button[data-variant='accent-error'] {
    background: var(--wui-color-error-glass-015);
    color: var(--wui-color-error-100);
    border: none;
    box-shadow: inset 0 0 0 1px var(--wui-color-error-glass-010);
  }

  button[data-variant='accent-success'] {
    background: var(--wui-color-success-glass-015);
    color: var(--wui-color-success-100);
    border: none;
    box-shadow: inset 0 0 0 1px var(--wui-color-success-glass-010);
  }

  button[data-variant='neutral'] {
    background: transparent;
    color: var(--wui-color-fg-100);
    border: none;
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-005);
  }

  /* -- Focus states --------------------------------------------------- */
  button[data-variant='main']:focus-visible:enabled {
    background-color: var(--wui-color-accent-090);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-accent-100),
      0 0 0 4px var(--wui-color-accent-glass-020);
  }
  button[data-variant='inverse']:focus-visible:enabled {
    background-color: var(--wui-color-inverse-100);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-gray-glass-010),
      0 0 0 4px var(--wui-color-accent-glass-020);
  }
  button[data-variant='accent']:focus-visible:enabled {
    background-color: var(--wui-color-accent-glass-010);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-accent-100),
      0 0 0 4px var(--wui-color-accent-glass-020);
  }
  button[data-variant='accent-error']:focus-visible:enabled {
    background: var(--wui-color-error-glass-015);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-error-100),
      0 0 0 4px var(--wui-color-error-glass-020);
  }
  button[data-variant='accent-success']:focus-visible:enabled {
    background: var(--wui-color-success-glass-015);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-success-100),
      0 0 0 4px var(--wui-color-success-glass-020);
  }
  button[data-variant='neutral']:focus-visible:enabled {
    background: var(--wui-color-gray-glass-005);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-gray-glass-010),
      0 0 0 4px var(--wui-color-gray-glass-002);
  }

  /* -- Hover & Active states ----------------------------------------------------------- */
  @media (hover: hover) and (pointer: fine) {
    button[data-variant='main']:hover:enabled {
      background-color: var(--wui-color-accent-090);
    }

    button[data-variant='main']:active:enabled {
      background-color: var(--wui-color-accent-080);
    }

    button[data-variant='accent']:hover:enabled {
      background-color: var(--wui-color-accent-glass-015);
    }

    button[data-variant='accent']:active:enabled {
      background-color: var(--wui-color-accent-glass-020);
    }

    button[data-variant='accent-error']:hover:enabled {
      background: var(--wui-color-error-glass-020);
      color: var(--wui-color-error-100);
    }

    button[data-variant='accent-error']:active:enabled {
      background: var(--wui-color-error-glass-030);
      color: var(--wui-color-error-100);
    }

    button[data-variant='accent-success']:hover:enabled {
      background: var(--wui-color-success-glass-020);
      color: var(--wui-color-success-100);
    }

    button[data-variant='accent-success']:active:enabled {
      background: var(--wui-color-success-glass-030);
      color: var(--wui-color-success-100);
    }

    button[data-variant='neutral']:hover:enabled {
      background: var(--wui-color-gray-glass-002);
    }

    button[data-variant='neutral']:active:enabled {
      background: var(--wui-color-gray-glass-005);
    }

    button[data-size='lg'][data-icon-left='true'][data-icon-right='false'] {
      padding-left: var(--wui-spacing-m);
    }

    button[data-size='lg'][data-icon-right='true'][data-icon-left='false'] {
      padding-right: var(--wui-spacing-m);
    }
  }

  /* -- Disabled state --------------------------------------------------- */
  button:disabled {
    background-color: var(--wui-color-gray-glass-002);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-002);
    color: var(--wui-color-gray-glass-020);
    cursor: not-allowed;
  }

  button > wui-text {
    transition: opacity var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: opacity;
    opacity: var(--local-opacity-100);
  }

  ::slotted(*) {
    transition: opacity var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: opacity;
    opacity: var(--local-opacity-100);
  }

  wui-loading-spinner {
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    opacity: var(--local-opacity-000);
  }
`;var G=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Le={main:"inverse-100",inverse:"inverse-000",accent:"accent-100","accent-error":"error-100","accent-success":"success-100",neutral:"fg-100",disabled:"gray-glass-020"},xo={lg:"paragraph-600",md:"small-600"},yo={lg:"md",md:"md"},A=class extends p{constructor(){super(...arguments),this.size="lg",this.disabled=!1,this.fullWidth=!1,this.loading=!1,this.variant="main",this.hasIconLeft=!1,this.hasIconRight=!1,this.borderRadius="m"}render(){this.style.cssText=`
    --local-width: ${this.fullWidth?"100%":"auto"};
    --local-opacity-100: ${this.loading?0:1};
    --local-opacity-000: ${this.loading?1:0};
    --local-border-radius: var(--wui-border-radius-${this.borderRadius});
    `;let t=this.textVariant??xo[this.size];return l`
      <button
        data-variant=${this.variant}
        data-icon-left=${this.hasIconLeft}
        data-icon-right=${this.hasIconRight}
        data-size=${this.size}
        ?disabled=${this.disabled}
      >
        ${this.loadingTemplate()}
        <slot name="iconLeft" @slotchange=${()=>this.handleSlotLeftChange()}></slot>
        <wui-text variant=${t} color="inherit">
          <slot></slot>
        </wui-text>
        <slot name="iconRight" @slotchange=${()=>this.handleSlotRightChange()}></slot>
      </button>
    `}handleSlotLeftChange(){this.hasIconLeft=!0}handleSlotRightChange(){this.hasIconRight=!0}loadingTemplate(){if(this.loading){let t=yo[this.size],o=this.disabled?Le.disabled:Le[this.variant];return l`<wui-loading-spinner color=${o} size=${t}></wui-loading-spinner>`}return l``}};A.styles=[b,C,Oe];G([c()],A.prototype,"size",void 0);G([c({type:Boolean})],A.prototype,"disabled",void 0);G([c({type:Boolean})],A.prototype,"fullWidth",void 0);G([c({type:Boolean})],A.prototype,"loading",void 0);G([c()],A.prototype,"variant",void 0);G([c({type:Boolean})],A.prototype,"hasIconLeft",void 0);G([c({type:Boolean})],A.prototype,"hasIconRight",void 0);G([c()],A.prototype,"borderRadius",void 0);G([c()],A.prototype,"textVariant",void 0);A=G([u("wui-button")],A);var je=f`
  button {
    padding: var(--wui-spacing-4xs) var(--wui-spacing-xxs);
    border-radius: var(--wui-border-radius-3xs);
    background-color: transparent;
    color: var(--wui-color-accent-100);
  }

  button:disabled {
    background-color: transparent;
    color: var(--wui-color-gray-glass-015);
  }

  button:hover {
    background-color: var(--wui-color-gray-glass-005);
  }
`;var Xt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},vt=class extends p{constructor(){super(...arguments),this.tabIdx=void 0,this.disabled=!1,this.color="inherit"}render(){return l`
      <button ?disabled=${this.disabled} tabindex=${d(this.tabIdx)}>
        <slot name="iconLeft"></slot>
        <wui-text variant="small-600" color=${this.color}>
          <slot></slot>
        </wui-text>
        <slot name="iconRight"></slot>
      </button>
    `}};vt.styles=[b,C,je];Xt([c()],vt.prototype,"tabIdx",void 0);Xt([c({type:Boolean})],vt.prototype,"disabled",void 0);Xt([c()],vt.prototype,"color",void 0);vt=Xt([u("wui-link")],vt);var Te=f`
  :host {
    display: block;
    width: var(--wui-box-size-md);
    height: var(--wui-box-size-md);
  }

  svg {
    width: var(--wui-box-size-md);
    height: var(--wui-box-size-md);
  }

  rect {
    fill: none;
    stroke: var(--wui-color-accent-100);
    stroke-width: 4px;
    stroke-linecap: round;
    animation: dash 1s linear infinite;
  }

  @keyframes dash {
    to {
      stroke-dashoffset: 0px;
    }
  }
`;var ke=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Yt=class extends p{constructor(){super(...arguments),this.radius=36}render(){return this.svgLoaderTemplate()}svgLoaderTemplate(){let t=this.radius>50?50:this.radius,i=36-t,r=116+i,e=245+i,n=360+i*1.75;return l`
      <svg viewBox="0 0 110 110" width="110" height="110">
        <rect
          x="2"
          y="2"
          width="106"
          height="106"
          rx=${t}
          stroke-dasharray="${r} ${e}"
          stroke-dashoffset=${n}
        />
      </svg>
    `}};Yt.styles=[b,Te];ke([c({type:Number})],Yt.prototype,"radius",void 0);Yt=ke([u("wui-loading-thumbnail")],Yt);var ze=f`
  button {
    border: none;
    border-radius: var(--wui-border-radius-3xl);
  }

  button[data-variant='main'] {
    background-color: var(--wui-color-accent-100);
    color: var(--wui-color-inverse-100);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-010);
  }

  button[data-variant='accent'] {
    background-color: var(--wui-color-accent-glass-010);
    color: var(--wui-color-accent-100);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-005);
  }

  button[data-variant='gray'] {
    background-color: transparent;
    color: var(--wui-color-fg-200);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-010);
  }

  button[data-variant='shade'] {
    background-color: transparent;
    color: var(--wui-color-accent-100);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-010);
  }

  button[data-size='sm'] {
    height: 32px;
    padding: 0 var(--wui-spacing-s);
  }

  button[data-size='md'] {
    height: 40px;
    padding: 0 var(--wui-spacing-l);
  }

  button[data-size='sm'] > wui-image {
    width: 16px;
    height: 16px;
  }

  button[data-size='md'] > wui-image {
    width: 24px;
    height: 24px;
  }

  button[data-size='sm'] > wui-icon {
    width: 12px;
    height: 12px;
  }

  button[data-size='md'] > wui-icon {
    width: 14px;
    height: 14px;
  }

  wui-image {
    border-radius: var(--wui-border-radius-3xl);
    overflow: hidden;
  }

  button.disabled > wui-icon,
  button.disabled > wui-image {
    filter: grayscale(1);
  }

  button[data-variant='main'] > wui-image {
    box-shadow: inset 0 0 0 1px var(--wui-color-accent-090);
  }

  button[data-variant='shade'] > wui-image,
  button[data-variant='gray'] > wui-image {
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-010);
  }

  @media (hover: hover) and (pointer: fine) {
    button[data-variant='main']:focus-visible {
      background-color: var(--wui-color-accent-090);
    }

    button[data-variant='main']:hover:enabled {
      background-color: var(--wui-color-accent-090);
    }

    button[data-variant='main']:active:enabled {
      background-color: var(--wui-color-accent-080);
    }

    button[data-variant='accent']:hover:enabled {
      background-color: var(--wui-color-accent-glass-015);
    }

    button[data-variant='accent']:active:enabled {
      background-color: var(--wui-color-accent-glass-020);
    }

    button[data-variant='shade']:focus-visible,
    button[data-variant='gray']:focus-visible,
    button[data-variant='shade']:hover,
    button[data-variant='gray']:hover {
      background-color: var(--wui-color-gray-glass-002);
    }

    button[data-variant='gray']:active,
    button[data-variant='shade']:active {
      background-color: var(--wui-color-gray-glass-005);
    }
  }

  button.disabled {
    color: var(--wui-color-gray-glass-020);
    background-color: var(--wui-color-gray-glass-002);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-002);
    pointer-events: none;
  }
`;var dt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},J=class extends p{constructor(){super(...arguments),this.variant="accent",this.imageSrc="",this.disabled=!1,this.icon="externalLink",this.size="md",this.text=""}render(){let t=this.size==="sm"?"small-600":"paragraph-600";return l`
      <button
        class=${this.disabled?"disabled":""}
        data-variant=${this.variant}
        data-size=${this.size}
      >
        ${this.imageSrc?l`<wui-image src=${this.imageSrc}></wui-image>`:null}
        <wui-text variant=${t} color="inherit"> ${this.text} </wui-text>
        <wui-icon name=${this.icon} color="inherit" size="inherit"></wui-icon>
      </button>
    `}};J.styles=[b,C,ze];dt([c()],J.prototype,"variant",void 0);dt([c()],J.prototype,"imageSrc",void 0);dt([c({type:Boolean})],J.prototype,"disabled",void 0);dt([c()],J.prototype,"icon",void 0);dt([c()],J.prototype,"size",void 0);dt([c()],J.prototype,"text",void 0);J=dt([u("wui-chip-button")],J);var Pe=f`
  wui-flex {
    width: 100%;
    background-color: var(--wui-color-gray-glass-002);
    border-radius: var(--wui-border-radius-xs);
  }
`;var Zt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},xt=class extends p{constructor(){super(...arguments),this.disabled=!1,this.label="",this.buttonLabel=""}render(){return l`
      <wui-flex
        justifyContent="space-between"
        alignItems="center"
        .padding=${["1xs","2l","1xs","2l"]}
      >
        <wui-text variant="paragraph-500" color="fg-200">${this.label}</wui-text>
        <wui-chip-button size="sm" variant="shade" text=${this.buttonLabel} icon="chevronRight">
        </wui-chip-button>
      </wui-flex>
    `}};xt.styles=[b,C,Pe];Zt([c({type:Boolean})],xt.prototype,"disabled",void 0);Zt([c()],xt.prototype,"label",void 0);Zt([c()],xt.prototype,"buttonLabel",void 0);xt=Zt([u("wui-cta-button")],xt);var De=f`
  :host {
    display: block;
    padding: 0 var(--wui-spacing-xl) var(--wui-spacing-xl);
  }
`;var Ue=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Jt=class extends p{constructor(){super(...arguments),this.wallet=void 0}render(){if(!this.wallet)return this.style.display="none",null;let{name:t,app_store:o,play_store:i,chrome_store:r,homepage:e}=this.wallet,n=h.isMobile(),s=h.isIos(),v=h.isAndroid(),H=[o,i,e,r].filter(Boolean).length>1,T=q.getTruncateString({string:t,charsStart:12,charsEnd:0,truncate:"end"});return H&&!n?l`
        <wui-cta-button
          label=${`Don't have ${T}?`}
          buttonLabel="Get"
          @click=${()=>x.push("Downloads",{wallet:this.wallet})}
        ></wui-cta-button>
      `:!H&&e?l`
        <wui-cta-button
          label=${`Don't have ${T}?`}
          buttonLabel="Get"
          @click=${this.onHomePage.bind(this)}
        ></wui-cta-button>
      `:o&&s?l`
        <wui-cta-button
          label=${`Don't have ${T}?`}
          buttonLabel="Get"
          @click=${this.onAppStore.bind(this)}
        ></wui-cta-button>
      `:i&&v?l`
        <wui-cta-button
          label=${`Don't have ${T}?`}
          buttonLabel="Get"
          @click=${this.onPlayStore.bind(this)}
        ></wui-cta-button>
      `:(this.style.display="none",null)}onAppStore(){this.wallet?.app_store&&h.openHref(this.wallet.app_store,"_blank")}onPlayStore(){this.wallet?.play_store&&h.openHref(this.wallet.play_store,"_blank")}onHomePage(){this.wallet?.homepage&&h.openHref(this.wallet.homepage,"_blank")}};Jt.styles=[De];Ue([c({type:Object})],Jt.prototype,"wallet",void 0);Jt=Ue([u("w3m-mobile-download-links")],Jt);var Ae=f`
  @keyframes shake {
    0% {
      transform: translateX(0);
    }
    25% {
      transform: translateX(3px);
    }
    50% {
      transform: translateX(-3px);
    }
    75% {
      transform: translateX(3px);
    }
    100% {
      transform: translateX(0);
    }
  }

  wui-flex:first-child:not(:only-child) {
    position: relative;
  }

  wui-loading-thumbnail {
    position: absolute;
  }

  wui-icon-box {
    position: absolute;
    right: calc(var(--wui-spacing-3xs) * -1);
    bottom: calc(var(--wui-spacing-3xs) * -1);
    opacity: 0;
    transform: scale(0.5);
    transition-property: opacity, transform;
    transition-duration: var(--wui-duration-lg);
    transition-timing-function: var(--wui-ease-out-power-2);
    will-change: opacity, transform;
  }

  wui-text[align='center'] {
    width: 100%;
    padding: 0px var(--wui-spacing-l);
  }

  [data-error='true'] wui-icon-box {
    opacity: 1;
    transform: scale(1);
  }

  [data-error='true'] > wui-flex:first-child {
    animation: shake 250ms cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
  }

  [data-retry='false'] wui-link {
    display: none;
  }

  [data-retry='true'] wui-link {
    display: block;
    opacity: 1;
  }
`;var Q=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},_=class extends p{constructor(){super(),this.wallet=x.state.data?.wallet,this.connector=x.state.data?.connector,this.timeout=void 0,this.secondaryBtnIcon="refresh",this.onConnect=void 0,this.onRender=void 0,this.onAutoConnect=void 0,this.isWalletConnect=!0,this.unsubscribe=[],this.imageSrc=R.getWalletImage(this.wallet)??R.getConnectorImage(this.connector),this.name=this.wallet?.name??this.connector?.name??"Wallet",this.isRetrying=!1,this.uri=g.state.wcUri,this.error=g.state.wcError,this.ready=!1,this.showRetry=!1,this.secondaryBtnLabel="Try again",this.secondaryLabel="Accept connection request in the wallet",this.isLoading=!1,this.isMobile=!1,this.onRetry=void 0,this.unsubscribe.push(g.subscribeKey("wcUri",t=>{this.uri=t,this.isRetrying&&this.onRetry&&(this.isRetrying=!1,this.onConnect?.())}),g.subscribeKey("wcError",t=>this.error=t)),(h.isTelegram()||h.isSafari())&&h.isIos()&&g.state.wcUri&&this.onConnect?.()}firstUpdated(){this.onAutoConnect?.(),this.showRetry=!this.onAutoConnect}disconnectedCallback(){this.unsubscribe.forEach(t=>t()),g.setWcError(!1),clearTimeout(this.timeout)}render(){this.onRender?.(),this.onShowRetry();let t=this.error?"Connection can be declined if a previous request is still active":this.secondaryLabel,o=`Continue in ${this.name}`;return this.error&&(o="Connection declined"),l`
      <wui-flex
        data-error=${d(this.error)}
        data-retry=${this.showRetry}
        flexDirection="column"
        alignItems="center"
        .padding=${["3xl","xl","xl","xl"]}
        gap="xl"
      >
        <wui-flex justifyContent="center" alignItems="center">
          <wui-wallet-image size="lg" imageSrc=${d(this.imageSrc)}></wui-wallet-image>

          ${this.error?null:this.loaderTemplate()}

          <wui-icon-box
            backgroundColor="error-100"
            background="opaque"
            iconColor="error-100"
            icon="close"
            size="sm"
            border
            borderColor="wui-color-bg-125"
          ></wui-icon-box>
        </wui-flex>

        <wui-flex flexDirection="column" alignItems="center" gap="xs">
          <wui-text variant="paragraph-500" color=${this.error?"error-100":"fg-100"}>
            ${o}
          </wui-text>
          <wui-text align="center" variant="small-500" color="fg-200">${t}</wui-text>
        </wui-flex>

        ${this.secondaryBtnLabel?l`
              <wui-button
                variant="accent"
                size="md"
                ?disabled=${this.isRetrying||this.isLoading}
                @click=${this.onTryAgain.bind(this)}
                data-testid="w3m-connecting-widget-secondary-button"
              >
                <wui-icon color="inherit" slot="iconLeft" name=${this.secondaryBtnIcon}></wui-icon>
                ${this.secondaryBtnLabel}
              </wui-button>
            `:null}
      </wui-flex>

      ${this.isWalletConnect?l`
            <wui-flex .padding=${["0","xl","xl","xl"]} justifyContent="center">
              <wui-link @click=${this.onCopyUri} color="fg-200" data-testid="wui-link-copy">
                <wui-icon size="xs" color="fg-200" slot="iconLeft" name="copy"></wui-icon>
                Copy link
              </wui-link>
            </wui-flex>
          `:null}

      <w3m-mobile-download-links .wallet=${this.wallet}></w3m-mobile-download-links>
    `}onShowRetry(){this.error&&!this.showRetry&&(this.showRetry=!0,this.shadowRoot?.querySelector("wui-button")?.animate([{opacity:0},{opacity:1}],{fill:"forwards",easing:"ease"}))}onTryAgain(){g.setWcError(!1),this.onRetry?(this.isRetrying=!0,this.onRetry?.()):this.onConnect?.()}loaderTemplate(){let t=_t.state.themeVariables["--w3m-border-radius-master"],o=t?parseInt(t.replace("px",""),10):4;return l`<wui-loading-thumbnail radius=${o*9}></wui-loading-thumbnail>`}onCopyUri(){try{this.uri&&(h.copyToClopboard(this.uri),lt.showSuccess("Link copied"))}catch{lt.showError("Failed to copy")}}};_.styles=Ae;Q([m()],_.prototype,"isRetrying",void 0);Q([m()],_.prototype,"uri",void 0);Q([m()],_.prototype,"error",void 0);Q([m()],_.prototype,"ready",void 0);Q([m()],_.prototype,"showRetry",void 0);Q([m()],_.prototype,"secondaryBtnLabel",void 0);Q([m()],_.prototype,"secondaryLabel",void 0);Q([m()],_.prototype,"isLoading",void 0);Q([c({type:Boolean})],_.prototype,"isMobile",void 0);Q([c()],_.prototype,"onRetry",void 0);var Co=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Be=class extends _{constructor(){if(super(),!this.wallet)throw new Error("w3m-connecting-wc-browser: No wallet provided");this.onConnect=this.onConnectProxy.bind(this),this.onAutoConnect=this.onConnectProxy.bind(this),I.sendEvent({type:"track",event:"SELECT_WALLET",properties:{name:this.wallet.name,platform:"browser"}})}async onConnectProxy(){try{this.error=!1;let{connectors:t}=w.state,o=t.find(i=>i.type==="ANNOUNCED"&&i.info?.rdns===this.wallet?.rdns||i.type==="INJECTED"||i.name===this.wallet?.name);if(o)await g.connectExternal(o,o.chain);else throw new Error("w3m-connecting-wc-browser: No connector found");Ut.close(),I.sendEvent({type:"track",event:"CONNECT_SUCCESS",properties:{method:"browser",name:this.wallet?.name||"Unknown"}})}catch(t){I.sendEvent({type:"track",event:"CONNECT_ERROR",properties:{message:t?.message??"Unknown"}}),this.error=!0}}};Be=Co([u("w3m-connecting-wc-browser")],Be);var $o=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Ne=class extends _{constructor(){if(super(),!this.wallet)throw new Error("w3m-connecting-wc-desktop: No wallet provided");this.onConnect=this.onConnectProxy.bind(this),this.onRender=this.onRenderProxy.bind(this),I.sendEvent({type:"track",event:"SELECT_WALLET",properties:{name:this.wallet.name,platform:"desktop"}})}onRenderProxy(){!this.ready&&this.uri&&(this.ready=!0,this.onConnect?.())}onConnectProxy(){if(this.wallet?.desktop_link&&this.uri)try{this.error=!1;let{desktop_link:t,name:o}=this.wallet,{redirect:i,href:r}=h.formatNativeUrl(t,this.uri);g.setWcLinking({name:o,href:r}),g.setRecentWallet(this.wallet),h.openHref(i,"_blank")}catch{this.error=!0}}};Ne=$o([u("w3m-connecting-wc-desktop")],Ne);var yt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},mt=class extends _{constructor(){if(super(),this.btnLabelTimeout=void 0,this.redirectDeeplink=void 0,this.redirectUniversalLink=void 0,this.target=void 0,this.preferUniversalLinks=O.state.experimental_preferUniversalLinks,this.isLoading=!0,this.onConnect=()=>{if(this.wallet?.mobile_link&&this.uri)try{this.error=!1;let{mobile_link:t,link_mode:o,name:i}=this.wallet,{redirect:r,redirectUniversalLink:e,href:n}=h.formatNativeUrl(t,this.uri,o);this.redirectDeeplink=r,this.redirectUniversalLink=e,this.target=h.isIframe()?"_top":"_self",g.setWcLinking({name:i,href:n}),g.setRecentWallet(this.wallet),this.preferUniversalLinks&&this.redirectUniversalLink?h.openHref(this.redirectUniversalLink,this.target):h.openHref(this.redirectDeeplink,this.target)}catch(t){I.sendEvent({type:"track",event:"CONNECT_PROXY_ERROR",properties:{message:t instanceof Error?t.message:"Error parsing the deeplink",uri:this.uri,mobile_link:this.wallet.mobile_link,name:this.wallet.name}}),this.error=!0}},!this.wallet)throw new Error("w3m-connecting-wc-mobile: No wallet provided");this.secondaryBtnLabel="Open",this.secondaryLabel=Dt.CONNECT_LABELS.MOBILE,this.secondaryBtnIcon="externalLink",this.onHandleURI(),this.unsubscribe.push(g.subscribeKey("wcUri",()=>{this.onHandleURI()})),I.sendEvent({type:"track",event:"SELECT_WALLET",properties:{name:this.wallet.name,platform:"mobile"}})}disconnectedCallback(){super.disconnectedCallback(),clearTimeout(this.btnLabelTimeout)}onHandleURI(){this.isLoading=!this.uri,!this.ready&&this.uri&&(this.ready=!0,this.onConnect?.())}onTryAgain(){g.setWcError(!1),this.onConnect?.()}};yt([m()],mt.prototype,"redirectDeeplink",void 0);yt([m()],mt.prototype,"redirectUniversalLink",void 0);yt([m()],mt.prototype,"target",void 0);yt([m()],mt.prototype,"preferUniversalLinks",void 0);yt([m()],mt.prototype,"isLoading",void 0);mt=yt([u("w3m-connecting-wc-mobile")],mt);var Me=bo(vo(),1);var Wo=.1,qe=2.5,tt=7;function he(a,t,o){return a===t?!1:(a-t<0?t-a:a-t)<=o+Wo}function Ro(a,t){let o=Array.prototype.slice.call(Me.default.create(a,{errorCorrectionLevel:t}).modules.data,0),i=Math.sqrt(o.length);return o.reduce((r,e,n)=>(n%i===0?r.push([e]):r[r.length-1].push(e))&&r,[])}var Ve={generate({uri:a,size:t,logoSize:o,dotColor:i="#141414"}){let r="transparent",n=[],s=Ro(a,"Q"),v=t/s.length,H=[{x:0,y:0},{x:1,y:0},{x:0,y:1}];H.forEach(({x:E,y:$})=>{let k=(s.length-tt)*v*E,W=(s.length-tt)*v*$,z=.45;for(let S=0;S<H.length;S+=1){let K=v*(tt-S*2);n.push(ot`
            <rect
              fill=${S===2?i:r}
              width=${S===0?K-5:K}
              rx= ${S===0?(K-5)*z:K*z}
              ry= ${S===0?(K-5)*z:K*z}
              stroke=${i}
              stroke-width=${S===0?5:0}
              height=${S===0?K-5:K}
              x= ${S===0?W+v*S+5/2:W+v*S}
              y= ${S===0?k+v*S+5/2:k+v*S}
            />
          `)}});let T=Math.floor((o+25)/v),L=s.length/2-T/2,Rt=s.length/2+T/2-1,Pt=[];s.forEach((E,$)=>{E.forEach((k,W)=>{if(s[$][W]&&!($<tt&&W<tt||$>s.length-(tt+1)&&W<tt||$<tt&&W>s.length-(tt+1))&&!($>L&&$<Rt&&W>L&&W<Rt)){let z=$*v+v/2,S=W*v+v/2;Pt.push([z,S])}})});let st={};return Pt.forEach(([E,$])=>{st[E]?st[E]?.push($):st[E]=[$]}),Object.entries(st).map(([E,$])=>{let k=$.filter(W=>$.every(z=>!he(W,z,v)));return[Number(E),k]}).forEach(([E,$])=>{$.forEach(k=>{n.push(ot`<circle cx=${E} cy=${k} fill=${i} r=${v/qe} />`)})}),Object.entries(st).filter(([E,$])=>$.length>1).map(([E,$])=>{let k=$.filter(W=>$.some(z=>he(W,z,v)));return[Number(E),k]}).map(([E,$])=>{$.sort((W,z)=>W<z?-1:1);let k=[];for(let W of $){let z=k.find(S=>S.some(K=>he(W,K,v)));z?z.push(W):k.push([W])}return[E,k.map(W=>[W[0],W[W.length-1]])]}).forEach(([E,$])=>{$.forEach(([k,W])=>{n.push(ot`
              <line
                x1=${E}
                x2=${E}
                y1=${k}
                y2=${W}
                stroke=${i}
                stroke-width=${v/(qe/2)}
                stroke-linecap="round"
              />
            `)})}),n}};var He=f`
  :host {
    position: relative;
    user-select: none;
    display: block;
    overflow: hidden;
    aspect-ratio: 1 / 1;
    width: var(--local-size);
  }

  :host([data-theme='dark']) {
    border-radius: clamp(0px, var(--wui-border-radius-l), 40px);
    background-color: var(--wui-color-inverse-100);
    padding: var(--wui-spacing-l);
  }

  :host([data-theme='light']) {
    box-shadow: 0 0 0 1px var(--wui-color-bg-125);
    background-color: var(--wui-color-bg-125);
  }

  :host([data-clear='true']) > wui-icon {
    display: none;
  }

  svg:first-child,
  wui-image,
  wui-icon {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translateY(-50%) translateX(-50%);
  }

  wui-image {
    width: 25%;
    height: 25%;
    border-radius: var(--wui-border-radius-xs);
  }

  wui-icon {
    width: 100%;
    height: 100%;
    color: var(--local-icon-color) !important;
    transform: translateY(-50%) translateX(-50%) scale(0.25);
  }
`;var et=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},_o="#3396ff",M=class extends p{constructor(){super(...arguments),this.uri="",this.size=0,this.theme="dark",this.imageSrc=void 0,this.alt=void 0,this.arenaClear=void 0,this.farcaster=void 0}render(){return this.dataset.theme=this.theme,this.dataset.clear=String(this.arenaClear),this.style.cssText=`
     --local-size: ${this.size}px;
     --local-icon-color: ${this.color??_o}
    `,l`${this.templateVisual()} ${this.templateSvg()}`}templateSvg(){let t=this.theme==="light"?this.size:this.size-32;return ot`
      <svg height=${t} width=${t}>
        ${Ve.generate({uri:this.uri,size:t,logoSize:this.arenaClear?0:t/4,dotColor:this.color})}
      </svg>
    `}templateVisual(){return this.imageSrc?l`<wui-image src=${this.imageSrc} alt=${this.alt??"logo"}></wui-image>`:this.farcaster?l`<wui-icon
        class="farcaster"
        size="inherit"
        color="inherit"
        name="farcaster"
      ></wui-icon>`:l`<wui-icon size="inherit" color="inherit" name="walletConnect"></wui-icon>`}};M.styles=[b,He];et([c()],M.prototype,"uri",void 0);et([c({type:Number})],M.prototype,"size",void 0);et([c()],M.prototype,"theme",void 0);et([c()],M.prototype,"imageSrc",void 0);et([c()],M.prototype,"alt",void 0);et([c()],M.prototype,"color",void 0);et([c({type:Boolean})],M.prototype,"arenaClear",void 0);et([c({type:Boolean})],M.prototype,"farcaster",void 0);M=et([u("wui-qr-code")],M);var Ke=f`
  :host {
    display: block;
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-005);
    background: linear-gradient(
      120deg,
      var(--wui-color-bg-200) 5%,
      var(--wui-color-bg-200) 48%,
      var(--wui-color-bg-300) 55%,
      var(--wui-color-bg-300) 60%,
      var(--wui-color-bg-300) calc(60% + 10px),
      var(--wui-color-bg-200) calc(60% + 12px),
      var(--wui-color-bg-200) 100%
    );
    background-size: 250%;
    animation: shimmer 3s linear infinite reverse;
  }

  :host([variant='light']) {
    background: linear-gradient(
      120deg,
      var(--wui-color-bg-150) 5%,
      var(--wui-color-bg-150) 48%,
      var(--wui-color-bg-200) 55%,
      var(--wui-color-bg-200) 60%,
      var(--wui-color-bg-200) calc(60% + 10px),
      var(--wui-color-bg-150) calc(60% + 12px),
      var(--wui-color-bg-150) 100%
    );
    background-size: 250%;
  }

  @keyframes shimmer {
    from {
      background-position: -250% 0;
    }
    to {
      background-position: 250% 0;
    }
  }
`;var Tt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ht=class extends p{constructor(){super(...arguments),this.width="",this.height="",this.borderRadius="m",this.variant="default"}render(){return this.style.cssText=`
      width: ${this.width};
      height: ${this.height};
      border-radius: ${`clamp(0px,var(--wui-border-radius-${this.borderRadius}), 40px)`};
    `,l`<slot></slot>`}};ht.styles=[Ke];Tt([c()],ht.prototype,"width",void 0);Tt([c()],ht.prototype,"height",void 0);Tt([c()],ht.prototype,"borderRadius",void 0);Tt([c()],ht.prototype,"variant",void 0);ht=Tt([u("wui-shimmer")],ht);var Fe="https://reown.com";var Ge=f`
  .reown-logo {
    height: var(--wui-spacing-xxl);
  }

  a {
    text-decoration: none;
    cursor: pointer;
  }

  a:hover {
    opacity: 0.9;
  }
`;var Eo=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},fe=class extends p{render(){return l`
      <a
        data-testid="ux-branding-reown"
        href=${Fe}
        rel="noreferrer"
        target="_blank"
        style="text-decoration: none;"
      >
        <wui-flex
          justifyContent="center"
          alignItems="center"
          gap="xs"
          .padding=${["0","0","l","0"]}
        >
          <wui-text variant="small-500" color="fg-100"> UX by </wui-text>
          <wui-icon name="reown" size="xxxl" class="reown-logo"></wui-icon>
        </wui-flex>
      </a>
    `}};fe.styles=[b,C,Ge];fe=Eo([u("wui-ux-by-reown")],fe);var Qe=f`
  @keyframes fadein {
    from {
      opacity: 0;
    }
    to {
      opacity: 1;
    }
  }

  wui-shimmer {
    width: 100%;
    aspect-ratio: 1 / 1;
    border-radius: clamp(0px, var(--wui-border-radius-l), 40px) !important;
  }

  wui-qr-code {
    opacity: 0;
    animation-duration: 200ms;
    animation-timing-function: ease;
    animation-name: fadein;
    animation-fill-mode: forwards;
  }
`;var So=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},we=class extends _{constructor(){super(),this.forceUpdate=()=>{this.requestUpdate()},window.addEventListener("resize",this.forceUpdate),I.sendEvent({type:"track",event:"SELECT_WALLET",properties:{name:this.wallet?.name??"WalletConnect",platform:"qrcode"}})}disconnectedCallback(){super.disconnectedCallback(),this.unsubscribe?.forEach(t=>t()),window.removeEventListener("resize",this.forceUpdate)}render(){return this.onRenderProxy(),l`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        .padding=${["0","xl","xl","xl"]}
        gap="xl"
      >
        <wui-shimmer borderRadius="l" width="100%"> ${this.qrCodeTemplate()} </wui-shimmer>

        <wui-text variant="paragraph-500" color="fg-100">
          Scan this QR Code with your phone
        </wui-text>
        ${this.copyTemplate()}
      </wui-flex>
      <w3m-mobile-download-links .wallet=${this.wallet}></w3m-mobile-download-links>
    `}onRenderProxy(){!this.ready&&this.uri&&(this.timeout=setTimeout(()=>{this.ready=!0},200))}qrCodeTemplate(){if(!this.uri||!this.ready)return null;let t=this.getBoundingClientRect().width-40,o=this.wallet?this.wallet.name:void 0;return g.setWcLinking(void 0),g.setRecentWallet(this.wallet),l` <wui-qr-code
      size=${t}
      theme=${_t.state.themeMode}
      uri=${this.uri}
      imageSrc=${d(R.getWalletImage(this.wallet))}
      color=${d(_t.state.themeVariables["--w3m-qr-color"])}
      alt=${d(o)}
      data-testid="wui-qr-code"
    ></wui-qr-code>`}copyTemplate(){let t=!this.uri||!this.ready;return l`<wui-link
      .disabled=${t}
      @click=${this.onCopyUri}
      color="fg-200"
      data-testid="copy-wc2-uri"
    >
      <wui-icon size="xs" color="fg-200" slot="iconLeft" name="copy"></wui-icon>
      Copy link
    </wui-link>`}};we.styles=Qe;we=So([u("w3m-connecting-wc-qrcode")],we);var Io=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Xe=class extends p{constructor(){if(super(),this.wallet=x.state.data?.wallet,!this.wallet)throw new Error("w3m-connecting-wc-unsupported: No wallet provided");I.sendEvent({type:"track",event:"SELECT_WALLET",properties:{name:this.wallet.name,platform:"browser"}})}render(){return l`
      <wui-flex
        flexDirection="column"
        alignItems="center"
        .padding=${["3xl","xl","xl","xl"]}
        gap="xl"
      >
        <wui-wallet-image
          size="lg"
          imageSrc=${d(R.getWalletImage(this.wallet))}
        ></wui-wallet-image>

        <wui-text variant="paragraph-500" color="fg-100">Not Detected</wui-text>
      </wui-flex>

      <w3m-mobile-download-links .wallet=${this.wallet}></w3m-mobile-download-links>
    `}};Xe=Io([u("w3m-connecting-wc-unsupported")],Xe);var Ye=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ge=class extends _{constructor(){if(super(),this.isLoading=!0,!this.wallet)throw new Error("w3m-connecting-wc-web: No wallet provided");this.onConnect=this.onConnectProxy.bind(this),this.secondaryBtnLabel="Open",this.secondaryLabel=Dt.CONNECT_LABELS.MOBILE,this.secondaryBtnIcon="externalLink",this.updateLoadingState(),this.unsubscribe.push(g.subscribeKey("wcUri",()=>{this.updateLoadingState()})),I.sendEvent({type:"track",event:"SELECT_WALLET",properties:{name:this.wallet.name,platform:"web"}})}updateLoadingState(){this.isLoading=!this.uri}onConnectProxy(){if(this.wallet?.webapp_link&&this.uri)try{this.error=!1;let{webapp_link:t,name:o}=this.wallet,{redirect:i,href:r}=h.formatUniversalUrl(t,this.uri);g.setWcLinking({name:o,href:r}),g.setRecentWallet(this.wallet),h.openHref(i,"_blank")}catch{this.error=!0}}};Ye([m()],ge.prototype,"isLoading",void 0);ge=Ye([u("w3m-connecting-wc-web")],ge);var kt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Ct=class extends p{constructor(){super(),this.wallet=x.state.data?.wallet,this.unsubscribe=[],this.platform=void 0,this.platforms=[],this.isSiwxEnabled=!!O.state.siwx,this.remoteFeatures=O.state.remoteFeatures,this.determinePlatforms(),this.initializeConnection(),this.unsubscribe.push(O.subscribeKey("remoteFeatures",t=>this.remoteFeatures=t))}disconnectedCallback(){this.unsubscribe.forEach(t=>t())}render(){return l`
      ${this.headerTemplate()}
      <div>${this.platformTemplate()}</div>
      ${this.reownBrandingTemplate()}
    `}reownBrandingTemplate(){return this.remoteFeatures?.reownBranding?l`<wui-ux-by-reown></wui-ux-by-reown>`:null}async initializeConnection(t=!1){if(!(this.platform==="browser"||O.state.manualWCControl&&!t))try{let{wcPairingExpiry:o,status:i}=g.state;(t||O.state.enableEmbedded||h.isPairingExpired(o)||i==="connecting")&&(await g.connectWalletConnect(),this.isSiwxEnabled||Ut.close())}catch(o){I.sendEvent({type:"track",event:"CONNECT_ERROR",properties:{message:o?.message??"Unknown"}}),g.setWcError(!0),lt.showError(o.message??"Connection error"),g.resetWcConnection(),x.goBack()}}determinePlatforms(){if(!this.wallet){this.platforms.push("qrcode"),this.platform="qrcode";return}if(this.platform)return;let{mobile_link:t,desktop_link:o,webapp_link:i,injected:r,rdns:e}=this.wallet,n=r?.map(({injected_id:st})=>st).filter(Boolean),s=[...e?[e]:n??[]],v=O.state.isUniversalProvider?!1:s.length,H=t,T=i,L=g.checkInstalled(s),Rt=v&&L,Pt=o&&!h.isMobile();Rt&&!Et.state.noAdapters&&this.platforms.push("browser"),H&&this.platforms.push(h.isMobile()?"mobile":"qrcode"),T&&this.platforms.push("web"),Pt&&this.platforms.push("desktop"),!Rt&&v&&!Et.state.noAdapters&&this.platforms.push("unsupported"),this.platform=this.platforms[0]}platformTemplate(){switch(this.platform){case"browser":return l`<w3m-connecting-wc-browser></w3m-connecting-wc-browser>`;case"web":return l`<w3m-connecting-wc-web></w3m-connecting-wc-web>`;case"desktop":return l`
          <w3m-connecting-wc-desktop .onRetry=${()=>this.initializeConnection(!0)}>
          </w3m-connecting-wc-desktop>
        `;case"mobile":return l`
          <w3m-connecting-wc-mobile isMobile .onRetry=${()=>this.initializeConnection(!0)}>
          </w3m-connecting-wc-mobile>
        `;case"qrcode":return l`<w3m-connecting-wc-qrcode></w3m-connecting-wc-qrcode>`;default:return l`<w3m-connecting-wc-unsupported></w3m-connecting-wc-unsupported>`}}headerTemplate(){return this.platforms.length>1?l`
      <w3m-connecting-header
        .platforms=${this.platforms}
        .onSelectPlatfrom=${this.onSelectPlatform.bind(this)}
      >
      </w3m-connecting-header>
    `:null}async onSelectPlatform(t){let o=this.shadowRoot?.querySelector("div");o&&(await o.animate([{opacity:1},{opacity:0}],{duration:200,fill:"forwards",easing:"ease"}).finished,this.platform=t,o.animate([{opacity:0},{opacity:1}],{duration:200,fill:"forwards",easing:"ease"}))}};kt([m()],Ct.prototype,"platform",void 0);kt([m()],Ct.prototype,"platforms",void 0);kt([m()],Ct.prototype,"isSiwxEnabled",void 0);kt([m()],Ct.prototype,"remoteFeatures",void 0);Ct=kt([u("w3m-connecting-wc-view")],Ct);var Ze=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},be=class extends p{constructor(){super(...arguments),this.isMobile=h.isMobile()}render(){if(this.isMobile){let{featured:t,recommended:o}=y.state,{customWallets:i}=O.state,r=it.getRecentWallets(),e=t.length||o.length||i?.length||r.length;return l`<wui-flex
        flexDirection="column"
        gap="xs"
        .margin=${["3xs","s","s","s"]}
      >
        ${e?l`<w3m-connector-list></w3m-connector-list>`:null}
        <w3m-all-wallets-widget></w3m-all-wallets-widget>
      </wui-flex>`}return l`<wui-flex flexDirection="column" .padding=${["0","0","l","0"]}>
      <w3m-connecting-wc-view></w3m-connecting-wc-view>
      <wui-flex flexDirection="column" .padding=${["0","m","0","m"]}>
        <w3m-all-wallets-widget></w3m-all-wallets-widget> </wui-flex
    ></wui-flex>`}};Ze([m()],be.prototype,"isMobile",void 0);be=Ze([u("w3m-connecting-wc-basic-view")],be);var Je=f`
  :host {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  label {
    position: relative;
    display: inline-block;
    width: 32px;
    height: 22px;
  }

  input {
    width: 0;
    height: 0;
    opacity: 0;
  }

  span {
    position: absolute;
    cursor: pointer;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: var(--wui-color-blue-100);
    border-width: 1px;
    border-style: solid;
    border-color: var(--wui-color-gray-glass-002);
    border-radius: 999px;
    transition:
      background-color var(--wui-ease-inout-power-1) var(--wui-duration-md),
      border-color var(--wui-ease-inout-power-1) var(--wui-duration-md);
    will-change: background-color, border-color;
  }

  span:before {
    position: absolute;
    content: '';
    height: 16px;
    width: 16px;
    left: 3px;
    top: 2px;
    background-color: var(--wui-color-inverse-100);
    transition: transform var(--wui-ease-inout-power-1) var(--wui-duration-lg);
    will-change: transform;
    border-radius: 50%;
  }

  input:checked + span {
    border-color: var(--wui-color-gray-glass-005);
    background-color: var(--wui-color-blue-100);
  }

  input:not(:checked) + span {
    background-color: var(--wui-color-gray-glass-010);
  }

  input:checked + span:before {
    transform: translateX(calc(100% - 7px));
  }
`;var to=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},te=class extends p{constructor(){super(...arguments),this.inputElementRef=wt(),this.checked=void 0}render(){return l`
      <label>
        <input
          ${gt(this.inputElementRef)}
          type="checkbox"
          ?checked=${d(this.checked)}
          @change=${this.dispatchChangeEvent.bind(this)}
        />
        <span></span>
      </label>
    `}dispatchChangeEvent(){this.dispatchEvent(new CustomEvent("switchChange",{detail:this.inputElementRef.value?.checked,bubbles:!0,composed:!0}))}};te.styles=[b,C,$e,Je];to([c({type:Boolean})],te.prototype,"checked",void 0);te=to([u("wui-switch")],te);var eo=f`
  :host {
    height: 100%;
  }

  button {
    display: flex;
    align-items: center;
    justify-content: center;
    column-gap: var(--wui-spacing-1xs);
    padding: var(--wui-spacing-xs) var(--wui-spacing-s);
    background-color: var(--wui-color-gray-glass-002);
    border-radius: var(--wui-border-radius-xs);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-002);
    transition: background-color var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: background-color;
    cursor: pointer;
  }

  wui-switch {
    pointer-events: none;
  }
`;var oo=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ee=class extends p{constructor(){super(...arguments),this.checked=void 0}render(){return l`
      <button>
        <wui-icon size="xl" name="walletConnectBrown"></wui-icon>
        <wui-switch ?checked=${d(this.checked)}></wui-switch>
      </button>
    `}};ee.styles=[b,C,eo];oo([c({type:Boolean})],ee.prototype,"checked",void 0);ee=oo([u("wui-certified-switch")],ee);var io=f`
  button {
    background-color: var(--wui-color-fg-300);
    border-radius: var(--wui-border-radius-4xs);
    width: 16px;
    height: 16px;
  }

  button:disabled {
    background-color: var(--wui-color-bg-300);
  }

  wui-icon {
    color: var(--wui-color-bg-200) !important;
  }

  button:focus-visible {
    background-color: var(--wui-color-fg-250);
    border: 1px solid var(--wui-color-accent-100);
  }

  @media (hover: hover) and (pointer: fine) {
    button:hover:enabled {
      background-color: var(--wui-color-fg-250);
    }

    button:active:enabled {
      background-color: var(--wui-color-fg-225);
    }
  }
`;var ro=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},oe=class extends p{constructor(){super(...arguments),this.icon="copy"}render(){return l`
      <button>
        <wui-icon color="inherit" size="xxs" name=${this.icon}></wui-icon>
      </button>
    `}};oe.styles=[b,C,io];ro([c()],oe.prototype,"icon",void 0);oe=ro([u("wui-input-element")],oe);var no=f`
  :host {
    position: relative;
    width: 100%;
    display: inline-block;
    color: var(--wui-color-fg-275);
  }

  input {
    width: 100%;
    border-radius: var(--wui-border-radius-xs);
    box-shadow: inset 0 0 0 1px var(--wui-color-gray-glass-002);
    background: var(--wui-color-gray-glass-002);
    font-size: var(--wui-font-size-paragraph);
    letter-spacing: var(--wui-letter-spacing-paragraph);
    color: var(--wui-color-fg-100);
    transition:
      background-color var(--wui-ease-inout-power-1) var(--wui-duration-md),
      border-color var(--wui-ease-inout-power-1) var(--wui-duration-md),
      box-shadow var(--wui-ease-inout-power-1) var(--wui-duration-md);
    will-change: background-color, border-color, box-shadow;
    caret-color: var(--wui-color-accent-100);
  }

  input:disabled {
    cursor: not-allowed;
    border: 1px solid var(--wui-color-gray-glass-010);
  }

  input:disabled::placeholder,
  input:disabled + wui-icon {
    color: var(--wui-color-fg-300);
  }

  input::placeholder {
    color: var(--wui-color-fg-275);
  }

  input:focus:enabled {
    background-color: var(--wui-color-gray-glass-005);
    -webkit-box-shadow:
      inset 0 0 0 1px var(--wui-color-accent-100),
      0px 0px 0px 4px var(--wui-box-shadow-blue);
    -moz-box-shadow:
      inset 0 0 0 1px var(--wui-color-accent-100),
      0px 0px 0px 4px var(--wui-box-shadow-blue);
    box-shadow:
      inset 0 0 0 1px var(--wui-color-accent-100),
      0px 0px 0px 4px var(--wui-box-shadow-blue);
  }

  input:hover:enabled {
    background-color: var(--wui-color-gray-glass-005);
  }

  wui-icon {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    pointer-events: none;
  }

  .wui-size-sm {
    padding: 9px var(--wui-spacing-m) 10px var(--wui-spacing-s);
  }

  wui-icon + .wui-size-sm {
    padding: 9px var(--wui-spacing-m) 10px 36px;
  }

  wui-icon[data-input='sm'] {
    left: var(--wui-spacing-s);
  }

  .wui-size-md {
    padding: 15px var(--wui-spacing-m) var(--wui-spacing-l) var(--wui-spacing-m);
  }

  wui-icon + .wui-size-md,
  wui-loading-spinner + .wui-size-md {
    padding: 10.5px var(--wui-spacing-3xl) 10.5px var(--wui-spacing-3xl);
  }

  wui-icon[data-input='md'] {
    left: var(--wui-spacing-l);
  }

  .wui-size-lg {
    padding: var(--wui-spacing-s) var(--wui-spacing-s) var(--wui-spacing-s) var(--wui-spacing-l);
    letter-spacing: var(--wui-letter-spacing-medium-title);
    font-size: var(--wui-font-size-medium-title);
    font-weight: var(--wui-font-weight-light);
    line-height: 130%;
    color: var(--wui-color-fg-100);
    height: 64px;
  }

  .wui-padding-right-xs {
    padding-right: var(--wui-spacing-xs);
  }

  .wui-padding-right-s {
    padding-right: var(--wui-spacing-s);
  }

  .wui-padding-right-m {
    padding-right: var(--wui-spacing-m);
  }

  .wui-padding-right-l {
    padding-right: var(--wui-spacing-l);
  }

  .wui-padding-right-xl {
    padding-right: var(--wui-spacing-xl);
  }

  .wui-padding-right-2xl {
    padding-right: var(--wui-spacing-2xl);
  }

  .wui-padding-right-3xl {
    padding-right: var(--wui-spacing-3xl);
  }

  .wui-padding-right-4xl {
    padding-right: var(--wui-spacing-4xl);
  }

  .wui-padding-right-5xl {
    padding-right: var(--wui-spacing-5xl);
  }

  wui-icon + .wui-size-lg,
  wui-loading-spinner + .wui-size-lg {
    padding-left: 50px;
  }

  wui-icon[data-input='lg'] {
    left: var(--wui-spacing-l);
  }

  .wui-size-mdl {
    padding: 17.25px var(--wui-spacing-m) 17.25px var(--wui-spacing-m);
  }
  wui-icon + .wui-size-mdl,
  wui-loading-spinner + .wui-size-mdl {
    padding: 17.25px var(--wui-spacing-3xl) 17.25px 40px;
  }
  wui-icon[data-input='mdl'] {
    left: var(--wui-spacing-m);
  }

  input:placeholder-shown ~ ::slotted(wui-input-element),
  input:placeholder-shown ~ ::slotted(wui-icon) {
    opacity: 0;
    pointer-events: none;
  }

  input::-webkit-outer-spin-button,
  input::-webkit-inner-spin-button {
    -webkit-appearance: none;
    margin: 0;
  }

  input[type='number'] {
    -moz-appearance: textfield;
  }

  ::slotted(wui-input-element),
  ::slotted(wui-icon) {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
  }

  ::slotted(wui-input-element) {
    right: var(--wui-spacing-m);
  }

  ::slotted(wui-icon) {
    right: 0px;
  }
`;var X=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},B=class extends p{constructor(){super(...arguments),this.inputElementRef=wt(),this.size="md",this.disabled=!1,this.placeholder="",this.type="text",this.value=""}render(){let t=`wui-padding-right-${this.inputRightPadding}`,i={[`wui-size-${this.size}`]:!0,[t]:!!this.inputRightPadding};return l`${this.templateIcon()}
      <input
        data-testid="wui-input-text"
        ${gt(this.inputElementRef)}
        class=${ye(i)}
        type=${this.type}
        enterkeyhint=${d(this.enterKeyHint)}
        ?disabled=${this.disabled}
        placeholder=${this.placeholder}
        @input=${this.dispatchInputChangeEvent.bind(this)}
        .value=${this.value||""}
        tabindex=${d(this.tabIdx)}
      />
      <slot></slot>`}templateIcon(){return this.icon?l`<wui-icon
        data-input=${this.size}
        size=${this.size}
        color="inherit"
        name=${this.icon}
      ></wui-icon>`:null}dispatchInputChangeEvent(){this.dispatchEvent(new CustomEvent("inputChange",{detail:this.inputElementRef.value?.value,bubbles:!0,composed:!0}))}};B.styles=[b,C,no];X([c()],B.prototype,"size",void 0);X([c()],B.prototype,"icon",void 0);X([c({type:Boolean})],B.prototype,"disabled",void 0);X([c()],B.prototype,"placeholder",void 0);X([c()],B.prototype,"type",void 0);X([c()],B.prototype,"keyHint",void 0);X([c()],B.prototype,"value",void 0);X([c()],B.prototype,"inputRightPadding",void 0);X([c()],B.prototype,"tabIdx",void 0);B=X([u("wui-input-text")],B);var ao=f`
  :host {
    position: relative;
    display: inline-block;
    width: 100%;
  }
`;var Oo=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ve=class extends p{constructor(){super(...arguments),this.inputComponentRef=wt()}render(){return l`
      <wui-input-text
        ${gt(this.inputComponentRef)}
        placeholder="Search wallet"
        icon="search"
        type="search"
        enterKeyHint="search"
        size="sm"
      >
        <wui-input-element @click=${this.clearValue} icon="close"></wui-input-element>
      </wui-input-text>
    `}clearValue(){let o=this.inputComponentRef.value?.inputElementRef.value;o&&(o.value="",o.focus(),o.dispatchEvent(new Event("input")))}};ve.styles=[b,ao];ve=Oo([u("wui-search-bar")],ve);var so=ot`<svg  viewBox="0 0 48 54" fill="none">
  <path
    d="M43.4605 10.7248L28.0485 1.61089C25.5438 0.129705 22.4562 0.129705 19.9515 1.61088L4.53951 10.7248C2.03626 12.2051 0.5 14.9365 0.5 17.886V36.1139C0.5 39.0635 2.03626 41.7949 4.53951 43.2752L19.9515 52.3891C22.4562 53.8703 25.5438 53.8703 28.0485 52.3891L43.4605 43.2752C45.9637 41.7949 47.5 39.0635 47.5 36.114V17.8861C47.5 14.9365 45.9637 12.2051 43.4605 10.7248Z"
  />
</svg>`;var lo=f`
  :host {
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 104px;
    row-gap: var(--wui-spacing-xs);
    padding: var(--wui-spacing-xs) 10px;
    background-color: var(--wui-color-gray-glass-002);
    border-radius: clamp(0px, var(--wui-border-radius-xs), 20px);
    position: relative;
  }

  wui-shimmer[data-type='network'] {
    border: none;
    -webkit-clip-path: var(--wui-path-network);
    clip-path: var(--wui-path-network);
  }

  svg {
    position: absolute;
    width: 48px;
    height: 54px;
    z-index: 1;
  }

  svg > path {
    stroke: var(--wui-color-gray-glass-010);
    stroke-width: 1px;
  }

  @media (max-width: 350px) {
    :host {
      width: 100%;
    }
  }
`;var co=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ie=class extends p{constructor(){super(...arguments),this.type="wallet"}render(){return l`
      ${this.shimmerTemplate()}
      <wui-shimmer width="56px" height="20px" borderRadius="xs"></wui-shimmer>
    `}shimmerTemplate(){return this.type==="network"?l` <wui-shimmer
          data-type=${this.type}
          width="48px"
          height="54px"
          borderRadius="xs"
        ></wui-shimmer>
        ${so}`:l`<wui-shimmer width="56px" height="56px" borderRadius="xs"></wui-shimmer>`}};ie.styles=[b,C,lo];co([c()],ie.prototype,"type",void 0);ie=co([u("wui-card-select-loader")],ie);var uo=f`
  :host {
    display: grid;
    width: inherit;
    height: inherit;
  }
`;var N=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},D=class extends p{render(){return this.style.cssText=`
      grid-template-rows: ${this.gridTemplateRows};
      grid-template-columns: ${this.gridTemplateColumns};
      justify-items: ${this.justifyItems};
      align-items: ${this.alignItems};
      justify-content: ${this.justifyContent};
      align-content: ${this.alignContent};
      column-gap: ${this.columnGap&&`var(--wui-spacing-${this.columnGap})`};
      row-gap: ${this.rowGap&&`var(--wui-spacing-${this.rowGap})`};
      gap: ${this.gap&&`var(--wui-spacing-${this.gap})`};
      padding-top: ${this.padding&&q.getSpacingStyles(this.padding,0)};
      padding-right: ${this.padding&&q.getSpacingStyles(this.padding,1)};
      padding-bottom: ${this.padding&&q.getSpacingStyles(this.padding,2)};
      padding-left: ${this.padding&&q.getSpacingStyles(this.padding,3)};
      margin-top: ${this.margin&&q.getSpacingStyles(this.margin,0)};
      margin-right: ${this.margin&&q.getSpacingStyles(this.margin,1)};
      margin-bottom: ${this.margin&&q.getSpacingStyles(this.margin,2)};
      margin-left: ${this.margin&&q.getSpacingStyles(this.margin,3)};
    `,l`<slot></slot>`}};D.styles=[b,uo];N([c()],D.prototype,"gridTemplateRows",void 0);N([c()],D.prototype,"gridTemplateColumns",void 0);N([c()],D.prototype,"justifyItems",void 0);N([c()],D.prototype,"alignItems",void 0);N([c()],D.prototype,"justifyContent",void 0);N([c()],D.prototype,"alignContent",void 0);N([c()],D.prototype,"columnGap",void 0);N([c()],D.prototype,"rowGap",void 0);N([c()],D.prototype,"gap",void 0);N([c()],D.prototype,"padding",void 0);N([c()],D.prototype,"margin",void 0);D=N([u("wui-grid")],D);var po=f`
  button {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    cursor: pointer;
    width: 104px;
    row-gap: var(--wui-spacing-xs);
    padding: var(--wui-spacing-s) var(--wui-spacing-0);
    background-color: var(--wui-color-gray-glass-002);
    border-radius: clamp(0px, var(--wui-border-radius-xs), 20px);
    transition:
      color var(--wui-duration-lg) var(--wui-ease-out-power-1),
      background-color var(--wui-duration-lg) var(--wui-ease-out-power-1),
      border-radius var(--wui-duration-lg) var(--wui-ease-out-power-1);
    will-change: background-color, color, border-radius;
    outline: none;
    border: none;
  }

  button > wui-flex > wui-text {
    color: var(--wui-color-fg-100);
    max-width: 86px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    justify-content: center;
  }

  button > wui-flex > wui-text.certified {
    max-width: 66px;
  }

  button:hover:enabled {
    background-color: var(--wui-color-gray-glass-005);
  }

  button:disabled > wui-flex > wui-text {
    color: var(--wui-color-gray-glass-015);
  }

  [data-selected='true'] {
    background-color: var(--wui-color-accent-glass-020);
  }

  @media (hover: hover) and (pointer: fine) {
    [data-selected='true']:hover:enabled {
      background-color: var(--wui-color-accent-glass-015);
    }
  }

  [data-selected='true']:active:enabled {
    background-color: var(--wui-color-accent-glass-010);
  }

  @media (max-width: 350px) {
    button {
      width: 100%;
    }
  }
`;var zt=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ft=class extends p{constructor(){super(),this.observer=new IntersectionObserver(()=>{}),this.visible=!1,this.imageSrc=void 0,this.imageLoading=!1,this.wallet=void 0,this.observer=new IntersectionObserver(t=>{t.forEach(o=>{o.isIntersecting?(this.visible=!0,this.fetchImageSrc()):this.visible=!1})},{threshold:.01})}firstUpdated(){this.observer.observe(this)}disconnectedCallback(){this.observer.disconnect()}render(){let t=this.wallet?.badge_type==="certified";return l`
      <button>
        ${this.imageTemplate()}
        <wui-flex flexDirection="row" alignItems="center" justifyContent="center" gap="3xs">
          <wui-text
            variant="tiny-500"
            color="inherit"
            class=${d(t?"certified":void 0)}
            >${this.wallet?.name}</wui-text
          >
          ${t?l`<wui-icon size="sm" name="walletConnectBrown"></wui-icon>`:null}
        </wui-flex>
      </button>
    `}imageTemplate(){return!this.visible&&!this.imageSrc||this.imageLoading?this.shimmerTemplate():l`
      <wui-wallet-image
        size="md"
        imageSrc=${d(this.imageSrc)}
        name=${this.wallet?.name}
        .installed=${this.wallet?.installed}
        badgeSize="sm"
      >
      </wui-wallet-image>
    `}shimmerTemplate(){return l`<wui-shimmer width="56px" height="56px" borderRadius="xs"></wui-shimmer>`}async fetchImageSrc(){this.wallet&&(this.imageSrc=R.getWalletImage(this.wallet),!this.imageSrc&&(this.imageLoading=!0,this.imageSrc=await R.fetchWalletImage(this.wallet.image_id),this.imageLoading=!1))}};ft.styles=po;zt([m()],ft.prototype,"visible",void 0);zt([m()],ft.prototype,"imageSrc",void 0);zt([m()],ft.prototype,"imageLoading",void 0);zt([c()],ft.prototype,"wallet",void 0);ft=zt([u("w3m-all-wallets-list-item")],ft);var mo=f`
  wui-grid {
    max-height: clamp(360px, 400px, 80vh);
    overflow: scroll;
    scrollbar-width: none;
    grid-auto-rows: min-content;
    grid-template-columns: repeat(auto-fill, 104px);
  }

  @media (max-width: 350px) {
    wui-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  wui-grid[data-scroll='false'] {
    overflow: hidden;
  }

  wui-grid::-webkit-scrollbar {
    display: none;
  }

  wui-loading-spinner {
    padding-top: var(--wui-spacing-l);
    padding-bottom: var(--wui-spacing-l);
    justify-content: center;
    grid-column: 1 / span 4;
  }
`;var $t=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ho="local-paginator",at=class extends p{constructor(){super(),this.unsubscribe=[],this.paginationObserver=void 0,this.loading=!y.state.wallets.length,this.wallets=y.state.wallets,this.recommended=y.state.recommended,this.featured=y.state.featured,this.filteredWallets=y.state.filteredWallets,this.unsubscribe.push(y.subscribeKey("wallets",t=>this.wallets=t),y.subscribeKey("recommended",t=>this.recommended=t),y.subscribeKey("featured",t=>this.featured=t),y.subscribeKey("filteredWallets",t=>this.filteredWallets=t))}firstUpdated(){this.initialFetch(),this.createPaginationObserver()}disconnectedCallback(){this.unsubscribe.forEach(t=>t()),this.paginationObserver?.disconnect()}render(){return l`
      <wui-grid
        data-scroll=${!this.loading}
        .padding=${["0","s","s","s"]}
        columnGap="xxs"
        rowGap="l"
        justifyContent="space-between"
      >
        ${this.loading?this.shimmerTemplate(16):this.walletsTemplate()}
        ${this.paginationLoaderTemplate()}
      </wui-grid>
    `}async initialFetch(){this.loading=!0;let t=this.shadowRoot?.querySelector("wui-grid");t&&(await y.fetchWalletsByPage({page:1}),await t.animate([{opacity:1},{opacity:0}],{duration:200,fill:"forwards",easing:"ease"}).finished,this.loading=!1,t.animate([{opacity:0},{opacity:1}],{duration:200,fill:"forwards",easing:"ease"}))}shimmerTemplate(t,o){return[...Array(t)].map(()=>l`
        <wui-card-select-loader type="wallet" id=${d(o)}></wui-card-select-loader>
      `)}walletsTemplate(){let t=this.filteredWallets?.length>0?h.uniqueBy([...this.featured,...this.recommended,...this.filteredWallets],"id"):h.uniqueBy([...this.featured,...this.recommended,...this.wallets],"id");return rt.markWalletsAsInstalled(t).map(i=>l`
        <w3m-all-wallets-list-item
          @click=${()=>this.onConnectWallet(i)}
          .wallet=${i}
        ></w3m-all-wallets-list-item>
      `)}paginationLoaderTemplate(){let{wallets:t,recommended:o,featured:i,count:r}=y.state,e=window.innerWidth<352?3:4,n=t.length+o.length,v=Math.ceil(n/e)*e-n+e;return v-=t.length?i.length%e:0,r===0&&i.length>0?null:r===0||[...i,...t,...o].length<r?this.shimmerTemplate(v,ho):null}createPaginationObserver(){let t=this.shadowRoot?.querySelector(`#${ho}`);t&&(this.paginationObserver=new IntersectionObserver(([o])=>{if(o?.isIntersecting&&!this.loading){let{page:i,count:r,wallets:e}=y.state;e.length<r&&y.fetchWalletsByPage({page:i+1})}}),this.paginationObserver.observe(t))}onConnectWallet(t){w.selectWalletConnector(t)}};at.styles=mo;$t([m()],at.prototype,"loading",void 0);$t([m()],at.prototype,"wallets",void 0);$t([m()],at.prototype,"recommended",void 0);$t([m()],at.prototype,"featured",void 0);$t([m()],at.prototype,"filteredWallets",void 0);at=$t([u("w3m-all-wallets-list")],at);var fo=f`
  wui-grid,
  wui-loading-spinner,
  wui-flex {
    height: 360px;
  }

  wui-grid {
    overflow: scroll;
    scrollbar-width: none;
    grid-auto-rows: min-content;
    grid-template-columns: repeat(auto-fill, 104px);
  }

  wui-grid[data-scroll='false'] {
    overflow: hidden;
  }

  wui-grid::-webkit-scrollbar {
    display: none;
  }

  wui-loading-spinner {
    justify-content: center;
    align-items: center;
  }

  @media (max-width: 350px) {
    wui-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }
`;var re=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},Wt=class extends p{constructor(){super(...arguments),this.prevQuery="",this.prevBadge=void 0,this.loading=!0,this.query=""}render(){return this.onSearch(),this.loading?l`<wui-loading-spinner color="accent-100"></wui-loading-spinner>`:this.walletsTemplate()}async onSearch(){(this.query.trim()!==this.prevQuery.trim()||this.badge!==this.prevBadge)&&(this.prevQuery=this.query,this.prevBadge=this.badge,this.loading=!0,await y.searchWallet({search:this.query,badge:this.badge}),this.loading=!1)}walletsTemplate(){let{search:t}=y.state,o=rt.markWalletsAsInstalled(t);return t.length?l`
      <wui-grid
        data-testid="wallet-list"
        .padding=${["0","s","s","s"]}
        rowGap="l"
        columnGap="xs"
        justifyContent="space-between"
      >
        ${o.map(i=>l`
            <w3m-all-wallets-list-item
              @click=${()=>this.onConnectWallet(i)}
              .wallet=${i}
              data-testid="wallet-search-item-${i.id}"
            ></w3m-all-wallets-list-item>
          `)}
      </wui-grid>
    `:l`
        <wui-flex
          data-testid="no-wallet-found"
          justifyContent="center"
          alignItems="center"
          gap="s"
          flexDirection="column"
        >
          <wui-icon-box
            size="lg"
            iconColor="fg-200"
            backgroundColor="fg-300"
            icon="wallet"
            background="transparent"
          ></wui-icon-box>
          <wui-text data-testid="no-wallet-found-text" color="fg-200" variant="paragraph-500">
            No Wallet found
          </wui-text>
        </wui-flex>
      `}onConnectWallet(t){w.selectWalletConnector(t)}};Wt.styles=fo;re([m()],Wt.prototype,"loading",void 0);re([c()],Wt.prototype,"query",void 0);re([c()],Wt.prototype,"badge",void 0);Wt=re([u("w3m-all-wallets-search")],Wt);var xe=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},ne=class extends p{constructor(){super(...arguments),this.search="",this.onDebouncedSearch=h.debounce(t=>{this.search=t})}render(){let t=this.search.length>=2;return l`
      <wui-flex .padding=${["0","s","s","s"]} gap="xs">
        <wui-search-bar @inputChange=${this.onInputChange.bind(this)}></wui-search-bar>
        <wui-certified-switch
          ?checked=${this.badge}
          @click=${this.onClick.bind(this)}
          data-testid="wui-certified-switch"
        ></wui-certified-switch>
        ${this.qrButtonTemplate()}
      </wui-flex>
      ${t||this.badge?l`<w3m-all-wallets-search
            query=${this.search}
            badge=${d(this.badge)}
          ></w3m-all-wallets-search>`:l`<w3m-all-wallets-list badge=${d(this.badge)}></w3m-all-wallets-list>`}
    `}onInputChange(t){this.onDebouncedSearch(t.detail)}onClick(){if(this.badge==="certified"){this.badge=void 0;return}this.badge="certified",lt.showSvg("Only WalletConnect certified",{icon:"walletConnectBrown",iconColor:"accent-100"})}qrButtonTemplate(){return h.isMobile()?l`
        <wui-icon-box
          size="lg"
          iconSize="xl"
          iconColor="accent-100"
          backgroundColor="accent-100"
          icon="qrCode"
          background="transparent"
          border
          borderColor="wui-accent-glass-010"
          @click=${this.onWalletConnectQr.bind(this)}
        ></wui-icon-box>
      `:null}onWalletConnectQr(){x.push("ConnectingWalletConnect")}};xe([m()],ne.prototype,"search",void 0);xe([m()],ne.prototype,"badge",void 0);ne=xe([u("w3m-all-wallets-view")],ne);var wo=f`
  button {
    column-gap: var(--wui-spacing-s);
    padding: 11px 18px 11px var(--wui-spacing-s);
    width: 100%;
    background-color: var(--wui-color-gray-glass-002);
    border-radius: var(--wui-border-radius-xs);
    color: var(--wui-color-fg-250);
    transition:
      color var(--wui-ease-out-power-1) var(--wui-duration-md),
      background-color var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: color, background-color;
  }

  button[data-iconvariant='square'],
  button[data-iconvariant='square-blue'] {
    padding: 6px 18px 6px 9px;
  }

  button > wui-flex {
    flex: 1;
  }

  button > wui-image {
    width: 32px;
    height: 32px;
    box-shadow: 0 0 0 2px var(--wui-color-gray-glass-005);
    border-radius: var(--wui-border-radius-3xl);
  }

  button > wui-icon {
    width: 36px;
    height: 36px;
    transition: opacity var(--wui-ease-out-power-1) var(--wui-duration-md);
    will-change: opacity;
  }

  button > wui-icon-box[data-variant='blue'] {
    box-shadow: 0 0 0 2px var(--wui-color-accent-glass-005);
  }

  button > wui-icon-box[data-variant='overlay'] {
    box-shadow: 0 0 0 2px var(--wui-color-gray-glass-005);
  }

  button > wui-icon-box[data-variant='square-blue'] {
    border-radius: var(--wui-border-radius-3xs);
    position: relative;
    border: none;
    width: 36px;
    height: 36px;
  }

  button > wui-icon-box[data-variant='square-blue']::after {
    content: '';
    position: absolute;
    top: 0;
    bottom: 0;
    left: 0;
    right: 0;
    border-radius: inherit;
    border: 1px solid var(--wui-color-accent-glass-010);
    pointer-events: none;
  }

  button > wui-icon:last-child {
    width: 14px;
    height: 14px;
  }

  button:disabled {
    color: var(--wui-color-gray-glass-020);
  }

  button[data-loading='true'] > wui-icon {
    opacity: 0;
  }

  wui-loading-spinner {
    position: absolute;
    right: 18px;
    top: 50%;
    transform: translateY(-50%);
  }
`;var V=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},U=class extends p{constructor(){super(...arguments),this.tabIdx=void 0,this.variant="icon",this.disabled=!1,this.imageSrc=void 0,this.alt=void 0,this.chevron=!1,this.loading=!1}render(){return l`
      <button
        ?disabled=${this.loading?!0:!!this.disabled}
        data-loading=${this.loading}
        data-iconvariant=${d(this.iconVariant)}
        tabindex=${d(this.tabIdx)}
      >
        ${this.loadingTemplate()} ${this.visualTemplate()}
        <wui-flex gap="3xs">
          <slot></slot>
        </wui-flex>
        ${this.chevronTemplate()}
      </button>
    `}visualTemplate(){if(this.variant==="image"&&this.imageSrc)return l`<wui-image src=${this.imageSrc} alt=${this.alt??"list item"}></wui-image>`;if(this.iconVariant==="square"&&this.icon&&this.variant==="icon")return l`<wui-icon name=${this.icon}></wui-icon>`;if(this.variant==="icon"&&this.icon&&this.iconVariant){let t=["blue","square-blue"].includes(this.iconVariant)?"accent-100":"fg-200",o=this.iconVariant==="square-blue"?"mdl":"md",i=this.iconSize?this.iconSize:o;return l`
        <wui-icon-box
          data-variant=${this.iconVariant}
          icon=${this.icon}
          iconSize=${i}
          background="transparent"
          iconColor=${t}
          backgroundColor=${t}
          size=${o}
        ></wui-icon-box>
      `}return null}loadingTemplate(){return this.loading?l`<wui-loading-spinner
        data-testid="wui-list-item-loading-spinner"
        color="fg-300"
      ></wui-loading-spinner>`:l``}chevronTemplate(){return this.chevron?l`<wui-icon size="inherit" color="fg-200" name="chevronRight"></wui-icon>`:null}};U.styles=[b,C,wo];V([c()],U.prototype,"icon",void 0);V([c()],U.prototype,"iconSize",void 0);V([c()],U.prototype,"tabIdx",void 0);V([c()],U.prototype,"variant",void 0);V([c()],U.prototype,"iconVariant",void 0);V([c({type:Boolean})],U.prototype,"disabled",void 0);V([c()],U.prototype,"imageSrc",void 0);V([c()],U.prototype,"alt",void 0);V([c({type:Boolean})],U.prototype,"chevron",void 0);V([c({type:Boolean})],U.prototype,"loading",void 0);U=V([u("wui-list-item")],U);var Lo=function(a,t,o,i){var r=arguments.length,e=r<3?t:i===null?i=Object.getOwnPropertyDescriptor(t,o):i,n;if(typeof Reflect=="object"&&typeof Reflect.decorate=="function")e=Reflect.decorate(a,t,o,i);else for(var s=a.length-1;s>=0;s--)(n=a[s])&&(e=(r<3?n(e):r>3?n(t,o,e):n(t,o))||e);return r>3&&e&&Object.defineProperty(t,o,e),e},go=class extends p{constructor(){super(...arguments),this.wallet=x.state.data?.wallet}render(){if(!this.wallet)throw new Error("w3m-downloads-view");return l`
      <wui-flex gap="xs" flexDirection="column" .padding=${["s","s","l","s"]}>
        ${this.chromeTemplate()} ${this.iosTemplate()} ${this.androidTemplate()}
        ${this.homepageTemplate()}
      </wui-flex>
    `}chromeTemplate(){return this.wallet?.chrome_store?l`<wui-list-item
      variant="icon"
      icon="chromeStore"
      iconVariant="square"
      @click=${this.onChromeStore.bind(this)}
      chevron
    >
      <wui-text variant="paragraph-500" color="fg-100">Chrome Extension</wui-text>
    </wui-list-item>`:null}iosTemplate(){return this.wallet?.app_store?l`<wui-list-item
      variant="icon"
      icon="appStore"
      iconVariant="square"
      @click=${this.onAppStore.bind(this)}
      chevron
    >
      <wui-text variant="paragraph-500" color="fg-100">iOS App</wui-text>
    </wui-list-item>`:null}androidTemplate(){return this.wallet?.play_store?l`<wui-list-item
      variant="icon"
      icon="playStore"
      iconVariant="square"
      @click=${this.onPlayStore.bind(this)}
      chevron
    >
      <wui-text variant="paragraph-500" color="fg-100">Android App</wui-text>
    </wui-list-item>`:null}homepageTemplate(){return this.wallet?.homepage?l`
      <wui-list-item
        variant="icon"
        icon="browser"
        iconVariant="square-blue"
        @click=${this.onHomePage.bind(this)}
        chevron
      >
        <wui-text variant="paragraph-500" color="fg-100">Website</wui-text>
      </wui-list-item>
    `:null}onChromeStore(){this.wallet?.chrome_store&&h.openHref(this.wallet.chrome_store,"_blank")}onAppStore(){this.wallet?.app_store&&h.openHref(this.wallet.app_store,"_blank")}onPlayStore(){this.wallet?.play_store&&h.openHref(this.wallet.play_store,"_blank")}onHomePage(){this.wallet?.homepage&&h.openHref(this.wallet.homepage,"_blank")}};go=Lo([u("w3m-downloads-view")],go);export{ne as W3mAllWalletsView,be as W3mConnectingWcBasicView,go as W3mDownloadsView};
