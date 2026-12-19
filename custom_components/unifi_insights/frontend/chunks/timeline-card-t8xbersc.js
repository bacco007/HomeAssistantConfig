import{E as e,K as t,O as n,Q as r,T as i,W as a,g as o,i as s,m as c,pt as l,t as u,x as d,y as f,z as p}from"./localize-DJlxY-Fn.js";import{f as m,g as h,n as g,p as _,r as v,t as y}from"./register-dashboard-card-9ZsCGkbG.js";function b(n,r){let o=String(n.kind??`event`),s=o===`smartDetect`||o===`smartDetectZone`,c=s&&Array.isArray(n.smart_detect_types)?n.smart_detect_types.filter(e=>typeof e==`string`&&e.trim()).map(e=>e.trim()):[],l=c.length>0?c:[s?`motion`:o];return[...new Set(l.map(e=>e===`vehicle`?`car`:e))].map(n=>{switch(n){case`person`:return{label:r(`timeline.person`),icon:d};case`animal`:return{label:r(`timeline.animal`),icon:t};case`car`:return{label:r(`timeline.car`),icon:e};case`motion`:return{label:r(`timeline.motion`),icon:a};case`ring`:return{label:r(`timeline.doorbell`),icon:i};default:return{label:s&&c.length>0?r(`timeline.unknown_object`,{value:n}):n,icon:s&&c.length>0?p:a}}})}var x=class extends g{static editorTag=_;static styles=[...g.styles,f`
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
    `];get cardType(){return`custom:${m}`}get sourceCommand(){return l}get subscribeCommand(){return`unifi_insights/timeline/subscribe`}get defaultTitle(){return`Event Timeline`}get headerIcon(){return r}renderHeaderBadge(){if(!this.snapshot)return c;let e=Array.isArray(this.snapshot.items)?this.snapshot.items:[];return o`<span class="chip ${e.length>0?`warning`:`ok`}">
      ${e.length} Events
    </span>`}renderContent(){let e=this.snapshot;if(!e)return o`<div class="state">No events</div>`;let t=Array.isArray(e.items)?e.items:[];return t.length===0?e.status===`ok`?o`
        <div class="empty-hero">
          <div class="icon-badge">${s(n)}</div>
          <div class="empty-title">All Quiet · 0 Events</div>
          <div class="empty-sub">
            No security or motion detections in the recent window.
          </div>
        </div>
      `:o`<div class="state">
          ${u(this.hass?.language)(`dashboard.no_events`)}
        </div>`:o`
      <div class="list" tabindex="0" role="region" aria-label="Recent events">
        ${t.slice(0,6).map(e=>{let t=e.source??{},n=b(e,u(this.hass?.language)),r=String(e.severity??`info`),i=h(e.timestamp);return o`
            <div class="item-card">
              <div
                class="item-icon ${r===`warning`?`offline`:`online`}"
              >
                ${s(n[0].icon)}
              </div>
              <div class="item-body">
                <div class="item-top">
                  <span class="item-name">
                    ${String(t.name??`Src`)}
                  </span>
                  <span class="event-labels"
                    >${n.map(({label:e,icon:t})=>o`
                        <span
                          class="chip ${r===`warning`?`warning`:`ok`}"
                        >
                          ${s(t)} ${e}
                        </span>
                      `)}</span
                  >
                </div>
                ${i?o`<div class="item-meta">
                      <span>${i}</span>
                    </div>`:c}
              </div>
            </div>
          `})}
      </div>
    `}};y({tag:m,editorTag:_,card:x,editor:class extends v{constructor(){super(m,l)}},name:`UniFi Event Timeline`,description:`Recent UniFi Protect security and device activity timeline.`});