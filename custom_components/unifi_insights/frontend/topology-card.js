import{A as c,C as m,D as b,E as ee,M as i,O as a,S as o,T as s,b as e,j as l,k as u,w as d,x as f}from"./chunks/register-dashboard-card-_2LFu7cD.js";import{A as p,B as t,G as h,H as g,I as _,J as v,M,N as n,R,U,a as C,at as r,c as w,ct as te,d as ne,dt as T,et as E,f as re,ft as ie,g as D,gt as ae,ht as oe,i as O,it,k as ce,l as le,lt,m as k,n as de,nt,o as ue,ot,p as A,pt as at,r as se,rt,s as et,st,t as ct,tt,u as j,v as y,y as ut}from"./chunks/localize-BiMBpyMd.js";import"./chunks/internet-activity-card-CBH_3aIT.js";import"./chunks/performance-card-CiN1DnPH.js";import"./chunks/protect-status-card-BoJq2lHq.js";import"./chunks/site-health-card-Z0QSrC91.js";import"./chunks/timeline-card-Wh4TtlUc.js";import{a as dt,i as en,n as tn,o as nn,r as rn,t as N}from"./chunks/repeat-CYOilX1N.js";var an={status:`idle`},on=class{onChange;current=an;keyId;connection;generation=0;constructor(e){this.onChange=e}get state(){return this.current}select(e,t){let n=t&&j(e)&&!t.node_id.startsWith(`group:`)?JSON.stringify([t.entry_id,t.site_id,t.node_id]):void 0,r=e?.connection;if(n===this.keyId&&r===this.connection||(this.stop(),this.keyId=n,this.connection=r,!e||!t||n===void 0))return;let i=this.generation;this.current={status:`loading`};let a={type:ie,...t};this.fetch(e,a,i)}stop(){this.generation++,this.current=an,this.keyId=void 0,this.connection=void 0}async fetch(e,t,n){let r;try{r={status:`ready`,details:await e.callWS(t)}}catch{r=an}n===this.generation&&(this.current=r,this.onChange())}},sn=e=>typeof e==`string`&&e!==``,cn=class{last=-1/0;pending;timer;emit;intervalMs;constructor(e,t=5e3){this.emit=e,this.intervalMs=t}announce(e){let t=this.last+this.intervalMs-Date.now();t<=0&&this.timer===void 0?(this.last=Date.now(),this.emit(e)):(this.pending=e,this.timer??=setTimeout(()=>{this.timer=void 0;let e=this.pending;this.pending=void 0,e!==void 0&&(this.last=Date.now(),this.emit(e))},Math.max(t,0)))}dispose(){this.timer!==void 0&&clearTimeout(this.timer),this.timer=void 0,this.pending=void 0}},ln={[lt]:{key:`issue.site_unavailable`},[r]:{key:`issue.devices_unavailable`,action:`integration`},[st]:{key:`issue.legacy_uplink_missing`},[te]:{key:`issue.parents_unresolved`},[it]:{key:`issue.clients_truncated`},[ot]:{key:`issue.entry_unloaded`}},un={[tt]:{key:`error.entry_not_found`,action:`edit`},[rt]:{key:`error.site_not_selected`,action:`edit`},[nt]:{key:`error.entry_not_loaded`,action:`integration`}};function dn(e,t,n){let r=ln[e.code];if(!r)return{code:e.code,severity:e.severity,key:`issue.unknown`,vars:{code:e.code}};let i={code:e.code,severity:e.severity,key:r.key};return e.code===`parents_unresolved`&&(i.vars={count:t.unresolved.length}),e.code===`clients_truncated`&&t.truncation&&(i.vars={included:t.truncation.clients_included,total:t.truncation.clients_total,max:n}),r.action&&(i.action=r.action),i}var er=`group:unconnected`,tr=e=>`group:${e}`,nr={wan:0,gateway:1,switch:2,access_point:3,other:4,client:5},rr=(e,t)=>e.name.localeCompare(t.name)||e.id.localeCompare(t.id),ir=(e,t)=>nr[e.kind]-nr[t.kind]||rr(e,t);function ar(e,t){let n=e.toggledGroups.has(t);return e.clients===`expanded`?!n:n}var or=()=>({total:0,wired:0,wireless:0,offline:0});function sr(e,t){e.total++,t.connection===`wired`&&e.wired++,t.connection===`wireless`&&e.wireless++,t.state===`offline`&&e.offline++}function cr(e,t){for(let n of e.visuals.values())if(n.type===`group`&&n.members.some(e=>e.id===t))return n}var lr={wan:`kind.wan`,gateway:`kind.gateway`,switch:`kind.switch`,access_point:`kind.access_point`,client:`kind.client`,other:`kind.other`},ur={online:`state.online`,offline:`state.offline`,unknown:`state.unknown`},dr={online:`state.connected`,offline:`state.disconnected`,unknown:`state.unknown`},ei={essential:`policy.essential`,optional:`policy.optional`},ti={graph:`view.graph`,list:`view.list`},ni={wired:`medium.wired`,wireless:`medium.wireless`,unknown:`medium.unknown`},ri=e=>Number.isInteger(e)?String(e):e.toFixed(1);function ii(e){return e>=1e3?`${ri(e/1e3)}G`:`${e}M`}var ai=new Map([[`RJ45`,`RJ45`],[`SFP`,`SFP`],[`SFPPLUS`,`SFP+`],[`SFP28`,`SFP28`],[`QSFP28`,`QSFP28`]]);function oi(e,t){switch(e){case`UP`:return t(`ports.up`);case`DOWN`:return t(`ports.down`);case`LIMITED`:return t(`ports.limited`);case`UNKNOWN`:return t(`state.unknown`);default:return e}}function si(e,t){return e>=1e3?t(`ports.speed_gbps`,{speed:ri(e/1e3)}):t(`ports.speed_mbps`,{speed:e})}function ci(e,t){return e.type===`group`?e.id===`group:unconnected`?t(`group.unconnected`):e.id===`group:root`?t(`group.root`):e.counts.total===1?t(`group.client_one`):t(`group.clients`,{count:e.counts.total}):e.node.name}function li(e,t){return e&&ae(e)&&t===`offline`?`state.offline_optional`:e?.kind===`wan`?dr[t]:ur[t]}function ui(e){return li(e.type===`group`?void 0:e.node,di(e))}function di(e){return e.type===`group`?e.counts.offline===e.counts.total?`offline`:`online`:e.node.state}function ea(e){return e.type!==`group`&&ae(e.node)}function ta(e,t,n){var r;if(t.type===`group`)return`${ci(t,n)}: ${n(`group.summary`,{wireless:t.counts.wireless,offline:t.counts.offline})}`;let i=t.node,a=[n(`node.label`,{kind:n(lr[i.kind]),name:i.name,state:n(li(i,i.state)).toLocaleLowerCase()})],o=e.uplinkOwner.get(i.id);o!==void 0&&a.push(n(`node.wan_of`,{device:e.nodes.get(o).name}));let s=e.clientCounts.get(i.id)?.total??0;s>0&&a.push(s===1?n(`node.client_one`):n(`node.clients`,{count:s}));let c=e.edges.get(i.id);return c?.parent_port===void 0?i.connection&&a.push(n(ni[i.connection]).toLocaleLowerCase()):a.push(c.speed_mbps?n(`node.uplink_speed`,{port:c.parent_port,speed:(r=c.speed_mbps)>=1e3?`${ri(r/1e3)} gigabit`:`${r} megabit`}):n(`node.uplink`,{port:c.parent_port})),a.join(`, `)}var na=rn(class extends en{constructor(){super(...arguments),this.key=k}render(e,t){return this.key=e,t}update(e,[t,n]){return t!==this.key&&(tn(e),this.key=t),n}});async function ra(e,t=document.body){if(navigator.clipboard?.writeText)try{return await navigator.clipboard.writeText(e),!0}catch{}return function(e,t){let n=function(){let e=document.activeElement;for(;e?.shadowRoot?.activeElement;)e=e.shadowRoot.activeElement;return e instanceof HTMLElement?e:null}(),r=document.createElement(`textarea`);r.value=e,r.setAttribute(`readonly`,``),r.setAttribute(`aria-hidden`,`true`),r.style.cssText=`position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;pointer-events:none`,t.append(r);try{return r.focus(),r.select(),typeof document.execCommand==`function`&&document.execCommand(`copy`)}catch{return!1}finally{r.remove(),n?.focus()}}(e,t)}var ia={copy_ip:`menu.copy_ip`,copy_mac:`menu.copy_mac`,open_device:`detail.open_device`,open_entity:`menu.open_entity`},aa={copy_ip:n,copy_mac:n,open_device:h,open_entity:t},oa=0;E(`uit-node-menu`,class extends A{static properties={actions:{attribute:!1},localize:{attribute:!1},open:{state:!0}};menuId=`uit-node-menu-${++oa}`;listening=!1;tabClose;constructor(){super(),this.actions=[],this.open=!1}get trigger(){return this.renderRoot.querySelector(`button.trigger`)}get menu(){return this.renderRoot.querySelector(`[role="menu"]`)}get items(){return[...this.renderRoot.querySelectorAll(`[role="menuitem"]`)]}get focusedItem(){let e=this.renderRoot.activeElement;return e instanceof HTMLElement&&this.menu?.contains(e)?e:null}get hasContent(){return this.actions.length>0}connectedCallback(){super.connectedCallback(),this.listenOutside(this.open)}disconnectedCallback(){super.disconnectedCallback(),this.hide(!1),this.listenOutside(!1)}async show(e=`first`){if(!this.hasContent)return;clearTimeout(this.tabClose),this.open=!0,await this.updateComplete;let t=this.items,n=t[e===`first`?0:t.length-1];for(let e of t)e.tabIndex=e===n?0:-1;n?.focus()}hide(e=!0){clearTimeout(this.tabClose),this.tabClose=void 0,this.open&&(this.open=!1,e&&this.trigger?.focus())}willUpdate(){this.hasContent||(this.open=!1)}updated(e){e.has(`open`)&&this.listenOutside(this.open)}listenOutside(e){e!==this.listening&&(this.listening=e,e?document.addEventListener(`pointerdown`,this.onOutsidePress,!0):document.removeEventListener(`pointerdown`,this.onOutsidePress,!0))}onOutsidePress=e=>{e.composedPath().includes(this)||this.hide(!1)};onTriggerKeydown(e){e.key===`ArrowDown`||e.key===`ArrowUp`?(e.preventDefault(),this.show(e.key===`ArrowDown`?`first`:`last`)):e.key===`Escape`&&this.open&&(this.swallow(e),this.hide())}swallow(e){e.preventDefault(),e.stopPropagation()}onMenuKeydown(e){e.stopPropagation();let t=this.items,n=this.focusedItem?t.indexOf(this.focusedItem):-1,r;switch(e.key){case`ArrowDown`:r=(n+1)%t.length;break;case`ArrowUp`:r=n<=0?t.length-1:n-1;break;case`Home`:r=0;break;case`End`:r=t.length-1;break;case`Escape`:this.swallow(e),this.hide();return;case`Tab`:this.tabClose=setTimeout(()=>this.hide(!1),0);return;default:return}e.preventDefault();for(let e of t)e.tabIndex=e===t[r]?0:-1;t[r]?.focus()}choose(e){this.hide(),w(this,`uit-action`,{action:e})}render(){let{localize:e}=this;if(!e||!this.hasContent)return k;let t=e(`menu.label`);return D`<button
        class="trigger"
        type="button"
        aria-haspopup="menu"
        aria-expanded=${String(this.open)}
        aria-controls=${this.menuId}
        aria-label=${t}
        title=${t}
        @click=${e=>{e.stopPropagation(),this.open?this.hide():this.show()}}
        @keydown=${e=>this.onTriggerKeydown(e)}
      >
        ${O(_)}<span>${t}</span>
      </button>
      ${this.open?D`<div
            id=${this.menuId}
            class="menu"
            role="menu"
            aria-label=${t}
            @click=${e=>e.stopPropagation()}
            @pointerdown=${e=>e.stopPropagation()}
            @contextmenu=${e=>e.stopPropagation()}
            @keydown=${e=>this.onMenuKeydown(e)}
          >
            ${N(this.actions,e=>e,t=>D`<button
                  type="button"
                  role="menuitem"
                  tabindex="-1"
                  data-action=${t}
                  @click=${()=>this.choose(t)}
                >
                  ${O(aa[t])}<span
                    >${e(ia[t])}</span
                  >
                </button>`)}
          </div>`:k}`}static styles=[et,C,ue]});var sa=class extends A{static properties={model:{attribute:!1},selectedId:{attribute:!1},localize:{attribute:!1},hass:{attribute:!1},menuRequest:{attribute:!1},details:{attribute:!1},narrow:{type:Boolean,reflect:!0},memberQuery:{state:!0},modal:{state:!0},copyStatus:{state:!0},portsExpanded:{state:!0}};focusPorts=!1;currentPorts;pressedBackdrop=!1;menuPending=!1;copyScope;copyGeneration=0;constructor(){super(),this.narrow=!1,this.memberQuery=``,this.modal=!1,this.portsExpanded=!1}disconnectedCallback(){super.disconnectedCallback(),this.closeMenu(),this.menuPending=!1,this.copyGeneration++,this.copyStatus=void 0,this.renderRoot.querySelector(`dialog`)?.close()}willUpdate(e){(e.has(`selectedId`)||e.has(`model`)&&(this.model?.snapshot.entry_id!==e.get(`model`)?.snapshot.entry_id||this.model?.snapshot.site_id!==e.get(`model`)?.snapshot.site_id))&&(this.memberQuery=``,this.portsExpanded=!1);let t=JSON.stringify([this.model?.snapshot.entry_id,this.model?.snapshot.site_id,this.selectedId,j(this.hass)]);if(t!==this.copyScope&&(this.closeMenu(),this.menuPending=!1,this.copyScope=t,this.copyGeneration++,this.copyStatus=void 0),this.selectedId===void 0&&(this.modal=!1),e.has(`menuRequest`)){let e=this.menuRequest;this.menuPending=e!==void 0&&e.node_id===this.selectedId&&e.entry_id===this.model?.snapshot.entry_id&&e.site_id===this.model?.snapshot.site_id}}updated(e){if(!this.isConnected)return;let t=this.selectedId===void 0?void 0:this.model?.nodes.get(this.selectedId)?.port_inventory,n=this.portsExpanded&&this.currentPorts!==t;this.currentPorts=t;let r=this.renderRoot.querySelector(`dialog`);if(r)r.open||r.showModal(),this.focusPorts&&=(this.renderRoot.querySelector(`.port-toggle`)?.focus(),!1);else if(e.has(`selectedId`)||e.has(`narrow`)||e.has(`details`)||e.has(`portsExpanded`)||n){let e=this.renderRoot.querySelector(`.panel`);if(e&&e.scrollHeight>e.clientHeight+1){this.focusPorts=this.renderRoot.querySelector(`.port-toggle`)===this.shadowRoot?.activeElement,this.modal=!0;return}}this.openRequestedMenu()}closeMenu(){this.renderRoot.querySelector(`uit-node-menu`)?.hide(!1)}get menuOpen(){return this.renderRoot.querySelector(`uit-node-menu`)?.open===!0}openRequestedMenu(){this.menuPending&&this.details&&(this.menuPending=!1,this.renderRoot.querySelector(`uit-node-menu`)?.show())}close(){this.closeMenu(),this.menuPending=!1;let e=this.renderRoot.querySelector(`dialog`);e?e.close():w(this,`uit-close`)}render(){let{model:e,selectedId:t,localize:n}=this;if(!e||!t||!n)return k;let r=e.visuals.get(t);if(r?.type===`group`)return this.shell(ci(r,n),this.groupBody(r,n));let i=e.nodes.get(t);if(!i)return k;let a=i.kind===`client`?this.clientBody(e,i,n):this.deviceBody(e,i,n);return this.shell(i.name,a)}shell(e,t){let n=this.panel(e,t);return this.modal?D`<dialog
      aria-labelledby="title"
      @close=${()=>{this.closeMenu(),this.menuPending=!1,w(this,`uit-close`)}}
      @cancel=${e=>{this.menuOpen&&(e.preventDefault(),this.renderRoot.querySelector(`uit-node-menu`)?.hide())}}
      @keydown=${e=>{e.key===`Escape`&&(e.preventDefault(),e.stopPropagation(),this.close())}}
      @pointerdown=${{capture:!0,handleEvent:e=>{this.pressedBackdrop=e.target===e.currentTarget}}}
      @click=${e=>{e.target===e.currentTarget&&this.pressedBackdrop&&this.close()}}
    >
      ${n}
    </dialog>`:n}panel(e,t){let n=this.localize;return D`<section
      class="panel"
      role=${this.modal?k:`region`}
      aria-label=${this.modal?k:e}
      @keydown=${e=>{e.key===`Escape`&&this.menuOpen&&(e.preventDefault(),e.stopPropagation(),this.renderRoot.querySelector(`uit-node-menu`)?.hide())}}
    >
      <header>
        <h3 id="title" title=${e}>${e}</h3>
        <button
          class="close"
          aria-label=${n(`detail.close`)}
          title=${n(`detail.close`)}
          @click=${()=>this.close()}
        >
          ${O(M)}
        </button>
      </header>
      ${t}${this.statusRegion(n)}
    </section>`}menu(e,t){let n=function(e,t){if(!t||!e)return[];let n=[];return sn(e.ip_address)&&n.push(`copy_ip`),sn(e.mac_address)&&n.push(`copy_mac`),sn(e.device_id)&&n.push(`open_device`),sn(e.entity_id)&&n.push(`open_entity`),n}(this.details,j(this.hass));return n.length===0?k:D`${na(e.id,D`<uit-node-menu
        .actions=${n}
        .localize=${t}
        @uit-action=${e=>this.runAction(e.detail.action)}
      ></uit-node-menu>`)}`}statusRegion(e){let t=this.copyStatus?.value===void 0||j(this.hass)?this.copyStatus:void 0;return D`<div
      class="status ${t?`has-message`:``}"
      role="status"
      aria-live="polite"
    >
      ${t?D`<span>${e(t.key,t.vars)}</span
            >${t.value===void 0?k:D`<code class="manual">${t.value}</code>`}`:k}
    </div>`}runAction(e){if(!j(this.hass))return;let t=this.details;switch(e){case`copy_ip`:this.copy(t?.ip_address,`menu.copied_ip`);break;case`copy_mac`:this.copy(t?.mac_address,`menu.copied_mac`);break;case`open_device`:{let e=t?.device_id;e&&this.openDevice(e);break}case`open_entity`:t?.entity_id&&(this.renderRoot.querySelector(`dialog`)?.close(),le(this,t.entity_id))}}async copy(e,t){if(!e)return;this.copyStatus=void 0;let n=this.copyGeneration,r=await ra(e,this.renderRoot.querySelector(`dialog`)??this.renderRoot);if(n===this.copyGeneration&&(this.copyStatus=r?{key:t}:{key:`menu.copy_failed`,value:e},!r)){if(await this.updateComplete,n!==this.copyGeneration)return;let e=this.renderRoot.querySelector(`.manual`);if(e){let t=document.createRange();t.selectNodeContents(e);let n=window.getSelection();n?.removeAllRanges(),n?.addRange(t)}}}openDevice(e){this.renderRoot.querySelector(`dialog`)?.close(),ne(`/config/devices/device/${encodeURIComponent(e)}`)}rows(e){let t=e.filter(e=>e[1]!==void 0&&e[1]!==``);return D`<dl>
      ${t.map(([e,t])=>D`<div class="row">
            <dt>${this.localize(e)}</dt>
            <dd>${t}</dd>
          </div>`)}
    </dl>`}uplinkRows(e,t,n,r){let i=e.realParent.get(t)??e.uplinkOwner.get(t),a=e.edges.get(t),o;return a?.parent_port!==void 0&&(o=a.child_port===void 0?String(a.parent_port):`${a.parent_port} → ${a.child_port}`),[[`detail.parent`,i===void 0?void 0:e.nodes.get(i)?.name],[`detail.port`,o],[`detail.speed`,a?.speed_mbps?ii(a.speed_mbps):void 0],[`detail.medium`,r&&a?n(ni[a.medium]):void 0],[`detail.poe`,a?.poe_power_w===void 0?void 0:`${a.poe_power_w.toFixed(1)} W`]]}deviceBody(e,t,n){let r=e.clientCounts.get(t.id),i=e.links.get(t.id)?.viaHidden??[],a=t.ha_device_id?D`<button
          class="action"
          @click=${()=>this.openDevice(t.ha_device_id)}
        >
          ${O(h)}${n(`detail.open_device`)}
        </button>`:k;return D`${this.menu(t,n)}${this.rows([[`detail.kind`,n(lr[t.kind])],[`detail.model`,t.model],[`detail.state`,n(li(t,t.state))],[`detail.availability`,t.kind!==`wan`&&t.availability_policy===`optional`?n(ei.optional):void 0],...this.uplinkRows(e,t.id,n,!0),[`detail.clients`,r?n(`detail.clients_value`,{total:r.total,wired:r.wired,wireless:r.wireless}):void 0],[`detail.via_hidden`,i.length>0?i.map(e=>n(lr[e])).join(`, `):void 0]])}
    ${t.port_inventory===void 0?a:this.portBody(t.port_inventory,a,n)}`}portBody(e,t,n){let r=e?.status,i=r===`ok`?void 0:r===`stale`?`ports.stale`:r===`unavailable`?`ports.unavailable`:`ports.unknown`,a=(r===`ok`||r===`stale`)&&Array.isArray(e.ports)?e.ports.filter(e=>Number.isInteger(e?.idx)&&e.idx>0):[],o=n(`ports.summary`,{count:a.length,up:a.filter(e=>e.state===`UP`).length});return D`<div class="port-section">
      <div class="port-header">
        ${t}
        ${a.length?D`<button
              class="port-toggle"
              aria-expanded=${String(this.portsExpanded)}
              aria-controls="port-list"
              @click=${()=>{this.portsExpanded=!this.portsExpanded}}
            >
              ${n(`ports.title`)} · ${o}
            </button>`:D`<strong>${n(`ports.title`)}</strong>`}
      </div>
      ${i?D`<p>${n(i)}</p>`:a.length===0?D`<p>${n(`ports.empty`)}</p>`:k}
      <div id="port-list" ?hidden=${!this.portsExpanded}>
        ${this.portsExpanded?this.portGroups(a,n):k}
      </div>
    </div>`}portGroups(e,t){let n=new Map;for(let t of e){let e=typeof t.connector==`string`&&ai.has(t.connector)?t.connector:``,r=n.get(e);r?r.push(t):n.set(e,[t])}return[...ai.keys(),``].flatMap(e=>{let r=n.get(e);if(!r)return[];let i=ai.get(e)??t(`ports.group_other`);return[D`<div class="port-group" role="group" aria-label=${i}>
          <strong>${i}</strong>
          <ul class="port-grid">
            ${r.sort((e,t)=>e.idx-t.idx).map(n=>{let r=t(`ports.port`,{index:n.idx}),i=function(e,t){let n=[];typeof e.state==`string`&&n.push(oi(e.state,t)),typeof e.speed_mbps==`number`&&Number.isFinite(e.speed_mbps)&&n.push(si(e.speed_mbps,t)),typeof e.max_speed_mbps==`number`&&Number.isFinite(e.max_speed_mbps)&&n.push(t(`ports.max_speed`,{speed:si(e.max_speed_mbps,t)}));let r=e.poe;return typeof r?.enabled==`boolean`&&n.push(t(r.enabled?`ports.poe_enabled`:`ports.poe_disabled`)),typeof r?.state==`string`&&n.push(t(`ports.poe_state`,{state:oi(r.state,t)})),typeof r?.standard==`string`&&n.push(t(`ports.poe_standard`,{standard:r.standard})),Number.isInteger(r?.type)&&typeof r?.type==`number`&&n.push(t(`ports.poe_type`,{type:r.type})),n}(n,t),a=typeof n.connector==`string`?ai.get(n.connector)??n.connector:``;return D`<li
                  aria-label=${[r,a,...i].filter(Boolean).join(`, `)}
                >
                  <strong>${r}</strong>
                  ${!e&&a?D`<span>${a}</span>`:k}
                  ${i.map(e=>D`<span>${e}</span>`)}
                </li>`})}
          </ul>
        </div>`]})}clientBody(e,t,n){return D`${this.menu(t,n)}${this.rows([[`detail.state`,n(ur[t.state])],[`detail.connection`,t.connection?n(ni[t.connection]):void 0],[`detail.vlan`,t.vlan_id===void 0?void 0:String(t.vlan_id)],[`detail.network`,t.network_name],...this.uplinkRows(e,t.id,n,!1)])}`}groupBody(e,t){let n=this.memberQuery.trim().toLowerCase(),r=n?e.members.filter(e=>e.name.toLowerCase().includes(n)):e.members,i=e.counts;return D`${this.rows([[`detail.clients`,t(`detail.clients_value`,{total:i.total,wired:i.wired,wireless:i.wireless})]])}
      <input
        type="search"
        .value=${this.memberQuery}
        placeholder=${t(`detail.search_members`)}
        aria-label=${t(`detail.search_members`)}
        @input=${e=>{this.memberQuery=e.target.value}}
      />
      <ul class="members">
        ${r.map(e=>D`<li>
              <button
                class="member ${e.state}"
                @click=${()=>w(this,`uit-select`,{id:e.id})}
              >
                ${O(se(e))}<span class="name" title=${e.name}
                  >${e.name}</span
                >
                ${e.state===`online`?k:D`<span class="state-text"
                      >${t(ur[e.state])}</span
                    >`}
              </button>
            </li>`)}
      </ul>`}static styles=[et,C,ut`
      :host {
        position: absolute;
        top: 8px;
        right: 8px;
        bottom: 8px;
        width: min(320px, 45%);
        display: flex;
        flex-direction: column;
        z-index: 2;
        pointer-events: none;
      }
      :host([narrow]) {
        top: auto;
        left: 0;
        right: 0;
        bottom: 0;
        width: auto;
        max-height: calc(100% - 8px);
      }
      .panel {
        pointer-events: auto;
        box-sizing: border-box;
        flex: 1 1 auto;
        min-height: 0;
        overflow: auto;
        padding: 0 16px 16px;
        background: var(--card-background-color);
        border: 1px solid var(--uit-line);
        border-radius: var(--ha-card-border-radius, 12px);
        box-shadow: var(--ha-card-box-shadow, none);
      }
      header {
        position: sticky;
        top: 0;
        z-index: 1;
        display: flex;
        align-items: center;
        gap: 8px;
        padding-top: 4px;
        background: var(--card-background-color);
      }
      h3 {
        flex: 1;
        min-width: 0;
        margin: 0;
        font-size: 1.1em;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      button.close {
        border: none;
        padding: 0;
      }
      dl {
        margin: 8px 0;
      }
      /* Tight, so the details fit a default 8-row card without a dialog (#186). */
      .row {
        display: flex;
        gap: 12px;
        padding: 4px 0;
      }
      dt {
        color: var(--secondary-text-color);
        min-width: 7em;
      }
      dd {
        margin: 0;
        overflow-wrap: anywhere;
      }
      input {
        width: 100%;
      }
      .port-header {
        display: grid;
        grid-template-columns: max-content minmax(0, 1fr);
        align-items: center;
        gap: 8px;
      }
      .port-header button.action {
        margin: 0;
      }
      .port-section p {
        margin: 8px 0;
        color: var(--secondary-text-color);
      }
      .port-toggle {
        justify-self: start;
        max-width: 100%;
        padding-inline: 8px;
        text-align: start;
        white-space: normal;
      }
      .port-group {
        margin-block-start: 12px;
      }
      .port-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(min(100%, 108px), 1fr));
        gap: 6px;
        margin: 6px 0 0;
        padding: 0;
        list-style: none;
      }
      .port-grid li {
        display: grid;
        align-content: start;
        gap: 3px;
        padding: 8px;
        border: 1px solid var(--uit-line);
        border-radius: var(--ha-card-border-radius, 12px);
        overflow-wrap: anywhere;
      }
      .members {
        list-style: none;
        margin: 8px 0 0;
        padding: 0;
      }
      .member {
        width: 100%;
        border: none;
        border-radius: 8px;
        justify-content: flex-start;
      }
      .member .name {
        flex: 1;
        min-width: 0;
        text-align: start;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .member.offline .name {
        opacity: 0.55;
      }
      .state-text {
        color: var(--uit-offline);
        font-weight: 600;
      }
      .action {
        margin-top: 8px;
      }
      .status.has-message {
        margin-top: 8px;
        color: var(--secondary-text-color);
      }
      .manual {
        display: block;
        margin-top: 4px;
        padding: 6px 8px;
        border: 1px solid var(--uit-line);
        border-radius: 8px;
        color: var(--primary-text-color);
        overflow-wrap: anywhere;
        user-select: text;
      }
      dialog {
        pointer-events: auto;
        box-sizing: border-box;
        width: min(400px, calc(100% - 32px));
        max-width: none;
        max-height: calc(100% - 32px);
        padding: 0;
        border: none;
        background: none;
        color: inherit;
        overflow: visible;
      }
      dialog::backdrop {
        background: rgba(0, 0, 0, 0.32);
      }
      dialog .panel {
        max-height: calc(100vh - 32px);
        max-height: calc(100dvh - 32px);
      }
    `]};E(`uit-detail-panel`,sa);var ca=class{pointers=new Set;origin={x:0,y:0,moved:!1};down(e){e.isPrimary?(this.pointers=new Set([e.pointerId]),this.origin={x:e.clientX,y:e.clientY,moved:!1}):(this.pointers.add(e.pointerId),this.origin.moved=!0)}move(e){!this.origin.moved&&this.pointers.has(e.pointerId)&&Math.hypot(e.clientX-this.origin.x,e.clientY-this.origin.y)>8&&(this.origin.moved=!0)}end(e){this.pointers.delete(e.pointerId)}get allowsMenu(){return!this.origin.moved&&this.pointers.size<=1}},la=`http://www.w3.org/1999/xhtml`,ua={svg:`http://www.w3.org/2000/svg`,xhtml:la,xlink:`http://www.w3.org/1999/xlink`,xml:`http://www.w3.org/XML/1998/namespace`,xmlns:`http://www.w3.org/2000/xmlns/`};function da(e){var t=e+=``,n=t.indexOf(`:`);return n>=0&&(t=e.slice(0,n))!==`xmlns`&&(e=e.slice(n+1)),ua.hasOwnProperty(t)?{space:ua[t],local:e}:e}function eo(e){var t=da(e);return(t.local?function(e){return function(){return this.ownerDocument.createElementNS(e.space,e.local)}}:function(e){return function(){var t=this.ownerDocument,n=this.namespaceURI;return n===la&&t.documentElement.namespaceURI===la?t.createElement(e):t.createElementNS(n,e)}})(t)}function to(){}function no(e){return e==null?to:function(){return this.querySelector(e)}}function ro(){return[]}function io(e){return e==null?ro:function(){return this.querySelectorAll(e)}}function ao(e){return function(){return this.matches(e)}}function oo(e){return function(t){return t.matches(e)}}var so=Array.prototype.find;function co(){return this.firstElementChild}var lo=Array.prototype.filter;function uo(){return Array.from(this.children)}function es(e){return Array(e.length)}function ts(e,t){this.ownerDocument=e.ownerDocument,this.namespaceURI=e.namespaceURI,this._next=null,this._parent=e,this.__data__=t}function ns(e,t,n,r,i,a){for(var o=0,s,c=t.length,l=a.length;o<l;++o)(s=t[o])?(s.__data__=a[o],r[o]=s):n[o]=new ts(e,a[o]);for(;o<c;++o)(s=t[o])&&(i[o]=s)}function rs(e,t,n,r,i,a,o){var s,c,l=new Map,u=t.length,d=a.length,f=Array(u),p;for(s=0;s<u;++s)(c=t[s])&&(f[s]=p=o.call(c,c.__data__,s,t)+``,l.has(p)?i[s]=c:l.set(p,c));for(s=0;s<d;++s)p=o.call(e,a[s],s,a)+``,(c=l.get(p))?(r[s]=c,c.__data__=a[s],l.delete(p)):n[s]=new ts(e,a[s]);for(s=0;s<u;++s)(c=t[s])&&l.get(f[s])===c&&(i[s]=c)}function is(e){return e.__data__}function as(e){return typeof e==`object`&&`length`in e?e:Array.from(e)}function os(e,t){return e<t?-1:e>t?1:e>=t?0:NaN}function ss(e){return e.ownerDocument&&e.ownerDocument.defaultView||e.document&&e||e.defaultView}function P(e,t){return e.style.getPropertyValue(t)||ss(e).getComputedStyle(e,null).getPropertyValue(t)}function cs(e){return e.trim().split(/^|\s+/)}function ls(e){return e.classList||new us(e)}function us(e){this._node=e,this._names=cs(e.getAttribute(`class`)||``)}ts.prototype={constructor:ts,appendChild:function(e){return this._parent.insertBefore(e,this._next)},insertBefore:function(e,t){return this._parent.insertBefore(e,t)},querySelector:function(e){return this._parent.querySelector(e)},querySelectorAll:function(e){return this._parent.querySelectorAll(e)}},us.prototype={add:function(e){this._names.indexOf(e)<0&&(this._names.push(e),this._node.setAttribute(`class`,this._names.join(` `)))},remove:function(e){var t=this._names.indexOf(e);t>=0&&(this._names.splice(t,1),this._node.setAttribute(`class`,this._names.join(` `)))},contains:function(e){return this._names.indexOf(e)>=0}};function ds(e,t){for(var n=ls(e),r=-1,i=t.length;++r<i;)n.add(t[r])}function ec(e,t){for(var n=ls(e),r=-1,i=t.length;++r<i;)n.remove(t[r])}function tc(){this.textContent=``}function nc(){this.innerHTML=``}function rc(){this.nextSibling&&this.parentNode.appendChild(this)}function ic(){this.previousSibling&&this.parentNode.insertBefore(this,this.parentNode.firstChild)}function ac(){return null}function oc(){var e=this.parentNode;e&&e.removeChild(this)}function sc(){var e=this.cloneNode(!1),t=this.parentNode;return t?t.insertBefore(e,this.nextSibling):e}function cc(){var e=this.cloneNode(!0),t=this.parentNode;return t?t.insertBefore(e,this.nextSibling):e}function lc(e){return function(){var t=this.__on;if(t){for(var n=0,r=-1,i=t.length,a;n<i;++n)a=t[n],(!e.type||a.type===e.type)&&a.name===e.name?this.removeEventListener(a.type,a.listener,a.options):t[++r]=a;++r?t.length=r:delete this.__on}}}function uc(e,t,n){return function(){var r=this.__on,i,a=function(e){return function(t){e.call(this,t,this.__data__)}}(t);if(r){for(var o=0,s=r.length;o<s;++o)if((i=r[o]).type===e.type&&i.name===e.name){this.removeEventListener(i.type,i.listener,i.options),this.addEventListener(i.type,i.listener=a,i.options=n),i.value=t;return}}this.addEventListener(e.type,a,n),i={type:e.type,name:e.name,value:t,listener:a,options:n},r?r.push(i):this.__on=[i]}}function dc(e,t,n){var r=ss(e),i=r.CustomEvent;typeof i==`function`?i=new i(t,n):(i=r.document.createEvent(`Event`),n?(i.initEvent(t,n.bubbles,n.cancelable),i.detail=n.detail):i.initEvent(t,!1,!1)),e.dispatchEvent(i)}var el=[null];function F(e,t){this._groups=e,this._parents=t}function tl(){return new F([[document.documentElement]],el)}F.prototype=tl.prototype={constructor:F,select:function(e){typeof e!=`function`&&(e=no(e));for(var t=this._groups,n=t.length,r=Array(n),i=0;i<n;++i)for(var a=t[i],o=a.length,s=r[i]=Array(o),c,l,u=0;u<o;++u)(c=a[u])&&(l=e.call(c,c.__data__,u,a))&&(`__data__`in c&&(l.__data__=c.__data__),s[u]=l);return new F(r,this._parents)},selectAll:function(e){e=typeof e==`function`?function(e){return function(){var t=e.apply(this,arguments);return t==null?[]:Array.isArray(t)?t:Array.from(t)}}(e):io(e);for(var t=this._groups,n=t.length,r=[],i=[],a=0;a<n;++a)for(var o=t[a],s=o.length,c,l=0;l<s;++l)(c=o[l])&&(r.push(e.call(c,c.__data__,l,o)),i.push(c));return new F(r,i)},selectChild:function(e){return this.select(e==null?co:function(e){return function(){return so.call(this.children,e)}}(typeof e==`function`?e:oo(e)))},selectChildren:function(e){return this.selectAll(e==null?uo:function(e){return function(){return lo.call(this.children,e)}}(typeof e==`function`?e:oo(e)))},filter:function(e){typeof e!=`function`&&(e=ao(e));for(var t=this._groups,n=t.length,r=Array(n),i=0;i<n;++i)for(var a=t[i],o=a.length,s=r[i]=[],c,l=0;l<o;++l)(c=a[l])&&e.call(c,c.__data__,l,a)&&s.push(c);return new F(r,this._parents)},data:function(e,t){if(!arguments.length)return Array.from(this,is);var n=t?rs:ns,r=this._parents,i=this._groups;typeof e!=`function`&&(e=function(e){return function(){return e}}(e));for(var a=i.length,o=Array(a),s=Array(a),c=Array(a),l=0;l<a;++l){var u=r[l],d=i[l],f=d.length,p=as(e.call(u,u&&u.__data__,l,r)),m=p.length,h=s[l]=Array(m),g=o[l]=Array(m);n(u,d,h,g,c[l]=Array(f),p,t);for(var _=0,v=0,M,b;_<m;++_)if(M=h[_]){for(_>=v&&(v=_+1);!(b=g[v])&&++v<m;);M._next=b||null}}return o=new F(o,r),o._enter=s,o._exit=c,o},enter:function(){return new F(this._enter||this._groups.map(es),this._parents)},exit:function(){return new F(this._exit||this._groups.map(es),this._parents)},join:function(e,t,n){var r=this.enter(),i=this,a=this.exit();return typeof e==`function`?(r=e(r),r&&=r.selection()):r=r.append(e+``),t!=null&&(i=t(i),i&&=i.selection()),n==null?a.remove():n(a),r&&i?r.merge(i).order():i},merge:function(e){for(var t=e.selection?e.selection():e,n=this._groups,r=t._groups,i=n.length,a=r.length,o=Math.min(i,a),s=Array(i),c=0;c<o;++c)for(var l=n[c],u=r[c],d=l.length,f=s[c]=Array(d),p,m=0;m<d;++m)(p=l[m]||u[m])&&(f[m]=p);for(;c<i;++c)s[c]=n[c];return new F(s,this._parents)},selection:function(){return this},order:function(){for(var e=this._groups,t=-1,n=e.length;++t<n;)for(var r=e[t],i=r.length-1,a=r[i],o;--i>=0;)(o=r[i])&&(a&&o.compareDocumentPosition(a)^4&&a.parentNode.insertBefore(o,a),a=o);return this},sort:function(e){e||=os;function t(t,n){return t&&n?e(t.__data__,n.__data__):!t-!n}for(var n=this._groups,r=n.length,i=Array(r),a=0;a<r;++a){for(var o=n[a],s=o.length,c=i[a]=Array(s),l,u=0;u<s;++u)(l=o[u])&&(c[u]=l);c.sort(t)}return new F(i,this._parents).order()},call:function(){var e=arguments[0];return arguments[0]=this,e.apply(null,arguments),this},nodes:function(){return Array.from(this)},node:function(){for(var e=this._groups,t=0,n=e.length;t<n;++t)for(var r=e[t],i=0,a=r.length;i<a;++i){var o=r[i];if(o)return o}return null},size:function(){let e=0;for(let t of this)++e;return e},empty:function(){return!this.node()},each:function(e){for(var t=this._groups,n=0,r=t.length;n<r;++n)for(var i=t[n],a=0,o=i.length,s;a<o;++a)(s=i[a])&&e.call(s,s.__data__,a,i);return this},attr:function(e,t){var n=da(e);if(arguments.length<2){var r=this.node();return n.local?r.getAttributeNS(n.space,n.local):r.getAttribute(n)}return this.each((t==null?n.local?function(e){return function(){this.removeAttributeNS(e.space,e.local)}}:function(e){return function(){this.removeAttribute(e)}}:typeof t==`function`?n.local?function(e,t){return function(){var n=t.apply(this,arguments);n==null?this.removeAttributeNS(e.space,e.local):this.setAttributeNS(e.space,e.local,n)}}:function(e,t){return function(){var n=t.apply(this,arguments);n==null?this.removeAttribute(e):this.setAttribute(e,n)}}:n.local?function(e,t){return function(){this.setAttributeNS(e.space,e.local,t)}}:function(e,t){return function(){this.setAttribute(e,t)}})(n,t))},style:function(e,t,n){return arguments.length>1?this.each((t==null?function(e){return function(){this.style.removeProperty(e)}}:typeof t==`function`?function(e,t,n){return function(){var r=t.apply(this,arguments);r==null?this.style.removeProperty(e):this.style.setProperty(e,r,n)}}:function(e,t,n){return function(){this.style.setProperty(e,t,n)}})(e,t,n??``)):P(this.node(),e)},property:function(e,t){return arguments.length>1?this.each((t==null?function(e){return function(){delete this[e]}}:typeof t==`function`?function(e,t){return function(){var n=t.apply(this,arguments);n==null?delete this[e]:this[e]=n}}:function(e,t){return function(){this[e]=t}})(e,t)):this.node()[e]},classed:function(e,t){var n=cs(e+``);if(arguments.length<2){for(var r=ls(this.node()),i=-1,a=n.length;++i<a;)if(!r.contains(n[i]))return!1;return!0}return this.each((typeof t==`function`?function(e,t){return function(){(t.apply(this,arguments)?ds:ec)(this,e)}}:t?function(e){return function(){ds(this,e)}}:function(e){return function(){ec(this,e)}})(n,t))},text:function(e){return arguments.length?this.each(e==null?tc:(typeof e==`function`?function(e){return function(){var t=e.apply(this,arguments);this.textContent=t??``}}:function(e){return function(){this.textContent=e}})(e)):this.node().textContent},html:function(e){return arguments.length?this.each(e==null?nc:(typeof e==`function`?function(e){return function(){var t=e.apply(this,arguments);this.innerHTML=t??``}}:function(e){return function(){this.innerHTML=e}})(e)):this.node().innerHTML},raise:function(){return this.each(rc)},lower:function(){return this.each(ic)},append:function(e){var t=typeof e==`function`?e:eo(e);return this.select(function(){return this.appendChild(t.apply(this,arguments))})},insert:function(e,t){var n=typeof e==`function`?e:eo(e),r=t==null?ac:typeof t==`function`?t:no(t);return this.select(function(){return this.insertBefore(n.apply(this,arguments),r.apply(this,arguments)||null)})},remove:function(){return this.each(oc)},clone:function(e){return this.select(e?cc:sc)},datum:function(e){return arguments.length?this.property(`__data__`,e):this.node().__data__},on:function(e,t,n){var r=(e+``).trim().split(/^|\s+/).map(function(e){var t=``,n=e.indexOf(`.`);return n>=0&&(t=e.slice(n+1),e=e.slice(0,n)),{type:e,name:t}}),i,a=r.length,o;if(arguments.length<2){var s=this.node().__on;if(s){for(var c=0,l=s.length,u;c<l;++c)for(i=0,u=s[c];i<a;++i)if((o=r[i]).type===u.type&&o.name===u.name)return u.value}}else{for(s=t?uc:lc,i=0;i<a;++i)this.each(s(r[i],t,n));return this}},dispatch:function(e,t){return this.each((typeof t==`function`?function(e,t){return function(){return dc(this,e,t.apply(this,arguments))}}:function(e,t){return function(){return dc(this,e,t)}})(e,t))},[Symbol.iterator]:function*(){for(var e=this._groups,t=0,n=e.length;t<n;++t)for(var r=e[t],i=0,a=r.length,o;i<a;++i)(o=r[i])&&(yield o)}};function I(e){return typeof e==`string`?new F([[document.querySelector(e)]],[document.documentElement]):new F([[e]],el)}var nl=0;function rl(){this._=`@`+(++nl).toString(36)}rl.prototype=function(){return new rl}.prototype={constructor:rl,get:function(e){for(var t=this._;!(t in e);)if(!(e=e.parentNode))return;return e[t]},set:function(e,t){return e[this._]=t},remove:function(e){return this._ in e&&delete e[this._]},toString:function(){return this._}};function L(e,t){if(e=function(e){let t;for(;t=e.sourceEvent;)e=t;return e}(e),t===void 0&&(t=e.currentTarget),t){var n=t.ownerSVGElement||t;if(n.createSVGPoint){var r=n.createSVGPoint();return r.x=e.clientX,r.y=e.clientY,r=r.matrixTransform(t.getScreenCTM().inverse()),[r.x,r.y]}if(t.getBoundingClientRect){var i=t.getBoundingClientRect();return[e.clientX-i.left-t.clientLeft,e.clientY-i.top-t.clientTop]}}return[e.pageX,e.pageY]}var il={value:()=>{}};function al(){for(var e=0,t=arguments.length,n={},r;e<t;++e){if(!(r=arguments[e]+``)||r in n||/[\s.]/.test(r))throw Error(`illegal type: `+r);n[r]=[]}return new ol(n)}function ol(e){this._=e}ol.prototype=al.prototype={constructor:ol,on:function(e,t){var n=this._,r=function(e,t){return e.trim().split(/^|\s+/).map(function(e){var n=``,r=e.indexOf(`.`);if(r>=0&&(n=e.slice(r+1),e=e.slice(0,r)),e&&!t.hasOwnProperty(e))throw Error(`unknown type: `+e);return{type:e,name:n}})}(e+``,n),i,a=-1,o=r.length;if(arguments.length<2){for(;++a<o;)if((i=(e=r[a]).type)&&(i=sl(n[i],e.name)))return i}else{if(t!=null&&typeof t!=`function`)throw Error(`invalid callback: `+t);for(;++a<o;)if(i=(e=r[a]).type)n[i]=cl(n[i],e.name,t);else if(t==null)for(i in n)n[i]=cl(n[i],e.name,null);return this}},copy:function(){var e={},t=this._;for(var n in t)e[n]=t[n].slice();return new ol(e)},call:function(e,t){if((i=arguments.length-2)>0)for(var n=Array(i),r=0,i,a;r<i;++r)n[r]=arguments[r+2];if(!this._.hasOwnProperty(e))throw Error(`unknown type: `+e);for(a=this._[e],r=0,i=a.length;r<i;++r)a[r].value.apply(t,n)},apply:function(e,t,n){if(!this._.hasOwnProperty(e))throw Error(`unknown type: `+e);for(var r=this._[e],i=0,a=r.length;i<a;++i)r[i].value.apply(t,n)}};function sl(e,t){for(var n=0,r=e.length,i;n<r;++n)if((i=e[n]).name===t)return i.value}function cl(e,t,n){for(var r=0,i=e.length;r<i;++r)if(e[r].name===t){e[r]=il,e=e.slice(0,r).concat(e.slice(r+1));break}return n!=null&&e.push({name:t,value:n}),e}var x=0,ll=0,ul=0,dl=1e3,eu,tu,nu=0,z=0,ru=0,iu=typeof performance==`object`&&performance.now?performance:Date,au=typeof window==`object`&&window.requestAnimationFrame?window.requestAnimationFrame.bind(window):function(e){setTimeout(e,17)};function ou(){return z||=(au(su),iu.now()+ru)}function su(){z=0}function cu(){this._call=this._time=this._next=null}cu.prototype=lu.prototype={constructor:cu,restart:function(e,t,n){if(typeof e!=`function`)throw TypeError(`callback is not a function`);n=(n==null?ou():+n)+(t==null?0:+t),!this._next&&tu!==this&&(tu?tu._next=this:eu=this,tu=this),this._call=e,this._time=n,nd()},stop:function(){this._call&&(this._call=null,this._time=1/0,nd())}};function lu(e,t,n){var r=new cu;return r.restart(e,t,n),r}function uu(){ou(),++x;for(var e=eu,t;e;)(t=z-e._time)>=0&&e._call.call(void 0,t),e=e._next;--x}function du(){z=(nu=iu.now())+ru,x=ll=0;try{uu()}finally{x=0,td(),z=0}}function ed(){var e=iu.now(),t=e-nu;t>dl&&(ru-=t,nu=e)}function td(){for(var e,t=eu,n,r=1/0;t;)t._call?(r>t._time&&(r=t._time),e=t,t=t._next):(n=t._next,t._next=null,t=e?e._next=n:eu=n);tu=e,nd(r)}function nd(e){x||(ll&&=clearTimeout(ll),e-z>24?(e<1/0&&(ll=setTimeout(du,e-iu.now()-ru)),ul&&=clearInterval(ul)):(ul||=(nu=iu.now(),setInterval(ed,dl)),x=1,au(du)))}function rd(e,t,n){var r=new cu;return t=t==null?0:+t,r.restart(n=>{r.stop(),e(n+t)},t,n),r}function id(e,t,n){e.prototype=t.prototype=n,n.constructor=e}function ad(e,t){var n=Object.create(e.prototype);for(var r in t)n[r]=t[r];return n}function od(){}var sd=.7,cd=1/sd,B=`\\s*([+-]?\\d+)\\s*`,ld=`\\s*([+-]?(?:\\d*\\.)?\\d+(?:[eE][+-]?\\d+)?)\\s*`,V=`\\s*([+-]?(?:\\d*\\.)?\\d+(?:[eE][+-]?\\d+)?)%\\s*`,ud=/^#([0-9a-f]{3,8})$/,dd=RegExp(`^rgb\\(${B},${B},${B}\\)$`),ef=RegExp(`^rgb\\(${V},${V},${V}\\)$`),tf=RegExp(`^rgba\\(${B},${B},${B},${ld}\\)$`),nf=RegExp(`^rgba\\(${V},${V},${V},${ld}\\)$`),rf=RegExp(`^hsl\\(${ld},${V},${V}\\)$`),af=RegExp(`^hsla\\(${ld},${V},${V},${ld}\\)$`),of={aliceblue:0xf0f8ff,antiquewhite:0xfaebd7,aqua:65535,aquamarine:8388564,azure:0xf0ffff,beige:0xf5f5dc,bisque:0xffe4c4,black:0,blanchedalmond:0xffebcd,blue:255,blueviolet:9055202,brown:0xa52a2a,burlywood:0xdeb887,cadetblue:6266528,chartreuse:8388352,chocolate:0xd2691e,coral:0xff7f50,cornflowerblue:6591981,cornsilk:0xfff8dc,crimson:0xdc143c,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:0xb8860b,darkgray:0xa9a9a9,darkgreen:25600,darkgrey:0xa9a9a9,darkkhaki:0xbdb76b,darkmagenta:9109643,darkolivegreen:5597999,darkorange:0xff8c00,darkorchid:0x9932cc,darkred:9109504,darksalmon:0xe9967a,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:0xff1493,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:0xb22222,floralwhite:0xfffaf0,forestgreen:2263842,fuchsia:0xff00ff,gainsboro:0xdcdcdc,ghostwhite:0xf8f8ff,gold:0xffd700,goldenrod:0xdaa520,gray:8421504,green:32768,greenyellow:0xadff2f,grey:8421504,honeydew:0xf0fff0,hotpink:0xff69b4,indianred:0xcd5c5c,indigo:4915330,ivory:0xfffff0,khaki:0xf0e68c,lavender:0xe6e6fa,lavenderblush:0xfff0f5,lawngreen:8190976,lemonchiffon:0xfffacd,lightblue:0xadd8e6,lightcoral:0xf08080,lightcyan:0xe0ffff,lightgoldenrodyellow:0xfafad2,lightgray:0xd3d3d3,lightgreen:9498256,lightgrey:0xd3d3d3,lightpink:0xffb6c1,lightsalmon:0xffa07a,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:0xb0c4de,lightyellow:0xffffe0,lime:65280,limegreen:3329330,linen:0xfaf0e6,magenta:0xff00ff,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:0xba55d3,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:0xc71585,midnightblue:1644912,mintcream:0xf5fffa,mistyrose:0xffe4e1,moccasin:0xffe4b5,navajowhite:0xffdead,navy:128,oldlace:0xfdf5e6,olive:8421376,olivedrab:7048739,orange:0xffa500,orangered:0xff4500,orchid:0xda70d6,palegoldenrod:0xeee8aa,palegreen:0x98fb98,paleturquoise:0xafeeee,palevioletred:0xdb7093,papayawhip:0xffefd5,peachpuff:0xffdab9,peru:0xcd853f,pink:0xffc0cb,plum:0xdda0dd,powderblue:0xb0e0e6,purple:8388736,rebeccapurple:6697881,red:0xff0000,rosybrown:0xbc8f8f,royalblue:4286945,saddlebrown:9127187,salmon:0xfa8072,sandybrown:0xf4a460,seagreen:3050327,seashell:0xfff5ee,sienna:0xa0522d,silver:0xc0c0c0,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:0xfffafa,springgreen:65407,steelblue:4620980,tan:0xd2b48c,teal:32896,thistle:0xd8bfd8,tomato:0xff6347,turquoise:4251856,violet:0xee82ee,wheat:0xf5deb3,white:0xffffff,whitesmoke:0xf5f5f5,yellow:0xffff00,yellowgreen:0x9acd32};function sf(){return this.rgb().formatHex()}function cf(){return this.rgb().formatRgb()}function lf(e){var t,n;return e=(e+``).trim().toLowerCase(),(t=ud.exec(e))?(n=t[1].length,t=parseInt(t[1],16),n===6?uf(t):n===3?new H(t>>8&15|t>>4&240,t>>4&15|t&240,(t&15)<<4|t&15,1):n===8?df(t>>24&255,t>>16&255,t>>8&255,(t&255)/255):n===4?df(t>>12&15|t>>8&240,t>>8&15|t>>4&240,t>>4&15|t&240,((t&15)<<4|t&15)/255):null):(t=dd.exec(e))?new H(t[1],t[2],t[3],1):(t=ef.exec(e))?new H(t[1]*255/100,t[2]*255/100,t[3]*255/100,1):(t=tf.exec(e))?df(t[1],t[2],t[3],t[4]):(t=nf.exec(e))?df(t[1]*255/100,t[2]*255/100,t[3]*255/100,t[4]):(t=rf.exec(e))?ip(t[1],t[2]/100,t[3]/100,1):(t=af.exec(e))?ip(t[1],t[2]/100,t[3]/100,t[4]):of.hasOwnProperty(e)?uf(of[e]):e===`transparent`?new H(NaN,NaN,NaN,0):null}function uf(e){return new H(e>>16&255,e>>8&255,e&255,1)}function df(e,t,n,r){return r<=0&&(e=t=n=NaN),new H(e,t,n,r)}function ep(e,t,n,r){return arguments.length===1?function(e){return e instanceof od||(e=lf(e)),e?(e=e.rgb(),new H(e.r,e.g,e.b,e.opacity)):new H}(e):new H(e,t,n,r??1)}function H(e,t,n,r){this.r=+e,this.g=+t,this.b=+n,this.opacity=+r}function tp(){return`#${W(this.r)}${W(this.g)}${W(this.b)}`}function np(){let e=rp(this.opacity);return`${e===1?`rgb(`:`rgba(`}${S(this.r)}, ${S(this.g)}, ${S(this.b)}${e===1?`)`:`, ${e})`}`}function rp(e){return isNaN(e)?1:Math.max(0,Math.min(1,e))}function S(e){return Math.max(0,Math.min(255,Math.round(e)||0))}function W(e){return((e=S(e))<16?`0`:``)+e.toString(16)}function ip(e,t,n,r){return r<=0?e=t=n=NaN:n<=0||n>=1?e=t=NaN:t<=0&&(e=NaN),new G(e,t,n,r)}function ap(e){if(e instanceof G)return new G(e.h,e.s,e.l,e.opacity);if(e instanceof od||(e=lf(e)),!e)return new G;if(e instanceof G)return e;e=e.rgb();var t=e.r/255,n=e.g/255,r=e.b/255,i=Math.min(t,n,r),a=Math.max(t,n,r),o=NaN,s=a-i,c=(a+i)/2;return s?(o=t===a?(n-r)/s+(n<r)*6:n===a?(r-t)/s+2:(t-n)/s+4,s/=c<.5?a+i:2-a-i,o*=60):s=c>0&&c<1?0:o,new G(o,s,c,e.opacity)}function G(e,t,n,r){this.h=+e,this.s=+t,this.l=+n,this.opacity=+r}id(od,lf,{copy(e){return Object.assign(new this.constructor,this,e)},displayable(){return this.rgb().displayable()},hex:sf,formatHex:sf,formatHex8:function(){return this.rgb().formatHex8()},formatHsl:function(){return ap(this).formatHsl()},formatRgb:cf,toString:cf}),id(H,ep,ad(od,{brighter(e){return e=e==null?cd:cd**+e,new H(this.r*e,this.g*e,this.b*e,this.opacity)},darker(e){return e=e==null?sd:sd**+e,new H(this.r*e,this.g*e,this.b*e,this.opacity)},rgb(){return this},clamp(){return new H(S(this.r),S(this.g),S(this.b),rp(this.opacity))},displayable(){return-.5<=this.r&&this.r<255.5&&-.5<=this.g&&this.g<255.5&&-.5<=this.b&&this.b<255.5&&0<=this.opacity&&this.opacity<=1},hex:tp,formatHex:tp,formatHex8:function(){return`#${W(this.r)}${W(this.g)}${W(this.b)}${W((isNaN(this.opacity)?1:this.opacity)*255)}`},formatRgb:np,toString:np})),id(G,function(e,t,n,r){return arguments.length===1?ap(e):new G(e,t,n,r??1)},ad(od,{brighter(e){return e=e==null?cd:cd**+e,new G(this.h,this.s,this.l*e,this.opacity)},darker(e){return e=e==null?sd:sd**+e,new G(this.h,this.s,this.l*e,this.opacity)},rgb(){var e=this.h%360+(this.h<0)*360,t=isNaN(e)||isNaN(this.s)?0:this.s,n=this.l,r=n+(n<.5?n:1-n)*t,i=2*n-r;return new H(cp(e>=240?e-240:e+120,i,r),cp(e,i,r),cp(e<120?e+240:e-120,i,r),this.opacity)},clamp(){return new G(op(this.h),sp(this.s),sp(this.l),rp(this.opacity))},displayable(){return(0<=this.s&&this.s<=1||isNaN(this.s))&&0<=this.l&&this.l<=1&&0<=this.opacity&&this.opacity<=1},formatHsl(){let e=rp(this.opacity);return`${e===1?`hsl(`:`hsla(`}${op(this.h)}, ${sp(this.s)*100}%, ${sp(this.l)*100}%${e===1?`)`:`, ${e})`}`}}));function op(e){return(e=(e||0)%360)<0?e+360:e}function sp(e){return Math.max(0,Math.min(1,e||0))}function cp(e,t,n){return(e<60?t+(n-t)*e/60:e<180?n:e<240?t+(n-t)*(240-e)/60:t)*255}var lp=e=>()=>e;function up(e,t){var n=t-e;return n?function(e,t){return function(n){return e+n*t}}(e,n):lp(isNaN(e)?t:e)}var dp=(function e(t){var n=function(e){return(e=+e)==1?up:function(t,n){return n-t?function(e,t,n){return e**=+n,t=t**+n-e,n=1/n,function(r){return(e+r*t)**+n}}(t,n,e):lp(isNaN(t)?n:t)}}(t);function r(e,t){var r=n((e=ep(e)).r,(t=ep(t)).r),i=n(e.g,t.g),a=n(e.b,t.b),o=up(e.opacity,t.opacity);return function(t){return e.r=r(t),e.g=i(t),e.b=a(t),e.opacity=o(t),e+``}}return r.gamma=e,r})(1);function K(e,t){return e=+e,t=+t,function(n){return e*(1-n)+t*n}}var em=/[-+]?(?:\d+\.?\d*|\.?\d+)(?:[eE][-+]?\d+)?/g,tm=new RegExp(em.source,`g`),nm=180/Math.PI,rm={translateX:0,translateY:0,rotate:0,skewX:0,scaleX:1,scaleY:1};function im(e,t,n,r,i,a){var o,s,c;return(o=Math.sqrt(e*e+t*t))&&(e/=o,t/=o),(c=e*n+t*r)&&(n-=e*c,r-=t*c),(s=Math.sqrt(n*n+r*r))&&(n/=s,r/=s,c/=s),e*r<t*n&&(e=-e,t=-t,c=-c,o=-o),{translateX:i,translateY:a,rotate:Math.atan2(t,e)*nm,skewX:Math.atan(c)*nm,scaleX:o,scaleY:s}}var am;function om(e,t,n,r){function i(e){return e.length?e.pop()+` `:``}return function(a,o){var s=[],c=[];return a=e(a),o=e(o),function(e,r,i,a,o,s){if(e!==i||r!==a){var c=o.push(`translate(`,null,t,null,n);s.push({i:c-4,x:K(e,i)},{i:c-2,x:K(r,a)})}else(i||a)&&o.push(`translate(`+i+t+a+n)}(a.translateX,a.translateY,o.translateX,o.translateY,s,c),function(e,t,n,a){e===t?t&&n.push(i(n)+`rotate(`+t+r):(e-t>180?t+=360:t-e>180&&(e+=360),a.push({i:n.push(i(n)+`rotate(`,null,r)-2,x:K(e,t)}))}(a.rotate,o.rotate,s,c),function(e,t,n,a){e===t?t&&n.push(i(n)+`skewX(`+t+r):a.push({i:n.push(i(n)+`skewX(`,null,r)-2,x:K(e,t)})}(a.skewX,o.skewX,s,c),function(e,t,n,r,a,o){if(e!==n||t!==r){var s=a.push(i(a)+`scale(`,null,`,`,null,`)`);o.push({i:s-4,x:K(e,n)},{i:s-2,x:K(t,r)})}else(n!==1||r!==1)&&a.push(i(a)+`scale(`+n+`,`+r+`)`)}(a.scaleX,a.scaleY,o.scaleX,o.scaleY,s,c),a=o=null,function(e){for(var t=-1,n=c.length,r;++t<n;)s[(r=c[t]).i]=r.x(e);return s.join(``)}}}var sm=om(function(e){let t=new(typeof DOMMatrix==`function`?DOMMatrix:WebKitCSSMatrix)(e+``);return t.isIdentity?rm:im(t.a,t.b,t.c,t.d,t.e,t.f)},`px, `,`px)`,`deg)`),cm=om(function(e){return e==null||((am||=document.createElementNS(`http://www.w3.org/2000/svg`,`g`)).setAttribute(`transform`,e),!(e=am.transform.baseVal.consolidate()))?rm:(e=e.matrix,im(e.a,e.b,e.c,e.d,e.e,e.f))},`, `,`)`,`)`),lm=1e-12;function um(e){return((e=Math.exp(e))+1/e)/2}var dm=(function e(t,n,r){function i(e,i){var a=e[0],o=e[1],s=e[2],c=i[0],l=i[1],u=i[2],d=c-a,f=l-o,p=d*d+f*f,m,h;if(p<lm)h=Math.log(u/s)/t,m=function(e){return[a+e*d,o+e*f,s*Math.exp(t*e*h)]};else{var g=Math.sqrt(p),_=(u*u-s*s+r*p)/(2*s*n*g),v=(u*u-s*s-r*p)/(2*u*n*g),M=Math.log(Math.sqrt(_*_+1)-_);h=(Math.log(Math.sqrt(v*v+1)-v)-M)/t,m=function(e){var r=e*h,i=um(M),c=s/(n*g)*(i*function(e){return((e=Math.exp(2*e))-1)/(e+1)}(t*r+M)-function(e){return((e=Math.exp(e))-1/e)/2}(M));return[a+c*d,o+c*f,s*i/um(t*r+M)]}}return m.duration=h*1e3*t/Math.SQRT2,m}return i.rho=function(t){var n=Math.max(.001,+t),r=n*n;return e(n,r,r*r)},i})(Math.SQRT2,2,4),eh=al(`start`,`end`,`cancel`,`interrupt`),th=[],nh=2,rh=5,ih=6;function ah(e,t,n,r,i,a){var o=e.__transition;if(!o)e.__transition={};else if(n in o)return;(function(e,t,n){var r=e.__transition,i;r[t]=n,n.timer=lu(function(e){n.state=1,n.timer.restart(a,n.delay,n.time),n.delay<=e&&a(e-n.delay)},0,n.time);function a(c){var l,u,d,f;if(n.state!==1)return s();for(l in r)if((f=r[l]).name===n.name){if(f.state===3)return rd(a);f.state===4?(f.state=ih,f.timer.stop(),f.on.call(`interrupt`,e,e.__data__,f.index,f.group),delete r[l]):+l<t&&(f.state=ih,f.timer.stop(),f.on.call(`cancel`,e,e.__data__,f.index,f.group),delete r[l])}if(rd(function(){n.state===3&&(n.state=4,n.timer.restart(o,n.delay,n.time),o(c))}),n.state=nh,n.on.call(`start`,e,e.__data__,n.index,n.group),n.state===nh){for(n.state=3,i=Array(d=n.tween.length),l=0,u=-1;l<d;++l)(f=n.tween[l].value.call(e,e.__data__,n.index,n.group))&&(i[++u]=f);i.length=u+1}}function o(t){for(var r=t<n.duration?n.ease.call(null,t/n.duration):(n.timer.restart(s),n.state=rh,1),a=-1,o=i.length;++a<o;)i[a].call(e,r);n.state===rh&&(n.on.call(`end`,e,e.__data__,n.index,n.group),s())}function s(){for(var i in n.state=ih,n.timer.stop(),delete r[t],r)return;delete e.__transition}})(e,n,{name:t,index:r,group:i,on:eh,tween:th,time:a.time,delay:a.delay,duration:a.duration,ease:a.ease,timer:null,state:0})}function oh(e,t){var n=J(e,t);if(n.state>0)throw Error(`too late; already scheduled`);return n}function q(e,t){var n=J(e,t);if(n.state>3)throw Error(`too late; already running`);return n}function J(e,t){var n=e.__transition;if(!n||!(n=n[t]))throw Error(`transition not found`);return n}function sh(e,t){var n=e.__transition,r,i,a=!0,o;if(n){for(o in t=t==null?null:t+``,n)(r=n[o]).name===t?(i=r.state>nh&&r.state<rh,r.state=ih,r.timer.stop(),r.on.call(i?`interrupt`:`cancel`,e,e.__data__,r.index,r.group),delete n[o]):a=!1;a&&delete e.__transition}}function ch(e,t,n){var r=e._id;return e.each(function(){var e=q(this,r);(e.value||={})[t]=n.apply(this,arguments)}),function(e){return J(e,r).value[t]}}function lh(e,t){var n;return(typeof t==`number`?K:t instanceof lf?dp:(n=lf(t))?(t=n,dp):function(e,t){var n=em.lastIndex=tm.lastIndex=0,r,i,a,o=-1,s=[],c=[];for(e+=``,t+=``;(r=em.exec(e))&&(i=tm.exec(t));)(a=i.index)>n&&(a=t.slice(n,a),s[o]?s[o]+=a:s[++o]=a),(r=r[0])===(i=i[0])?s[o]?s[o]+=i:s[++o]=i:(s[++o]=null,c.push({i:o,x:K(r,i)})),n=tm.lastIndex;return n<t.length&&(a=t.slice(n),s[o]?s[o]+=a:s[++o]=a),s.length<2?c[0]?function(e){return function(t){return e(t)+``}}(c[0].x):function(e){return function(){return e}}(t):(t=c.length,function(e){for(var n=0,r;n<t;++n)s[(r=c[n]).i]=r.x(e);return s.join(``)})})(e,t)}var uh=tl.prototype.constructor;function dh(e){return function(){this.style.removeProperty(e)}}var eg=0;function Y(e,t,n,r){this._groups=e,this._parents=t,this._name=n,this._id=r}function tg(){return++eg}var X=tl.prototype;Y.prototype={constructor:Y,select:function(e){var t=this._name,n=this._id;typeof e!=`function`&&(e=no(e));for(var r=this._groups,i=r.length,a=Array(i),o=0;o<i;++o)for(var s=r[o],c=s.length,l=a[o]=Array(c),u,d,f=0;f<c;++f)(u=s[f])&&(d=e.call(u,u.__data__,f,s))&&(`__data__`in u&&(d.__data__=u.__data__),l[f]=d,ah(l[f],t,n,f,l,J(u,n)));return new Y(a,this._parents,t,n)},selectAll:function(e){var t=this._name,n=this._id;typeof e!=`function`&&(e=io(e));for(var r=this._groups,i=r.length,a=[],o=[],s=0;s<i;++s)for(var c=r[s],l=c.length,u,d=0;d<l;++d)if(u=c[d]){for(var f=e.call(u,u.__data__,d,c),p,m=J(u,n),h=0,g=f.length;h<g;++h)(p=f[h])&&ah(p,t,n,h,f,m);a.push(f),o.push(u)}return new Y(a,o,t,n)},selectChild:X.selectChild,selectChildren:X.selectChildren,filter:function(e){typeof e!=`function`&&(e=ao(e));for(var t=this._groups,n=t.length,r=Array(n),i=0;i<n;++i)for(var a=t[i],o=a.length,s=r[i]=[],c,l=0;l<o;++l)(c=a[l])&&e.call(c,c.__data__,l,a)&&s.push(c);return new Y(r,this._parents,this._name,this._id)},merge:function(e){if(e._id!==this._id)throw Error();for(var t=this._groups,n=e._groups,r=t.length,i=n.length,a=Math.min(r,i),o=Array(r),s=0;s<a;++s)for(var c=t[s],l=n[s],u=c.length,d=o[s]=Array(u),f,p=0;p<u;++p)(f=c[p]||l[p])&&(d[p]=f);for(;s<r;++s)o[s]=t[s];return new Y(o,this._parents,this._name,this._id)},selection:function(){return new uh(this._groups,this._parents)},transition:function(){for(var e=this._name,t=this._id,n=tg(),r=this._groups,i=r.length,a=0;a<i;++a)for(var o=r[a],s=o.length,c,l=0;l<s;++l)if(c=o[l]){var u=J(c,t);ah(c,e,n,l,o,{time:u.time+u.delay+u.duration,delay:0,duration:u.duration,ease:u.ease})}return new Y(r,this._parents,e,n)},call:X.call,nodes:X.nodes,node:X.node,size:X.size,empty:X.empty,each:X.each,on:function(e,t){var n=this._id;return arguments.length<2?J(this.node(),n).on.on(e):this.each(function(e,t,n){var r,i,a=(t+``).trim().split(/^|\s+/).every(function(e){var t=e.indexOf(`.`);return t>=0&&(e=e.slice(0,t)),!e||e===`start`})?oh:q;return function(){var o=a(this,e),s=o.on;s!==r&&(i=(r=s).copy()).on(t,n),o.on=i}}(n,e,t))},attr:function(e,t){var n=da(e),r=n===`transform`?cm:lh;return this.attrTween(e,typeof t==`function`?(n.local?function(e,t,n){var r,i,a;return function(){var o,s=n(this),c;return s==null?void this.removeAttributeNS(e.space,e.local):(o=this.getAttributeNS(e.space,e.local),c=s+``,o===c?null:o===r&&c===i?a:(i=c,a=t(r=o,s)))}}:function(e,t,n){var r,i,a;return function(){var o,s=n(this),c;return s==null?void this.removeAttribute(e):(o=this.getAttribute(e),c=s+``,o===c?null:o===r&&c===i?a:(i=c,a=t(r=o,s)))}})(n,r,ch(this,`attr.`+e,t)):t==null?(n.local?function(e){return function(){this.removeAttributeNS(e.space,e.local)}}:function(e){return function(){this.removeAttribute(e)}})(n):(n.local?function(e,t,n){var r,i=n+``,a;return function(){var o=this.getAttributeNS(e.space,e.local);return o===i?null:o===r?a:a=t(r=o,n)}}:function(e,t,n){var r,i=n+``,a;return function(){var o=this.getAttribute(e);return o===i?null:o===r?a:a=t(r=o,n)}})(n,r,t))},attrTween:function(e,t){var n=`attr.`+e;if(arguments.length<2)return(n=this.tween(n))&&n._value;if(t==null)return this.tween(n,null);if(typeof t!=`function`)throw Error();var r=da(e);return this.tween(n,(r.local?function(e,t){var n,r;function i(){var i=t.apply(this,arguments);return i!==r&&(n=(r=i)&&function(e,t){return function(n){this.setAttributeNS(e.space,e.local,t.call(this,n))}}(e,i)),n}return i._value=t,i}:function(e,t){var n,r;function i(){var i=t.apply(this,arguments);return i!==r&&(n=(r=i)&&function(e,t){return function(n){this.setAttribute(e,t.call(this,n))}}(e,i)),n}return i._value=t,i})(r,t))},style:function(e,t,n){var r=(e+=``)==`transform`?sm:lh;return t==null?this.styleTween(e,function(e,t){var n,r,i;return function(){var a=P(this,e),o=(this.style.removeProperty(e),P(this,e));return a===o?null:a===n&&o===r?i:i=t(n=a,r=o)}}(e,r)).on(`end.style.`+e,dh(e)):typeof t==`function`?this.styleTween(e,function(e,t,n){var r,i,a;return function(){var o=P(this,e),s=n(this),c=s+``;return s??(c=s=(this.style.removeProperty(e),P(this,e))),o===c?null:o===r&&c===i?a:(i=c,a=t(r=o,s))}}(e,r,ch(this,`style.`+e,t))).each(function(e,t){var n,r,i,a=`style.`+t,o=`end.`+a,s;return function(){var c=q(this,e),l=c.on,u=c.value[a]==null?s||=dh(t):void 0;(l!==n||i!==u)&&(r=(n=l).copy()).on(o,i=u),c.on=r}}(this._id,e)):this.styleTween(e,function(e,t,n){var r,i=n+``,a;return function(){var o=P(this,e);return o===i?null:o===r?a:a=t(r=o,n)}}(e,r,t),n).on(`end.style.`+e,null)},styleTween:function(e,t,n){var r=`style.`+(e+=``);if(arguments.length<2)return(r=this.tween(r))&&r._value;if(t==null)return this.tween(r,null);if(typeof t!=`function`)throw Error();return this.tween(r,function(e,t,n){var r,i;function a(){var a=t.apply(this,arguments);return a!==i&&(r=(i=a)&&function(e,t,n){return function(r){this.style.setProperty(e,t.call(this,r),n)}}(e,a,n)),r}return a._value=t,a}(e,t,n??``))},text:function(e){return this.tween(`text`,typeof e==`function`?function(e){return function(){var t=e(this);this.textContent=t??``}}(ch(this,`text`,e)):function(e){return function(){this.textContent=e}}(e==null?``:e+``))},textTween:function(e){var t=`text`;if(arguments.length<1)return(t=this.tween(t))&&t._value;if(e==null)return this.tween(t,null);if(typeof e!=`function`)throw Error();return this.tween(t,function(e){var t,n;function r(){var r=e.apply(this,arguments);return r!==n&&(t=(n=r)&&function(e){return function(t){this.textContent=e.call(this,t)}}(r)),t}return r._value=e,r}(e))},remove:function(){return this.on(`end.remove`,function(e){return function(){var t=this.parentNode;for(var n in this.__transition)if(+n!==e)return;t&&t.removeChild(this)}}(this._id))},tween:function(e,t){var n=this._id;if(e+=``,arguments.length<2){for(var r=J(this.node(),n).tween,i=0,a=r.length,o;i<a;++i)if((o=r[i]).name===e)return o.value;return null}return this.each((t==null?function(e,t){var n,r;return function(){var i=q(this,e),a=i.tween;if(a!==n){r=n=a;for(var o=0,s=r.length;o<s;++o)if(r[o].name===t){(r=r.slice()).splice(o,1);break}}i.tween=r}}:function(e,t,n){var r,i;if(typeof n!=`function`)throw Error();return function(){var a=q(this,e),o=a.tween;if(o!==r){i=(r=o).slice();for(var s={name:t,value:n},c=0,l=i.length;c<l;++c)if(i[c].name===t){i[c]=s;break}c===l&&i.push(s)}a.tween=i}})(n,e,t))},delay:function(e){var t=this._id;return arguments.length?this.each((typeof e==`function`?function(e,t){return function(){oh(this,e).delay=+t.apply(this,arguments)}}:function(e,t){return t=+t,function(){oh(this,e).delay=t}})(t,e)):J(this.node(),t).delay},duration:function(e){var t=this._id;return arguments.length?this.each((typeof e==`function`?function(e,t){return function(){q(this,e).duration=+t.apply(this,arguments)}}:function(e,t){return t=+t,function(){q(this,e).duration=t}})(t,e)):J(this.node(),t).duration},ease:function(e){var t=this._id;return arguments.length?this.each(function(e,t){if(typeof t!=`function`)throw Error();return function(){q(this,e).ease=t}}(t,e)):J(this.node(),t).ease},easeVarying:function(e){if(typeof e!=`function`)throw Error();return this.each(function(e,t){return function(){var n=t.apply(this,arguments);if(typeof n!=`function`)throw Error();q(this,e).ease=n}}(this._id,e))},end:function(){var e,t,n=this,r=n._id,i=n.size();return new Promise(function(a,o){var s={value:o},c={value:function(){--i===0&&a()}};n.each(function(){var n=q(this,r),i=n.on;i!==e&&((t=(e=i).copy())._.cancel.push(s),t._.interrupt.push(s),t._.end.push(c)),n.on=t}),i===0&&a()})},[Symbol.iterator]:X[Symbol.iterator]};var ng={time:null,delay:0,duration:250,ease:function(e){return((e*=2)<=1?e*e*e:(e-=2)*e*e+2)/2}};function rg(e,t){for(var n;!(n=e.__transition)||!(n=n[t]);)if(!(e=e.parentNode))throw Error(`transition ${t} not found`);return n}tl.prototype.interrupt=function(e){return this.each(function(){sh(this,e)})},tl.prototype.transition=function(e){var t,n;e instanceof Y?(t=e._id,e=e._name):(t=tg(),(n=ng).time=ou(),e=e==null?null:e+``);for(var r=this._groups,i=r.length,a=0;a<i;++a)for(var o=r[a],s=o.length,c,l=0;l<s;++l)(c=o[l])&&ah(c,e,t,l,o,n||rg(c,t));return new Y(r,this._parents,e,t)};var ig={capture:!0,passive:!1};function ag(e){e.preventDefault(),e.stopImmediatePropagation()}var og=e=>()=>e;function sg(e,{sourceEvent:t,target:n,transform:r,dispatch:i}){Object.defineProperties(this,{type:{value:e,enumerable:!0,configurable:!0},sourceEvent:{value:t,enumerable:!0,configurable:!0},target:{value:n,enumerable:!0,configurable:!0},transform:{value:r,enumerable:!0,configurable:!0},_:{value:i}})}function Z(e,t,n){this.k=e,this.x=t,this.y=n}Z.prototype={constructor:Z,scale:function(e){return e===1?this:new Z(this.k*e,this.x,this.y)},translate:function(e,t){return e===0&t===0?this:new Z(this.k,this.x+this.k*e,this.y+this.k*t)},apply:function(e){return[e[0]*this.k+this.x,e[1]*this.k+this.y]},applyX:function(e){return e*this.k+this.x},applyY:function(e){return e*this.k+this.y},invert:function(e){return[(e[0]-this.x)/this.k,(e[1]-this.y)/this.k]},invertX:function(e){return(e-this.x)/this.k},invertY:function(e){return(e-this.y)/this.k},rescaleX:function(e){return e.copy().domain(e.range().map(this.invertX,this).map(e.invert,e))},rescaleY:function(e){return e.copy().domain(e.range().map(this.invertY,this).map(e.invert,e))},toString:function(){return`translate(`+this.x+`,`+this.y+`) scale(`+this.k+`)`}};var cg=new Z(1,0,0);function lg(e){e.stopImmediatePropagation()}function ug(e){e.preventDefault(),e.stopImmediatePropagation()}function dg(e){return(!e.ctrlKey||e.type===`wheel`)&&!e.button}function e_(){var e=this;return e instanceof SVGElement?(e=e.ownerSVGElement||e).hasAttribute(`viewBox`)?(e=e.viewBox.baseVal,[[e.x,e.y],[e.x+e.width,e.y+e.height]]):[[0,0],[e.width.baseVal.value,e.height.baseVal.value]]:[[0,0],[e.clientWidth,e.clientHeight]]}function t_(){return this.__zoom||cg}function n_(e){return-e.deltaY*(e.deltaMode===1?.05:e.deltaMode?1:.002)*(e.ctrlKey?10:1)}function r_(){return navigator.maxTouchPoints||`ontouchstart`in this}function i_(e,t,n){var r=e.invertX(t[0][0])-n[0][0],i=e.invertX(t[1][0])-n[1][0],a=e.invertY(t[0][1])-n[0][1],o=e.invertY(t[1][1])-n[1][1];return e.translate(i>r?(r+i)/2:Math.min(0,r)||Math.max(0,i),o>a?(a+o)/2:Math.min(0,a)||Math.max(0,o))}function a_(e){var t=0,n=e.children,r=n&&n.length;if(!r)t=1;else for(;--r>=0;)t+=n[r].value;e.value=t}function o_(e,t){if(e===t)return e;var n=e.ancestors(),r=t.ancestors(),i=null;for(e=n.pop(),t=r.pop();e===t;)i=e,e=n.pop(),t=r.pop();return i}function s_(e,t){e instanceof Map?(e=[void 0,e],t===void 0&&(t=l_)):t===void 0&&(t=c_);for(var n=new e1(e),r,i=[n],a,o,s,c;r=i.pop();)if((o=t(r.data))&&(c=(o=Array.from(o)).length))for(r.children=o,s=c-1;s>=0;--s)i.push(a=o[s]=new e1(o[s])),a.parent=r,a.depth=r.depth+1;return n.eachBefore(d_)}function c_(e){return e.children}function l_(e){return Array.isArray(e)?e[1]:null}function u_(e){e.data.value!==void 0&&(e.value=e.data.value),e.data=e.data.data}function d_(e){var t=0;do e.height=t;while((e=e.parent)&&e.height<++t)}function e1(e){this.data=e,this.depth=this.height=0,this.parent=null}function t1(e,t,n,r,i){for(var a=e.children,o,s=-1,c=a.length,l=e.value&&(r-t)/e.value;++s<c;)o=a[s],o.y0=n,o.y1=i,o.x0=t,o.x1=t+=o.value*l}function n1(e,t){return e.parent===t.parent?1:2}function r1(e){var t=e.children;return t?t[0]:e.t}function i1(e){var t=e.children;return t?t[t.length-1]:e.t}function a1(e,t,n){var r=n/(t.i-e.i);t.c-=r,t.s+=n,e.c+=r,t.z+=n,t.m+=n}function o1(e,t,n){return e.a.parent===t.parent?e.a:n}function s1(e,t){this._=e,this.parent=null,this.children=null,this.A=null,this.a=this,this.z=0,this.m=0,this.c=0,this.s=0,this.t=null,this.i=t}(function(e){for(;!e.__zoom;)if(!(e=e.parentNode))return cg;return e.__zoom}).prototype=Z.prototype,e1.prototype=s_.prototype={constructor:e1,count:function(){return this.eachAfter(a_)},each:function(e,t){let n=-1;for(let r of this)e.call(t,r,++n,this);return this},eachAfter:function(e,t){for(var n=this,r=[n],i=[],a,o,s,c=-1;n=r.pop();)if(i.push(n),a=n.children)for(o=0,s=a.length;o<s;++o)r.push(a[o]);for(;n=i.pop();)e.call(t,n,++c,this);return this},eachBefore:function(e,t){for(var n=this,r=[n],i,a,o=-1;n=r.pop();)if(e.call(t,n,++o,this),i=n.children)for(a=i.length-1;a>=0;--a)r.push(i[a]);return this},find:function(e,t){let n=-1;for(let r of this)if(e.call(t,r,++n,this))return r},sum:function(e){return this.eachAfter(function(t){for(var n=+e(t.data)||0,r=t.children,i=r&&r.length;--i>=0;)n+=r[i].value;t.value=n})},sort:function(e){return this.eachBefore(function(t){t.children&&t.children.sort(e)})},path:function(e){for(var t=this,n=o_(t,e),r=[t];t!==n;)t=t.parent,r.push(t);for(var i=r.length;e!==n;)r.splice(i,0,e),e=e.parent;return r},ancestors:function(){for(var e=this,t=[e];e=e.parent;)t.push(e);return t},descendants:function(){return Array.from(this)},leaves:function(){var e=[];return this.eachBefore(function(t){t.children||e.push(t)}),e},links:function(){var e=this,t=[];return e.each(function(n){n!==e&&t.push({source:n.parent,target:n})}),t},copy:function(){return s_(this).eachBefore(u_)},[Symbol.iterator]:function*(){var e=this,t,n=[e],r,i,a;do for(t=n.reverse(),n=[];e=t.pop();)if(yield e,r=e.children)for(i=0,a=r.length;i<a;++i)n.push(r[i]);while(n.length)}},s1.prototype=Object.create(e1.prototype);function c1(e,t,n,r,i){for(var a=e.children,o,s=-1,c=a.length,l=e.value&&(i-n)/e.value;++s<c;)o=a[s],o.x0=t,o.x1=r,o.y0=n,o.y1=n+=o.value*l}var l1=(1+Math.sqrt(5))/2;function u1(e,t,n,r,i,a){for(var o=[],s=t.children,c,l,u=0,d=0,f=s.length,p,m,h=t.value,g,_,v,M,b,R,U;u<f;){p=i-n,m=a-r;do g=s[d++].value;while(!g&&d<f);for(_=v=g,R=Math.max(m/p,p/m)/(h*e),U=g*g*R,b=Math.max(v/U,U/_);d<f;++d){if(g+=l=s[d].value,l<_&&(_=l),l>v&&(v=l),U=g*g*R,(M=Math.max(v/U,U/_))>b){g-=l;break}b=M}o.push(c={value:g,dice:p<m,children:s.slice(u,d)}),c.dice?t1(c,n,r,i,h?r+=m*g/h:a):c1(c,n,r,h?n+=p*g/h:i,a),h-=g,u=d}return o}(function e(t){function n(e,n,r,i,a){u1(t,e,n,r,i,a)}return n.ratio=function(t){return e((t=+t)>1?t:1)},n})(l1),(function e(t){function n(e,n,r,i,a){if((o=e._squarify)&&o.ratio===t)for(var o,s,c,l,u=-1,d,f=o.length,p=e.value;++u<f;){for(s=o[u],c=s.children,l=s.value=0,d=c.length;l<d;++l)s.value+=c[l].value;s.dice?t1(s,n,r,i,p?r+=(a-r)*s.value/p:a):c1(s,n,r,p?n+=(i-n)*s.value/p:i,a),p-=s.value}else e._squarify=o=u1(t,e,n,r,i,a),o.ratio=t}return n.ratio=function(t){return e((t=+t)>1?t:1)},n})(l1);var d1={comfortable:{breadth:132,depth:150},compact:{breadth:92,depth:112}},e0=`\0root`,t0=()=>({positions:new Map,bounds:{minX:0,minY:0,maxX:0,maxY:0}}),n0=(e,t,n)=>n===`vertical`?{x:e,y:t}:{x:t,y:e};function r0(e){let t={minX:1/0,minY:1/0,maxX:-1/0,maxY:-1/0};for(let n of e.values())t.minX=Math.min(t.minX,n.x),t.minY=Math.min(t.minY,n.y),t.maxX=Math.max(t.maxX,n.x),t.maxY=Math.max(t.maxY,n.y);return{positions:e,bounds:t}}function i0(e,t,n,r=`tree`){return r===`tiered`?function(e,t,n){if(e.roots.length===0)return t0();let{breadth:r,depth:i}=d1[t],a=new Map,o=[...e.roots].reverse(),s=[],c=Array(o0).fill(0);for(;o.length>0;){let t=o.pop();s.push(t);let n=s0(e.visuals.get(t)),r=e.parentOf.get(t),i=r===void 0?void 0:a.get(r),l=Math.max(n,i?.tier??n),u={tier:l,sub:i?.tier===l?i.sub+1:0};a.set(t,u),c[u.tier]=Math.max(c[u.tier],u.sub+1);for(let n of e.uplinks.get(t)??[])s.push(n),a.set(n,{tier:a0.wan,sub:0}),c[a0.wan]=1;o.push(...[...e.children.get(t)??[]].reverse())}let l=[],u=0;for(let e of c)l.push(u),u+=e;let d=Array.from({length:u},()=>[]);for(let e of s){let{tier:t,sub:n}=a.get(e);d[l[t]+n].push(e)}let f=new Map;return d.forEach((e,t)=>{e.forEach((a,o)=>{let s=(o-(e.length-1)/2)*r;f.set(a,n0(s,t*i,n))})}),r0(f)}(e,t,n):function(e,t,n){if(e.roots.length===0)return t0();let{breadth:r,depth:i}=d1[t],a=s_(e0,t=>t===e0?e.roots:e.children.get(t)),o=function(){var e=n1,t=1,n=1,r=null;function i(i){var c=function(e){for(var t=new s1(e,0),n,r=[t],i,a,o,s;n=r.pop();)if(a=n._.children)for(n.children=Array(s=a.length),o=s-1;o>=0;--o)r.push(i=n.children[o]=new s1(a[o],o)),i.parent=n;return(t.parent=new s1(null,0)).children=[t],t}(i);if(c.eachAfter(a),c.parent.m=-c.z,c.eachBefore(o),r)i.eachBefore(s);else{var l=i,u=i,d=i;i.eachBefore(function(e){e.x<l.x&&(l=e),e.x>u.x&&(u=e),e.depth>d.depth&&(d=e)});var f=l===u?1:e(l,u)/2,p=f-l.x,m=t/(u.x+f+p),h=n/(d.depth||1);i.eachBefore(function(e){e.x=(e.x+p)*m,e.y=e.depth*h})}return i}function a(t){var n=t.children,r=t.parent.children,i=t.i?r[t.i-1]:null;if(n){(function(e){for(var t=0,n=0,r=e.children,i=r.length,a;--i>=0;)a=r[i],a.z+=t,a.m+=t,t+=a.s+(n+=a.c)})(t);var a=(n[0].z+n[n.length-1].z)/2;i?(t.z=i.z+e(t._,i._),t.m=t.z-a):t.z=a}else i&&(t.z=i.z+e(t._,i._));t.parent.A=function(t,n,r){if(n){for(var i=t,a=t,o=n,s=i.parent.children[0],c=i.m,l=a.m,u=o.m,d=s.m,f;o=i1(o),i=r1(i),o&&i;)s=r1(s),a=i1(a),a.a=t,(f=o.z+u-i.z-c+e(o._,i._))>0&&(a1(o1(o,t,r),t,f),c+=f,l+=f),u+=o.m,c+=i.m,d+=s.m,l+=a.m;o&&!i1(a)&&(a.t=o,a.m+=u-l),i&&!r1(s)&&(s.t=i,s.m+=c-d,r=t)}return r}(t,i,t.parent.A||r[0])}function o(e){e._.x=e.z+e.parent.m,e.m+=e.parent.m}function s(e){e.x*=t,e.y=e.depth*n}return i.separation=function(t){return arguments.length?(e=t,i):e},i.size=function(e){return arguments.length?(r=!1,t=+e[0],n=+e[1],i):r?null:[t,n]},i.nodeSize=function(e){return arguments.length?(r=!0,t=+e[0],n=+e[1],i):r?[t,n]:null},i}().nodeSize([r,i]).separation((e,t)=>e.parent===t.parent?1:1.25)(a),s=new Map,c=new Map;for(let t of o.descendants()){if(t.data===e0)continue;let a=(t.depth-1)*i;s.set(t.data,n0(t.x,a,n));let o=e.uplinks.get(t.data)??[];if(o.length===0)continue;let l=c.get(a-i)??[];c.set(a-i,l),o.forEach((e,n)=>l.push({id:e,along:t.x+(n-(o.length-1)/2)*r}))}for(let[e,t]of c)t.sort((e,t)=>e.along-t.along),t.forEach((i,a)=>{a>0&&(i.along=Math.max(i.along,t[a-1].along+r)),s.set(i.id,n0(i.along,e,n))});return r0(s)}(e,t,n)}var a0={wan:0,gateway:1,switch:2,access_point:3,other:4,client:5},o0=a0.client+1,s0=e=>e.type===`group`?a0.client:a0[e.node.kind]??a0.other;function c0(e,t,n,r=48){let i=Math.max(e.maxX-e.minX,1),a=Math.max(e.maxY-e.minY,1),o=Math.min(1.5,Math.max(.2,Math.min((t-2*r)/i,(n-2*r)/a))),s=(e.minX+e.maxX)/2,c=(e.minY+e.maxY)/2;return{k:o,x:t/2-s*o,y:n/2-c*o}}function l0(e,t,n,r,i=120){let a=new Set;for(let[o,s]of e.positions){let e=s.x*t.k+t.x,c=s.y*t.k+t.y;e>=-i&&e<=n+i&&c>=-i&&c<=r+i&&a.add(o)}return a}var u0={comfortable:22,compact:16},d0=250,ev=22,tv=class extends A{static properties={model:{attribute:!1},density:{attribute:!1},orientation:{attribute:!1},layoutMode:{attribute:!1},showLabels:{attribute:!1},selectedId:{attribute:!1},localize:{attribute:!1},siteName:{attribute:!1},ctrlZoom:{attribute:!1},reducedMotion:{attribute:!1},focusId:{state:!0},hintVisible:{state:!0}};layout;entering=new Set;exiting=new Map;lastVisuals=new Map;exitTimer;hintTimer;transform={x:0,y:0,k:1};width=0;height=0;fitted=!1;zoomBehavior;resizeObserver;gesture=new ca;constructor(){super(),this.density=`comfortable`,this.orientation=`vertical`,this.layoutMode=`tree`,this.showLabels=!0,this.siteName=``,this.ctrlZoom=!0,this.reducedMotion=!1,this.hintVisible=!1}connectedCallback(){super.connectedCallback(),this.resizeObserver=new ResizeObserver(e=>{let t=e[0]?.contentRect;t&&this.setViewportSize(t.width,t.height)}),this.resizeObserver.observe(this)}disconnectedCallback(){super.disconnectedCallback(),this.resizeObserver?.disconnect(),this.exitTimer!==void 0&&clearTimeout(this.exitTimer),this.hintTimer!==void 0&&clearTimeout(this.hintTimer),this.exitTimer=void 0,this.hintTimer=void 0}setViewportSize(e,t){this.width=e,this.height=t,this.fitted?this.needsCulling&&this.requestUpdate():this.tryInitialFit()}get needsCulling(){return(this.layout?.positions.size??0)>300}get svgEl(){return this.renderRoot.querySelector(`svg.canvas`)}willUpdate(e){if(e.has(`layoutMode`)&&(this.fitted=!1),this.model&&(e.has(`model`)||e.has(`density`)||e.has(`orientation`)||e.has(`layoutMode`))){let e=i0(this.model,this.density,this.orientation,this.layoutMode),t=this.layout;this.entering=new Set(t?[...e.positions.keys()].filter(e=>!t.positions.has(e)):[]);for(let t of e.positions.keys())this.exiting.delete(t);if(t&&!this.reducedMotion){for(let[n,r]of t.positions){let t=this.lastVisuals.get(n);!e.positions.has(n)&&t&&this.exiting.set(n,{point:r,visual:t})}this.scheduleExitCleanup()}this.layout=e,this.lastVisuals=new Map(this.model.visuals),this.focusId!==void 0&&this.model.visuals.has(this.focusId)||(this.focusId=this.model.roots[0])}}firstUpdated(){let e=this.svgEl;e&&(this.zoomBehavior=function(){var e=dg,t=e_,n=i_,r=n_,i=r_,a=[0,1/0],o=[[-1/0,-1/0],[1/0,1/0]],s=250,c=dm,l=al(`start`,`zoom`,`end`),u,d,f,p=500,m=150,h=0,g=10;function _(e){e.property(`__zoom`,t_).on(`wheel.zoom`,ee,{passive:!1}).on(`mousedown.zoom`,w).on(`dblclick.zoom`,te).filter(i).on(`touchstart.zoom`,ne).on(`touchmove.zoom`,T).on(`touchend.zoom touchcancel.zoom`,E).style(`-webkit-tap-highlight-color`,`rgba(0,0,0,0)`)}function v(e,t){return(t=Math.max(a[0],Math.min(a[1],t)))===e.k?e:new Z(t,e.x,e.y)}function M(e,t,n){var r=t[0]-n[0]*e.k,i=t[1]-n[1]*e.k;return r===e.x&&i===e.y?e:new Z(e.k,r,i)}function b(e){return[(+e[0][0]+ +e[1][0])/2,(+e[0][1]+ +e[1][1])/2]}function R(e,n,r,i){e.on(`start.zoom`,function(){U(this,arguments).event(i).start()}).on(`interrupt.zoom end.zoom`,function(){U(this,arguments).event(i).end()}).tween(`zoom`,function(){var e=this,a=arguments,o=U(e,a).event(i),s=t.apply(e,a),l=r==null?b(s):typeof r==`function`?r.apply(e,a):r,u=Math.max(s[1][0]-s[0][0],s[1][1]-s[0][1]),d=e.__zoom,f=typeof n==`function`?n.apply(e,a):n,p=c(d.invert(l).concat(u/d.k),f.invert(l).concat(u/f.k));return function(e){if(e===1)e=f;else{var t=p(e),n=u/t[2];e=new Z(n,l[0]-t[0]*n,l[1]-t[1]*n)}o.zoom(null,e)}})}function U(e,t,n){return!n&&e.__zooming||new C(e,t)}function C(e,n){this.that=e,this.args=n,this.active=0,this.sourceEvent=null,this.extent=t.apply(e,n),this.taps=0}function ee(t,...i){if(e.apply(this,arguments)){var s=U(this,i).event(t),c=this.__zoom,l=Math.max(a[0],Math.min(a[1],c.k*2**r.apply(this,arguments))),u=L(t);if(s.wheel)(s.mouse[0][0]!==u[0]||s.mouse[0][1]!==u[1])&&(s.mouse[1]=c.invert(s.mouse[0]=u)),clearTimeout(s.wheel);else if(c.k===l)return;else s.mouse=[u,c.invert(u)],sh(this),s.start();ug(t),s.wheel=setTimeout(function(){s.wheel=null,s.end()},m),s.zoom(`mouse`,n(M(v(c,l),s.mouse[0],s.mouse[1]),s.extent,o))}}function w(t,...r){if(!f&&e.apply(this,arguments)){var i=t.currentTarget,a=U(this,r,!0).event(t),s=I(t.view).on(`mousemove.zoom`,function(e){if(ug(e),!a.moved){var t=e.clientX-l,r=e.clientY-u;a.moved=t*t+r*r>h}a.event(e).zoom(`mouse`,n(M(a.that.__zoom,a.mouse[0]=L(e,i),a.mouse[1]),a.extent,o))},!0).on(`mouseup.zoom`,function(e){s.on(`mousemove.zoom mouseup.zoom`,null),function(e,t){var n=e.document.documentElement,r=I(e).on(`dragstart.drag`,null);t&&(r.on(`click.drag`,ag,ig),setTimeout(function(){r.on(`click.drag`,null)},0)),`onselectstart`in n?r.on(`selectstart.drag`,null):(n.style.MozUserSelect=n.__noselect,delete n.__noselect)}(e.view,a.moved),ug(e),a.event(e).end()},!0),c=L(t,i),l=t.clientX,u=t.clientY;(function(e){var t=e.document.documentElement,n=I(e).on(`dragstart.drag`,ag,ig);`onselectstart`in t?n.on(`selectstart.drag`,ag,ig):(t.__noselect=t.style.MozUserSelect,t.style.MozUserSelect=`none`)})(t.view),lg(t),a.mouse=[c,this.__zoom.invert(c)],sh(this),a.start()}}function te(r,...i){if(e.apply(this,arguments)){var a=this.__zoom,c=L(r.changedTouches?r.changedTouches[0]:r,this),l=a.invert(c),u=a.k*(r.shiftKey?.5:2),d=n(M(v(a,u),c,l),t.apply(this,i),o);ug(r),s>0?I(this).transition().duration(s).call(R,d,c,r):I(this).call(_.transform,d,c,r)}}function ne(t,...n){if(e.apply(this,arguments)){var r=t.touches,i=r.length,a=U(this,n,t.changedTouches.length===i).event(t),o,s,c,l;for(lg(t),s=0;s<i;++s)c=r[s],l=L(c,this),l=[l,this.__zoom.invert(l),c.identifier],a.touch0?!a.touch1&&a.touch0[2]!==l[2]&&(a.touch1=l,a.taps=0):(a.touch0=l,o=!0,a.taps=1+!!u);u&&=clearTimeout(u),o&&(a.taps<2&&(d=l[0],u=setTimeout(function(){u=null},p)),sh(this),a.start())}}function T(e,...t){if(this.__zooming){var r=U(this,t).event(e),i=e.changedTouches,a=i.length,s,c,l,u;for(ug(e),s=0;s<a;++s)c=i[s],l=L(c,this),r.touch0&&r.touch0[2]===c.identifier?r.touch0[0]=l:r.touch1&&r.touch1[2]===c.identifier&&(r.touch1[0]=l);if(c=r.that.__zoom,r.touch1){var d=r.touch0[0],f=r.touch0[1],p=r.touch1[0],m=r.touch1[1],h=(h=p[0]-d[0])*h+(h=p[1]-d[1])*h,g=(g=m[0]-f[0])*g+(g=m[1]-f[1])*g;c=v(c,Math.sqrt(h/g)),l=[(d[0]+p[0])/2,(d[1]+p[1])/2],u=[(f[0]+m[0])/2,(f[1]+m[1])/2]}else if(r.touch0)l=r.touch0[0],u=r.touch0[1];else return;r.zoom(`touch`,n(M(c,l,u),r.extent,o))}}function E(e,...t){if(this.__zooming){var n=U(this,t).event(e),r=e.changedTouches,i=r.length,a,o;for(lg(e),f&&clearTimeout(f),f=setTimeout(function(){f=null},p),a=0;a<i;++a)o=r[a],n.touch0&&n.touch0[2]===o.identifier?delete n.touch0:n.touch1&&n.touch1[2]===o.identifier&&delete n.touch1;if(n.touch1&&!n.touch0&&(n.touch0=n.touch1,delete n.touch1),n.touch0)n.touch0[1]=this.__zoom.invert(n.touch0[0]);else if(n.end(),n.taps===2&&(o=L(o,this),Math.hypot(d[0]-o[0],d[1]-o[1])<g)){var s=I(this).on(`dblclick.zoom`);s&&s.apply(this,arguments)}}}return _.transform=function(e,t,n,r){var i=e.selection?e.selection():e;i.property(`__zoom`,t_),e===i?i.interrupt().each(function(){U(this,arguments).event(r).start().zoom(null,typeof t==`function`?t.apply(this,arguments):t).end()}):R(e,t,n,r)},_.scaleBy=function(e,t,n,r){_.scaleTo(e,function(){return this.__zoom.k*(typeof t==`function`?t.apply(this,arguments):t)},n,r)},_.scaleTo=function(e,r,i,a){_.transform(e,function(){var e=t.apply(this,arguments),a=this.__zoom,s=i==null?b(e):typeof i==`function`?i.apply(this,arguments):i,c=a.invert(s),l=typeof r==`function`?r.apply(this,arguments):r;return n(M(v(a,l),s,c),e,o)},i,a)},_.translateBy=function(e,r,i,a){_.transform(e,function(){return n(this.__zoom.translate(typeof r==`function`?r.apply(this,arguments):r,typeof i==`function`?i.apply(this,arguments):i),t.apply(this,arguments),o)},null,a)},_.translateTo=function(e,r,i,a,s){_.transform(e,function(){var e=t.apply(this,arguments),s=this.__zoom,c=a==null?b(e):typeof a==`function`?a.apply(this,arguments):a;return n(cg.translate(c[0],c[1]).scale(s.k).translate(typeof r==`function`?-r.apply(this,arguments):-r,typeof i==`function`?-i.apply(this,arguments):-i),e,o)},a,s)},C.prototype={event:function(e){return e&&(this.sourceEvent=e),this},start:function(){return++this.active===1&&(this.that.__zooming=this,this.emit(`start`)),this},zoom:function(e,t){return this.mouse&&e!==`mouse`&&(this.mouse[1]=t.invert(this.mouse[0])),this.touch0&&e!==`touch`&&(this.touch0[1]=t.invert(this.touch0[0])),this.touch1&&e!==`touch`&&(this.touch1[1]=t.invert(this.touch1[0])),this.that.__zoom=t,this.emit(`zoom`),this},end:function(){return--this.active===0&&(delete this.that.__zooming,this.emit(`end`)),this},emit:function(e){var t=I(this.that).datum();l.call(e,this.that,new sg(e,{sourceEvent:this.sourceEvent,target:_,transform:this.that.__zoom,dispatch:l}),t)}},_.wheelDelta=function(e){return arguments.length?(r=typeof e==`function`?e:og(+e),_):r},_.filter=function(t){return arguments.length?(e=typeof t==`function`?t:og(!!t),_):e},_.touchable=function(e){return arguments.length?(i=typeof e==`function`?e:og(!!e),_):i},_.extent=function(e){return arguments.length?(t=typeof e==`function`?e:og([[+e[0][0],+e[0][1]],[+e[1][0],+e[1][1]]]),_):t},_.scaleExtent=function(e){return arguments.length?(a[0]=+e[0],a[1]=+e[1],_):[a[0],a[1]]},_.translateExtent=function(e){return arguments.length?(o[0][0]=+e[0][0],o[1][0]=+e[1][0],o[0][1]=+e[0][1],o[1][1]=+e[1][1],_):[[o[0][0],o[0][1]],[o[1][0],o[1][1]]]},_.constrain=function(e){return arguments.length?(n=e,_):n},_.duration=function(e){return arguments.length?(s=+e,_):s},_.interpolate=function(e){return arguments.length?(c=e,_):c},_.on=function(){var e=l.on.apply(l,arguments);return e===l?_:e},_.clickDistance=function(e){return arguments.length?(h=(e=+e)*e,_):Math.sqrt(h)},_.tapDistance=function(e){return arguments.length?(g=+e,_):g},_}().scaleExtent([.2,4]).extent(()=>[[0,0],[Math.max(this.width,1),Math.max(this.height,1)]]).filter(e=>{let t=function(e,t){return e.type===`wheel`?t&&!e.ctrlKey&&!e.metaKey?`hint`:`zoom`:e.ctrlKey||(e.button??0)!==0?`ignore`:`zoom`}(e,this.ctrlZoom);return t===`hint`&&this.flashHint(),t===`zoom`}).on(`zoom`,e=>this.onZoom(e.transform)).on(`end`,()=>{this.needsCulling&&this.requestUpdate()}),I(e).call(this.zoomBehavior).on(`dblclick.zoom`,null),this.tryInitialFit())}updated(){this.tryInitialFit()}tryInitialFit(){this.fitted||!this.layout||!this.zoomBehavior||this.width<=0||this.height<=0||(this.fitted=!0,this.fit(!1))}onZoom(e){this.transform={x:e.x,y:e.y,k:e.k},this.renderRoot.querySelector(`g.viewport`)?.setAttribute(`transform`,this.transformAttr())}transformAttr(){let{x:e,y:t,k:n}=this.transform;return`translate(${e},${t}) scale(${n})`}fit(e=!0){let t=this.svgEl;if(!this.layout||!this.zoomBehavior||!t)return;let n=c0(this.layout.bounds,this.width,this.height),r=cg.translate(n.x,n.y).scale(n.k);e&&!this.reducedMotion?this.zoomBehavior.transform(I(t).transition().duration(300),r):this.zoomBehavior.transform(I(t),r)}zoomBy(e){let t=this.svgEl;this.zoomBehavior&&t&&(this.reducedMotion?this.zoomBehavior.scaleBy(I(t),e):this.zoomBehavior.scaleBy(I(t).transition().duration(200),e))}async focusNode(e){this.focusId=e,await this.updateComplete;let t=this.layout?.positions.get(e),n=this.svgEl;if(t&&n&&this.zoomBehavior&&this.width>0){let e=t.x*this.transform.k+this.transform.x,r=t.y*this.transform.k+this.transform.y;(e<40||e>this.width-40||r<40||r>this.height-40)&&(this.zoomBehavior.translateTo(I(n),t.x,t.y),await this.updateComplete)}for(let t of this.renderRoot.querySelectorAll(`g.nodes g.node`))t.getAttribute(`data-id`)===e&&t.focus()}flashHint(){this.hintVisible=!0,this.hintTimer!==void 0&&clearTimeout(this.hintTimer),this.hintTimer=setTimeout(()=>{this.hintVisible=!1},1500)}scheduleExitCleanup(){this.exiting.size!==0&&this.exitTimer===void 0&&(this.exitTimer=setTimeout(()=>{this.exitTimer=void 0,this.exiting.clear(),this.requestUpdate()},d0))}highlightedPath(){let e=new Set,t=this.model;if(!t||this.selectedId===void 0)return e;let n=t.visuals.has(this.selectedId)?this.selectedId:cr(t,this.selectedId)?.id;for(;n!==void 0;)e.add(n),n=t.parentOf.get(n)??t.uplinkOwner.get(n);return e}onKeydown(e){let t=this.model;if(!t)return;let n=function(e,t,n,r){let i=r===`vertical`,a={parent:i?`ArrowUp`:`ArrowLeft`,child:i?`ArrowDown`:`ArrowRight`,previous:i?`ArrowLeft`:`ArrowUp`,next:i?`ArrowRight`:`ArrowDown`};if(!Object.values(a).includes(n))return;if(t===void 0||!e.visuals.has(t))return e.roots[0];let o=function(e,t){let n=e.uplinkOwner.get(t);if(n!==void 0)return e.uplinks.get(n);let r=e.parentOf.get(t);return r===void 0?e.roots:e.children.get(r)??[]}(e,t),s=o.indexOf(t);switch(n){case a.parent:return e.parentOf.get(t)??e.uplinks.get(t)?.[0]??t;case a.child:return e.children.get(t)?.[0]??e.uplinkOwner.get(t)??t;case a.previous:return o[s-1]??t;default:return o[s+1]??t}}(t,this.focusId,e.key,this.orientation);n===void 0?(e.key===`Enter`||e.key===` `)&&this.focusId!==void 0?(e.preventDefault(),w(this,`uit-activate`,{id:this.focusId})):e.key===`+`||e.key===`=`?(e.preventDefault(),this.zoomBy(1.25)):e.key===`-`?(e.preventDefault(),this.zoomBy(.8)):e.key===`0`?(e.preventDefault(),this.fit()):(e.key===`ContextMenu`||e.key===`F10`&&e.shiftKey)&&this.focusId!==void 0&&(e.preventDefault(),w(this,`uit-context`,{id:this.focusId})):(e.preventDefault(),this.focusNode(n))}onPointerDown(e){this.gesture.down(e)}onPointerMove(e){this.gesture.move(e)}onPointerEnd(e){this.gesture.end(e)}onContextMenu(e,t){e.preventDefault(),this.gesture.allowsMenu&&w(this,`uit-context`,{id:t})}render(){let{model:e,layout:t,localize:n}=this;if(!e||!t||!n)return k;let r=u0[this.density],i=[...t.positions.keys()],a=[...e.links.values()],o=e.uplinkLinks;if(this.needsCulling&&this.width>0){let e=l0(t,this.transform,this.width,this.height);this.focusId!==void 0&&e.add(this.focusId),this.selectedId!==void 0&&e.add(this.selectedId),i=i.filter(t=>e.has(t));let n=t=>e.has(t.childId)||e.has(t.parentId);a=a.filter(n),o=o.filter(n)}let s=this.highlightedPath();return D`
      <svg
        class="canvas ${this.reducedMotion?`still`:``}"
        role="application"
        aria-roledescription=${n(`graph.roledescription`)}
        aria-label=${n(`graph.label`,{site:this.siteName,devices:e.stats.devices,clients:e.stats.clients})}
        @keydown=${this.onKeydown}
        @pointerdown=${this.onPointerDown}
        @pointermove=${this.onPointerMove}
        @pointerup=${this.onPointerEnd}
        @pointercancel=${this.onPointerEnd}
      >
        <g class="viewport" transform=${this.transformAttr()}>
          <g class="links">
            ${N(a,e=>e.childId,e=>this.renderLink(e,t,s))}
            ${N(o,e=>e.parentId,e=>this.renderLink(e,t,s,!0))}
          </g>
          <g class="nodes">
            ${N(i,e=>e,n=>this.renderNode(e,e.visuals.get(n),t.positions.get(n),r,s,!0))}
          </g>
          <g class="exits" aria-hidden="true">
            ${N([...this.exiting],([e])=>e,([,t])=>this.renderGhost(e,t,r))}
          </g>
        </g>
      </svg>
      <div class="hint" aria-hidden="true" ?hidden=${!this.hintVisible}>
        ${n(`zoom.hint`)}
      </div>
    `}renderLink(e,t,n,r=!1){let i=t.positions.get(e.parentId),a=t.positions.get(e.childId);if(!i||!a)return k;let o=this.orientation===`vertical`?(i.y+a.y)/2:(i.x+a.x)/2,s=this.orientation===`vertical`?`M${i.x},${i.y} C${i.x},${o} ${a.x},${o} ${a.x},${a.y}`:`M${i.x},${i.y} C${o},${i.y} ${o},${a.y} ${a.x},${a.y}`,c=this.showLabels?function(e){if(!e)return``;let t=[];return e.parent_port!==void 0&&t.push(`p${e.parent_port}`),e.speed_mbps&&t.push(ii(e.speed_mbps)),e.poe_power_w!==void 0&&t.push(`PoE`),t.join(` · `)}(e.edge):``,l=[`link`,e.edge?.medium??`unknown`,e.viaHidden.length>0?`via-hidden`:``,n.has(r?e.parentId:e.childId)?`on-path`:``,r&&this.model?.nodes.get(e.parentId)?.state===`offline`?`down`:``];return y`<path class=${l.join(` `)} d=${s}></path>${c?y`<text class="link-label" x=${(i.x+a.x)/2} y=${(i.y+a.y)/2}>${c}</text>`:k}`}renderNode(e,t,n,r,i,a){let o=this.localize,s=t.id,c=di(t),l=ci(t,o),u=t.type===`group`?`group`:t.node.kind,d=[`node`,t.type,u,c,ea(t)?`optional`:``,s===this.selectedId?`selected`:``,i.has(s)?`on-path`:``,this.entering.has(s)?`enter`:``],f=t.type===`group`?de:se(t.node),p=r+16;return y`<g
      class=${d.join(` `)}
      data-id=${s}
      role=${a?`button`:k}
      tabindex=${a?s===this.focusId?0:-1:k}
      aria-label=${a?ta(e,t,o):k}
      aria-expanded=${a&&t.type===`group`?String(t.expanded):k}
      style=${`transform: translate(${n.x}px, ${n.y}px)`}
      @click=${a?()=>w(this,`uit-activate`,{id:s}):k}
      @contextmenu=${a?e=>this.onContextMenu(e,s):k}
      @focus=${a?()=>{this.focusId=s}:k}
    >
      <title>${l}</title>
      <circle class="hit" r=${Math.max(r,22)}></circle>
      <circle class="ring" r=${r+5}></circle>
      <circle class="disc" r=${r}></circle>
      <svg class="glyph" x=${-r*.6} y=${-r*.6} width=${r*1.2} height=${r*1.2} viewBox="0 0 24 24" aria-hidden="true">
        <path d=${f}></path>
      </svg>
      <circle class="status" cx=${r*.72} cy=${-r*.72} r=${Math.max(4,r*.24)}></circle>
      ${t.type===`group`&&(!this.showLabels||t.id===`group:root`||t.id===`group:unconnected`)?y`<text class="badge" x=${r*.95} y=${r+2}>${t.counts.total}</text>`:k}
      ${this.showLabels?y`<text class="label" y=${p}>${function(e,t){let n=[...e];return n.length>t?`${n.slice(0,t-1).join(``)}…`:e}(l,ev)}</text>`:k}
      ${c===`offline`?y`<text class="state-text" y=${this.showLabels?p+14:p}>${o(ui(t))}</text>`:k}
    </g>`}renderGhost(e,t,n){return this.renderNode(e,t.visual,t.point,n,new Set,!1)}static styles=[et,ut`
      :host {
        display: block;
        position: relative;
        flex: 1;
        min-width: 0;
        min-height: 0;
      }
      svg.canvas {
        display: block;
        width: 100%;
        height: 100%;
        touch-action: none;
        user-select: none;
      }
      .node {
        cursor: pointer;
        outline: none;
        transition: transform 250ms ease;
      }
      .still .node {
        transition: none;
      }
      .node.enter {
        animation: uit-fade-in 250ms ease;
      }
      .exits .node {
        animation: uit-fade-out 250ms ease forwards;
        pointer-events: none;
      }
      .still .node.enter,
      .still .exits .node {
        animation: none;
      }
      @keyframes uit-fade-in {
        from {
          opacity: 0;
        }
      }
      @keyframes uit-fade-out {
        to {
          opacity: 0;
        }
      }
      .hit {
        fill: transparent;
      }
      .ring {
        fill: none;
        stroke: none;
      }
      .node:focus-visible .ring {
        stroke: var(--uit-focus);
        stroke-width: 2;
      }
      .disc {
        fill: var(--card-background-color, #fff);
        stroke: color-mix(in srgb, var(--primary-color) 40%, var(--uit-line));
        stroke-width: 2;
        filter: drop-shadow(0 2px 5px rgba(0, 0, 0, 0.1));
      }
      .selected .disc,
      .on-path .disc {
        stroke: var(--uit-focus);
      }
      .selected .disc {
        stroke-width: 3;
      }
      .glyph path {
        fill: var(--primary-color);
      }
      .offline .disc,
      .offline .glyph {
        opacity: 0.55;
      }
      .status {
        fill: var(--uit-online);
        stroke: var(--card-background-color, #fff);
        stroke-width: 2;
      }
      .offline .status {
        fill: var(--uit-offline);
      }
      .optional.offline .status {
        fill: var(--uit-optional);
      }
      .unknown .status {
        fill: var(--uit-unknown);
      }
      text {
        font-size: 12px;
        font-weight: 500;
        fill: var(--primary-text-color);
        text-anchor: middle;
        dominant-baseline: hanging;
      }
      .badge {
        font-weight: 700;
        text-anchor: start;
      }
      .state-text {
        fill: var(--uit-offline);
        font-weight: 600;
      }
      .optional.offline .state-text {
        fill: var(--uit-optional);
      }
      .link {
        fill: none;
        stroke: color-mix(
          in srgb,
          var(--primary-color) 45%,
          var(--secondary-text-color)
        );
        stroke-opacity: 0.65;
        stroke-width: 1.75;
      }
      .link.wireless {
        stroke-dasharray: 2 4;
      }
      .link.via-hidden {
        stroke-dasharray: 8 4;
      }
      .link.down {
        stroke: var(--uit-offline);
        stroke-dasharray: 4 4;
      }
      .link.on-path {
        stroke: var(--uit-focus);
        stroke-opacity: 1;
        stroke-width: 2.5;
      }
      .link-label {
        font-size: 10px;
        fill: var(--secondary-text-color);
        paint-order: stroke;
        stroke: var(--card-background-color, #fff);
        stroke-width: 3;
      }
      .hint {
        position: absolute;
        left: 50%;
        bottom: 12px;
        transform: translateX(-50%);
        padding: 6px 12px;
        border-radius: 16px;
        background: var(--primary-text-color);
        color: var(--card-background-color, #fff);
        font-size: 12px;
        pointer-events: none;
      }
      .hint[hidden] {
        display: none;
      }
      @media (prefers-reduced-motion: reduce) {
        .node {
          transition: none;
        }
        .node.enter,
        .exits .node {
          animation: none;
        }
      }
    `]};E(`uit-graph-view`,tv);function nv(e,t){return e.type===`group`?e.members.some(e=>e.name.toLowerCase().includes(t)):e.node.name.toLowerCase().includes(t)}var rv=class extends A{static properties={model:{attribute:!1},selectedId:{attribute:!1},localize:{attribute:!1},siteName:{attribute:!1},query:{state:!0},collapsed:{state:!0},focusId:{state:!0}};rows=[];gesture=new ca;typeahead=``;typeaheadTimer;constructor(){super(),this.siteName=``,this.query=``,this.collapsed=new Set}willUpdate(){this.model&&(this.rows=function(e,t,n){let r=n.trim().toLowerCase(),i;if(r){i=new Set;for(let[t,n]of e.visuals)if(nv(n,r))for(let n=t;n!==void 0&&!i.has(n);n=e.parentOf.get(n)??e.uplinkOwner.get(n))i.add(n)}let a=[],o=(n,s,c)=>{let l=n.flatMap(t=>[...e.uplinks.get(t)??[],t]),u=i?l.filter(e=>i.has(e)):l;u.forEach((n,i)=>{let l=e.visuals.get(n),d=e.children.get(n)??[],f=l.type===`group`,p=f||d.length>0,m=f?l.expanded:r!==``||!t.has(n);a.push({id:n,visual:l,level:s,posinset:i+1,setsize:u.length,hasChildren:p,expanded:p&&m,parentId:c}),m&&d.length>0&&o(d,s+1,n)})};return o(e.roots,1,void 0),a}(this.model,this.collapsed,this.query),this.rows.some(e=>e.id===this.focusId)||(this.focusId=this.rows[0]?.id))}render(){let{model:e,localize:t}=this;return!e||!t?k:D`
      <div class="search">
        <input
          type="search"
          .value=${this.query}
          placeholder=${t(`list.search`)}
          aria-label=${t(`list.search`)}
          @input=${e=>{this.query=e.target.value}}
        />
      </div>
      ${this.rows.length===0?D`<p class="empty">${t(`list.no_matches`)}</p>`:D`<div
            class="tree"
            role="tree"
            aria-label=${t(`list.label`,{site:this.siteName})}
            @keydown=${this.onKeydown}
          >
            ${N(this.rows,e=>e.id,n=>this.renderRow(e,n,t))}
          </div>`}
    `}renderRow(e,t,n){let r=t.visual,i=ci(r,n),a=di(r),o=[`row`,a,ea(r)?`optional`:``,t.id===this.selectedId?`selected`:``];return D`<div
      class=${o.join(` `)}
      role="treeitem"
      data-id=${t.id}
      aria-level=${t.level}
      aria-setsize=${t.setsize}
      aria-posinset=${t.posinset}
      aria-selected=${String(t.id===this.selectedId)}
      aria-expanded=${t.hasChildren?String(t.expanded):k}
      aria-label=${ta(e,r,n)}
      tabindex=${t.id===this.focusId?0:-1}
      style=${`--level: ${t.level}`}
      @click=${()=>w(this,`uit-activate`,{id:t.id})}
      @pointerdown=${e=>this.gesture.down(e)}
      @pointermove=${e=>this.gesture.move(e)}
      @pointerup=${e=>this.gesture.end(e)}
      @pointercancel=${e=>this.gesture.end(e)}
      @contextmenu=${e=>{e.preventDefault(),this.gesture.allowsMenu&&w(this,`uit-context`,{id:t.id})}}
      @focus=${()=>{this.focusId=t.id}}
    >
      <span
        class="chevron"
        aria-hidden="true"
        @click=${e=>{e.stopPropagation(),t.hasChildren&&this.toggle(t)}}
        >${t.hasChildren?O(t.expanded?ce:p):k}</span
      >
      ${O(r.type===`group`?de:se(r.node))}
      <span class="name" title=${i}>${i}</span>
      ${r.type===`group`?D`<span class="count">${r.counts.total}</span>`:D`<span class="dot" aria-hidden="true"></span>${a===`online`?k:D`<span class="state-text"
                  >${n(ui(r))}</span
                >`}`}
    </div>`}toggle(e){if(e.visual.type===`group`){w(this,`uit-toggle-group`,{id:e.id});return}let t=new Set(this.collapsed);t.has(e.id)?t.delete(e.id):t.add(e.id),this.collapsed=t}onKeydown(e){let t=this.rows,n=t.findIndex(e=>e.id===this.focusId),r=t[n],i;if(r){if(e.key===`ContextMenu`||e.key===`F10`&&e.shiftKey)e.preventDefault(),w(this,`uit-context`,{id:r.id});else{switch(e.key){case`ArrowDown`:i=t[n+1]?.id;break;case`ArrowUp`:i=t[n-1]?.id;break;case`Home`:i=t[0]?.id;break;case`End`:i=t.at(-1)?.id;break;case`ArrowRight`:r.hasChildren&&!r.expanded?this.toggle(r):r.expanded&&(i=t[n+1]?.id);break;case`ArrowLeft`:r.expanded?this.toggle(r):i=r.parentId;break;case`Enter`:case` `:w(this,`uit-activate`,{id:r.id});break;default:e.key.length!==1||e.ctrlKey||e.metaKey||e.altKey||(e.preventDefault(),this.typeAhead(e.key,n));return}e.preventDefault(),i!==void 0&&this.focusRow(i)}}}typeAhead(e,t){this.typeahead+=e.toLowerCase(),this.typeaheadTimer!==void 0&&clearTimeout(this.typeaheadTimer),this.typeaheadTimer=setTimeout(()=>{this.typeahead=``},500);let n=this.rows;for(let e=1;e<=n.length;e++){let r=n[(t+e)%n.length];if(ci(r.visual,this.localize).toLowerCase().startsWith(this.typeahead)){this.focusRow(r.id);return}}}async focusRow(e){this.focusId=e,await this.updateComplete;let t=this.renderRoot.querySelectorAll(`[role="treeitem"]`);for(let n of t)n.getAttribute(`data-id`)===e&&n.focus()}static styles=[et,C,ut`
      :host {
        display: flex;
        flex-direction: column;
        flex: 1;
        min-height: 0;
        min-width: 0;
      }
      .search {
        padding: 8px 12px;
      }
      .search input {
        width: 100%;
      }
      .tree {
        overflow: auto;
        flex: 1;
        padding: 0 4px 8px;
      }
      .row {
        display: flex;
        align-items: center;
        gap: 8px;
        min-height: 44px;
        padding-inline-start: calc((var(--level) - 1) * 20px + 4px);
        padding-inline-end: 12px;
        border-radius: 8px;
        cursor: pointer;
      }
      .row.selected {
        background: color-mix(in srgb, var(--uit-focus) 16%, transparent);
      }
      .row.offline .icon,
      .row.offline .name {
        opacity: 0.55;
      }
      .chevron {
        width: 24px;
        display: inline-flex;
      }
      .name {
        flex: 1;
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: var(--uit-online);
        flex: none;
      }
      .offline .dot {
        background: var(--uit-offline);
      }
      .optional.offline .dot {
        background: var(--uit-optional);
      }
      .unknown .dot {
        background: var(--uit-unknown);
      }
      .state-text {
        color: var(--uit-offline);
        font-weight: 600;
        font-size: 0.85em;
      }
      .optional.offline .state-text {
        color: var(--uit-optional);
      }
      .count {
        color: var(--secondary-text-color);
      }
      .empty {
        padding: 16px;
        color: var(--secondary-text-color);
      }
    `]};E(`uit-list-view`,rv);var iv=600,av=`/config/integrations/integration/unifi_insights`,ov={integration:`action.integration`,edit:`action.edit`},sv={loading:{key:`state.loading`},no_sources:{key:`state.no_sources`,action:`integration`},unconfigured:{key:`state.unconfigured`,action:`edit`},empty:{key:`state.empty`},incompatible:{key:`state.incompatible`},reloading:{key:`state.reconnecting`}},cv=e=>e?.nodes.filter(oe).length??0,lv=class extends A{static properties={hass:{attribute:!1},layout:{attribute:!1},config:{state:!0},sources:{state:!0},snapshot:{state:!0},lastGood:{state:!0},error:{state:!0},incompatible:{state:!0},disconnected:{state:!0},ui:{state:!0},view:{state:!0},selectedId:{state:!0},menuRequest:{state:!0},siteOverride:{state:!0},narrow:{state:!0},reducedMotion:{state:!0},announcement:{state:!0}};subscription=new dt({onSnapshot:e=>this.applySnapshot(e),onError:e=>{this.error=e},onIncompatible:()=>{this.incompatible=!0},onDisconnected:()=>{this.disconnected=!0},onReconnected:()=>{this.hass&&this.loadSources(this.hass)}});details=new on(()=>this.requestUpdate());selectionScope;buildModel=function(){let e,t,n;return(r,i)=>n&&r===e&&i===t?n:(e=r,t=i,n=function(e,t){let n=new Map(e.nodes.map(e=>[e.id,e])),r=new Map,i=new Map,a=new Map;for(let t of e.edges){let e=n.get(t.source),o=n.get(t.target);o?.kind===`wan`?e&&e.kind!==`wan`&&!a.has(o.id)&&a.set(o.id,{owner:e.id,edge:t}):e?.kind!==`wan`&&e&&o&&e.id!==o.id&&o.kind!==`client`&&!r.has(e.id)&&(r.set(e.id,o.id),i.set(e.id,t))}{let t=e.nodes,n=new Set;for(let e of t){let t=new Set,a=e.id;for(;a!==void 0&&!n.has(a);){t.add(a);let e=r.get(a);if(e!==void 0&&t.has(e)){r.delete(a),i.delete(a);break}a=e}for(let e of t)n.add(e)}}let o=e.nodes.filter(e=>e.kind!==`client`&&e.kind!==`wan`).sort(ir),s=e.nodes.filter(e=>e.kind===`client`).sort(rr),c=new Map;for(let e of s){let t=r.get(e.id);if(t===void 0)continue;let n=c.get(t);n||c.set(t,n=or()),sr(n,e)}let l=new Map,u=new Map,d=new Map,f=new Map,p=[],m=e=>t.kinds.has(e.kind),h=e=>{let t=[],i=r.get(e);for(;i!==void 0;){let e=n.get(i);if(m(e))return{id:i,skipped:t};t.push(e.kind),i=r.get(i)}return{id:void 0,skipped:t}},g=(e,t,n,r)=>{if(t===void 0){p.push(e);return}d.set(e,t),f.set(e,{childId:e,parentId:t,edge:n,viaHidden:[...new Set(r)]});let i=u.get(t);i?i.push(e):u.set(t,[e])};for(let e of o){if(!m(e))continue;l.set(e.id,{type:`device`,id:e.id,node:e});let t=h(e.id);g(e.id,t.id,i.get(e.id),t.skipped)}let _=new Map,v=new Map,M=[];for(let t of e.nodes){let e=a.get(t.id);if(!e||!m(t)||!l.has(e.owner))continue;l.set(t.id,{type:`device`,id:t.id,node:t});let n=_.get(e.owner);n?n.push(t.id):_.set(e.owner,[t.id]),v.set(t.id,e.owner),M.push({childId:e.owner,parentId:t.id,edge:e.edge,viaHidden:[]})}if(t.clients!==`hidden`&&t.kinds.has(`client`)){let e=new Map;for(let t of s){let i=r.get(t.id),a,o=[],s;if(i===void 0)s=er;else{let e=n.get(i);if(m(e))a=i;else{let t=h(i);a=t.id,o=[e.kind,...t.skipped]}s=a===void 0?`group:root`:tr(a)}let c=e.get(s);c||e.set(s,c={parent:a,members:[],skipped:new Set}),c.members.push(t);for(let e of o)c.skipped.add(e)}let a=[...e].sort(([e],[t])=>Number(e===er)-Number(t===er));for(let[e,n]of a){let r=or();for(let e of n.members)sr(r,e);let a=ar(t,e);if(l.set(e,{type:`group`,id:e,members:n.members,counts:r,expanded:a}),g(e,n.parent,void 0,n.skipped),a)for(let t of n.members)l.set(t.id,{type:`client`,id:t.id,node:t}),g(t.id,e,i.get(t.id),[])}}return{snapshot:e,roots:p,visuals:l,children:u,parentOf:d,links:f,nodes:n,realParent:r,edges:i,clientCounts:c,uplinks:_,uplinkOwner:v,uplinkLinks:M,stats:{devices:o.length,clients:s.length,offlineDevices:o.filter(oe).length}}}(r,i))}();announcer=new cn(e=>{this.announcement=e});sourcesFor;sourcesPending=!1;sourcesRetry;sourcesAttempt=0;sourcesError;boundKey;cardState={phase:`loading`,stale:!1,notices:[]};model;resizeObserver;motionQuery;localizeLang;localizeFn;constructor(){super(),this.incompatible=!1,this.disconnected=!1,this.ui={kinds:new Set(T),clients:`collapsed`,toggledGroups:new Set},this.view=`graph`,this.narrow=!1,this.reducedMotion=!1,this.announcement=``}setConfig(e){let t=c(i(e));this.config=t,this.view=t.view,this.ui={kinds:new Set(t.kinds),clients:t.clients,toggledGroups:new Set},this.siteOverride=void 0}getCardSize(){return 8}getGridOptions(){return{columns:12,rows:8,min_columns:6,min_rows:4}}static getConfigElement(){return document.createElement(d)}static async getStubConfig(e){try{let t=a(await e.callWS({type:at}))[0];if(t)return{type:f,...t.binding}}catch{}return{type:f}}connectedCallback(){super.connectedCallback(),this.resizeObserver=new ResizeObserver(e=>{let t=e[0]?.contentRect.width??0;this.narrow=t>0&&t<iv}),this.resizeObserver.observe(this),this.motionQuery=window.matchMedia(`(prefers-reduced-motion: reduce)`),this.motionQuery.addEventListener(`change`,this.onMotionChange),this.onMotionChange(),this.sync()}disconnectedCallback(){super.disconnectedCallback(),this.subscription.stop(),this.details.stop(),this.menuRequest=void 0,this.announcer.dispose(),this.resizeObserver?.disconnect(),this.resizeObserver=void 0,this.motionQuery?.removeEventListener(`change`,this.onMotionChange),this.sourcesFor=void 0,this.clearSourcesRetry()}shouldUpdate(e){if(e.size!==1||!e.has(`hass`))return!0;let t=e.get(`hass`),n=this.hass;return!t||!n||t.connection!==n.connection||(t.locale?.language??t.language)!==(n.locale?.language??n.language)||j(t)!==j(n)}willUpdate(e){(e.has(`hass`)||e.has(`config`)||e.has(`sources`)||e.has(`siteOverride`))&&this.sync();let t=this.config;if(!t)return;this.cardState=function(e){if(e.incompatible)return{phase:`incompatible`,stale:!1,notices:[]};if(e.error)return{phase:`error`,render:e.lastGood,stale:e.lastGood!==void 0,notices:[function(e){let t=un[e.code];if(!t)return{code:e.code,severity:`error`,key:`error.unknown`,vars:{code:e.code}};let n={code:e.code,severity:`error`,key:t.key};return t.action&&(n.action=t.action),n}(e.error)]};if(e.disconnected){let t=e.snapshot,n=t&&t.nodes.length>0?t:e.lastGood;if(n)return{phase:`reloading`,render:n,stale:!0,notices:[]}}if(e.sources!==void 0&&e.sources.length===0&&e.snapshot===void 0)return{phase:`no_sources`,stale:!1,notices:[]};if(e.binding===void 0)return{phase:e.sources===void 0?`loading`:`unconfigured`,stale:!1,notices:[]};let t=e.snapshot;if(t===void 0)return{phase:`loading`,stale:!1,notices:[]};let n=t.issues.map(n=>dn(n,t,e.maxClients));if(t.status===`unavailable`){let r=t.issues.some(e=>e.code===ot),i=t.nodes.length>0?t:e.lastGood;return{phase:r?`reloading`:`unavailable`,render:i,stale:i!==void 0,notices:n}}return t.nodes.length===0?{phase:`empty`,stale:!1,notices:n}:{phase:t.status===`partial`?`partial`:`ok`,render:t,stale:!1,notices:n}}({sources:this.sources,binding:this.binding,snapshot:this.snapshot,lastGood:this.lastGood,error:this.error,incompatible:this.incompatible,disconnected:this.disconnected,maxClients:t.max_clients}),this.model=this.cardState.render?this.buildModel(this.cardState.render,this.ui):void 0;let n=this.selectedId;n!==void 0&&!(this.model?.visuals.has(n)||this.model?.nodes.has(n))&&this.deselect();let r=this.binding,i=r&&this.selectedId!==void 0?{...r,node_id:this.selectedId}:void 0,a=JSON.stringify(i);a!==this.selectionScope&&(this.selectionScope=a,JSON.stringify(this.menuRequest)!==a&&(this.menuRequest=void 0)),this.details.select(this.isConnected?this.hass:void 0,i)}get binding(){return this.config?this.siteOverride??u(this.config,this.sources):void 0}get localize(){let e=this.hass?.locale?.language??this.hass?.language??`en`;return e===this.localizeLang&&this.localizeFn||(this.localizeLang=e,this.localizeFn=ct(e)),this.localizeFn}get graphView(){return this.renderRoot.querySelector(`uit-graph-view`)}sync(){let{hass:e,config:t}=this;if(!this.isConnected||!e||!t)return;this.sourcesFor!==e.connection&&(this.sourcesFor=e.connection,this.disconnected=!1,this.clearSourcesRetry(),this.sourcesAttempt=0,this.loadSources(e));let n=this.binding,r=n?`${n.entry_id}\0${n.site_id}`:void 0;r!==this.boundKey&&(this.boundKey=r,this.snapshot=void 0,this.lastGood=void 0,this.error=void 0,this.sourcesError=void 0,this.incompatible=!1,this.deselect()),this.subscription.update(e.connection,n?{...n,max_clients:t.max_clients}:void 0)}async loadSources(e){if(this.sourcesPending)return;this.sourcesPending=!0,this.clearSourcesRetry();let t=e.connection;try{let n=await e.callWS({type:at});if(this.sourcesFor!==t)return;this.sources=n,this.sourcesError&&this.error===this.sourcesError&&(this.error=void 0),this.sourcesError=void 0,n.length>0?this.sourcesAttempt=0:this.scheduleSourcesRetry()}catch(e){if(this.sourcesFor!==t)return;let n=this.sourcesError;this.sourcesError=re(e),this.error&&this.error!==n||(this.error=this.sourcesError),this.scheduleSourcesRetry()}finally{this.sourcesPending=!1,this.isConnected&&this.sourcesFor!==void 0&&this.sourcesFor!==t&&this.hass&&this.loadSources(this.hass)}}scheduleSourcesRetry(){this.isConnected&&(this.sourcesRetry=setTimeout(()=>{this.sourcesRetry=void 0,this.hass&&this.loadSources(this.hass)},nn(this.sourcesAttempt++)))}clearSourcesRetry(){this.sourcesRetry!==void 0&&clearTimeout(this.sourcesRetry),this.sourcesRetry=void 0}applySnapshot(e){let t=this.snapshot;this.snapshot=e,this.error=void 0,this.incompatible=!1,this.disconnected=!1,e.status!==`unavailable`&&e.nodes.length>0&&(this.lastGood=e),this.hass&&this.sources!==void 0&&!this.sources.some(t=>t.entry_id===e.entry_id)&&this.loadSources(this.hass);let n=this.localize,r=n(`announce.updated`),i=e.issues[0],a=cv(e);if(e.status===`unavailable`&&i){let t=dn(i,e,this.config?.max_clients??0);r=n(t.key,t.vars)}else a>0&&a!==cv(t)&&(r=n(`announce.offline`,{count:a}));this.announcer.announce(r)}onMotionChange=()=>{this.reducedMotion=this.motionQuery?.matches??!1};onActivate=e=>{let t=e.detail.id;this.model?.visuals.get(t)?.type===`group`&&this.toggleGroup(t),this.selectedId=t};onSelect=e=>{let t=e.detail.id,n=this.model;if(n&&!n.visuals.has(t)){let e=cr(n,t);e&&!e.expanded&&this.toggleGroup(e.id)}this.selectedId=t};onToggleGroup=e=>{this.toggleGroup(e.detail.id)};onContext=e=>{let t=e.detail.id;if(!this.model?.visuals.has(t)&&!this.model?.nodes.has(t))return;this.onSelect(e);let n=this.binding;this.menuRequest=n&&!t.startsWith(`group:`)?{...n,node_id:t}:void 0};onClose=()=>{this.deselect()};onKeydown=e=>{e.key===`Escape`&&this.selectedId!==void 0&&!this.renderRoot.querySelector(`uit-detail-panel`)?.menuOpen&&(e.stopPropagation(),this.deselect())};deselect(){this.selectedId=void 0,this.menuRequest=void 0}toggleGroup(e){let t=new Set(this.ui.toggledGroups);t.has(e)?t.delete(e):t.add(e),this.ui={...this.ui,toggledGroups:t}}toggleKind(e){let t=new Set(this.ui.kinds);if(t.has(e)){if(t.size===1)return;t.delete(e)}else t.add(e);this.ui={...this.ui,kinds:t}}runAction(e){ne(e===`integration`?av:`${location.pathname}?edit=1`)}render(){let e=this.config;if(!e)return k;let t=this.localize,n=this.cardState,r=this.model,i=e.title??n.render?.site_name??this.snapshot?.site_name??t(`card.name`),a=n.render?.nodes??[],o=a.filter(e=>e.kind!==`client`&&e.kind!==`wan`).length,s=a.filter(e=>e.kind===`client`).length;return D`<ha-card>
      <div
        class="card ${this.narrow?`narrow`:``}"
        @keydown=${this.onKeydown}
        @uit-activate=${this.onActivate}
        @uit-select=${this.onSelect}
        @uit-context=${this.onContext}
        @uit-toggle-group=${this.onToggleGroup}
        @uit-close=${this.onClose}
      >
        <header>
          <div class="header-icon" aria-hidden="true">
            ${O(v)}
          </div>
          <div class="header-text">
            <h2 class="title" title=${i}>${i}</h2>
            ${a.length>0?D`<div class="subtitle">
                  ${t(`header.summary`,{devices:o,clients:s})}
                </div>`:k}
          </div>
          ${this.renderSiteSelector(e,t)}
        </header>
        ${r?this.renderToolbar(t):k}
        ${r?this.renderNotices(n.notices,t):k}
        <div class="body">
          ${r?this.renderContent(r,n,e,t):this.renderMessage(n,t)}
        </div>
        <div class="sr-only" role="status" aria-live="polite">
          ${this.announcement}
        </div>
      </div>
    </ha-card>`}renderSiteSelector(e,t){let n=a(this.sources??[]);if(!e.show_site_selector||n.length<2)return k;let r=this.binding;return D`<label class="site">
      <span class="sr-only">${t(`toolbar.site`)}</span>
      <select
        @change=${e=>{let t=n[Number(e.target.value)];t&&(this.siteOverride=t.binding)}}
      >
        ${n.map((e,t)=>D`<option
              value=${t}
              ?selected=${l(e.binding,r)}
            >
              ${e.label}
            </option>`)}
      </select>
    </label>`}renderToolbar(e){let t=D`
      <div class="group" role="group" aria-label=${e(`toolbar.view`)}>
        ${b.map(t=>D`<button
              aria-pressed=${String(this.view===t)}
              @click=${()=>{this.view=t}}
            >
              ${e(ti[t])}
            </button>`)}
      </div>
      <div class="group" role="group" aria-label=${e(`toolbar.filters`)}>
        ${T.filter(e=>this.config?.show_wan!==!1||e!==`wan`).map(t=>D`<button
              aria-pressed=${String(this.ui.kinds.has(t))}
              @click=${()=>this.toggleKind(t)}
            >
              ${e(lr[t])}
            </button>`)}
      </div>
      ${this.view===`graph`?D`<div
            class="group"
            role="group"
            aria-label=${e(`toolbar.zoom`)}
          >
            ${this.iconButton(U,e(`zoom.in`),()=>this.graphView?.zoomBy(1.25))}
            ${this.iconButton(g,e(`zoom.out`),()=>this.graphView?.zoomBy(.8))}
            ${this.iconButton(R,e(`zoom.fit`),()=>this.graphView?.fit())}
          </div>`:k}
    `;return this.narrow?D`<details class="toolbar">
          <summary>${e(`toolbar.options`)}</summary>
          <div class="controls">${t}</div>
        </details>`:D`<div class="toolbar">
          <div class="controls">${t}</div>
        </div>`}iconButton(e,t,n){return D`<button
      class="icon-button"
      aria-label=${t}
      title=${t}
      @click=${n}
    >
      ${O(e)}
    </button>`}actionButton(e,t){return D`<button class="action" @click=${()=>this.runAction(e)}>
      ${t(ov[e])}
    </button>`}renderNotices(e,t){return e.length===0?k:D`<ul class="notices">
      ${e.map(e=>D`<li class=${e.severity}>
            <span>${t(e.key,e.vars)}</span>${e.action?this.actionButton(e.action,t):k}
          </li>`)}
    </ul>`}renderMessage(e,t){let n=sv[e.phase],r={site:this.snapshot?.site_name??``},i=[];return n&&i.push({...n,vars:r}),i.push(...e.notices),D`<div class="message ${e.phase}">
      ${e.phase===`loading`?D`<svg class="skeleton" viewBox="0 0 120 60" aria-hidden="true">
            <path d="M60 18 L30 37 M60 18 L90 37"></path>
            <circle cx="60" cy="10" r="8"></circle>
            <circle cx="30" cy="45" r="8"></circle>
            <circle cx="90" cy="45" r="8"></circle>
          </svg>`:k}
      ${i.map(e=>D`<p>${t(e.key,e.vars)}</p>
            ${e.action?this.actionButton(e.action,t):k}`)}
    </div>`}renderContent(e,t,n,r){let i=n.density??(this.narrow?`compact`:`comfortable`),a=t.render?.site_name??``,o=t.phase===`reloading`?`${r(`state.stale`)} · ${r(`state.reconnecting`)}`:r(`state.stale`);return D`<div class="content ${t.stale?`stale`:``}">
      ${t.stale?D`<span class="badge stale">${o}</span>`:k}
      ${this.view===`graph`?D`<uit-graph-view
            .model=${e}
            .density=${i}
            .orientation=${n.orientation}
            .layoutMode=${n.layout}
            .showLabels=${n.show_labels}
            .selectedId=${this.selectedId}
            .localize=${r}
            .siteName=${a}
            .ctrlZoom=${this.layout!==`panel`}
            .reducedMotion=${this.reducedMotion}
          ></uit-graph-view>`:D`<uit-list-view
            .model=${e}
            .selectedId=${this.selectedId}
            .localize=${r}
            .siteName=${a}
          ></uit-list-view>`}
      <uit-detail-panel
        .model=${e}
        .selectedId=${this.selectedId}
        .hass=${this.hass}
        .menuRequest=${this.menuRequest}
        .details=${this.details.state.status===`ready`?this.details.state.details:void 0}
        .localize=${r}
        ?narrow=${this.narrow}
      ></uit-detail-panel>
    </div>`}static styles=[et,C,ut`
      :host {
        display: block;
        height: 100%;
      }
      ha-card {
        height: 100%;
        display: flex;
        flex-direction: column;
        overflow: hidden;
        container-type: inline-size;
      }
      .card {
        position: relative;
        display: flex;
        flex-direction: column;
        flex: 1;
        min-height: 0;
      }
      header {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 14px 16px 6px;
      }
      .header-icon {
        width: 38px;
        height: 38px;
        border-radius: 12px;
        display: grid;
        place-items: center;
        background: color-mix(in srgb, var(--primary-color) 15%, transparent);
        color: var(--primary-color);
        flex: none;
      }
      .header-text {
        flex: 1;
        min-width: 0;
      }
      .title {
        margin: 0;
        font-size: 1.05rem;
        font-weight: 600;
        line-height: 1.25;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .subtitle {
        font-size: 0.76rem;
        color: var(--secondary-text-color);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .toolbar {
        padding: 4px 16px 8px;
      }
      details.toolbar > summary {
        min-height: 44px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        cursor: pointer;
        padding: 0 14px;
        border-radius: 999px;
        border: 1px solid var(--uit-line);
        background: color-mix(
          in srgb,
          var(--primary-text-color) 5%,
          transparent
        );
        font-size: 0.82rem;
        font-weight: 600;
        list-style: none;
      }
      details.toolbar > summary::-webkit-details-marker {
        display: none;
      }
      details.toolbar[open] > .controls {
        margin-top: 8px;
      }
      .controls {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px 16px;
      }
      .group {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
      }
      .icon-button {
        padding: 0;
        justify-content: center;
      }
      .notices {
        list-style: none;
        margin: 4px 16px;
        padding: 0;
        display: flex;
        flex-direction: column;
        gap: 4px;
      }
      .notices li {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 6px 10px;
        border-radius: 8px;
        border-inline-start: 4px solid var(--uit-warning);
        background: color-mix(in srgb, var(--uit-warning) 12%, transparent);
      }
      .notices li.info {
        border-color: var(--uit-focus);
        background: color-mix(in srgb, var(--uit-focus) 10%, transparent);
      }
      .notices li.error {
        border-color: var(--uit-offline);
        background: color-mix(in srgb, var(--uit-offline) 12%, transparent);
      }
      .notices li span {
        flex: 1;
      }
      .body {
        position: relative;
        display: flex;
        flex: 1 1 280px;
        min-height: 0;
        margin: 4px 12px 12px;
        border-radius: 14px;
        border: 1px solid var(--uit-line);
        background-color: color-mix(
          in srgb,
          var(--primary-text-color) 2.5%,
          transparent
        );
        background-image: radial-gradient(
          color-mix(in srgb, var(--primary-text-color) 12%, transparent) 1px,
          transparent 1px
        );
        background-size: 18px 18px;
        overflow: hidden;
      }
      .content {
        position: relative;
        display: flex;
        flex: 1;
        min-width: 0;
        min-height: 0;
      }
      .content.stale uit-graph-view,
      .content.stale uit-list-view {
        opacity: 0.55;
        filter: grayscale(1);
      }
      .badge.stale {
        position: absolute;
        top: 8px;
        left: 12px;
        z-index: 1;
        padding: 2px 10px;
        border-radius: 12px;
        background: var(--card-background-color);
        border: 1px solid var(--uit-line);
        font-size: 0.85em;
      }
      .message {
        margin: auto;
        padding: 24px;
        text-align: center;
        color: var(--secondary-text-color);
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 8px;
      }
      .message p {
        margin: 0;
      }
      .skeleton {
        width: 120px;
        fill: var(--uit-line);
        stroke: var(--uit-line);
        stroke-width: 2;
        animation: uit-pulse 1.5s ease-in-out infinite;
      }
      @keyframes uit-pulse {
        50% {
          opacity: 0.4;
        }
      }
      @container (width < 600px) {
        header {
          padding: 8px 12px 0;
        }
        .body {
          flex-basis: 240px;
        }
      }
    `]},uv=`current`,dv=``,ey={collapsed:`clients.collapsed`,expanded:`clients.expanded`,hidden:`clients.hidden`},ty={auto:`density.auto`,comfortable:`density.comfortable`,compact:`density.compact`},ny={vertical:`orientation.vertical`,horizontal:`orientation.horizontal`},ry={tree:`layout.tree`,tiered:`layout.tiered`},iy={site:`editor.site`,title:`editor.title`,view:`editor.view`,clients:`editor.clients`,kinds:`editor.kinds`,density:`editor.density`,orientation:`editor.orientation`,layout:`editor.layout`,show_site_selector:`editor.show_site_selector`,show_labels:`editor.show_labels`,show_wan:`editor.show_wan`,max_clients:`editor.max_clients`};function Q(e,t,n){return e.map(e=>({value:e,label:n(t[e])}))}var $=(e,t)=>typeof e==`string`&&t.includes(e);function ay(e,t){let{entry_id:n,site_id:r}=e;if(n===void 0||r===void 0)return dv;let i=t.findIndex(e=>l(e.binding,{entry_id:n,site_id:r}));return i>=0?String(i):uv}async function oy(e=customElements,t=window.loadCardHelpers){e.get(`ha-form`)||await((await t?.())?.createCardElement({type:`entities`,entities:[]})?.constructor)?.getConfigElement?.()}var sy=class extends A{static properties={hass:{attribute:!1},config:{state:!0},sources:{state:!0},formReady:{state:!0}};sourcesRequested=!1;constructor(){super(),this.formReady=!1}setConfig(e){this.config={...e}}connectedCallback(){super.connectedCallback(),oy().catch(()=>void 0).then(()=>{this.formReady=!0})}willUpdate(){this.hass&&!this.sourcesRequested&&(this.sourcesRequested=!0,this.hass.callWS({type:at}).then(e=>{this.sources=e},()=>{this.sources=[]}))}render(){let{hass:e,config:t}=this;if(!e||!t)return k;let n=ct(e.locale?.language??e.language);if(!this.formReady)return D`<p>${n(`state.loading`)}</p>`;let r=a(this.sources??[]);return D`<ha-form
      .hass=${e}
      .data=${function(e,t){return{site:ay(e,t),title:e.title??``,view:e.view??`graph`,clients:e.clients??`collapsed`,density:e.density??`auto`,orientation:e.orientation??`vertical`,layout:e.layout??`tree`,kinds:e.kinds?[...e.kinds]:[...T],show_site_selector:e.show_site_selector??!1,show_labels:e.show_labels??!0,show_wan:e.show_wan??!0,max_clients:e.max_clients??500}}(t,r)}
      .schema=${function(e,t,n){let r=t.map((e,t)=>({value:String(t),label:e.label}));return ay(e,t)===`current`&&r.push({value:uv,label:n(`editor.site_unavailable`,{site:e.site_id??``})}),[{name:`site`,selector:{select:{mode:`dropdown`,options:r}}},{name:`title`,selector:{text:{}}},{name:``,type:`grid`,schema:[{name:`view`,selector:{select:{mode:`dropdown`,options:Q(b,ti,n)}}},{name:`clients`,selector:{select:{mode:`dropdown`,options:Q(o,ey,n)}}},{name:`density`,selector:{select:{mode:`dropdown`,options:Q([`auto`,...m],ty,n)}}},{name:`orientation`,selector:{select:{mode:`dropdown`,options:Q(ee,ny,n)}}},{name:`layout`,selector:{select:{mode:`dropdown`,options:Q(s,ry,n)}}}]},{name:`kinds`,selector:{select:{multiple:!0,mode:`list`,options:Q(T,lr,n)}}},{name:`show_site_selector`,selector:{boolean:{}}},{name:`show_labels`,selector:{boolean:{}}},{name:`show_wan`,selector:{boolean:{}}},{name:`max_clients`,selector:{number:{min:1,max:500,mode:`box`}}}]}(t,r,n)}
      .computeLabel=${e=>{let t=iy[e.name];return t?n(t):``}}
      @value-changed=${this.onValueChanged}
    ></ha-form>`}onValueChanged=e=>{e.stopPropagation();let t=this.config;if(!t)return;let n=function(e,t,n){let r={...t},i=e.site??dv;if(i===dv)delete r.entry_id,delete r.site_id;else if(i!==`current`){let e=n[Number(i)];e&&(r.entry_id=e.binding.entry_id,r.site_id=e.binding.site_id)}e.title?r.title=e.title:delete r.title,$(e.view,b)&&(r.view=e.view),$(e.clients,o)&&(r.clients=e.clients),$(e.orientation,ee)&&(r.orientation=e.orientation),e.layout===`tree`?delete r.layout:$(e.layout,s)&&(r.layout=e.layout),$(e.density,m)?r.density=e.density:e.density===`auto`&&delete r.density;let a=(e.kinds??[]).filter(e=>$(e,T));a.length===T.length?delete r.kinds:a.length>0&&(r.kinds=T.filter(e=>a.includes(e))),typeof e.show_site_selector==`boolean`&&(r.show_site_selector=e.show_site_selector),typeof e.show_labels==`boolean`&&(r.show_labels=e.show_labels),e.show_wan===!0?delete r.show_wan:e.show_wan===!1&&(r.show_wan=!1);let c=e.max_clients;return c===500?delete r.max_clients:typeof c==`number`&&Number.isInteger(c)&&c>=1&&c<=500&&(r.max_clients=c),r}(e.detail.value,t,a(this.sources??[]));this.config=n,w(this,`config-changed`,{config:n})}};E(e,lv),E(d,sy);var cy=ct(`en`);window.customCards??=[],window.customCards.some(e=>e.type===`unifi-insights-topology-card`)||window.customCards.push({type:e,name:cy(`card.name`),description:cy(`card.description`),preview:!0,documentationURL:`https://github.com/tinkerologie/ha-unifi-insights#network-topology-card`});