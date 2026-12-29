import{D as e,S as o,g as s,i,m as a}from"./localize-BiMBpyMd.js";import{c,l,n,r,t,v as u}from"./register-dashboard-card-_2LFu7cD.js";t({tag:c,editorTag:l,card:class extends n{static editorTag=l;get cardType(){return`custom:${c}`}get sourceCommand(){return`unifi_insights/protect/sources`}get subscribeCommand(){return`unifi_insights/protect/subscribe`}get defaultTitle(){return`Protect Status`}get headerIcon(){return e}get includeSiteInSubscribeMessage(){return!1}getBinding(){let e=this.config.entry_id;if(e)return{entry_id:e,site_id:this.config.site_id??`*`};if(this.sources.length===1)return{entry_id:this.sources[0].entry_id,site_id:this.config.site_id??`*`}}renderHeaderBadge(){if(!this.snapshot)return a;let e=Array.isArray(this.snapshot.devices)?this.snapshot.devices:[];if(this.snapshot.status===`degraded`&&e.length===0)return a;let o=e.filter(e=>e.connected===!1).length,i=e.length-o;return s`
      <span
        class="chip ${o>0||this.snapshot.status===`degraded`?`warning`:`ok`}"
      >
        <span class="status-dot"></span>
        ${i}/${e.length} Online
      </span>
    `}renderContent(){let c=this.snapshot;if(!c)return s`<div class="state">No Protect data</div>`;let l=Array.isArray(c.devices)?c.devices:[];if(c.status===`degraded`&&l.length===0)return a;let n=l.filter(e=>e.connected===!1).length,r=l.length-n;return s`
      <div class="kpi-grid">
        <div class="kpi-tile">
          <div class="kpi-top">
            <span>Devices</span>
            ${i(e)}
          </div>
          <div class="kpi-value">${l.length}</div>
          <div class="kpi-sub">${r} active</div>
        </div>
        <div class="kpi-tile">
          <div class="kpi-top">
            <span>Offline</span>
            ${i(o)}
          </div>
          <div class="kpi-value">${n}</div>
          <div class="kpi-sub">
            ${n===0&&c.status!==`degraded`?`All connected`:`Needs attention`}
          </div>
        </div>
      </div>

      <div class="list">
        ${l.slice(0,6).map(e=>{let o=typeof e.camera_entity_id==`string`?e.camera_entity_id:void 0,c=String(e.name??`Device`),l=String(e.kind??`device`),n=e.connected!==!1,r=n?`online`:`offline`,t=`${c} · ${l}`;return s`
            <div class="item-card">
              <div class="item-icon ${r}">
                ${i(u(l))}
              </div>
              <div class="item-body">
                <div class="item-top">
                  ${o?s`<button
                        type="button"
                        class="link item-name"
                        @click=${()=>this.openMoreInfo(o)}
                      >
                        ${t}
                      </button>`:s`<span class="item-name"> ${t} </span>`}
                  <span class="chip ${r}">
                    <span class="status-dot"></span>
                    ${r}
                  </span>
                </div>
                ${e.is_recording||e.motion_active?s`<div class="item-meta">
                      ${e.is_recording&&n?s`<span>● Recording</span>`:a}
                      ${e.motion_active?s`<span>· Motion detected</span>`:a}
                    </div>`:a}
              </div>
            </div>
          `})}
      </div>
    `}},editor:class extends r{constructor(){super(c,`unifi_insights/protect/sources`)}},name:`UniFi Protect Status`,description:`Live UniFi Protect camera, doorbell, chime, and NVR status summary.`});