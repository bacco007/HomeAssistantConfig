import{g as e,i,j as a,m as c,pt as l}from"./localize-BiMBpyMd.js";import{n,o,r,s,t,v as u,y as d}from"./register-dashboard-card-_2LFu7cD.js";t({tag:o,editorTag:s,card:class extends n{static editorTag=s;get cardType(){return`custom:${o}`}get sourceCommand(){return l}get subscribeCommand(){return`unifi_insights/performance/subscribe`}get defaultTitle(){return`Device Performance`}get headerIcon(){return a}renderHeaderBadge(){let i=Array.isArray(this.snapshot?.devices)?this.snapshot.devices:[];return this.snapshot?e`<span
      class="chip ${this.snapshot.status===`partial`?`partial`:``}"
      >${i.length} Devices</span
    >`:c}renderContent(){let a=this.snapshot;if(!a)return e`<div class="state">No devices</div>`;let l=Array.isArray(a.devices)?a.devices:[],n=l.map(e=>e.cpu_pct).filter(e=>typeof e==`number`&&Number.isFinite(e)&&e>=0),o=l.map(e=>e.memory_pct).filter(e=>typeof e==`number`&&Number.isFinite(e)&&e>=0),r=n.length>0?Math.round(n.reduce((e,i)=>e+i,0)/n.length):void 0,s=o.length>0?Math.round(o.reduce((e,i)=>e+i,0)/o.length):void 0;return e`
      <div class="ring-strip">
        <div class="ring-card">
          <div
            class="ring-gauge"
            style=${`--pct: ${r??0}; --ring-color: var(--uit-${r===void 0?`unknown`:d(r)===`ok`?`online`:d(r)===`warning`?`warning`:`offline`})`}
          >
            <span>${r===void 0?`--`:`${r}%`}</span>
          </div>
          <div>
            <div class="kpi-top">Avg CPU</div>
            <div class="kpi-sub">${l.length} Devices</div>
          </div>
        </div>
        <div class="ring-card">
          <div
            class="ring-gauge"
            style=${`--pct: ${s??0}; --ring-color: var(--primary-color)`}
          >
            <span>${s===void 0?`--`:`${s}%`}</span>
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
        ${l.slice(0,6).map(a=>{let l=String(a.name??`Device`),n=String(a.kind??`other`),o=Number(a.cpu_pct),r=a.cpu_pct==null||!Number.isFinite(o)?null:Math.min(100,Math.max(0,Math.round(o))),s=a.memory_pct==null?null:Math.round(Number(a.memory_pct)),t=r==null?`ok`:d(r),f=typeof a.clients==`number`?`${a.clients} clients`:void 0;return e`
            <div class="item-card">
              <div class="item-icon">${i(u(n))}</div>
              <div class="item-body">
                <div class="item-top">
                  <span class="item-name">${l}</span>
                  <span class="item-value">
                    ${r==null?`--`:`${r}%`}
                  </span>
                </div>
                <div class="bar-track" aria-hidden="true">
                  <div
                    class="bar-fill ${t}"
                    style=${`width: ${r??0}%`}
                  ></div>
                </div>
                ${s!=null||f?e`<div class="item-meta">
                      ${s==null?c:e`<span>RAM ${s}%</span>`}
                      ${f?e`<span>· ${f}</span>`:c}
                    </div>`:c}
              </div>
            </div>
          `})}
      </div>
    `}},editor:class extends r{constructor(){super(o,l)}},name:`UniFi Device Performance`,description:`Infrastructure CPU, memory, PoE, client load, and throughput summary.`});