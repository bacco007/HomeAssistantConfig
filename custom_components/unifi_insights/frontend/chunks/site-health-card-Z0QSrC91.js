import{$ as e,J as s,L as f,P as p,Y as o,g,i,m,pt as c,q as l}from"./localize-BiMBpyMd.js";import{_,d,n,r,t,u}from"./register-dashboard-card-_2LFu7cD.js";t({tag:u,editorTag:d,card:class extends n{static editorTag=d;get cardType(){return`custom:${u}`}get sourceCommand(){return c}get subscribeCommand(){return`unifi_insights/site_health/subscribe`}get defaultTitle(){return`Site Health`}get headerIcon(){return o}get headerAccent(){let e=String(this.snapshot?.health?.level??`unknown`);return e===`critical`?`var(--uit-offline)`:e===`degraded`?`var(--uit-warning)`:e===`healthy`?`var(--uit-online)`:`var(--uit-unknown)`}renderHeaderBadge(){if(!this.snapshot)return m;let e=this.snapshot.health??{},s=String(e.level??`unknown`);return g`<span class="chip ${s}">
      <span class="status-dot"></span>
      <span>${s}</span>
    </span>`}renderOptionalOffline(e){let s=e.optional_offline_count??0;if(s<=0)return m;let f=e.optional_offline_devices??[],p=f.map(e=>e.name).join(`, `),o=s-f.length;return g`<div class="kpi-tile optional">
      <div class="kpi-top">
        <span>Optional offline</span>
        ${i(l)}
      </div>
      <div class="kpi-value">${s}</div>
      <div class="kpi-sub">${p}${o>0?` and ${o} more`:``}</div>
    </div>`}renderContent(){let o=this.snapshot;if(!o)return g`<div class="state">Choose site.</div>`;let c=o.gateway??{},l=o.clients??{},d=o.devices??{},n=String(o.health?.level??`unknown`),r=String(c.internet??`unknown`),t=Number(l.total??0),u=Number(l.wired??0),a=Number(l.wireless??0),h=t>0?Math.round(a/t*100):50,v=0,y=0;for(let e of Object.values(d))if(e&&typeof e==`object`){let s=Number(e.online??0),f=Number(e.offline??0),p=Number(e.unknown??0);v+=s,y+=s+f+p}let b=typeof c.name==`string`&&c.name?c.name:`UniFi Gateway`,x=_(c.uptime_s);return g`
      <div class="hero-banner">
        <div class="hero-left">
          ${i(s)}
          <div>
            <div class="hero-title">${b}</div>
            <div class="hero-meta">
              Status: ${n}${x?` · Uptime ${x}`:``}
            </div>
          </div>
        </div>
        <span class="chip ${r===`online`?`ok`:`warning`}">
          <span class="status-dot"></span>
          ${r}
        </span>
      </div>

      <div class="kpi-grid">
        <div class="kpi-tile">
          <div class="kpi-top">
            <span>Internet</span>
            ${i(f)}
          </div>
          <div class="kpi-value">${r}</div>
          <div class="kpi-sub">WAN Health · ${n}</div>
        </div>

        <div class="kpi-tile">
          <div class="kpi-top">
            <span>Clients</span>
            ${i(e)}
          </div>
          <div class="kpi-value">${t}</div>
          <div class="bar-track" aria-hidden="true">
            <div class="bar-fill" style=${`width: ${h}%`}></div>
          </div>
          <div class="kpi-sub">
            ${a||u?`${a} Wi-Fi · ${u} Wired`:`Connected clients`}
          </div>
        </div>

        ${y>0?g`<div class="kpi-tile">
              <div class="kpi-top">
                <span>Devices</span>
                ${i(p)}
              </div>
              <div class="kpi-value">${v}/${y}</div>
              <div class="kpi-sub">Infrastructure online</div>
            </div>`:m}
        ${this.renderOptionalOffline(o)}
      </div>
    `}},editor:class extends r{constructor(){super(u,c)}},name:`UniFi Site Health`,description:`Compact site health summary with WAN, gateway, device, and client status.`});