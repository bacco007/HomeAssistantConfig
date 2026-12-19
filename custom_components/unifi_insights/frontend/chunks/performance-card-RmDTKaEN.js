import{g as e,i as t,j as n,m as r,pt as i}from"./localize-DJlxY-Fn.js";import{n as a,o,r as s,s as c,t as l,v as u,y as d}from"./register-dashboard-card-9ZsCGkbG.js";l({tag:o,editorTag:c,card:class extends a{static editorTag=c;get cardType(){return`custom:${o}`}get sourceCommand(){return i}get subscribeCommand(){return`unifi_insights/performance/subscribe`}get defaultTitle(){return`Device Performance`}get headerIcon(){return n}renderHeaderBadge(){let t=Array.isArray(this.snapshot?.devices)?this.snapshot.devices:[];return this.snapshot?e`<span
      class="chip ${this.snapshot.status===`partial`?`partial`:``}"
      >${t.length} Devices</span
    >`:r}renderContent(){let n=this.snapshot;if(!n)return e`<div class="state">No devices</div>`;let i=Array.isArray(n.devices)?n.devices:[],a=i.map(e=>e.cpu_pct).filter(e=>typeof e==`number`&&Number.isFinite(e)&&e>=0),o=i.map(e=>e.memory_pct).filter(e=>typeof e==`number`&&Number.isFinite(e)&&e>=0),s=a.length>0?Math.round(a.reduce((e,t)=>e+t,0)/a.length):void 0,c=o.length>0?Math.round(o.reduce((e,t)=>e+t,0)/o.length):void 0;return e`
      <div class="ring-strip">
        <div class="ring-card">
          <div
            class="ring-gauge"
            style=${`--pct: ${s??0}; --ring-color: var(--uit-${s===void 0?`unknown`:d(s)===`ok`?`online`:d(s)===`warning`?`warning`:`offline`})`}
          >
            <span>${s===void 0?`--`:`${s}%`}</span>
          </div>
          <div>
            <div class="kpi-top">Avg CPU</div>
            <div class="kpi-sub">${i.length} Devices</div>
          </div>
        </div>
        <div class="ring-card">
          <div
            class="ring-gauge"
            style=${`--pct: ${c??0}; --ring-color: var(--primary-color)`}
          >
            <span>${c===void 0?`--`:`${c}%`}</span>
          </div>
          <div>
            <div class="kpi-top">Avg Memory</div>
            <div class="kpi-sub">System Load</div>
          </div>
        </div>
      </div>

      <div
        class="list"
        tabindex="0"
        role="region"
        aria-label="Device performance"
      >
        ${i.slice(0,6).map(n=>{let i=String(n.name??`Device`),a=String(n.kind??`other`),o=Number(n.cpu_pct),s=n.cpu_pct==null||!Number.isFinite(o)?null:Math.min(100,Math.max(0,Math.round(o))),c=n.memory_pct==null?null:Math.round(Number(n.memory_pct)),l=s==null?`ok`:d(s),f=typeof n.clients==`number`?`${n.clients} clients`:void 0;return e`
            <div class="item-card">
              <div class="item-icon">${t(u(a))}</div>
              <div class="item-body">
                <div class="item-top">
                  <span class="item-name">${i}</span>
                  <span class="item-value">
                    ${s==null?`--`:`${s}%`}
                  </span>
                </div>
                <div class="bar-track" aria-hidden="true">
                  <div
                    class="bar-fill ${l}"
                    style=${`width: ${s??0}%`}
                  ></div>
                </div>
                ${c!=null||f?e`<div class="item-meta">
                      ${c==null?r:e`<span>RAM ${c}%</span>`}
                      ${f?e`<span>· ${f}</span>`:r}
                    </div>`:r}
              </div>
            </div>
          `})}
      </div>
    `}},editor:class extends s{constructor(){super(o,i)}},name:`UniFi Device Performance`,description:`Infrastructure CPU, memory, PoE, client load, and throughput summary.`});