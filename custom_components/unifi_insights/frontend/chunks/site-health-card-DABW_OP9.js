import{$ as e,J as t,L as n,P as r,Y as i,g as a,i as o,m as s,pt as c,q as l}from"./localize-DJlxY-Fn.js";import{_ as u,d,n as f,r as p,t as m,u as h}from"./register-dashboard-card-9ZsCGkbG.js";m({tag:h,editorTag:d,card:class extends f{static editorTag=d;get cardType(){return`custom:${h}`}get sourceCommand(){return c}get subscribeCommand(){return`unifi_insights/site_health/subscribe`}get defaultTitle(){return`Site Health`}get headerIcon(){return i}get headerAccent(){let e=String(this.snapshot?.health?.level??`unknown`);return e===`critical`?`var(--uit-offline)`:e===`degraded`?`var(--uit-warning)`:e===`healthy`?`var(--uit-online)`:`var(--uit-unknown)`}renderHeaderBadge(){if(!this.snapshot)return s;let e=this.snapshot.health??{},t=String(e.level??`unknown`);return a`<span class="chip ${t}">
      <span class="status-dot"></span>
      <span>${t}</span>
    </span>`}renderOptionalOffline(e){let t=e.optional_offline_count??0;if(t<=0)return s;let n=e.optional_offline_devices??[],r=n.map(e=>e.name).join(`, `),i=t-n.length;return a`<div class="kpi-tile optional">
      <div class="kpi-top">
        <span>Optional offline</span>
        ${o(l)}
      </div>
      <div class="kpi-value">${t}</div>
      <div class="kpi-sub">${r}${i>0?` and ${i} more`:``}</div>
    </div>`}renderContent(){let i=this.snapshot;if(!i)return a`<div class="state">Choose site.</div>`;let c=i.gateway??{},l=i.clients??{},d=i.devices??{},f=String(i.health?.level??`unknown`),p=String(c.internet??`unknown`),m=Number(l.total??0),h=Number(l.wired??0),g=Number(l.wireless??0),_=m>0?Math.round(g/m*100):50,v=0,y=0;for(let e of Object.values(d))if(e&&typeof e==`object`){let t=Number(e.online??0),n=Number(e.offline??0),r=Number(e.unknown??0);v+=t,y+=t+n+r}let b=typeof c.name==`string`&&c.name?c.name:`UniFi Gateway`,x=u(c.uptime_s);return a`
      <div class="hero-banner">
        <div class="hero-left">
          ${o(t)}
          <div>
            <div class="hero-title">${b}</div>
            <div class="hero-meta">
              Status: ${f}${x?` · Uptime ${x}`:``}
            </div>
          </div>
        </div>
        <span class="chip ${p===`online`?`ok`:`warning`}">
          <span class="status-dot"></span>
          ${p}
        </span>
      </div>

      <div class="kpi-grid">
        <div class="kpi-tile">
          <div class="kpi-top">
            <span>Internet</span>
            ${o(n)}
          </div>
          <div class="kpi-value">${p}</div>
          <div class="kpi-sub">WAN Health · ${f}</div>
        </div>

        <div class="kpi-tile">
          <div class="kpi-top">
            <span>Clients</span>
            ${o(e)}
          </div>
          <div class="kpi-value">${m}</div>
          <div class="bar-track" aria-hidden="true">
            <div class="bar-fill" style=${`width: ${_}%`}></div>
          </div>
          <div class="kpi-sub">
            ${g||h?`${g} Wi-Fi · ${h} Wired`:`Connected clients`}
          </div>
        </div>

        ${y>0?a`<div class="kpi-tile">
              <div class="kpi-top">
                <span>Devices</span>
                ${o(r)}
              </div>
              <div class="kpi-value">${v}/${y}</div>
              <div class="kpi-sub">Infrastructure online</div>
            </div>`:s}
        ${this.renderOptionalOffline(i)}
      </div>
    `}},editor:class extends p{constructor(){super(h,c)}},name:`UniFi Site Health`,description:`Compact site health summary with WAN, gateway, device, and client status.`});