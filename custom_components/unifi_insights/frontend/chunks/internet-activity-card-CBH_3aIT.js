import{C,L as c,X as f,g,i,m,pt as o,w}from"./localize-BiMBpyMd.js";import{a,h,i as u,m as d,n,r,t}from"./register-dashboard-card-_2LFu7cD.js";var l=class extends n{static editorTag=a;static properties={...n.properties,selectedWindow:{state:!0}};constructor(){super(),this.selectedWindow=`1d`}get cardType(){return`custom:${u}`}get sourceCommand(){return o}get subscribeCommand(){return`unifi_insights/internet_activity/subscribe`}get defaultTitle(){return`Internet Activity`}get headerIcon(){return f}resolveActiveWindow(C){let c=[`1h`,`1d`,`1w`,`1m`].filter(c=>c in C);return{keys:c,activeWindow:this.selectedWindow in C?this.selectedWindow:c[0]??`1d`}}renderHeaderBadge(){let C=this.snapshot?.windows??{},{keys:c,activeWindow:f}=this.resolveActiveWindow(C);return c.length<=1?m:g`
      <div class="pill-tabs" role="group" aria-label="Time window">
        ${c.map(C=>g`
            <button
              type="button"
              class="pill-tab"
              aria-pressed=${String(f===C)}
              @click=${()=>{this.selectedWindow=C}}
            >
              ${C}
            </button>
          `)}
      </div>
    `}renderContent(){let f=this.snapshot;if(!f)return g`<div class="state">No data</div>`;let o=f.windows??{},{activeWindow:a}=this.resolveActiveWindow(o),u=o[a]??o[`1d`]??o[`1h`]??{},n=C=>typeof C==`number`&&Number.isFinite(C)&&C>=0?C:void 0,r=n(u.download_bytes),t=n(u.upload_bytes),l=r!==void 0&&t!==void 0?r+t:void 0,p=C=>C===void 0?`--`:`${Math.round(C/1e6)} MB`,_=C=>C===void 0?`--`:h(C),v=p(r),y=p(t),b=p(l),x=l!==void 0&&r!==void 0?l>0?Math.round(r/l*100):0:void 0,S=l!==void 0&&t!==void 0?l>0?100-(x??0):0:void 0,e=f.throughput??{},s=d(e.rx_bps),T=d(e.tx_bps),E=f.entity_ids??{},D=E[`download_${a}`],O=E[`upload_${a}`];return g`
      ${s||T?g`<div class="hero-banner">
            <div class="hero-left">
              ${i(c)}
              <div>
                <div class="hero-title">
                  ${s&&T?`Live Throughput`:`Throughput`}
                </div>
                <div class="hero-meta">
                  ↓ ${s??`--`} · ↑ ${T??`--`}
                </div>
              </div>
            </div>
            ${s&&T?g`<span class="chip ok">
                  <span class="status-dot"></span>Live
                </span>`:m}
          </div>`:m}

      <div class="kpi-grid">
        <button
          type="button"
          class="kpi-tile ${D?`clickable`:``}"
          ?disabled=${!D}
          @click=${D?()=>this.openMoreInfo(D):m}
        >
          <div class="kpi-top">
            <span>Download</span>
            ${i(C)}
          </div>
          <div class="kpi-value">${_(r)}</div>
          <div class="kpi-sub">
            ${v} · ${x===void 0?`--`:`${x}%`}
          </div>
        </button>

        <button
          type="button"
          class="kpi-tile ${O?`clickable`:``}"
          ?disabled=${!O}
          @click=${O?()=>this.openMoreInfo(O):m}
        >
          <div class="kpi-top">
            <span>Upload</span>
            ${i(w)}
          </div>
          <div class="kpi-value">${_(t)}</div>
          <div class="kpi-sub">
            ${y} · ${S===void 0?`--`:`${S}%`}
          </div>
        </button>
      </div>

      <div class="kpi-tile">
        <div class="item-top">
          <span class="kpi-top">Total Traffic (${a})</span>
          <span class="item-value"> ${_(l)} (${b}) </span>
        </div>
        <div class="bar-track" aria-hidden="true">
          <div class="bar-fill" style=${`width: ${x??0}%`}></div>
          <div
            class="bar-fill secondary"
            style=${`width: ${S??0}%`}
          ></div>
        </div>
      </div>
    `}};t({tag:u,editorTag:a,card:l,editor:class extends r{constructor(){super(u,o)}},name:`UniFi Internet Activity`,description:`Historical WAN download/upload activity and live gateway throughput.`});