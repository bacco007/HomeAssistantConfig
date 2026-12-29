import{E as e,K as u,O as o,Q as v,T as s,W as a,g,i,m,pt as l,t,x as d,y,z as _}from"./localize-BiMBpyMd.js";import{f,g as h,n,p,r,t as c}from"./register-dashboard-card-_2LFu7cD.js";var b=class extends n{static editorTag=p;static styles=[...n.styles,y`
      .event-labels {
        display: flex;
        flex-wrap: wrap;
        gap: var(--ha-space-2, 6px);
        min-width: 0;
      }
      .event-labels .chip {
        white-space: normal;
        overflow-wrap: anywhere;
        min-width: 0;
      }
    `];get cardType(){return`custom:${f}`}get sourceCommand(){return l}get subscribeCommand(){return`unifi_insights/timeline/subscribe`}get defaultTitle(){return`Event Timeline`}get headerIcon(){return v}renderHeaderBadge(){if(!this.snapshot)return m;let e=Array.isArray(this.snapshot.items)?this.snapshot.items:[];return g`<span class="chip ${e.length>0?`warning`:`ok`}">
      ${e.length} Events
    </span>`}renderContent(){let v=this.snapshot;if(!v)return g`<div class="state">No events</div>`;let l=Array.isArray(v.items)?v.items:[];return l.length===0?v.status===`ok`?g`
        <div class="empty-hero">
          <div class="icon-badge">${i(o)}</div>
          <div class="empty-title">All Quiet · 0 Events</div>
          <div class="empty-sub">
            No security or motion detections in the recent window.
          </div>
        </div>
      `:g`<div class="state">
          ${t(this.hass?.language)(`dashboard.no_events`)}
        </div>`:g`
      <div class="list" tabindex="0" role="region" aria-label="Recent events">
        ${l.slice(0,6).map(o=>{let v=o.source??{},l=function(o,v){let g=String(o.kind??`event`),i=g===`smartDetect`||g===`smartDetectZone`,m=i&&Array.isArray(o.smart_detect_types)?o.smart_detect_types.filter(e=>typeof e==`string`&&e.trim()).map(e=>e.trim()):[],l=m.length>0?m:[i?`motion`:g];return[...new Set(l.map(e=>e===`vehicle`?`car`:e))].map(o=>{switch(o){case`person`:return{label:v(`timeline.person`),icon:d};case`animal`:return{label:v(`timeline.animal`),icon:u};case`car`:return{label:v(`timeline.car`),icon:e};case`motion`:return{label:v(`timeline.motion`),icon:a};case`ring`:return{label:v(`timeline.doorbell`),icon:s};default:return{label:i&&m.length>0?v(`timeline.unknown_object`,{value:o}):o,icon:i&&m.length>0?_:a}}})}(o,t(this.hass?.language)),y=String(o.severity??`info`),f=h(o.timestamp);return g`
            <div class="item-card">
              <div
                class="item-icon ${y===`warning`?`offline`:`online`}"
              >
                ${i(l[0].icon)}
              </div>
              <div class="item-body">
                <div class="item-top">
                  <span class="item-name">
                    ${String(v.name??`Src`)}
                  </span>
                  <span class="event-labels"
                    >${l.map(({label:e,icon:u})=>g`
                        <span
                          class="chip ${y===`warning`?`warning`:`ok`}"
                        >
                          ${i(u)} ${e}
                        </span>
                      `)}</span
                  >
                </div>
                ${f?g`<div class="item-meta">
                      <span>${f}</span>
                    </div>`:m}
              </div>
            </div>
          `})}
      </div>
    `}};c({tag:f,editorTag:p,card:b,editor:class extends r{constructor(){super(f,l)}},name:`UniFi Event Timeline`,description:`Recent UniFi Protect security and device activity timeline.`});