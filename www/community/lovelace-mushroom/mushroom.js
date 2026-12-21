import{i as t,t as e}from"./chunks/rolldown-runtime-BAaaESqP.js";import{$ as i,$n as o,$t as s,A as n,An as r,At as a,B as c,Bt as l,Cn as h,D as u,Dn as d,Dt as m,En as p,Et as g,F as v,Fn as f,G as _,Gt as y,H as b,Ht as $,I as C,It as w,J as x,Jn as k,K as T,Kt as E,L as S,Lt as A,M as O,Mn as j,Mt as R,N as P,Nn as I,Nt as M,O as D,On as z,Ot as V,P as N,Pn as B,Pt as H,Q as F,Qn as U,Qt as K,R as Y,Rt as L,Sn as q,Tn as X,Tt as W,U as G,Ut as Z,V as Q,Vt as J,W as tt,Wt as et,X as it,Xn as ot,Y as st,Yn as nt,Z as rt,Zn as at,Zt as ct,_ as lt,_n as ht,_r as ut,_t as dt,an as mt,ar as pt,at as gt,b as vt,bn as ft,br as _t,cn as yt,cr as bt,ct as $t,dn as Ct,dr as wt,dt as xt,en as kt,er as Tt,et as Et,f as St,fn as At,fr as Ot,ft as jt,g as Rt,gn as Pt,gt as It,h as Mt,hn as Dt,ht as zt,in as Vt,ir as Nt,it as Bt,j as Ht,jn as Ft,jt as Ut,k as Kt,kn as Yt,kt as Lt,ln as qt,lr as Xt,lt as Wt,m as Gt,mn as Zt,mr as Qt,nn as Jt,nr as te,nt as ee,on as ie,ot as oe,p as se,pn as ne,pr as re,pt as ae,q as ce,qt as le,rn as he,rt as ue,sn as de,st as me,tn as pe,tr as ge,tt as ve,un as fe,ur as _e,ut as ye,v as be,vn as $e,vr as Ce,wn as we,wt as xe,x as ke,xn as Te,xr as Ee,y as Se,yn as Ae,yr as Oe,z as je,zt as Re}from"./chunks/shared-CAPj7gMA.js";yt(t=>{const e={};for(const i of t)e[i.entity_id]=i;return e}),yt(t=>{const e={};for(const i of t)e[i.id]=i;return e});var Pe=/* @__PURE__ */function(t){return t[t.ARM_HOME=1]="ARM_HOME",t[t.ARM_AWAY=2]="ARM_AWAY",t[t.ARM_NIGHT=4]="ARM_NIGHT",t[t.TRIGGER=8]="TRIGGER",t[t.ARM_CUSTOM_BYPASS=16]="ARM_CUSTOM_BYPASS",t[t.ARM_VACATION=32]="ARM_VACATION",t}({}),Ie={armed_home:{feature:Pe.ARM_HOME,service:"alarm_arm_home",icon:"mdi:home"},armed_away:{feature:Pe.ARM_AWAY,service:"alarm_arm_away",icon:"mdi:lock"},armed_night:{feature:Pe.ARM_NIGHT,service:"alarm_arm_night",icon:"mdi:moon-waning-crescent"},armed_vacation:{feature:Pe.ARM_VACATION,service:"alarm_arm_vacation",icon:"mdi:airplane"},armed_custom_bypass:{feature:Pe.ARM_CUSTOM_BYPASS,service:"alarm_arm_custom_bypass",icon:"mdi:shield"},disarmed:{service:"alarm_disarm",icon:"mdi:shield-off"}},Me=class extends re{constructor(...t){super(...t),this.title="",this.disabled=!1}render(){return ut`
      <button
        type="button"
        class="button"
        .title=${this.title}
        .disabled=${this.disabled}
      >
        <slot> </slot>
      </button>
    `}static get styles(){return Ce`
      :host {
        --icon-color: var(--primary-text-color);
        --icon-color-disabled: rgb(var(--rgb-disabled));
        --bg-color: rgba(var(--rgb-primary-text-color), 0.05);
        --bg-color-disabled: rgba(var(--rgb-disabled), 0.2);
        height: var(--control-height);
        width: calc(var(--control-height) * var(--control-button-ratio));
        flex: none;
      }
      .button {
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        height: 100%;
        border-radius: var(--control-border-radius);
        border: none;
        background-color: var(--bg-color);
        transition: background-color 280ms ease-in-out;
        font-size: var(--control-height);
        margin: 0;
        padding: 0;
        box-sizing: border-box;
        line-height: 0;
      }
      .button:disabled {
        cursor: not-allowed;
        background-color: var(--bg-color-disabled);
      }
      .button ::slotted(*) {
        --mdc-icon-size: var(--control-icon-size);
        color: var(--icon-color);
        pointer-events: none;
      }
      .button:disabled ::slotted(*) {
        color: var(--icon-color-disabled);
      }
    `}};y([wt()],Me.prototype,"title",void 0),y([wt({type:Boolean})],Me.prototype,"disabled",void 0),Me=y([Ot("mushroom-button")],Me);var De=class extends re{constructor(...t){super(...t),this.fill=!1,this.rtl=!1}render(){return ut`
      <div
        class=${pt({container:!0,fill:this.fill})}
      >
        <slot></slot>
      </div>
    `}static get styles(){return Ce`
      :host {
        display: flex;
        flex-direction: row;
        width: 100%;
      }
      .container {
        width: 100%;
        display: flex;
        flex-direction: row;
        justify-content: flex-end;
      }
      .container ::slotted(*:not(:last-child)) {
        margin-right: var(--spacing);
      }
      :host([rtl]) .container ::slotted(*:not(:last-child)) {
        margin-right: initial;
        margin-left: var(--spacing);
      }
      .container > ::slotted(mushroom-button) {
        width: 0;
        flex-grow: 0;
        flex-shrink: 1;
        flex-basis: calc(var(--control-height) * var(--control-button-ratio));
      }
      .container > ::slotted(mushroom-input-number) {
        width: 0;
        flex-grow: 0;
        flex-shrink: 1;
        flex-basis: calc(
          var(--control-height) * var(--control-button-ratio) * 3
        );
      }
      .container.fill > ::slotted(mushroom-button),
      .container.fill > ::slotted(mushroom-input-number) {
        flex-grow: 1;
      }
    `}};function ze(t){var e,i;return{layout:null!==(e=t.layout)&&void 0!==e?e:Ve(t),fill_container:null!==(i=t.fill_container)&&void 0!==i&&i,primary_info:t.primary_info||Be(t),secondary_info:t.secondary_info||He(t),icon_type:t.icon_type||Ne(t)}}function Ve(t){return t.vertical?"vertical":"default"}function Ne(t){return t.hide_icon?"none":t.use_entity_picture||t.use_media_artwork?"entity-picture":"icon"}function Be(t){return t.hide_name?"none":"name"}function He(t){return t.hide_state?"none":"state"}y([wt()],De.prototype,"fill",void 0),y([wt()],De.prototype,"rtl",void 0),De=y([Ot("mushroom-button-group")],De);var Fe=class extends L{constructor(...t){super(...t),this._translations=new E(this)}get _stateObj(){if(!this._config||!this.hass||!this._config.entity)return;const t=this._config.entity;return this.hass.states[t]}get hasControls(){return!1}setConfig(t){this._config=_e({tap_action:{action:"more-info"},hold_action:{action:"more-info"}},t)}getCardSize(){var t;let e=1;if(!this._config)return e;const i=ze(this._config);return"vertical"===i.layout&&(e+=1),"horizontal"===(null==i?void 0:i.layout)||!this.hasControls||"collapsible_controls"in this._config&&(null===(t=this._config)||void 0===t?void 0:t.collapsible_controls)||(e+=1),e}getLayoutOptions(){if(!this._config)return{grid_columns:2,grid_rows:1};const t={grid_columns:2,grid_rows:0},e=ze(this._config),i="collapsible_controls"in this._config&&Boolean(this._config.collapsible_controls),o="none"!==e.primary_info||"none"!==e.secondary_info,s="none"!==e.icon_type,n=this._stateObj&&X(this._stateObj),r=this.hasControls&&(!i||n);return"vertical"===e.layout&&(s&&(t.grid_rows+=1),o&&(t.grid_rows+=1),r&&(t.grid_rows+=1)),"horizontal"===e.layout&&(t.grid_rows=1,t.grid_columns=4),"default"===e.layout&&((o||s)&&(t.grid_rows+=1),r&&(t.grid_rows+=1)),r||o||(t.grid_columns=1,t.grid_rows=1),t.grid_rows=Math.max(t.grid_rows,1),t}getGridOptions(){if(!this._config)return{columns:6,rows:1};const t={min_rows:1,min_columns:4,columns:6,rows:0},e=ze(this._config),i="collapsible_controls"in this._config&&Boolean(this._config.collapsible_controls),o="none"!==e.primary_info||"none"!==e.secondary_info,s="none"!==e.icon_type,n=this._stateObj&&X(this._stateObj),r=this.hasControls&&(!i||n);return"vertical"===e.layout&&(s&&(t.rows+=1),o&&(t.rows+=1),r&&(t.rows+=1),t.min_columns=2),"horizontal"===e.layout&&(t.rows=1,t.columns=12),"default"===e.layout&&((o||s)&&(t.rows+=1),r&&(t.rows+=1)),r||o||(t.columns=3,t.rows=1,t.min_columns=2),t.rows=Math.max(t.rows,1),t.min_rows=t.rows,t}renderPicture(t){return ut`
      <mushroom-shape-avatar
        slot="icon"
        .picture_url=${this.hass.hassUrl(t)}
      ></mushroom-shape-avatar>
    `}renderNotFound(t){const e=ze(t),i=f(this.hass),o=this._translations.localize;return ut`
      <ha-card
        class=${pt({"fill-container":e.fill_container})}
      >
        <mushroom-card .appearance=${e} ?rtl=${i}>
          <mushroom-state-item ?rtl=${i} .appearance=${e} disabled>
            <mushroom-shape-icon slot="icon" disabled>
              <ha-icon icon="mdi:help"></ha-icon>
            </mushroom-shape-icon>
            <mushroom-badge-icon
              slot="badge"
              class="not-found"
              icon="mdi:exclamation-thick"
            ></mushroom-badge-icon>
            <mushroom-state-info
              slot="info"
              .primary=${t.entity}
              .secondary=${o("card.not_found")}
            ></mushroom-state-info>
          </mushroom-state-item>
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){return ut`
      <mushroom-shape-icon slot="icon" .disabled=${!X(t)}>
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon
      ></mushroom-shape-icon>
    `}renderBadge(t){return p(t)?Qt:ut`
          <mushroom-badge-icon
            class="unavailable"
            slot="badge"
            icon="mdi:help"
          ></mushroom-badge-icon>
        `}renderStateInfo(t,e,i,o){const s=this.hass.formatEntityState(t),n=null!=o?o:s;return ut`
      <mushroom-state-info
        slot="info"
        .primary=${A(e.primary_info,i,n,t,this.hass)}
        .secondary=${A(e.secondary_info,i,n,t,this.hass)}
      ></mushroom-state-info>
    `}};y([Xt()],Fe.prototype,"_config",void 0),y([wt({reflect:!0,type:String})],Fe.prototype,"layout",void 0);var Ue=Ce`
  ha-card {
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: var(--layout-align);
    height: auto;
    display: flex;
    flex-direction: column;
  }
  ha-card.fill-container {
    height: 100%;
  }
  :host([layout="grid"]) ha-card {
    height: 100%;
  }
  .actions {
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: flex-start;
    overflow-x: auto;
    overflow-y: hidden;
    scrollbar-width: none; /* Firefox */
    -ms-overflow-style: none; /* IE 10+ */
    padding: var(--control-spacing);
    padding-top: 0;
    box-sizing: border-box;
    gap: var(--control-spacing);
  }
  .actions::-webkit-scrollbar {
    background: transparent; /* Chrome/Safari/Webkit */
    height: 0px;
  }
  .unavailable {
    --main-color: rgb(var(--rgb-warning));
  }
  .not-found {
    --main-color: rgb(var(--rgb-danger));
  }
  mushroom-state-item[disabled] {
    cursor: initial;
  }
`;function Ke(t,e,i){return t.formatEntityName(e,i)}function Ye(t){var e;return null!==(e=a[t.split("_")[0]])&&void 0!==e?e:Lt}function Le(t){return["arming","triggered","pending",q].indexOf(t)>=0}H({type:R,name:"Mushroom Alarm Control Panel Card",description:"Card for alarm control panel"});var qe=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/alarm-control-panel-card-editor-JDxyzdRX.js"),le()]),document.createElement(Ut)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>M.includes(t.split(".")[0]));return{type:`custom:${R}`,entity:e[0],states:["armed_home","armed_away"]}}get hasControls(){var t;return Boolean(null===(t=this._config)||void 0===t||null===(t=t.states)||void 0===t?void 0:t.length)}_onTap(t,e){t.stopPropagation(),(async(t,e,i,o)=>{const{service:s}=Ie[o];let n;if("disarmed"!==o&&i.attributes.code_arm_required||"disarmed"===o&&i.attributes.code_format){var r;const s=await((t,e)=>t.callWS({type:"config/entity_registry/get",entity_id:e}))(e,i.entity_id).catch(()=>{});if(!(null==s||null===(r=s.options)||void 0===r||null===(r=r.alarm_control_panel)||void 0===r?void 0:r.default_code)){const s="disarmed"===o,r=await(await window.loadCardHelpers()).showEnterCodeDialog(t,{codeFormat:i.attributes.code_format,title:e.localize("ui.card.alarm_control_panel."+(s?"disarm":"arm")),submitText:e.localize("ui.card.alarm_control_panel."+(s?"disarm":"arm"))});if(null==r)throw new Error("Code dialog closed");n=r}}await e.callService("alarm_control_panel",s,{entity_id:i.entity_id,code:n})})(this,this.hass,this._stateObj,e)}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this.hass||!this._config||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type),r=this._config.states&&this._config.states.length>0?function(t){return"disarmed"===t.state}(t)?this._config.states.map(t=>({mode:t})):[{mode:"disarmed"}]:[],a=function(t){return q!==t.state}(t),c=f(this.hass);return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${c}>
          <mushroom-state-item
            ?rtl=${c}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e)};
          </mushroom-state-item>
          ${r.length>0?ut`
                <div class="actions">
                  <mushroom-button-group
                    .fill="${"horizontal"!==o.layout}"
                    ?rtl=${c}
                  >
                    ${r.map(t=>ut`
                        <mushroom-button
                          @click=${e=>this._onTap(e,t.mode)}
                          .disabled=${!a}
                        >
                          <ha-icon .icon=${Ie[t.mode].icon}>
                          </ha-icon>
                        </mushroom-button>
                      `)}
                  </mushroom-button-group>
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){const i=Ye(t.state),o=Le(t.state);return ut`
      <mushroom-shape-icon
        slot="icon"
        style=${Nt({"--icon-color":`rgb(${i})`,"--shape-color":`rgba(${i}, 0.2)`})}
        class=${pt({pulse:o})}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon.pulse {
          --shape-animation: 1s ease 0s infinite normal none running pulse;
        }
      `]}};qe=y([Ot(R)],qe);var Xe=class extends re{constructor(...t){super(...t),this.icon="",this.label="",this.avatar="",this.avatarOnly=!1}render(){return ut`
      <ha-card>
        ${this.avatar?ut` <img class="avatar" src=${this.avatar} /> `:Qt}
        ${this.avatarOnly?Qt:ut`
              <div class="content">
                <slot></slot>
              </div>
            `}
      </ha-card>
    `}static get styles(){return[et,Ce`
        :host {
          --icon-color: var(--primary-text-color);
          --text-color: var(--primary-text-color);
        }
        ha-card {
          box-sizing: border-box;
          height: var(--chip-height);
          min-width: var(--chip-height);
          font-size: var(--chip-height);
          width: auto;
          border-radius: var(--chip-border-radius);
          display: flex;
          flex-direction: row;
          align-items: center;
          background: var(--chip-background);
          border-width: var(--chip-border-width);
          border-color: var(--chip-border-color);
          box-shadow: var(--chip-box-shadow);
          box-sizing: content-box;
        }
        .avatar {
          --avatar-size: calc(
            var(--chip-height) - 2 * var(--chip-avatar-padding)
          );
          border-radius: var(--chip-avatar-border-radius);
          height: var(--avatar-size);
          width: var(--avatar-size);
          margin-left: var(--chip-avatar-padding);
          box-sizing: border-box;
          object-fit: cover;
        }
        :host([rtl]) .avatar {
          margin-left: initial;
          margin-right: var(--chip-avatar-padding);
        }
        .content {
          display: flex;
          flex-direction: row;
          align-items: center;
          justify-content: center;
          height: 100%;
          padding: var(--chip-padding);
          line-height: 0;
        }
        ::slotted(ha-icon),
        ::slotted(ha-state-icon) {
          display: flex;
          line-height: 0;
          --mdc-icon-size: var(--chip-icon-size);
          color: var(--icon-color);
        }
        ::slotted(svg) {
          width: var(--chip-icon-size);
          height: var(--chip-icon-size);
          display: flex;
        }
        ::slotted(span) {
          font-weight: var(--chip-font-weight);
          font-size: var(--chip-font-size);
          line-height: 1;
          color: var(--text-color);
        }
        ::slotted(*:not(:last-child)) {
          margin-right: 0.15em;
        }
        :host([rtl]) ::slotted(*:not(:last-child)) {
          margin-right: initial;
          margin-left: 0.15em;
        }
      `]}};y([wt()],Xe.prototype,"icon",void 0),y([wt()],Xe.prototype,"label",void 0),y([wt()],Xe.prototype,"avatar",void 0),y([wt()],Xe.prototype,"avatarOnly",void 0),Xe=y([Ot("mushroom-chip")],Xe);var We=class extends re{static async getConfigElement(){return await import("./chunks/entity-chip-editor-Cp1dnmsI.js"),document.createElement(m("entity"))}static async getStubConfig(t){return{type:"entity",entity:Object.keys(t.states)[0]}}setConfig(t){this._config=t}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){var t;if(!this.hass||!this._config||!this._config.entity)return Qt;const e=this._config.entity,i=this.hass.states[e];if(!i)return Qt;const o=Ke(this.hass,i,this._config.name),n=this._config.icon,r=this._config.icon_color,a=this._config.use_entity_picture?we(i):void 0,c=this.hass.formatEntityState(i),l=X(i),h=A(null!==(t=this._config.content_info)&&void 0!==t?t:"state",o,c,i,this.hass);return ut`
      <mushroom-chip
        ?rtl=${f(this.hass)}
        @action=${this._handleAction}
        .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
        .avatar=${a?this.hass.hassUrl(a):void 0}
        .avatarOnly=${a&&!h}
      >
        ${a?Qt:this.renderIcon(i,n,r,l)}
        ${h?ut`<span>${h}</span>`:Qt}
      </mushroom-chip>
    `}renderIcon(t,e,i,o){const s={};return i&&(s["--color"]=`rgb(${l(i)})`),ut`
      <ha-state-icon
        .hass=${this.hass}
        .stateObj=${t}
        .icon=${e}
        style=${Nt(s)}
        class=${pt({active:o})}
      ></ha-state-icon>
    `}static get styles(){return Ce`
      mushroom-chip {
        cursor: pointer;
      }
      ha-state-icon.active {
        color: var(--color);
      }
    `}};y([wt({attribute:!1})],We.prototype,"hass",void 0),y([Xt()],We.prototype,"_config",void 0),We=y([Ot(g("entity"))],We);var Ge=class extends re{static async getConfigElement(){return await import("./chunks/weather-chip-editor-CodqCzuX.js"),document.createElement(m("weather"))}static async getStubConfig(t){return{type:"weather",entity:Object.keys(t.states).filter(t=>"weather"===t.split(".")[0])[0]}}setConfig(t){this._config=t}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this.hass||!this._config||!this._config.entity)return Qt;const t=this._config.entity,e=this.hass.states[t];if(!e)return Qt;const i=xe(e.state,!0),o=[];if(this._config.show_conditions){const t=this.hass.formatEntityState(e);o.push(t)}if(this._config.show_temperature){const t=this.hass.formatEntityAttributeValue(e,"temperature");o.push(t)}return ut`
      <mushroom-chip
        ?rtl=${f(this.hass)}
        @action=${this._handleAction}
        .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
      >
        ${i}
        ${o.length>0?ut`<span>${o.join(" ⸱ ")}</span>`:Qt}
      </mushroom-chip>
    `}static get styles(){return[W,Ce`
        mushroom-chip {
          cursor: pointer;
        }
      `]}};y([wt({attribute:!1})],Ge.prototype,"hass",void 0),y([Xt()],Ge.prototype,"_config",void 0),Ge=y([Ot(g("weather"))],Ge);var Ze=/* @__PURE__ */t(dt()),Qe=new It(1e3),Je=["content","icon","icon_color","picture"],ti=class extends re{constructor(...t){super(...t),this._unsubRenderTemplates=/* @__PURE__ */new Map}static async getConfigElement(){return await import("./chunks/template-chip-editor-CL4gBnE8.js"),document.createElement(m("template"))}static async getStubConfig(t){return{type:"template"}}setConfig(t){Je.forEach(e=>{var i,o;(null===(i=this._config)||void 0===i?void 0:i[e])===t[e]&&(null===(o=this._config)||void 0===o?void 0:o.entity)==t.entity||this._tryDisconnectKey(e)}),this._config=_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)}connectedCallback(){super.connectedCallback(),this._tryConnect()}disconnectedCallback(){if(super.disconnectedCallback(),this._tryDisconnect(),this._config&&this._templateResults){const t=this._computeCacheKey();Qe.set(t,this._templateResults)}}_computeCacheKey(){return(0,Ze.default)(this._config)}willUpdate(t){if(super.willUpdate(t),this._config&&!this._templateResults){const t=this._computeCacheKey();Qe.has(t)?this._templateResults=Qe.get(t):this._templateResults={}}}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}isTemplate(t){var e;const i=null===(e=this._config)||void 0===e?void 0:e[t];return"string"==typeof i&&i.includes("{")}getValue(t){var e,i;return this.isTemplate(t)?null===(e=this._templateResults)||void 0===e||null===(e=e[t])||void 0===e||null===(e=e.result)||void 0===e?void 0:e.toString():null===(i=this._config)||void 0===i?void 0:i[t]}render(){if(!this.hass||!this._config)return Qt;const t=this.getValue("icon"),e=this.getValue("icon_color"),i=this.getValue("content"),o=this.getValue("picture"),n=f(this.hass),r=zt(t);return ut`
      <mushroom-chip
        ?rtl=${n}
        @action=${this._handleAction}
        .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
        .avatar=${o?this.hass.hassUrl(o):void 0}
        .avatarOnly=${o&&!i||!1}
      >
        ${o?Qt:r||(t?this.renderIcon(t,e):Qt)}
        ${i?this.renderContent(i):Qt}
      </mushroom-chip>
    `}renderIcon(t,e){const i={};return e&&(i["--color"]=`rgb(${l(e)})`),ut`<ha-state-icon
      .hass=${this.hass}
      .icon=${t}
      style=${Nt(i)}
    ></ha-state-icon>`}renderContent(t){return ut`<span>${t}</span>`}updated(t){super.updated(t),this._config&&this.hass&&this._tryConnect()}async _tryConnect(){var t=this;Je.forEach(e=>{t._tryConnectKey(e)})}async _tryConnectKey(t){var e=this;if(void 0===e._unsubRenderTemplates.get(t)&&e.hass&&e._config&&e.isTemplate(t))try{var i;const o=kt(e.hass.connection,i=>{e._templateResults=_e(_e({},e._templateResults),{},{[t]:i})},{template:null!==(i=e._config[t])&&void 0!==i?i:"",entity_ids:e._config.entity_id,variables:{config:e._config,user:e.hass.user.name,entity:e._config.entity},strict:!0});e._unsubRenderTemplates.set(t,o),await o}catch(s){var o;const i={result:null!==(o=e._config[t])&&void 0!==o?o:"",listeners:{all:!1,domains:[],entities:[],time:!1}};e._templateResults=_e(_e({},e._templateResults),{},{[t]:i}),e._unsubRenderTemplates.delete(t)}}async _tryDisconnect(){var t=this;Je.forEach(e=>{t._tryDisconnectKey(e)})}async _tryDisconnectKey(t){const e=this._unsubRenderTemplates.get(t);if(e){this._unsubRenderTemplates.delete(t);try{await(await e)()}catch(i){if("not_found"!==i.code&&"template_error"!==i.code)throw i}}}static get styles(){return Ce`
      mushroom-chip {
        cursor: pointer;
      }
      ha-state-icon {
        color: var(--color);
      }
      ${W}
    `}};y([wt({attribute:!1})],ti.prototype,"hass",void 0),y([Xt()],ti.prototype,"_config",void 0),y([Xt()],ti.prototype,"_templateResults",void 0),y([Xt()],ti.prototype,"_unsubRenderTemplates",void 0),ti=y([Ot(g("template"))],ti);var ei={aliceblue:[240,248,255],antiquewhite:[250,235,215],aqua:[0,255,255],aquamarine:[127,255,212],azure:[240,255,255],beige:[245,245,220],bisque:[255,228,196],black:[0,0,0],blanchedalmond:[255,235,205],blue:[0,0,255],blueviolet:[138,43,226],brown:[165,42,42],burlywood:[222,184,135],cadetblue:[95,158,160],chartreuse:[127,255,0],chocolate:[210,105,30],coral:[255,127,80],cornflowerblue:[100,149,237],cornsilk:[255,248,220],crimson:[220,20,60],cyan:[0,255,255],darkblue:[0,0,139],darkcyan:[0,139,139],darkgoldenrod:[184,134,11],darkgray:[169,169,169],darkgreen:[0,100,0],darkgrey:[169,169,169],darkkhaki:[189,183,107],darkmagenta:[139,0,139],darkolivegreen:[85,107,47],darkorange:[255,140,0],darkorchid:[153,50,204],darkred:[139,0,0],darksalmon:[233,150,122],darkseagreen:[143,188,143],darkslateblue:[72,61,139],darkslategray:[47,79,79],darkslategrey:[47,79,79],darkturquoise:[0,206,209],darkviolet:[148,0,211],deeppink:[255,20,147],deepskyblue:[0,191,255],dimgray:[105,105,105],dimgrey:[105,105,105],dodgerblue:[30,144,255],firebrick:[178,34,34],floralwhite:[255,250,240],forestgreen:[34,139,34],fuchsia:[255,0,255],gainsboro:[220,220,220],ghostwhite:[248,248,255],gold:[255,215,0],goldenrod:[218,165,32],gray:[128,128,128],green:[0,128,0],greenyellow:[173,255,47],grey:[128,128,128],honeydew:[240,255,240],hotpink:[255,105,180],indianred:[205,92,92],indigo:[75,0,130],ivory:[255,255,240],khaki:[240,230,140],lavender:[230,230,250],lavenderblush:[255,240,245],lawngreen:[124,252,0],lemonchiffon:[255,250,205],lightblue:[173,216,230],lightcoral:[240,128,128],lightcyan:[224,255,255],lightgoldenrodyellow:[250,250,210],lightgray:[211,211,211],lightgreen:[144,238,144],lightgrey:[211,211,211],lightpink:[255,182,193],lightsalmon:[255,160,122],lightseagreen:[32,178,170],lightskyblue:[135,206,250],lightslategray:[119,136,153],lightslategrey:[119,136,153],lightsteelblue:[176,196,222],lightyellow:[255,255,224],lime:[0,255,0],limegreen:[50,205,50],linen:[250,240,230],magenta:[255,0,255],maroon:[128,0,0],mediumaquamarine:[102,205,170],mediumblue:[0,0,205],mediumorchid:[186,85,211],mediumpurple:[147,112,219],mediumseagreen:[60,179,113],mediumslateblue:[123,104,238],mediumspringgreen:[0,250,154],mediumturquoise:[72,209,204],mediumvioletred:[199,21,133],midnightblue:[25,25,112],mintcream:[245,255,250],mistyrose:[255,228,225],moccasin:[255,228,181],navajowhite:[255,222,173],navy:[0,0,128],oldlace:[253,245,230],olive:[128,128,0],olivedrab:[107,142,35],orange:[255,165,0],orangered:[255,69,0],orchid:[218,112,214],palegoldenrod:[238,232,170],palegreen:[152,251,152],paleturquoise:[175,238,238],palevioletred:[219,112,147],papayawhip:[255,239,213],peachpuff:[255,218,185],peru:[205,133,63],pink:[255,192,203],plum:[221,160,221],powderblue:[176,224,230],purple:[128,0,128],rebeccapurple:[102,51,153],red:[255,0,0],rosybrown:[188,143,143],royalblue:[65,105,225],saddlebrown:[139,69,19],salmon:[250,128,114],sandybrown:[244,164,96],seagreen:[46,139,87],seashell:[255,245,238],sienna:[160,82,45],silver:[192,192,192],skyblue:[135,206,235],slateblue:[106,90,205],slategray:[112,128,144],slategrey:[112,128,144],snow:[255,250,250],springgreen:[0,255,127],steelblue:[70,130,180],tan:[210,180,140],teal:[0,128,128],thistle:[216,191,216],tomato:[255,99,71],turquoise:[64,224,208],violet:[238,130,238],wheat:[245,222,179],white:[255,255,255],whitesmoke:[245,245,245],yellow:[255,255,0],yellowgreen:[154,205,50]};for(const Io in ei)Object.freeze(ei[Io]);Object.freeze(ei);var ii=t=>{const e=Math.round(Math.min(Math.max(t,0),255)).toString(16);return 1===e.length?`0${e}`:e},oi=t=>`#${ii(t[0])}${ii(t[1])}${ii(t[2])}`;function si(t){return null!=t.attributes.rgb_color?t.attributes.rgb_color:void 0}function ni(t){const e=(t=>{const[e,i,o]=t,s=Math.max(e,i,o),n=s-Math.min(e,i,o),r=n&&(s===e?(i-o)/n:s===i?2+(o-e)/n:4+(e-i)/n);return[60*(r<0?r+6:r),s&&n/s,s]})([t[0],t[1],t[2]]);return e[1]<.4&&(e[1]<.1?e[2]=225:e[1]=.4),(t=>{const[e,i,o]=t,s=t=>{const s=(t+e/60)%6;return o-o*i*Math.max(Math.min(s,4-s,1),0)};return[s(5),s(3),s(1)]})(e)}var ri=class extends re{static async getConfigElement(){return await import("./chunks/light-chip-editor-CAF0KK6W.js"),document.createElement(m("light"))}static async getStubConfig(t){return{type:"light",entity:Object.keys(t.states).filter(t=>"light"===t.split(".")[0])[0]}}setConfig(t){this._config=_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){var t,e;if(!this.hass||!this._config||!this._config.entity)return Qt;const i=this._config.entity,o=this.hass.states[i];if(!o)return Qt;const n=Ke(this.hass,o,this._config.name),r=this._config.icon,a=this.hass.formatEntityState(o),c=X(o),l=si(o),h={};l&&(null===(t=this._config)||void 0===t?void 0:t.use_light_color)&&(h["--color"]=`rgb(${ni(l).join(",")})`);const u=A(null!==(e=this._config.content_info)&&void 0!==e?e:"state",n,a,o,this.hass);return ut`
      <mushroom-chip
        ?rtl=${f(this.hass)}
        @action=${this._handleAction}
        .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${o}
          .icon=${r}
          style=${Nt(h)}
          class=${pt({active:c})}
        ></ha-state-icon>
        ${u?ut`<span>${u}</span>`:Qt}
      </mushroom-chip>
    `}static get styles(){return Ce`
      :host {
        --color: rgb(var(--rgb-state-light));
      }
      mushroom-chip {
        cursor: pointer;
      }
      ha-state-icon.active {
        color: var(--color);
      }
    `}};y([wt({attribute:!1})],ri.prototype,"hass",void 0),y([Xt()],ri.prototype,"_config",void 0),ri=y([Ot(g("light"))],ri);var ai=class extends re{static async getConfigElement(){return await import("./chunks/alarm-control-panel-chip-editor-QhBtl5oq.js"),document.createElement(m("alarm-control-panel"))}static async getStubConfig(t){return{type:"alarm-control-panel",entity:Object.keys(t.states).filter(t=>M.includes(t.split(".")[0]))[0]}}setConfig(t){this._config=t}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){var t;if(!this.hass||!this._config||!this._config.entity)return Qt;const e=this._config.entity,i=this.hass.states[e];if(!i)return Qt;const o=Ke(this.hass,i,this._config.name),n=this._config.icon,r=Ye(i.state),a=Le(i.state),c=this.hass.formatEntityState(i),h={};r&&(h["--color"]=`rgb(${l(r)})`);const u=A(null!==(t=this._config.content_info)&&void 0!==t?t:"state",o,c,i,this.hass);return ut`
      <mushroom-chip
        ?rtl=${f(this.hass)}
        @action=${this._handleAction}
        .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${i}
          .icon=${n}
          style=${Nt(h)}
          class=${pt({pulse:a})}
        ></ha-state-icon>
        ${u?ut`<span>${u}</span>`:Qt}
      </mushroom-chip>
    `}static get styles(){return Ce`
      mushroom-chip {
        cursor: pointer;
      }
      ha-state-icon {
        color: var(--color);
      }
      ha-state-icon.pulse {
        animation: 1s ease 0s infinite normal none running pulse;
      }
      ${Z.pulse}
    `}};y([wt({attribute:!1})],ai.prototype,"hass",void 0),y([Xt()],ai.prototype,"_config",void 0),ai=y([Ot(g("alarm-control-panel"))],ai);var ci=class extends re{setConfig(){}static get styles(){return Ce`
      :host {
        flex-grow: 1;
      }
    `}};ci=y([Ot(g("spacer"))],ci),H({type:jt,name:"Mushroom Chips Card",description:"Card with chips to display informations"});var li=class extends re{static async getConfigElement(){return await Promise.all([import("./chunks/chips-card-editor-Dm80_MWJ.js"),le()]),document.createElement(xt)}static async getStubConfig(t){const e=await Promise.all([We.getStubConfig(t)]);return{type:`custom:${jt}`,chips:e}}set hass(t){var e;const i=Re(this._hass),o=Re(t);i!==o&&this.toggleAttribute("dark-mode",o),this._hass=t,null===(e=this.shadowRoot)||void 0===e||e.querySelectorAll("div > *").forEach(e=>{e.hass=t})}getCardSize(){return 1}setConfig(t){this._config=t}render(){if(!this._config||!this._hass)return Qt;let t="";this._config.alignment&&(t=`align-${this._config.alignment}`);const e=f(this._hass);return ut`
      <ha-card>
        <div class="chip-container ${t}" ?rtl=${e}>
          ${this._config.chips.map(t=>this.renderChip(t))}
        </div>
      </ha-card>
    `}renderChip(t){"conditional"===t.type&&ae();const e=V(t);return e?(this._hass&&(e.hass=this._hass),e.editMode=this.editMode||this.preview,e.preview=this.preview||this.editMode,ut`${e}`):Qt}static get styles(){return[L.styles,Ce`
        ha-card {
          background: none;
          box-shadow: none;
          border-radius: 0;
          border: none;
        }
        .chip-container {
          display: flex;
          flex-direction: row;
          align-items: flex-start;
          justify-content: flex-start;
          flex-wrap: wrap;
          gap: var(--chip-spacing);
        }
        .chip-container.align-end {
          justify-content: flex-end;
        }
        .chip-container.align-center {
          justify-content: center;
        }
        .chip-container.align-justify {
          justify-content: space-between;
        }
      `]}};y([wt()],li.prototype,"preview",void 0),y([wt()],li.prototype,"editMode",void 0),y([Xt()],li.prototype,"_config",void 0),li=y([Ot(jt)],li);var hi={auto:"var(--rgb-state-climate-auto)",cool:"var(--rgb-state-climate-cool)",dry:"var(--rgb-state-climate-dry)",fan_only:"var(--rgb-state-climate-fan-only)",heat:"var(--rgb-state-climate-heat)",heat_cool:"var(--rgb-state-climate-heat-cool)",off:"var(--rgb-state-climate-off)"},ui={cooling:"var(--rgb-state-climate-cool)",drying:"var(--rgb-state-climate-dry)",heating:"var(--rgb-state-climate-heat)",idle:"var(--rgb-state-climate-idle)",off:"var(--rgb-state-climate-off)"},di={auto:"mdi:thermostat-auto",cool:"mdi:snowflake",dry:"mdi:water-percent",fan_only:"mdi:fan",heat:"mdi:fire",heat_cool:"mdi:sun-snowflake-variant",off:"mdi:power"},mi={cooling:"mdi:snowflake",drying:"mdi:water-percent",heating:"mdi:fire",idle:"mdi:clock-outline",off:"mdi:power"};function pi(t){var e;return null!==(e=hi[t])&&void 0!==e?e:hi.off}var gi=class extends re{constructor(...t){super(...t),this.fill=!1}callService(t){t.stopPropagation();const e=t.target.mode;this.hass.callService("climate","set_hvac_mode",{entity_id:this.entity.entity_id,hvac_mode:e})}render(){const t=f(this.hass),e=this.entity.attributes.hvac_modes.filter(t=>{var e;return(null!==(e=this.modes)&&void 0!==e?e:[]).includes(t)}).sort(I);return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}>
        ${e.map(t=>this.renderModeButton(t))}
      </mushroom-button-group>
    `}renderModeButton(t){const e={},i="off"===t?"var(--rgb-grey)":pi(t);return t===this.entity.state&&(e["--icon-color"]=`rgb(${i})`,e["--bg-color"]=`rgba(${i}, 0.2)`),ut`
      <mushroom-button
        style=${Nt(e)}
        .mode=${t}
        .disabled=${!p(this.entity)}
        @click=${this.callService}
      >
        <ha-icon .icon=${o=t,null!==(s=di[o])&&void 0!==s?s:"mdi:thermostat"}></ha-icon>
      </mushroom-button>
    `;var o,s}};y([wt({attribute:!1})],gi.prototype,"hass",void 0),y([wt({attribute:!1})],gi.prototype,"entity",void 0),y([wt({attribute:!1})],gi.prototype,"modes",void 0),y([wt()],gi.prototype,"fill",void 0),gi=y([Ot("mushroom-climate-hvac-modes-control")],gi);var vi=class extends re{constructor(...t){super(...t),this.disabled=!1,this.formatOptions={},this.pending=!1,this.dispatchValue=t=>{this.pending=!1,this.dispatchEvent(new CustomEvent("change",{detail:{value:t}}))},this.debounceDispatchValue=this.dispatchValue}get _precision(){return at(this._step)}get _step(){var t;return null!==(t=this.step)&&void 0!==t?t:1}_incrementValue(t){if(t.stopPropagation(),null==this.value)return;const e=U(this.value+this._step,this._precision);this._processNewValue(e)}_decrementValue(t){if(t.stopPropagation(),null==this.value)return;const e=U(this.value-this._step,this._precision);this._processNewValue(e)}firstUpdated(t){super.firstUpdated(t);const e=(t=>{const e=window.getComputedStyle(t).getPropertyValue("--input-number-debounce"),i=parseFloat(e);return isNaN(i)?2e3:i})(this.container);e&&(this.debounceDispatchValue=B(this.dispatchValue,e))}_processNewValue(t){const e=Tt(t,this.min,this.max);this.value!==e&&(this.value=e,this.pending=!0),this.debounceDispatchValue(e)}render(){const t=null!=this.value?k(this.value,this.locale,this.formatOptions):"-";return ut`
      <div class="container" id="container">
        <button
          class="button minus"
          @click=${this._decrementValue}
          .disabled=${this.disabled}
        >
          <ha-icon icon="mdi:minus"></ha-icon>
        </button>
        <span
          class=${pt({value:!0,pending:this.pending,disabled:this.disabled})}
        >
          ${t}
        </span>
        <button
          class="button plus"
          @click=${this._incrementValue}
          .disabled=${this.disabled}
        >
          <ha-icon icon="mdi:plus"></ha-icon>
        </button>
      </div>
    `}static get styles(){return Ce`
      :host {
        --text-color: var(--primary-text-color);
        --text-color-disabled: rgb(var(--rgb-disabled));
        --icon-color: var(--primary-text-color);
        --icon-color-disabled: rgb(var(--rgb-disabled));
        --bg-color: rgba(var(--rgb-primary-text-color), 0.05);
        --bg-color-disabled: rgba(var(--rgb-disabled), 0.2);
        height: var(--control-height);
        width: calc(var(--control-height) * var(--control-button-ratio) * 3);
        flex: none;
      }
      .container {
        box-sizing: border-box;
        width: 100%;
        height: 100%;
        padding: 6px;
        display: flex;
        flex-direction: row;
        align-items: center;
        justify-content: center;
        border-radius: var(--control-border-radius);
        border: none;
        background-color: var(--bg-color);
        transition: background-color 280ms ease-in-out;
        height: var(--control-height);
        overflow: hidden;
      }
      .button {
        display: flex;
        flex-direction: row;
        align-items: center;
        justify-content: center;
        padding: 4px;
        border: none;
        background: none;
        cursor: pointer;
        border-radius: var(--control-border-radius);
        line-height: 0;
        height: 100%;
      }
      .minus {
        padding-right: 0;
      }
      .plus {
        padding-left: 0;
      }
      .button:disabled {
        cursor: not-allowed;
      }
      .button ha-icon {
        font-size: var(--control-height);
        --mdc-icon-size: var(--control-icon-size);
        color: var(--icon-color);
        pointer-events: none;
      }
      .button:disabled ha-icon {
        color: var(--icon-color-disabled);
      }
      .value {
        text-align: center;
        flex-grow: 1;
        flex-shrink: 0;
        flex-basis: 20px;
        font-weight: bold;
        color: var(--text-color);
      }
      .value.disabled {
        color: var(--text-color-disabled);
      }
      .value.pending {
        opacity: 0.5;
      }
    `}};y([wt({attribute:!1})],vi.prototype,"locale",void 0),y([wt({type:Boolean})],vi.prototype,"disabled",void 0),y([wt({attribute:!1,type:Number,reflect:!0})],vi.prototype,"value",void 0),y([wt({type:Number})],vi.prototype,"step",void 0),y([wt({type:Number})],vi.prototype,"min",void 0),y([wt({type:Number})],vi.prototype,"max",void 0),y([wt({attribute:!1})],vi.prototype,"formatOptions",void 0),y([Xt()],vi.prototype,"pending",void 0),y([bt("#container")],vi.prototype,"container",void 0),vi=y([Ot("mushroom-input-number")],vi);var fi=class extends re{constructor(...t){super(...t),this.fill=!1}get _stepSize(){return this.entity.attributes.target_temp_step?this.entity.attributes.target_temp_step:"°F"===this.hass.config.unit_system.temperature?1:.5}_supportsTarget(){return"climate"===te(this.entity)&&ge(this.entity,j.TARGET_TEMPERATURE)}_supportsTargetRange(){return"climate"===te(this.entity)&&ge(this.entity,j.TARGET_TEMPERATURE_RANGE)}onValueChange(t){const e=t.detail.value;this.hass.callService("climate","set_temperature",{entity_id:this.entity.entity_id,temperature:e})}onLowValueChange(t){const e=t.detail.value;this.hass.callService("climate","set_temperature",{entity_id:this.entity.entity_id,target_temp_low:e,target_temp_high:this.entity.attributes.target_temp_high})}onHighValueChange(t){const e=t.detail.value;this.hass.callService("climate","set_temperature",{entity_id:this.entity.entity_id,target_temp_low:this.entity.attributes.target_temp_low,target_temp_high:e})}render(){const t=f(this.hass),e=p(this.entity),i=1===this._stepSize?{maximumFractionDigits:0}:{minimumFractionDigits:1,maximumFractionDigits:1},o=t=>({"--bg-color":`rgba(var(--rgb-state-climate-${t}), 0.05)`,"--icon-color":`rgb(var(--rgb-state-climate-${t}))`,"--text-color":`rgb(var(--rgb-state-climate-${t}))`}),s=this._supportsTarget(),n=this._supportsTargetRange(),r=null!=this.entity.attributes.temperature,a=null!=this.entity.attributes.target_temp_low&&null!=this.entity.attributes.target_temp_high,c=s&&r,l=!c&&n&&a;return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}>
        ${c?ut`
              <mushroom-input-number
                .locale=${this.hass.locale}
                .value=${this.entity.attributes.temperature}
                .step=${this._stepSize}
                .min=${this.entity.attributes.min_temp}
                .max=${this.entity.attributes.max_temp}
                .disabled=${!e}
                .formatOptions=${i}
                @change=${this.onValueChange}
              ></mushroom-input-number>
            `:Qt}
        ${l?ut`
              <mushroom-input-number
                style=${Nt(o("heat"))}
                .locale=${this.hass.locale}
                .value=${this.entity.attributes.target_temp_low}
                .step=${this._stepSize}
                .min=${this.entity.attributes.min_temp}
                .max=${this.entity.attributes.max_temp}
                .disabled=${!e}
                .formatOptions=${i}
                @change=${this.onLowValueChange}
              ></mushroom-input-number
              ><mushroom-input-number
                style=${Nt(o("cool"))}
                .locale=${this.hass.locale}
                .value=${this.entity.attributes.target_temp_high}
                .step=${this._stepSize}
                .min=${this.entity.attributes.min_temp}
                .max=${this.entity.attributes.max_temp}
                .disabled=${!e}
                .formatOptions=${i}
                @change=${this.onHighValueChange}
              ></mushroom-input-number>
            `:Qt}
      </mushroom-button-group>
    `}};y([wt({attribute:!1})],fi.prototype,"hass",void 0),y([wt({attribute:!1})],fi.prototype,"entity",void 0),y([wt()],fi.prototype,"fill",void 0),fi=y([Ot("mushroom-climate-temperature-control")],fi);var _i={temperature_control:"mdi:thermometer",hvac_mode_control:"mdi:thermostat"};H({type:Wt,name:"Mushroom Climate Card",description:"Card for climate entity"});var yi=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/climate-card-editor-IoTB50th.js"),le()]),document.createElement($t)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>ye.includes(t.split(".")[0]));return{type:`custom:${Wt}`,entity:e[0]}}get _controls(){if(!this._config||!this._stateObj)return[];const t=this._stateObj,e=[];var i;return(null!=(i=t).attributes.temperature||null!=i.attributes.target_temp_low&&null!=i.attributes.target_temp_high)&&this._config.show_temperature_control&&e.push("temperature_control"),((t,e)=>(t.attributes.hvac_modes||[]).some(t=>(null!=e?e:[]).includes(t)))(t,this._config.hvac_modes)&&e.push("hvac_mode_control"),e}get hasControls(){return this._controls.length>0}_onControlTap(t,e){e.stopPropagation(),this._activeControl=t}setConfig(t){super.setConfig(_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)),this.updateActiveControl()}updated(t){super.updated(t),this.hass&&t.has("hass")&&this.updateActiveControl()}updateActiveControl(){const t=!!this._activeControl&&this._controls.includes(this._activeControl);this._activeControl=t?this._activeControl:this._controls[0]}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this.hass||!this._config||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type);let r=this.hass.formatEntityState(t);if(null!=t.attributes.current_temperature){r+=` ⸱ ${this.hass.formatEntityAttributeValue(t,"current_temperature")}`}if(null!=t.attributes.current_humidity){r+=` ⸱ ${this.hass.formatEntityAttributeValue(t,"current_humidity")}`}const a=f(this.hass),c=(!this._config.collapsible_controls||X(t))&&this._controls.length;return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e,r)};
          </mushroom-state-item>
          ${c?ut`
                <div class="actions" ?rtl=${a}>
                  ${this.renderActiveControl(t)}
                  ${this.renderOtherControls()}
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){const i=p(t),o=pi(t.state),s={};return s["--icon-color"]=`rgb(${o})`,s["--shape-color"]=`rgba(${o}, 0.2)`,ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!i}
        style=${Nt(s)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}renderBadge(t){return p(t)?this.renderActionBadge(t):super.renderBadge(t)}renderActionBadge(t){const e=t.attributes.hvac_action;if(!e||"off"==e)return Qt;const i=null!==(o=ui[e])&&void 0!==o?o:ui.off;var o;const s=function(t){var e;return null!==(e=mi[t])&&void 0!==e?e:""}(e);return s?ut`
      <mushroom-badge-icon
        slot="badge"
        .icon=${s}
        style=${Nt({"--main-color":`rgb(${i})`})}
      ></mushroom-badge-icon>
    `:Qt}renderOtherControls(){return ut`
      ${this._controls.filter(t=>t!=this._activeControl).map(t=>ut`
          <mushroom-button @click=${e=>this._onControlTap(t,e)}>
            <ha-icon .icon=${_i[t]}></ha-icon>
          </mushroom-button>
        `)}
    `}renderActiveControl(t){var e;const i=null!==(e=this._config.hvac_modes)&&void 0!==e?e:[],o=ze(this._config);switch(this._activeControl){case"temperature_control":return ut`
          <mushroom-climate-temperature-control
            .hass=${this.hass}
            .entity=${t}
            .fill=${"horizontal"!==o.layout}
          ></mushroom-climate-temperature-control>
        `;case"hvac_mode_control":return ut`
          <mushroom-climate-hvac-modes-control
            .hass=${this.hass}
            .entity=${t}
            .modes=${i}
            .fill=${"horizontal"!==o.layout}
          ></mushroom-climate-hvac-modes-control>
        `;default:return Qt}}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-climate-temperature-control,
        mushroom-climate-hvac-modes-control {
          flex: 1;
        }
      `]}};y([Xt()],yi.prototype,"_activeControl",void 0),yi=y([Ot(Wt)],yi);var bi=class extends re{constructor(...t){super(...t),this.fill=!1}_onOpenTap(t){t.stopPropagation(),this.hass.callService("cover","open_cover",{entity_id:this.entity.entity_id})}_onCloseTap(t){t.stopPropagation(),this.hass.callService("cover","close_cover",{entity_id:this.entity.entity_id})}_onStopTap(t){t.stopPropagation(),this.hass.callService("cover","stop_cover",{entity_id:this.entity.entity_id})}get openDisabled(){const t=!0===this.entity.attributes.assumed_state;return(r(this.entity)||Ft(this.entity))&&!t}get closedDisabled(){const t=!0===this.entity.attributes.assumed_state;return(Yt(this.entity)||z(this.entity))&&!t}render(){const t=f(this.hass);return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}>
        ${ge(this.entity,1)?ut`
              <mushroom-button
                .disabled=${!p(this.entity)||this.openDisabled}
                @click=${this._onOpenTap}
              >
                <ha-icon .icon=${(t=>{switch(t.attributes.device_class){case"awning":case"curtain":case"door":case"gate":return"mdi:arrow-expand-horizontal";default:return"mdi:arrow-up"}})(this.entity)}></ha-icon>
              </mushroom-button>
            `:void 0}
        ${ge(this.entity,8)?ut`
              <mushroom-button
                .disabled=${!p(this.entity)}
                @click=${this._onStopTap}
              >
                <ha-icon icon="mdi:stop"></ha-icon>
              </mushroom-button>
            `:void 0}
        ${ge(this.entity,2)?ut`
              <mushroom-button
                .disabled=${!p(this.entity)||this.closedDisabled}
                @click=${this._onCloseTap}
              >
                <ha-icon .icon=${(t=>{switch(t.attributes.device_class){case"awning":case"curtain":case"door":case"gate":return"mdi:arrow-collapse-horizontal";default:return"mdi:arrow-down"}})(this.entity)}></ha-icon>
              </mushroom-button>
            `:void 0}
      </mushroom-button-group>
    `}};y([wt({attribute:!1})],bi.prototype,"hass",void 0),y([wt({attribute:!1})],bi.prototype,"entity",void 0),y([wt()],bi.prototype,"fill",void 0),bi=y([Ot("mushroom-cover-buttons-control")],bi);var $i=/* @__PURE__ */e((t,e)=>{!function(t,i,o,s){var n,r=["","webkit","Moz","MS","ms","o"],a=i.createElement("div"),c=Math.round,l=Math.abs,h=Date.now;function u(t,e,i){return setTimeout(_(t,i),e)}function d(t,e,i){return!!Array.isArray(t)&&(m(t,i[e],i),!0)}function m(t,e,i){var o;if(t)if(t.forEach)t.forEach(e,i);else if(t.length!==s)for(o=0;o<t.length;)e.call(i,t[o],o,t),o++;else for(o in t)t.hasOwnProperty(o)&&e.call(i,t[o],o,t)}function p(e,i,o){var s="DEPRECATED METHOD: "+i+"\n"+o+" AT \n";return function(){var i=/* @__PURE__ */new Error("get-stack-trace"),o=i&&i.stack?i.stack.replace(/^[^\(]+?[\n$]/gm,"").replace(/^\s+at\s+/gm,"").replace(/^Object.<anonymous>\s*\(/gm,"{anonymous}()@"):"Unknown Stack Trace",n=t.console&&(t.console.warn||t.console.log);return n&&n.call(t.console,s,o),e.apply(this,arguments)}}n="function"!=typeof Object.assign?function(t){if(t===s||null===t)throw new TypeError("Cannot convert undefined or null to object");for(var e=Object(t),i=1;i<arguments.length;i++){var o=arguments[i];if(o!==s&&null!==o)for(var n in o)o.hasOwnProperty(n)&&(e[n]=o[n])}return e}:Object.assign;var g=p(function(t,e,i){for(var o=Object.keys(e),n=0;n<o.length;)(!i||i&&t[o[n]]===s)&&(t[o[n]]=e[o[n]]),n++;return t},"extend","Use `assign`."),v=p(function(t,e){return g(t,e,!0)},"merge","Use `assign`.");function f(t,e,i){var o=e.prototype,s=t.prototype=Object.create(o);s.constructor=t,s._super=o,i&&n(s,i)}function _(t,e){return function(){return t.apply(e,arguments)}}function y(t,e){return"function"==typeof t?t.apply(e&&e[0]||s,e):t}function b(t,e){return t===s?e:t}function $(t,e,i){m(k(e),function(e){t.addEventListener(e,i,!1)})}function C(t,e,i){m(k(e),function(e){t.removeEventListener(e,i,!1)})}function w(t,e){for(;t;){if(t==e)return!0;t=t.parentNode}return!1}function x(t,e){return t.indexOf(e)>-1}function k(t){return t.trim().split(/\s+/g)}function T(t,e,i){if(t.indexOf&&!i)return t.indexOf(e);for(var o=0;o<t.length;){if(i&&t[o][i]==e||!i&&t[o]===e)return o;o++}return-1}function E(t){return Array.prototype.slice.call(t,0)}function S(t,e,i){for(var o=[],s=[],n=0;n<t.length;){var r=e?t[n][e]:t[n];T(s,r)<0&&o.push(t[n]),s[n]=r,n++}return i&&(o=e?o.sort(function(t,i){return t[e]>i[e]}):o.sort()),o}function A(t,e){for(var i,o,n=e[0].toUpperCase()+e.slice(1),a=0;a<r.length;){if((o=(i=r[a])?i+n:e)in t)return o;a++}return s}var O=1;function j(e){var i=e.ownerDocument||e;return i.defaultView||i.parentWindow||t}var R="ontouchstart"in t,P=A(t,"PointerEvent")!==s,I=R&&/mobile|tablet|ip(ad|hone|od)|android/i.test(navigator.userAgent),M="touch",D="mouse",z=24,V=["x","y"],N=["clientX","clientY"];function B(t,e){var i=this;this.manager=t,this.callback=e,this.element=t.element,this.target=t.options.inputTarget,this.domHandler=function(e){y(t.options.enable,[t])&&i.handler(e)},this.init()}function H(t,e,i){var o=i.pointers.length,n=i.changedPointers.length,r=1&e&&o-n===0,a=12&e&&o-n===0;i.isFirst=!!r,i.isFinal=!!a,r&&(t.session={}),i.eventType=e,function(t,e){var i=t.session,o=e.pointers,n=o.length;i.firstInput||(i.firstInput=F(e));n>1&&!i.firstMultiple?i.firstMultiple=F(e):1===n&&(i.firstMultiple=!1);var r=i.firstInput,a=i.firstMultiple,c=a?a.center:r.center,u=e.center=U(o);e.timeStamp=h(),e.deltaTime=e.timeStamp-r.timeStamp,e.angle=q(c,u),e.distance=L(c,u),function(t,e){var i=e.center,o=t.offsetDelta||{},s=t.prevDelta||{},n=t.prevInput||{};1!==e.eventType&&4!==n.eventType||(s=t.prevDelta={x:n.deltaX||0,y:n.deltaY||0},o=t.offsetDelta={x:i.x,y:i.y});e.deltaX=s.x+(i.x-o.x),e.deltaY=s.y+(i.y-o.y)}(i,e),e.offsetDirection=Y(e.deltaX,e.deltaY);var d=K(e.deltaTime,e.deltaX,e.deltaY);e.overallVelocityX=d.x,e.overallVelocityY=d.y,e.overallVelocity=l(d.x)>l(d.y)?d.x:d.y,e.scale=a?(m=a.pointers,p=o,L(p[0],p[1],N)/L(m[0],m[1],N)):1,e.rotation=a?function(t,e){return q(e[1],e[0],N)+q(t[1],t[0],N)}(a.pointers,o):0,e.maxPointers=i.prevInput?e.pointers.length>i.prevInput.maxPointers?e.pointers.length:i.prevInput.maxPointers:e.pointers.length,function(t,e){var i,o,n,r,a=t.lastInterval||e,c=e.timeStamp-a.timeStamp;if(8!=e.eventType&&(c>25||a.velocity===s)){var h=e.deltaX-a.deltaX,u=e.deltaY-a.deltaY,d=K(c,h,u);o=d.x,n=d.y,i=l(d.x)>l(d.y)?d.x:d.y,r=Y(h,u),t.lastInterval=e}else i=a.velocity,o=a.velocityX,n=a.velocityY,r=a.direction;e.velocity=i,e.velocityX=o,e.velocityY=n,e.direction=r}(i,e);var m,p;var g=t.element;w(e.srcEvent.target,g)&&(g=e.srcEvent.target);e.target=g}(t,i),t.emit("hammer.input",i),t.recognize(i),t.session.prevInput=i}function F(t){for(var e=[],i=0;i<t.pointers.length;)e[i]={clientX:c(t.pointers[i].clientX),clientY:c(t.pointers[i].clientY)},i++;return{timeStamp:h(),pointers:e,center:U(e),deltaX:t.deltaX,deltaY:t.deltaY}}function U(t){var e=t.length;if(1===e)return{x:c(t[0].clientX),y:c(t[0].clientY)};for(var i=0,o=0,s=0;s<e;)i+=t[s].clientX,o+=t[s].clientY,s++;return{x:c(i/e),y:c(o/e)}}function K(t,e,i){return{x:e/t||0,y:i/t||0}}function Y(t,e){return t===e?1:l(t)>=l(e)?t<0?2:4:e<0?8:16}function L(t,e,i){i||(i=V);var o=e[i[0]]-t[i[0]],s=e[i[1]]-t[i[1]];return Math.sqrt(o*o+s*s)}function q(t,e,i){i||(i=V);var o=e[i[0]]-t[i[0]],s=e[i[1]]-t[i[1]];return 180*Math.atan2(s,o)/Math.PI}B.prototype={handler:function(){},init:function(){this.evEl&&$(this.element,this.evEl,this.domHandler),this.evTarget&&$(this.target,this.evTarget,this.domHandler),this.evWin&&$(j(this.element),this.evWin,this.domHandler)},destroy:function(){this.evEl&&C(this.element,this.evEl,this.domHandler),this.evTarget&&C(this.target,this.evTarget,this.domHandler),this.evWin&&C(j(this.element),this.evWin,this.domHandler)}};var X={mousedown:1,mousemove:2,mouseup:4},W="mousedown",G="mousemove mouseup";function Z(){this.evEl=W,this.evWin=G,this.pressed=!1,B.apply(this,arguments)}f(Z,B,{handler:function(t){var e=X[t.type];1&e&&0===t.button&&(this.pressed=!0),2&e&&1!==t.which&&(e=4),this.pressed&&(4&e&&(this.pressed=!1),this.callback(this.manager,e,{pointers:[t],changedPointers:[t],pointerType:D,srcEvent:t}))}});var Q={pointerdown:1,pointermove:2,pointerup:4,pointercancel:8,pointerout:8},J={2:M,3:"pen",4:D,5:"kinect"},tt="pointerdown",et="pointermove pointerup pointercancel";function it(){this.evEl=tt,this.evWin=et,B.apply(this,arguments),this.store=this.manager.session.pointerEvents=[]}t.MSPointerEvent&&!t.PointerEvent&&(tt="MSPointerDown",et="MSPointerMove MSPointerUp MSPointerCancel"),f(it,B,{handler:function(t){var e=this.store,i=!1,o=Q[t.type.toLowerCase().replace("ms","")],s=J[t.pointerType]||t.pointerType,n=s==M,r=T(e,t.pointerId,"pointerId");1&o&&(0===t.button||n)?r<0&&(e.push(t),r=e.length-1):12&o&&(i=!0),r<0||(e[r]=t,this.callback(this.manager,o,{pointers:e,changedPointers:[t],pointerType:s,srcEvent:t}),i&&e.splice(r,1))}});var ot={touchstart:1,touchmove:2,touchend:4,touchcancel:8};function st(){this.evTarget="touchstart",this.evWin="touchstart touchmove touchend touchcancel",this.started=!1,B.apply(this,arguments)}function nt(t,e){var i=E(t.touches),o=E(t.changedTouches);return 12&e&&(i=S(i.concat(o),"identifier",!0)),[i,o]}f(st,B,{handler:function(t){var e=ot[t.type];if(1===e&&(this.started=!0),this.started){var i=nt.call(this,t,e);12&e&&i[0].length-i[1].length===0&&(this.started=!1),this.callback(this.manager,e,{pointers:i[0],changedPointers:i[1],pointerType:M,srcEvent:t})}}});var rt={touchstart:1,touchmove:2,touchend:4,touchcancel:8},at="touchstart touchmove touchend touchcancel";function ct(){this.evTarget=at,this.targetIds={},B.apply(this,arguments)}function lt(t,e){var i=E(t.touches),o=this.targetIds;if(3&e&&1===i.length)return o[i[0].identifier]=!0,[i,i];var s,n,r=E(t.changedTouches),a=[],c=this.target;if(n=i.filter(function(t){return w(t.target,c)}),1===e)for(s=0;s<n.length;)o[n[s].identifier]=!0,s++;for(s=0;s<r.length;)o[r[s].identifier]&&a.push(r[s]),12&e&&delete o[r[s].identifier],s++;return a.length?[S(n.concat(a),"identifier",!0),a]:void 0}f(ct,B,{handler:function(t){var e=rt[t.type],i=lt.call(this,t,e);i&&this.callback(this.manager,e,{pointers:i[0],changedPointers:i[1],pointerType:M,srcEvent:t})}});function ht(){B.apply(this,arguments);var t=_(this.handler,this);this.touch=new ct(this.manager,t),this.mouse=new Z(this.manager,t),this.primaryTouch=null,this.lastTouches=[]}function ut(t,e){1&t?(this.primaryTouch=e.changedPointers[0].identifier,dt.call(this,e)):12&t&&dt.call(this,e)}function dt(t){var e=t.changedPointers[0];if(e.identifier===this.primaryTouch){var i={x:e.clientX,y:e.clientY};this.lastTouches.push(i);var o=this.lastTouches;setTimeout(function(){var t=o.indexOf(i);t>-1&&o.splice(t,1)},2500)}}function mt(t){for(var e=t.srcEvent.clientX,i=t.srcEvent.clientY,o=0;o<this.lastTouches.length;o++){var s=this.lastTouches[o],n=Math.abs(e-s.x),r=Math.abs(i-s.y);if(n<=25&&r<=25)return!0}return!1}f(ht,B,{handler:function(t,e,i){var o=i.pointerType==M,s=i.pointerType==D;if(!(s&&i.sourceCapabilities&&i.sourceCapabilities.firesTouchEvents)){if(o)ut.call(this,e,i);else if(s&&mt.call(this,i))return;this.callback(t,e,i)}},destroy:function(){this.touch.destroy(),this.mouse.destroy()}});var pt=A(a.style,"touchAction"),gt=pt!==s,vt="compute",ft="auto",_t="manipulation",yt="none",bt="pan-x",$t="pan-y",Ct=function(){if(!gt)return!1;var e={},i=t.CSS&&t.CSS.supports;return["auto","manipulation","pan-y","pan-x","pan-x pan-y","none"].forEach(function(o){e[o]=!i||t.CSS.supports("touch-action",o)}),e}();function wt(t,e){this.manager=t,this.set(e)}wt.prototype={set:function(t){t==vt&&(t=this.compute()),gt&&this.manager.element.style&&Ct[t]&&(this.manager.element.style[pt]=t),this.actions=t.toLowerCase().trim()},update:function(){this.set(this.manager.options.touchAction)},compute:function(){var t=[];return m(this.manager.recognizers,function(e){y(e.options.enable,[e])&&(t=t.concat(e.getTouchAction()))}),function(t){if(x(t,yt))return yt;var e=x(t,bt),i=x(t,$t);return e&&i?yt:e||i?e?bt:$t:x(t,_t)?_t:ft}(t.join(" "))},preventDefaults:function(t){var e=t.srcEvent,i=t.offsetDirection;if(this.manager.session.prevented)e.preventDefault();else{var o=this.actions,s=x(o,yt)&&!Ct[yt],n=x(o,$t)&&!Ct[$t],r=x(o,bt)&&!Ct[bt];if(s){var a=1===t.pointers.length,c=t.distance<2,l=t.deltaTime<250;if(a&&c&&l)return}if(!r||!n)return s||n&&6&i||r&&i&z?this.preventSrc(e):void 0}},preventSrc:function(t){this.manager.session.prevented=!0,t.preventDefault()}};var xt=32;function kt(t){this.options=n({},this.defaults,t||{}),this.id=O++,this.manager=null,this.options.enable=b(this.options.enable,!0),this.state=1,this.simultaneous={},this.requireFail=[]}function Tt(t){return 16&t?"cancel":8&t?"end":4&t?"move":2&t?"start":""}function Et(t){return 16==t?"down":8==t?"up":2==t?"left":4==t?"right":""}function St(t,e){var i=e.manager;return i?i.get(t):t}function At(){kt.apply(this,arguments)}function Ot(){At.apply(this,arguments),this.pX=null,this.pY=null}function jt(){At.apply(this,arguments)}function Rt(){kt.apply(this,arguments),this._timer=null,this._input=null}function Pt(){At.apply(this,arguments)}function It(){At.apply(this,arguments)}function Mt(){kt.apply(this,arguments),this.pTime=!1,this.pCenter=!1,this._timer=null,this._input=null,this.count=0}function Dt(t,e){return(e=e||{}).recognizers=b(e.recognizers,Dt.defaults.preset),new zt(t,e)}kt.prototype={defaults:{},set:function(t){return n(this.options,t),this.manager&&this.manager.touchAction.update(),this},recognizeWith:function(t){if(d(t,"recognizeWith",this))return this;var e=this.simultaneous;return e[(t=St(t,this)).id]||(e[t.id]=t,t.recognizeWith(this)),this},dropRecognizeWith:function(t){return d(t,"dropRecognizeWith",this)||(t=St(t,this),delete this.simultaneous[t.id]),this},requireFailure:function(t){if(d(t,"requireFailure",this))return this;var e=this.requireFail;return-1===T(e,t=St(t,this))&&(e.push(t),t.requireFailure(this)),this},dropRequireFailure:function(t){if(d(t,"dropRequireFailure",this))return this;t=St(t,this);var e=T(this.requireFail,t);return e>-1&&this.requireFail.splice(e,1),this},hasRequireFailures:function(){return this.requireFail.length>0},canRecognizeWith:function(t){return!!this.simultaneous[t.id]},emit:function(t){var e=this,i=this.state;function o(i){e.manager.emit(i,t)}i<8&&o(e.options.event+Tt(i)),o(e.options.event),t.additionalEvent&&o(t.additionalEvent),i>=8&&o(e.options.event+Tt(i))},tryEmit:function(t){if(this.canEmit())return this.emit(t);this.state=xt},canEmit:function(){for(var t=0;t<this.requireFail.length;){if(!(33&this.requireFail[t].state))return!1;t++}return!0},recognize:function(t){var e=n({},t);if(!y(this.options.enable,[this,e]))return this.reset(),void(this.state=xt);56&this.state&&(this.state=1),this.state=this.process(e),30&this.state&&this.tryEmit(e)},process:function(t){},getTouchAction:function(){},reset:function(){}},f(At,kt,{defaults:{pointers:1},attrTest:function(t){var e=this.options.pointers;return 0===e||t.pointers.length===e},process:function(t){var e=this.state,i=t.eventType,o=6&e,s=this.attrTest(t);return o&&(8&i||!s)?16|e:o||s?4&i?8|e:2&e?4|e:2:xt}}),f(Ot,At,{defaults:{event:"pan",threshold:10,pointers:1,direction:30},getTouchAction:function(){var t=this.options.direction,e=[];return 6&t&&e.push($t),t&z&&e.push(bt),e},directionTest:function(t){var e=this.options,i=!0,o=t.distance,s=t.direction,n=t.deltaX,r=t.deltaY;return s&e.direction||(6&e.direction?(s=0===n?1:n<0?2:4,i=n!=this.pX,o=Math.abs(t.deltaX)):(s=0===r?1:r<0?8:16,i=r!=this.pY,o=Math.abs(t.deltaY))),t.direction=s,i&&o>e.threshold&&s&e.direction},attrTest:function(t){return At.prototype.attrTest.call(this,t)&&(2&this.state||!(2&this.state)&&this.directionTest(t))},emit:function(t){this.pX=t.deltaX,this.pY=t.deltaY;var e=Et(t.direction);e&&(t.additionalEvent=this.options.event+e),this._super.emit.call(this,t)}}),f(jt,At,{defaults:{event:"pinch",threshold:0,pointers:2},getTouchAction:function(){return[yt]},attrTest:function(t){return this._super.attrTest.call(this,t)&&(Math.abs(t.scale-1)>this.options.threshold||2&this.state)},emit:function(t){if(1!==t.scale){var e=t.scale<1?"in":"out";t.additionalEvent=this.options.event+e}this._super.emit.call(this,t)}}),f(Rt,kt,{defaults:{event:"press",pointers:1,time:251,threshold:9},getTouchAction:function(){return[ft]},process:function(t){var e=this.options,i=t.pointers.length===e.pointers,o=t.distance<e.threshold,s=t.deltaTime>e.time;if(this._input=t,!o||!i||12&t.eventType&&!s)this.reset();else if(1&t.eventType)this.reset(),this._timer=u(function(){this.state=8,this.tryEmit()},e.time,this);else if(4&t.eventType)return 8;return xt},reset:function(){clearTimeout(this._timer)},emit:function(t){8===this.state&&(t&&4&t.eventType?this.manager.emit(this.options.event+"up",t):(this._input.timeStamp=h(),this.manager.emit(this.options.event,this._input)))}}),f(Pt,At,{defaults:{event:"rotate",threshold:0,pointers:2},getTouchAction:function(){return[yt]},attrTest:function(t){return this._super.attrTest.call(this,t)&&(Math.abs(t.rotation)>this.options.threshold||2&this.state)}}),f(It,At,{defaults:{event:"swipe",threshold:10,velocity:.3,direction:30,pointers:1},getTouchAction:function(){return Ot.prototype.getTouchAction.call(this)},attrTest:function(t){var e,i=this.options.direction;return 30&i?e=t.overallVelocity:6&i?e=t.overallVelocityX:i&z&&(e=t.overallVelocityY),this._super.attrTest.call(this,t)&&i&t.offsetDirection&&t.distance>this.options.threshold&&t.maxPointers==this.options.pointers&&l(e)>this.options.velocity&&4&t.eventType},emit:function(t){var e=Et(t.offsetDirection);e&&this.manager.emit(this.options.event+e,t),this.manager.emit(this.options.event,t)}}),f(Mt,kt,{defaults:{event:"tap",pointers:1,taps:1,interval:300,time:250,threshold:9,posThreshold:10},getTouchAction:function(){return[_t]},process:function(t){var e=this.options,i=t.pointers.length===e.pointers,o=t.distance<e.threshold,s=t.deltaTime<e.time;if(this.reset(),1&t.eventType&&0===this.count)return this.failTimeout();if(o&&s&&i){if(4!=t.eventType)return this.failTimeout();var n=!this.pTime||t.timeStamp-this.pTime<e.interval,r=!this.pCenter||L(this.pCenter,t.center)<e.posThreshold;if(this.pTime=t.timeStamp,this.pCenter=t.center,r&&n?this.count+=1:this.count=1,this._input=t,this.count%e.taps===0)return this.hasRequireFailures()?(this._timer=u(function(){this.state=8,this.tryEmit()},e.interval,this),2):8}return xt},failTimeout:function(){return this._timer=u(function(){this.state=xt},this.options.interval,this),xt},reset:function(){clearTimeout(this._timer)},emit:function(){8==this.state&&(this._input.tapCount=this.count,this.manager.emit(this.options.event,this._input))}}),Dt.VERSION="2.0.7",Dt.defaults={domEvents:!1,touchAction:vt,enable:!0,inputTarget:null,inputClass:null,preset:[[Pt,{enable:!1}],[jt,{enable:!1},["rotate"]],[It,{direction:6}],[Ot,{direction:6},["swipe"]],[Mt],[Mt,{event:"doubletap",taps:2},["tap"]],[Rt]],cssProps:{userSelect:"none",touchSelect:"none",touchCallout:"none",contentZooming:"none",userDrag:"none",tapHighlightColor:"rgba(0,0,0,0)"}};function zt(t,e){var i;this.options=n({},Dt.defaults,e||{}),this.options.inputTarget=this.options.inputTarget||t,this.handlers={},this.session={},this.recognizers=[],this.oldCssProps={},this.element=t,this.input=new((i=this).options.inputClass||(P?it:I?ct:R?ht:Z))(i,H),this.touchAction=new wt(this,this.options.touchAction),Vt(this,!0),m(this.options.recognizers,function(t){var e=this.add(new t[0](t[1]));t[2]&&e.recognizeWith(t[2]),t[3]&&e.requireFailure(t[3])},this)}function Vt(t,e){var i,o=t.element;o.style&&(m(t.options.cssProps,function(s,n){i=A(o.style,n),e?(t.oldCssProps[i]=o.style[i],o.style[i]=s):o.style[i]=t.oldCssProps[i]||""}),e||(t.oldCssProps={}))}zt.prototype={set:function(t){return n(this.options,t),t.touchAction&&this.touchAction.update(),t.inputTarget&&(this.input.destroy(),this.input.target=t.inputTarget,this.input.init()),this},stop:function(t){this.session.stopped=t?2:1},recognize:function(t){var e=this.session;if(!e.stopped){var i;this.touchAction.preventDefaults(t);var o=this.recognizers,s=e.curRecognizer;(!s||s&&8&s.state)&&(s=e.curRecognizer=null);for(var n=0;n<o.length;)i=o[n],2===e.stopped||s&&i!=s&&!i.canRecognizeWith(s)?i.reset():i.recognize(t),!s&&14&i.state&&(s=e.curRecognizer=i),n++}},get:function(t){if(t instanceof kt)return t;for(var e=this.recognizers,i=0;i<e.length;i++)if(e[i].options.event==t)return e[i];return null},add:function(t){if(d(t,"add",this))return this;var e=this.get(t.options.event);return e&&this.remove(e),this.recognizers.push(t),t.manager=this,this.touchAction.update(),t},remove:function(t){if(d(t,"remove",this))return this;if(t=this.get(t)){var e=this.recognizers,i=T(e,t);-1!==i&&(e.splice(i,1),this.touchAction.update())}return this},on:function(t,e){if(t!==s&&e!==s){var i=this.handlers;return m(k(t),function(t){i[t]=i[t]||[],i[t].push(e)}),this}},off:function(t,e){if(t!==s){var i=this.handlers;return m(k(t),function(t){e?i[t]&&i[t].splice(T(i[t],e),1):delete i[t]}),this}},emit:function(t,e){this.options.domEvents&&function(t,e){var o=i.createEvent("Event");o.initEvent(t,!0,!0),o.gesture=e,e.target.dispatchEvent(o)}(t,e);var o=this.handlers[t]&&this.handlers[t].slice();if(o&&o.length){e.type=t,e.preventDefault=function(){e.srcEvent.preventDefault()};for(var s=0;s<o.length;)o[s](e),s++}},destroy:function(){this.element&&Vt(this,!1),this.handlers={},this.session={},this.input.destroy(),this.element=null}},n(Dt,{INPUT_START:1,INPUT_MOVE:2,INPUT_END:4,INPUT_CANCEL:8,STATE_POSSIBLE:1,STATE_BEGAN:2,STATE_CHANGED:4,STATE_ENDED:8,STATE_RECOGNIZED:8,STATE_CANCELLED:16,STATE_FAILED:xt,DIRECTION_NONE:1,DIRECTION_LEFT:2,DIRECTION_RIGHT:4,DIRECTION_UP:8,DIRECTION_DOWN:16,DIRECTION_HORIZONTAL:6,DIRECTION_VERTICAL:z,DIRECTION_ALL:30,Manager:zt,Input:B,TouchAction:wt,TouchInput:ct,MouseInput:Z,PointerEventInput:it,TouchMouseInput:ht,SingleTouchInput:st,Recognizer:kt,AttrRecognizer:At,Tap:Mt,Pan:Ot,Swipe:It,Pinch:jt,Rotate:Pt,Press:Rt,on:$,off:C,each:m,merge:v,extend:g,assign:n,inherit:f,bindFn:_,prefixed:A}),(void 0!==t?t:"undefined"!=typeof self?self:{}).Hammer=Dt,"function"==typeof define&&define.amd?define(function(){return Dt}):void 0!==e&&e.exports?e.exports=Dt:t.Hammer=Dt}(window,document)}),Ci=($i(),t=>{const e=t.center.x,i=t.target.getBoundingClientRect().left,o=t.target.clientWidth;return Math.max(Math.min(1,(e-i)/o),0)}),wi=class extends re{constructor(...t){super(...t),this.disabled=!1,this.inactive=!1,this.step=1,this.min=0,this.max=100,this.controlled=!1}valueToPercentage(t){return(t-this.min)/(this.max-this.min)}percentageToValue(t){return(this.max-this.min)*t+this.min}firstUpdated(t){super.firstUpdated(t),this.setupListeners()}connectedCallback(){super.connectedCallback(),this.setupListeners()}disconnectedCallback(){super.disconnectedCallback(),this.destroyListeners()}setupListeners(){if(this.slider&&!this._mc){const t=(t=>{const e=window.getComputedStyle(t).getPropertyValue("--slider-threshold"),i=parseFloat(e);return isNaN(i)?10:i})(this.slider);let e;this._mc=new Hammer.Manager(this.slider,{touchAction:"pan-y"}),this._mc.add(new Hammer.Pan({threshold:t,direction:Hammer.DIRECTION_ALL,enable:!0})),this._mc.add(new Hammer.Tap({event:"singletap"})),this._mc.on("panstart",()=>{this.disabled||(this.controlled=!0,e=this.value)}),this._mc.on("pancancel",()=>{this.controlled=!1,this.value=e,this.dispatchEvent(new CustomEvent("current-change",{detail:{value:void 0}}))}),this._mc.on("panmove",t=>{if(this.disabled)return;const e=Ci(t);this.value=this.percentageToValue(e),this.dispatchEvent(new CustomEvent("current-change",{detail:{value:Math.round(this.value/this.step)*this.step}}))}),this._mc.on("panend",t=>{if(this.controlled=!1,!this.disabled){const e=Ci(t);this.value=Math.round(this.percentageToValue(e)/this.step)*this.step}this.dispatchEvent(new CustomEvent("current-change",{detail:{value:void 0}})),this.disabled||this.dispatchEvent(new CustomEvent("change",{detail:{value:this.value}}))}),this._mc.on("singletap",t=>{if(this.disabled)return;const e=Ci(t);this.value=Math.round(this.percentageToValue(e)/this.step)*this.step,this.dispatchEvent(new CustomEvent("change",{detail:{value:this.value}}))})}}destroyListeners(){this._mc&&(this._mc.destroy(),this._mc=void 0)}render(){var t;return ut`
      <div
        class=${pt({container:!0,inactive:this.inactive||this.disabled,controlled:this.controlled})}
      >
        <div
          id="slider"
          class="slider"
          style=${Nt({"--value":`${this.valueToPercentage(null!==(t=this.value)&&void 0!==t?t:0)}`})}
        >
          <div class="slider-track-background"></div>
          ${this.showActive?ut`<div class="slider-track-active"></div>`:Qt}
          ${this.showIndicator?ut`<div class="slider-track-indicator"></div>`:Qt}
        </div>
      </div>
    `}static get styles(){return Ce`
      :host {
        --main-color: rgba(var(--rgb-secondary-text-color), 1);
        --bg-gradient: none;
        --bg-color: rgba(var(--rgb-secondary-text-color), 0.2);
        --main-color-inactive: rgb(var(--rgb-disabled));
        --bg-color-inactive: rgba(var(--rgb-disabled), 0.2);
      }
      .container {
        display: flex;
        flex-direction: row;
        height: var(--control-height);
      }
      .slider {
        position: relative;
        height: 100%;
        width: 100%;
        border-radius: var(--control-border-radius);
        transform: translateZ(0);
        overflow: hidden;
        cursor: pointer;
      }
      .slider * {
        pointer-events: none;
      }
      .slider .slider-track-background {
        position: absolute;
        top: 0;
        left: 0;
        height: 100%;
        width: 100%;
        background-color: var(--bg-color);
        background-image: var(--gradient);
      }
      .slider .slider-track-active {
        position: absolute;
        top: 0;
        left: 0;
        height: 100%;
        width: 100%;
        transform: scale3d(var(--value, 0), 1, 1);
        transform-origin: left;
        background-color: var(--main-color);
        transition: transform 180ms ease-in-out;
      }
      .slider .slider-track-indicator {
        position: absolute;
        top: 0;
        bottom: 0;
        left: calc(var(--value, 0) * (100% - 10px));
        width: 10px;
        border-radius: 3px;
        background-color: white;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
        transition: left 180ms ease-in-out;
      }
      .slider .slider-track-indicator:after {
        display: block;
        content: "";
        background-color: var(--main-color);
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        right: 0;
        margin: auto;
        height: 20px;
        width: 2px;
        border-radius: 1px;
      }
      .inactive .slider .slider-track-background {
        background-color: var(--bg-color-inactive);
        background-image: none;
      }
      .inactive .slider .slider-track-indicator:after {
        background-color: var(--main-color-inactive);
      }
      .inactive .slider .slider-track-active {
        background-color: var(--main-color-inactive);
      }
      .controlled .slider .slider-track-active {
        transition: none;
      }
      .controlled .slider .slider-track-indicator {
        transition: none;
      }
    `}};function xi(t){return null!=t.attributes.current_position?Math.round(t.attributes.current_position):void 0}y([wt({type:Boolean})],wi.prototype,"disabled",void 0),y([wt({type:Boolean})],wi.prototype,"inactive",void 0),y([wt({type:Boolean,attribute:"show-active"})],wi.prototype,"showActive",void 0),y([wt({type:Boolean,attribute:"show-indicator"})],wi.prototype,"showIndicator",void 0),y([wt({attribute:!1,type:Number,reflect:!0})],wi.prototype,"value",void 0),y([wt({type:Number})],wi.prototype,"step",void 0),y([wt({type:Number})],wi.prototype,"min",void 0),y([wt({type:Number})],wi.prototype,"max",void 0),y([Xt()],wi.prototype,"controlled",void 0),y([bt("#slider")],wi.prototype,"slider",void 0),wi=y([Ot("mushroom-slider")],wi);var ki=class extends re{onChange(t){const e=t.detail.value;this.hass.callService("cover","set_cover_position",{entity_id:this.entity.entity_id,position:e})}onCurrentChange(t){const e=t.detail.value;this.dispatchEvent(new CustomEvent("current-change",{detail:{value:e}}))}render(){return ut`
      <mushroom-slider
        .value=${xi(this.entity)}
        .disabled=${!p(this.entity)}
        .showActive=${!0}
        @change=${this.onChange}
        @current-change=${this.onCurrentChange}
      ></mushroom-slider>
    `}static get styles(){return Ce`
      mushroom-slider {
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
      }
    `}};y([wt({attribute:!1})],ki.prototype,"hass",void 0),y([wt({attribute:!1})],ki.prototype,"entity",void 0),ki=y([Ot("mushroom-cover-position-control")],ki);var Ti=function(t=24,e=.2){const i=[];for(let o=0;o<t;o++){const s=o/t,n=s+o/t**2*(1-e)+e/t;0!==o&&i.push([s,"transparent"]),i.push([s,"var(--slider-bg-color)"]),i.push([n,"var(--slider-bg-color)"]),i.push([n,"transparent"])}return i}(),Ei=class extends re{onChange(t){const e=t.detail.value;this.hass.callService("cover","set_cover_tilt_position",{entity_id:this.entity.entity_id,tilt_position:e})}onCurrentChange(t){const e=t.detail.value;this.dispatchEvent(new CustomEvent("current-change",{detail:{value:e}}))}render(){return ut`
      <mushroom-slider
        .value=${t=this.entity,null!=t.attributes.current_tilt_position?Math.round(t.attributes.current_tilt_position):void 0}
        .disabled=${!p(this.entity)}
        .showIndicator=${!0}
        @change=${this.onChange}
        @current-change=${this.onCurrentChange}
      ></mushroom-slider>
    `;var t}static get styles(){return Ce`
      mushroom-slider {
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
        --gradient: -webkit-linear-gradient(right, ${Oe(Ti.map(([t,e])=>`${e} ${100*t}%`).join(", "))});
      }
    `}};y([wt({attribute:!1})],Ei.prototype,"hass",void 0),y([wt({attribute:!1})],Ei.prototype,"entity",void 0),Ei=y([Ot("mushroom-cover-tilt-position-control")],Ei);var Si={buttons_control:"mdi:gesture-tap-button",position_control:"mdi:gesture-swipe-horizontal",tilt_position_control:"mdi:rotate-right"};H({type:oe,name:"Mushroom Cover Card",description:"Card for cover entity"});var Ai=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/cover-card-editor-ZlUSK3xv.js"),le()]),document.createElement(gt)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>me.includes(t.split(".")[0]));return{type:`custom:${oe}`,entity:e[0]}}get hasControls(){return this._controls.length>0}get _nextControl(){var t;if(this._activeControl)return null!==(t=this._controls[this._controls.indexOf(this._activeControl)+1])&&void 0!==t?t:this._controls[0]}_onNextControlTap(t){t.stopPropagation(),this._activeControl=this._nextControl}getCardSize(){return 1}setConfig(t){super.setConfig(_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)),this.updateActiveControl(),this.updatePosition()}get _controls(){if(!this._config||!this._stateObj)return[];const t=this._stateObj,e=[];var i;return this._config.show_buttons_control&&(ge(i=t,1)||ge(i,2)||ge(i,8))&&e.push("buttons_control"),this._config.show_position_control&&function(t){return ge(t,4)}(t)&&e.push("position_control"),this._config.show_tilt_position_control&&function(t){return ge(t,128)}(t)&&e.push("tilt_position_control"),e}updateActiveControl(){const t=!!this._activeControl&&this._controls.includes(this._activeControl);this._activeControl=t?this._activeControl:this._controls[0]}updated(t){super.updated(t),this.hass&&t.has("hass")&&(this.updatePosition(),this.updateActiveControl())}updatePosition(){this.position=void 0;const t=this._stateObj;t&&(this.position=xi(t))}onCurrentPositionChange(t){null!=t.detail.value&&(this.position=t.detail.value)}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this.hass||!this._config||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type);let r=this.hass.formatEntityState(t);if(this.position){r+=` ⸱ ${this.hass.formatEntityAttributeValue(t,"current_position",this.position)}`}const a=f(this.hass);return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e,r)};
          </mushroom-state-item>
          ${this._controls.length>0?ut`
                <div class="actions" ?rtl=${a}>
                  ${this.renderActiveControl(t,o.layout)}
                  ${this.renderNextControlButton()}
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}_computeColor(t){var e;const i=null===(e=this._config)||void 0===e?void 0:e.icon_color,o="open"===t.state||"opening"===t.state;return i&&o?l(i):function(t){const e=t.state;return"open"===e||"opening"===e?"var(--rgb-state-cover-open)":"closed"===e||"closing"===e?"var(--rgb-state-cover-closed)":"var(--rgb-disabled)"}(t)}renderIcon(t,e){const i={},o=p(t),s=this._computeColor(t);return i["--icon-color"]=`rgb(${s})`,i["--shape-color"]=`rgba(${s}, 0.2)`,ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!o}
        style=${Nt(i)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon
      ></mushroom-shape-icon>
    `}renderNextControlButton(){return this._nextControl&&this._nextControl!=this._activeControl?ut`
      <mushroom-button @click=${this._onNextControlTap}>
        <ha-icon .icon=${Si[this._nextControl]}></ha-icon>
      </mushroom-button>
    `:Qt}renderActiveControl(t,e){switch(this._activeControl){case"buttons_control":return ut`
          <mushroom-cover-buttons-control
            .hass=${this.hass}
            .entity=${t}
            .fill=${"horizontal"!==e}
          ></mushroom-cover-buttons-control>
        `;case"position_control":{const e=this._computeColor(t),i={};return i["--slider-color"]=`rgb(${e})`,i["--slider-bg-color"]=`rgba(${e}, 0.2)`,ut`
          <mushroom-cover-position-control
            .hass=${this.hass}
            .entity=${t}
            @current-change=${this.onCurrentPositionChange}
            style=${Nt(i)}
          ></mushroom-cover-position-control>
        `}case"tilt_position_control":{const e=this._computeColor(t),i={};return i["--slider-color"]=`rgb(${e})`,i["--slider-bg-color"]=`rgba(${e}, 0.2)`,ut`
          <mushroom-cover-tilt-position-control
            .hass=${this.hass}
            .entity=${t}
            style=${Nt(i)}
          ></mushroom-cover-tilt-position-control>
        `}default:return Qt}}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-cover));
          --shape-color: rgba(var(--rgb-state-cover), 0.2);
        }
        mushroom-cover-buttons-control,
        mushroom-cover-position-control {
          flex: 1;
        }
        mushroom-cover-tilt-position-control {
          flex: 1;
        }
      `]}};y([Xt()],Ai.prototype,"_activeControl",void 0),y([Xt()],Ai.prototype,"position",void 0),Ai=y([Ot(oe)],Ai),H({type:Bt,name:"Mushroom Empty Card",description:"The empty card allows you to add a placeholder between your cards."});var Oi=class extends L{constructor(...t){super(...t),this.preview=!1}static async getConfigElement(){return await Promise.all([import("./chunks/empty-card-editor-Dl4wtbkS.js"),le()]),document.createElement(ue)}getCardSize(){return 1}getGridOptions(){return{rows:1,columns:6}}setConfig(){}render(){return this.preview?ut`
      <ha-card>
        <ha-icon icon="mdi:dots-horizontal"></ha-icon>
      </ha-card>
    `:Qt}static get styles(){return[super.styles,Ce`
        :host {
          display: block;
          height: 100%;
        }

        ha-card {
          background: none;
          height: 100%;
          min-height: 56px;
          display: flex;
          justify-content: center;
          align-items: center;
          --mdc-icon-size: 40px;
          --icon-primary-color: var(--divider-color, rgba(0, 0, 0, 0.12));
        }
      `]}};y([wt({type:Boolean})],Oi.prototype,"preview",void 0),Oi=y([Ot(Bt)],Oi),H({type:ee,name:"Mushroom Entity Card",description:"Card for all entities"});var ji=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/entity-card-editor-CHVhx8sq.js"),le()]),document.createElement(ve)}static async getStubConfig(t){const e=Object.keys(t.states);return{type:`custom:${ee}`,entity:e[0]}}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type),r=f(this.hass);return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${r}>
          <mushroom-state-item
            ?rtl=${r}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e)};
          </mushroom-state-item>
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i;const o=X(t),s={},n=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(n){const t=l(n);s["--icon-color"]=`rgb(${t})`,s["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!o}
        style=${Nt(s)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-entity));
          --shape-color: rgba(var(--rgb-state-entity), 0.2);
        }
      `]}};function Ri(t){return null!=t.attributes.percentage?Math.round(t.attributes.percentage):void 0}function Pi(t){return null!=t.attributes.oscillating&&Boolean(t.attributes.oscillating)}ji=y([Ot(ee)],ji);var Ii=class extends re{_onTap(t){t.stopPropagation();const e=Pi(this.entity);this.hass.callService("fan","oscillate",{entity_id:this.entity.entity_id,oscillating:!e})}render(){const t=Pi(this.entity),e=X(this.entity);return ut`
      <mushroom-button
        class=${pt({active:t})}
        @click=${this._onTap}
        .disabled=${!e}
      >
        <ha-icon
          .icon=${t?"mdi:arrow-oscillating":"mdi:arrow-oscillating-off"}
        ></ha-icon>
      </mushroom-button>
    `}static get styles(){return Ce`
      :host {
        display: flex;
        --control-color: rgb(var(--rgb-state-fan));
        --control-bg-color: rgba(var(--rgb-state-fan), 0.2);
      }
      mushroom-button.active {
        --icon-color: var(--control-color);
        --bg-color: var(--control-bg-color);
      }
    `}};y([wt({attribute:!1})],Ii.prototype,"hass",void 0),y([wt({attribute:!1})],Ii.prototype,"entity",void 0),Ii=y([Ot("mushroom-fan-oscillate-control")],Ii);var Mi=class extends re{_onTap(t){t.stopPropagation();const e="forward"===this.entity.attributes.direction?"reverse":"forward";this.hass.callService("fan","set_direction",{entity_id:this.entity.entity_id,direction:e})}render(){const t=this.entity.attributes.direction,e=X(this.entity);return ut`
      <mushroom-button @click=${this._onTap} .disabled=${!e}>
        <ha-icon
          .icon=${"reverse"===t?"mdi:rotate-left":"mdi:rotate-right"}
        ></ha-icon>
      </mushroom-button>
    `}static get styles(){return Ce`
      :host {
        display: flex;
      }
    `}};y([wt({attribute:!1})],Mi.prototype,"hass",void 0),y([wt({attribute:!1})],Mi.prototype,"entity",void 0),Mi=y([Ot("mushroom-fan-direction-control")],Mi);var Di=class extends re{onChange(t){const e=t.detail.value;this.hass.callService("fan","set_percentage",{entity_id:this.entity.entity_id,percentage:e})}onCurrentChange(t){const e=t.detail.value;this.dispatchEvent(new CustomEvent("current-change",{detail:{value:e}}))}render(){return ut`
      <mushroom-slider
        .value=${Ri(this.entity)}
        .disabled=${!p(this.entity)}
        .inactive=${!X(this.entity)}
        .showActive=${!0}
        @change=${this.onChange}
        @current-change=${this.onCurrentChange}
        step=${t=this.entity,t.attributes.percentage_step?t.attributes.percentage_step:1}
      ></mushroom-slider>
    `;var t}static get styles(){return Ce`
      :host {
        --slider-color: rgb(var(--rgb-state-fan));
        --slider-bg-color: rgba(var(--rgb-state-fan), 0.2);
      }
      mushroom-slider {
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
      }
    `}};y([wt({attribute:!1})],Di.prototype,"hass",void 0),y([wt({attribute:!1})],Di.prototype,"entity",void 0),Di=y([Ot("mushroom-fan-percentage-control")],Di),H({type:i,name:"Mushroom Fan Card",description:"Card for fan entity"});var zi=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/fan-card-editor-SGnAcL1k.js"),le()]),document.createElement(F)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>Et.includes(t.split(".")[0]));return{type:`custom:${i}`,entity:e[0]}}get hasControls(){var t,e,i;return Boolean(null===(t=this._config)||void 0===t?void 0:t.show_percentage_control)||Boolean(null===(e=this._config)||void 0===e?void 0:e.show_oscillate_control)||Boolean(null===(i=this._config)||void 0===i?void 0:i.show_direction_control)}setConfig(t){super.setConfig(_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)),this.updatePercentage()}updated(t){super.updated(t),this.hass&&t.has("hass")&&this.updatePercentage()}updatePercentage(){this.percentage=void 0;const t=this._stateObj;this._config&&this.hass&&t&&(this.percentage=Ri(t))}onCurrentPercentageChange(t){null!=t.detail.value&&(this.percentage=Math.round(t.detail.value))}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type);let r=this.hass.formatEntityState(t);null!=this.percentage&&"on"===t.state&&(r=this.hass.formatEntityAttributeValue(t,"percentage",this.percentage));const a=f(this.hass),c=this._config.show_percentage_control&&function(t){return ge(t,1)}(t),h=this._config.show_oscillate_control&&function(t){return ge(t,2)}(t),u=this._config.show_direction_control&&function(t){return ge(t,4)}(t),d=(!this._config.collapsible_controls||X(t))&&(c||h||u),m={},p={},g=this._config.icon_color;if(g){const t=l(g);m["--slider-color"]=`rgb(${t})`,m["--slider-bg-color"]=`rgba(${t}, 0.2)`,p["--control-color"]=`rgb(${t})`,p["--control-bg-color"]=`rgba(${t}, 0.2)`}return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e,r)};
          </mushroom-state-item>
          ${d?ut`
                <div class="actions" ?rtl=${a}>
                  ${c?ut`
                        <mushroom-fan-percentage-control
                          .hass=${this.hass}
                          .entity=${t}
                          style=${Nt(m)}
                          @current-change=${this.onCurrentPercentageChange}
                        ></mushroom-fan-percentage-control>
                      `:Qt}
                  ${h?ut`
                        <mushroom-fan-oscillate-control
                          .hass=${this.hass}
                          .entity=${t}
                          style=${Nt(p)}
                        ></mushroom-fan-oscillate-control>
                      `:Qt}
                  ${u?ut`
                        <mushroom-fan-direction-control
                          .hass=${this.hass}
                          .entity=${t}
                        ></mushroom-fan-direction-control>
                      `:Qt}
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i,o;let s={};const n=Ri(t),r=X(t);r&&(s["--animation-duration"]=n?1/(1.5*(n/100)**.5)+"s":"1s");const a=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(a){const t=l(a);s["--icon-color"]=`rgb(${t})`,s["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        class=${pt({spin:r&&Boolean(null===(o=this._config)||void 0===o?void 0:o.icon_animation)})}
        style=${Nt(s)}
        .disabled=${!r}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-fan));
          --shape-color: rgba(var(--rgb-state-fan), 0.2);
        }
        ha-state-icon {
          animation: none;
          transform: translateZ(0);
        }
        .spin ha-state-icon {
          animation: var(--animation-duration) infinite linear spin;
        }
        mushroom-fan-percentage-control {
          flex: 1;
        }
      `]}};y([Xt()],zi.prototype,"percentage",void 0),zi=y([Ot(i)],zi);var Vi=class extends re{onChange(t){const e=t.detail.value;this.hass.callService("humidifier","set_humidity",{entity_id:this.entity.entity_id,humidity:e})}onCurrentChange(t){const e=t.detail.value;this.dispatchEvent(new CustomEvent("current-change",{detail:{value:e}}))}render(){const t=this.entity.attributes.max_humidity||100,e=this.entity.attributes.min_humidity||0;return ut`<mushroom-slider
      .value=${this.entity.attributes.humidity}
      .disabled=${!p(this.entity)}
      .inactive=${!X(this.entity)}
      .showActive=${!0}
      .min=${e}
      .max=${t}
      @change=${this.onChange}
      @current-change=${this.onCurrentChange}
    />`}static get styles(){return Ce`
      :host {
        --slider-color: rgb(var(--rgb-state-humidifier));
        --slider-bg-color: rgba(var(--rgb-state-humidifier), 0.2);
      }
      mushroom-slider {
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
      }
    `}};y([wt({attribute:!1})],Vi.prototype,"hass",void 0),y([wt({attribute:!1})],Vi.prototype,"entity",void 0),y([wt({attribute:!1})],Vi.prototype,"color",void 0),Vi=y([Ot("mushroom-humidifier-humidity-control")],Vi),H({type:it,name:"Mushroom Humidifier Card",description:"Card for humidifier entity"});var Ni=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/humidifier-card-editor-cUfGo_8k.js"),le()]),document.createElement(st)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>rt.includes(t.split(".")[0]));return{type:`custom:${it}`,entity:e[0]}}get hasControls(){var t;return Boolean(null===(t=this._config)||void 0===t?void 0:t.show_target_humidity_control)}setConfig(t){super.setConfig(_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t))}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type);let r=this.hass.formatEntityState(t);if(null!==t.attributes.current_humidity){r+=` ⸱ ${this.hass.formatEntityAttributeValue(t,"current_humidity")}`}const a=f(this.hass),c={},h=this._config.icon_color;if(h){const t=l(h);c["--slider-color"]=`rgb(${t})`,c["--slider-bg-color"]=`rgba(${t}, 0.2)`}const u=(!this._config.collapsible_controls||X(t))&&this._config.show_target_humidity_control;return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e,r)};
          </mushroom-state-item>
          ${u?ut`
                <div class="actions" ?rtl=${a}>
                  <mushroom-humidifier-humidity-control
                    .hass=${this.hass}
                    .entity=${t}
                    style=${Nt(c)}
                  ></mushroom-humidifier-humidity-control>
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i;const o={},s=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(s){const t=l(s);o["--icon-color"]=`rgb(${t})`,o["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!X(t)}
        style=${Nt(o)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon
      ></mushroom-shape-icon>
    `}renderBadge(t){return p(t)?this.renderActionBadge(t):super.renderBadge(t)}renderActionBadge(t){const e=t.attributes.action;return e&&"off"!=e?ut`
      <mushroom-badge-icon
        slot="badge"
        .icon=${"idle"===e?"mdi:clock-outline":"mdi:water-percent"}
        style=${Nt({"--main-color":`rgb(${"idle"===e?"var(--rgb-disabled)":"var(--rgb-state-humidifier)"})`})}
      ></mushroom-badge-icon>
    `:Qt}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-humidifier));
          --shape-color: rgba(var(--rgb-state-humidifier), 0.2);
        }
        mushroom-humidifier-humidity-control {
          flex: 1;
        }
      `]}};Ni=y([Ot(it)],Ni);var Bi=new It(1e3),Hi=["icon","icon_color","badge_color","badge_icon","primary","secondary","picture"],Fi=class extends L{constructor(...t){super(...t),this._unsubRenderTemplates=/* @__PURE__ */new Map}static async getConfigElement(){return await Promise.all([import("./chunks/legacy-template-card-editor-B5QuXzO8.js"),le()]),document.createElement(ce)}static async getStubConfig(t){return{type:`custom:${x}`,primary:"Hello, {{user}}",secondary:"How are you?",icon:"mdi:home"}}getCardSize(){let t=1;return this._config?("vertical"===ze(this._config).layout&&(t+=1),t):t}getLayoutOptions(){var t;const e={grid_columns:2,grid_rows:1};if(!this._config)return e;const i=ze(this._config);return"vertical"===i.layout&&(e.grid_rows+=1),"horizontal"===i.layout&&(e.grid_columns=4),(null===(t=this._config)||void 0===t?void 0:t.multiline_secondary)&&(e.grid_rows=void 0),e}getGridOptions(){var t;const e={columns:6,rows:1};if(!this._config)return e;const i=ze(this._config);return"vertical"===i.layout&&(e.rows+=1),"horizontal"===i.layout&&(e.columns=12),(null===(t=this._config)||void 0===t?void 0:t.multiline_secondary)&&(e.rows=void 0),e}setConfig(t){Hi.forEach(e=>{var i,o;(null===(i=this._config)||void 0===i?void 0:i[e])===t[e]&&(null===(o=this._config)||void 0===o?void 0:o.entity)==t.entity||this._tryDisconnectKey(e)}),this._config=_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)}connectedCallback(){super.connectedCallback(),this._tryConnect()}disconnectedCallback(){if(super.disconnectedCallback(),this._tryDisconnect(),this._config&&this._templateResults){const t=this._computeCacheKey();Bi.set(t,this._templateResults)}}_computeCacheKey(){return(0,Ze.default)(this._config)}willUpdate(t){if(super.willUpdate(t),this._config&&!this._templateResults){const t=this._computeCacheKey();Bi.has(t)?this._templateResults=Bi.get(t):this._templateResults={}}}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}isTemplate(t){var e;const i=null===(e=this._config)||void 0===e?void 0:e[t];return"string"==typeof i&&i.includes("{")}getValue(t){var e,i;return this.isTemplate(t)?null===(e=this._templateResults)||void 0===e||null===(e=e[t])||void 0===e||null===(e=e.result)||void 0===e?void 0:e.toString():null===(i=this._config)||void 0===i?void 0:i[t]}render(){if(!this._config||!this.hass)return Qt;const t=this.getValue("icon"),e=this.getValue("icon_color"),i=this.getValue("badge_icon"),o=this.getValue("badge_color"),n=this.getValue("primary"),r=this.getValue("secondary"),a=this.getValue("picture"),c=this._config.multiline_secondary,l=f(this.hass),h=ze({fill_container:this._config.fill_container,layout:this._config.layout,icon_type:Boolean(a)?"entity-picture":Boolean(t)?"icon":"none",primary_info:Boolean(n)?"name":"none",secondary_info:Boolean(r)?"state":"none"}),u=zt(t);return ut`
      <ha-card
        class=${pt({"fill-container":h.fill_container})}
      >
        <mushroom-card .appearance=${h} ?rtl=${l}>
          <mushroom-state-item
            ?rtl=${l}
            .appearance=${h}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${a?this.renderPicture(a):u?ut`<div slot="icon">${u}</div>`:t?this.renderIcon(t,e):Qt}
            ${(t||a)&&i?this.renderBadgeIcon(i,o):void 0}
            <mushroom-state-info
              slot="info"
              .primary=${n}
              .secondary=${r}
              .multiline_secondary=${c}
            ></mushroom-state-info>
          </mushroom-state-item>
        </mushroom-card>
      </ha-card>
    `}renderPicture(t){return ut`
      <mushroom-shape-avatar
        slot="icon"
        .picture_url=${this.hass.hassUrl(t)}
      ></mushroom-shape-avatar>
    `}renderIcon(t,e){const i={};if(e){const t=l(e);i["--icon-color"]=`rgb(${t})`,i["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon style=${Nt(i)} slot="icon">
        <ha-state-icon .hass=${this.hass} .icon=${t}></ha-state-icon>
      </mushroom-shape-icon>
    `}renderBadgeIcon(t,e){const i={};return e&&(i["--main-color"]=`rgba(${l(e)})`),ut`
      <mushroom-badge-icon
        slot="badge"
        .icon=${t}
        style=${Nt(i)}
      ></mushroom-badge-icon>
    `}updated(t){super.updated(t),this._config&&this.hass&&this._tryConnect()}async _tryConnect(){var t=this;Hi.forEach(e=>{t._tryConnectKey(e)})}async _tryConnectKey(t){var e=this;if(void 0===e._unsubRenderTemplates.get(t)&&e.hass&&e._config&&e.isTemplate(t))try{var i;const o=kt(e.hass.connection,i=>{e._templateResults=_e(_e({},e._templateResults),{},{[t]:i})},{template:null!==(i=e._config[t])&&void 0!==i?i:"",entity_ids:e._config.entity_id,variables:{config:e._config,user:e.hass.user.name,entity:e._config.entity},strict:!0});e._unsubRenderTemplates.set(t,o),await o}catch(s){var o;const i={result:null!==(o=e._config[t])&&void 0!==o?o:"",listeners:{all:!1,domains:[],entities:[],time:!1}};e._templateResults=_e(_e({},e._templateResults),{},{[t]:i}),e._unsubRenderTemplates.delete(t)}}async _tryDisconnect(){var t=this;Hi.forEach(e=>{t._tryDisconnectKey(e)})}async _tryDisconnectKey(t){const e=this._unsubRenderTemplates.get(t);if(e){this._unsubRenderTemplates.delete(t);try{await(await e)()}catch(i){if("not_found"!==i.code&&"template_error"!==i.code)throw i}}}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-disabled));
          --shape-color: rgba(var(--rgb-disabled), 0.2);
        }
        svg {
          width: var(--icon-size);
          height: var(--icon-size);
          display: flex;
        }
        ${W}
      `]}};y([Xt()],Fi.prototype,"_config",void 0),y([Xt()],Fi.prototype,"_templateResults",void 0),y([Xt()],Fi.prototype,"_unsubRenderTemplates",void 0),y([wt({reflect:!0,type:String})],Fi.prototype,"layout",void 0),Fi=y([Ot(x)],Fi);var Ui=class extends re{onChange(t){const e=t.detail.value;this.hass.callService("light","turn_on",{entity_id:this.entity.entity_id,brightness_pct:e})}onCurrentChange(t){const e=t.detail.value;this.dispatchEvent(new CustomEvent("current-change",{detail:{value:e}}))}render(){return ut`
      <mushroom-slider
        .value=${t=this.entity,null!=t.attributes.brightness?Math.max(Math.round(100*t.attributes.brightness/255),1):void 0}
        .disabled=${!p(this.entity)}
        .inactive=${!X(this.entity)}
        .showActive=${!0}
        min=${1}
        @change=${this.onChange}
        @current-change=${this.onCurrentChange}
      ></mushroom-slider>
    `;var t}static get styles(){return Ce`
      :host {
        --slider-color: rgb(var(--rgb-state-light));
        --slider-outline-color: transparent;
        --slider-bg-color: rgba(var(--rgb-state-light), 0.2);
      }
      mushroom-slider {
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
        --main-outline-color: var(--slider-outline-color);
      }
    `}};y([wt({attribute:!1})],Ui.prototype,"hass",void 0),y([wt({attribute:!1})],Ui.prototype,"entity",void 0),Ui=y([Ot("mushroom-light-brightness-control")],Ui);var Ki=[[0,"#f00"],[.17,"#ff0"],[.33,"#0f0"],[.5,"#0ff"],[.66,"#00f"],[.83,"#f0f"],[1,"#f00"]],Yi=class extends re{constructor(...t){super(...t),this._percent=0}_percentToRGB(t){const e=$({mode:"hsv",h:360*t,s:1,v:1});return e?[Math.round(255*e.r),Math.round(255*e.g),Math.round(255*e.b)]:[0,0,0]}_rgbToPercent(t){const e=J({mode:"rgb",r:t[0]/255,g:t[1]/255,b:t[2]/255});return((null==e?void 0:e.h)||0)/360}onChange(t){const e=t.detail.value;this._percent=e;const i=this._percentToRGB(e/100);3===i.length&&this.hass.callService("light","turn_on",{entity_id:this.entity.entity_id,rgb_color:i})}render(){return ut`
      <mushroom-slider
        .value=${this._percent||100*this._rgbToPercent(this.entity.attributes.rgb_color)}
        .disabled=${!p(this.entity)}
        .inactive=${!X(this.entity)}
        .min=${0}
        .max=${100}
        .showIndicator=${!0}
        @change=${this.onChange}
      ></mushroom-slider>
    `}static get styles(){return Ce`
      mushroom-slider {
        --gradient: -webkit-linear-gradient(left, ${Oe(Ki.map(([t,e])=>`${e} ${100*t}%`).join(", "))});
      }
    `}};y([wt({attribute:!1})],Yi.prototype,"hass",void 0),y([wt({attribute:!1})],Yi.prototype,"entity",void 0),Yi=y([Ot("mushroom-light-color-control")],Yi);var Li=t=>{const e=t/100;return[Math.round(qi(e)),Math.round(Xi(e)),Math.round(Wi(e))]},qi=t=>t<=66?255:o(329.698727446*(t-60)**-.1332047592,0,255),Xi=t=>{let e;return e=t<=66?99.4708025861*Math.log(t)-161.1195681661:288.1221695283*(t-60)**-.0755148492,o(e,0,255)},Wi=t=>t>=66?255:t<=19?0:o(138.5177312231*Math.log(t-10)-305.0447927307,0,255),Gi=class extends re{constructor(...t){super(...t),this._generateTemperatureGradient=yt((t,e)=>((t,e)=>{const i=[],o=(e-t)/10;for(let s=0;s<11;s++){const e=oi(Li(t+o*s));i.push([.1*s,e])}return i.map(([t,e])=>`${e} ${100*t}%`).join(", ")})(t,e))}onChange(t){t.stopPropagation();const e=t.detail.value;this.hass.callService("light","turn_on",{entity_id:this.entity.entity_id,color_temp_kelvin:e})}render(){var t,e;const i=null!=this.entity.attributes.color_temp_kelvin?this.entity.attributes.color_temp_kelvin:void 0,o=null!==(t=this.entity.attributes.min_color_temp_kelvin)&&void 0!==t?t:2700,s=null!==(e=this.entity.attributes.max_color_temp_kelvin)&&void 0!==e?e:6500,n=this._generateTemperatureGradient(o,s);return ut`
      <mushroom-slider
        .value=${i}
        .disabled=${!p(this.entity)}
        .inactive=${!X(this.entity)}
        .min=${o}
        .max=${s}
        .showIndicator=${!0}
        @change=${this.onChange}
        style=${Nt({"--temp-gradient":n})}
      ></mushroom-slider>
    `}static get styles(){return Ce`
      mushroom-slider {
        --gradient: -webkit-linear-gradient(left, var(--temp-gradient));
      }
    `}};y([wt({attribute:!1})],Gi.prototype,"hass",void 0),y([wt({attribute:!1})],Gi.prototype,"entity",void 0),Gi=y([Ot("mushroom-light-color-temp-control")],Gi);var Zi={brightness_control:"mdi:brightness-4",color_temp_control:"mdi:thermometer",color_control:"mdi:palette"};H({type:_,name:"Mushroom Light Card",description:"Card for light entity"});var Qi=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/light-card-editor-DOZ-QLFQ.js"),le()]),document.createElement(tt)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>T.includes(t.split(".")[0]));return{type:`custom:${_}`,entity:e[0]}}get _controls(){if(!this._config||!this._stateObj)return[];const t=this._stateObj,e=[];return this._config.show_brightness_control&&ft(t)&&e.push("brightness_control"),this._config.show_color_temp_control&&function(t){var e,i;return null!==(e=null===(i=t.attributes.supported_color_modes)||void 0===i?void 0:i.some(t=>[Ae.COLOR_TEMP].includes(t)))&&void 0!==e&&e}(t)&&e.push("color_temp_control"),this._config.show_color_control&&function(t){return Te(t)}(t)&&e.push("color_control"),e}get hasControls(){return this._controls.length>0}setConfig(t){super.setConfig(_e({tap_action:{action:"toggle"},hold_action:{action:"more-info"}},t)),this.updateActiveControl(),this.updateBrightness()}_onControlTap(t,e){e.stopPropagation(),this._activeControl=t}updated(t){super.updated(t),this.hass&&t.has("hass")&&(this.updateActiveControl(),this.updateBrightness())}updateBrightness(){this.brightness=void 0;const t=this._stateObj;t&&(this.brightness=t.attributes.brightness)}onCurrentBrightnessChange(t){null!=t.detail.value&&(this.brightness=255*t.detail.value/100)}updateActiveControl(){const t=!!this._activeControl&&this._controls.includes(this._activeControl);this._activeControl=t?this._activeControl:this._controls[0]}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type);let r=this.hass.formatEntityState(t);null!=this.brightness&&(r=this.hass.formatEntityAttributeValue(t,"brightness",this.brightness));const a=f(this.hass),c=(!this._config.collapsible_controls||X(t))&&this._controls.length;return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e,r)};
          </mushroom-state-item>
          ${c?ut`
                <div class="actions" ?rtl=${a}>
                  ${this.renderActiveControl(t)}
                  ${this.renderOtherControls()}
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i,o;const s=si(t),n=X(t),r={},a=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(s&&(null===(o=this._config)||void 0===o?void 0:o.use_light_color)){const t=ni(s).join(",");r["--icon-color"]=`rgb(${t})`,r["--shape-color"]=`rgba(${t}, 0.25)`}else if(a){const t=l(a);r["--icon-color"]=`rgb(${t})`,r["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!n}
        style=${Nt(r)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}renderOtherControls(){return ut`
      ${this._controls.filter(t=>t!=this._activeControl).map(t=>ut`
          <mushroom-button @click=${e=>this._onControlTap(t,e)}>
            <ha-icon .icon=${Zi[t]}></ha-icon>
          </mushroom-button>
        `)}
    `}renderActiveControl(t){switch(this._activeControl){case"brightness_control":var e,i;const o=si(t),s={},n=null===(e=this._config)||void 0===e?void 0:e.icon_color;if(o&&(null===(i=this._config)||void 0===i?void 0:i.use_light_color)){const t=ni(o).join(",");s["--slider-color"]=`rgb(${t})`,s["--slider-bg-color"]=`rgba(${t}, 0.2)`}else if(n){const t=l(n);s["--slider-color"]=`rgb(${t})`,s["--slider-bg-color"]=`rgba(${t}, 0.2)`}return ut`
          <mushroom-light-brightness-control
            .hass=${this.hass}
            .entity=${t}
            style=${Nt(s)}
            @current-change=${this.onCurrentBrightnessChange}
          ></mushroom-light-brightness-control>
        `;case"color_temp_control":return ut`
          <mushroom-light-color-temp-control
            .hass=${this.hass}
            .entity=${t}
          ></mushroom-light-color-temp-control>
        `;case"color_control":return ut`
          <mushroom-light-color-control
            .hass=${this.hass}
            .entity=${t}
          ></mushroom-light-color-control>
        `;default:return Qt}}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-light));
          --shape-color: rgba(var(--rgb-state-light), 0.2);
        }
        mushroom-light-brightness-control,
        mushroom-light-color-temp-control,
        mushroom-light-color-control {
          flex: 1;
        }
      `]}};function Ji(t){return t.state===ht}function to(t){return t.state===Dt}function eo(t){switch(t.state){case Pt:case $e:return!0;default:return!1}}y([Xt()],Qi.prototype,"_activeControl",void 0),y([Xt()],Qi.prototype,"brightness",void 0),Qi=y([Ot(_)],Qi);var io=[{icon:"mdi:lock",title:"lock",serviceName:"lock",isVisible:t=>Ji(t),isDisabled:()=>!1},{icon:"mdi:lock-open",title:"unlock",serviceName:"unlock",isVisible:t=>to(t),isDisabled:()=>!1},{icon:"mdi:lock-clock",isVisible:t=>eo(t),isDisabled:()=>!0},{icon:"mdi:door-open",title:"open",serviceName:"open",isVisible:t=>ge(t,1)&&Ji(t),isDisabled:t=>eo(t)}],oo=class extends re{constructor(...t){super(...t),this.fill=!1,this._translations=new E(this)}callService(t){t.stopPropagation();const e=t.target.entry;this.hass.callService("lock",e.serviceName,{entity_id:this.entity.entity_id})}render(){const t=f(this.hass),e=this._translations.localize;return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}
        >${io.filter(t=>t.isVisible(this.entity)).map(t=>ut`
            <mushroom-button
              .entry=${t}
              .title=${t.title?e(`editor.card.lock.${t.title}`):""}
              .disabled=${!p(this.entity)||t.isDisabled(this.entity)}
              @click=${this.callService}
            >
              <ha-icon .icon=${t.icon}></ha-icon>
            </mushroom-button>
          `)}</mushroom-button-group
      >
    `}};y([wt({attribute:!1})],oo.prototype,"hass",void 0),y([wt({attribute:!1})],oo.prototype,"entity",void 0),y([wt({type:Boolean})],oo.prototype,"fill",void 0),oo=y([Ot("mushroom-lock-buttons-control")],oo),H({type:b,name:"Mushroom Lock Card",description:"Card for all lock entities"});var so=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/lock-card-editor-BvntpZg_.js"),le()]),document.createElement(Q)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>G.includes(t.split(".")[0]));return{type:`custom:${b}`,entity:e[0]}}get hasControls(){return!0}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type),r=f(this.hass);return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${r}>
          <mushroom-state-item
            ?rtl=${r}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e)};
          </mushroom-state-item>
          <div class="actions" ?rtl=${r}>
            <mushroom-lock-buttons-control
              .hass=${this.hass}
              .entity=${t}
              .fill=${"horizontal"!==o.layout}
            >
            </mushroom-lock-buttons-control>
          </div>
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){const i=p(t),o={"--icon-color":"rgb(var(--rgb-state-lock))","--shape-color":"rgba(var(--rgb-state-lock), 0.2)"};return to(t)?(o["--icon-color"]="rgb(var(--rgb-state-lock-locked))",o["--shape-color"]="rgba(var(--rgb-state-lock-locked), 0.2)"):Ji(t)?(o["--icon-color"]="rgb(var(--rgb-state-lock-unlocked))",o["--shape-color"]="rgba(var(--rgb-state-lock-unlocked), 0.2)"):eo(t)&&(o["--icon-color"]="rgb(var(--rgb-state-lock-pending))",o["--shape-color"]="rgba(var(--rgb-state-lock-pending), 0.2)"),ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!i}
        style=${Nt(o)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-lock-buttons-control {
          flex: 1;
        }
      `]}};so=y([Ot(b)],so);var no=(t,e)=>{if(!t)return[];const i=t.state;if("off"===i)return ge(t,128)&&e.includes("on_off")?[{icon:"mdi:power",action:"turn_on"}]:[];const o=[];ge(t,256)&&e.includes("on_off")&&o.push({icon:"mdi:power",action:"turn_off"});const s=!0===t.attributes.assumed_state,n=t.attributes;return("playing"===i||"paused"===i||s)&&ge(t,32768)&&e.includes("shuffle")&&o.push({icon:!0===n.shuffle?"mdi:shuffle":"mdi:shuffle-disabled",action:"shuffle_set"}),("playing"===i||"paused"===i||s)&&ge(t,16)&&e.includes("previous")&&o.push({icon:"mdi:skip-previous",action:"media_previous_track"}),!s&&("playing"===i&&(ge(t,1)||ge(t,4096))||("paused"===i||"idle"===i)&&ge(t,16384)||"on"===i&&(ge(t,16384)||ge(t,1)))&&e.includes("play_pause_stop")&&o.push({icon:"on"===i?"mdi:play-pause":"playing"!==i?"mdi:play":ge(t,1)?"mdi:pause":"mdi:stop",action:"playing"!==i?"media_play":ge(t,1)?"media_pause":"media_stop"}),s&&ge(t,16384)&&e.includes("play_pause_stop")&&o.push({icon:"mdi:play",action:"media_play"}),s&&ge(t,1)&&e.includes("play_pause_stop")&&o.push({icon:"mdi:pause",action:"media_pause"}),s&&ge(t,4096)&&e.includes("play_pause_stop")&&o.push({icon:"mdi:stop",action:"media_stop"}),("playing"===i||"paused"===i||s)&&ge(t,32)&&e.includes("next")&&o.push({icon:"mdi:skip-next",action:"media_next_track"}),("playing"===i||"paused"===i||s)&&ge(t,262144)&&e.includes("repeat")&&o.push({icon:"all"===n.repeat?"mdi:repeat":"one"===n.repeat?"mdi:repeat-once":"mdi:repeat-off",action:"repeat_set"}),o.length>0?o:[]},ro=(t,e,i)=>{let o={};"shuffle_set"===i?o={shuffle:!e.attributes.shuffle}:"repeat_set"===i?o={repeat:"all"===e.attributes.repeat?"one":"off"===e.attributes.repeat?"all":"off"}:"volume_mute"===i&&(o={is_volume_muted:!e.attributes.is_volume_muted}),t.callService("media_player",i,_e({entity_id:e.entity_id},o))},ao=class extends re{constructor(...t){super(...t),this.fill=!1}_handleClick(t){t.stopPropagation();const e=t.target.action;ro(this.hass,this.entity,e)}render(){const t=f(this.hass),e=no(this.entity,this.controls);return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}>
        ${e.map(t=>ut`
            <mushroom-button
              .action=${t.action}
              @click=${this._handleClick}
            >
              <ha-icon .icon=${t.icon}></ha-icon>
            </mushroom-button>
          `)}
      </mushroom-button-group>
    `}};y([wt({attribute:!1})],ao.prototype,"hass",void 0),y([wt({attribute:!1})],ao.prototype,"entity",void 0),y([wt({attribute:!1})],ao.prototype,"controls",void 0),y([wt({type:Boolean})],ao.prototype,"fill",void 0),ao=y([Ot("mushroom-media-player-media-control")],ao);var co=class extends re{constructor(...t){super(...t),this.fill=!1}handleSliderChange(t){const e=t.detail.value;this.hass.callService("media_player","volume_set",{entity_id:this.entity.entity_id,volume_level:e/100})}handleSliderCurrentChange(t){let e=t.detail.value;this.dispatchEvent(new CustomEvent("current-change",{detail:{value:e}}))}handleClick(t){t.stopPropagation();const e=t.target.action;ro(this.hass,this.entity,e)}render(){var t,e,i;if(!this.entity)return Qt;const o=null!=(s=this.entity).attributes.volume_level?100*s.attributes.volume_level:void 0;var s;const n=f(this.hass),r=(null===(t=this.controls)||void 0===t?void 0:t.includes("volume_set"))&&ge(this.entity,4),a=(null===(e=this.controls)||void 0===e?void 0:e.includes("volume_mute"))&&ge(this.entity,8),c=(null===(i=this.controls)||void 0===i?void 0:i.includes("volume_buttons"))&&ge(this.entity,1024);return ut`
      <mushroom-button-group
        .fill=${this.fill&&!r}
        ?rtl=${n}
      >
        ${r?ut` <mushroom-slider
              .value=${o}
              .disabled=${!p(this.entity)||d(this.entity)}
              .inactive=${!X(this.entity)}
              .showActive=${!0}
              .min=${0}
              .max=${100}
              @change=${this.handleSliderChange}
              @current-change=${this.handleSliderCurrentChange}
            />`:Qt}
        ${a?ut`
              <mushroom-button
                .action=${"volume_mute"}
                .disabled=${!p(this.entity)||d(this.entity)}
                @click=${this.handleClick}
              >
                <ha-icon
                  .icon=${this.entity.attributes.is_volume_muted?"mdi:volume-off":"mdi:volume-high"}
                ></ha-icon>
              </mushroom-button>
            `:void 0}
        ${c?ut`
              <mushroom-button
                .action=${"volume_down"}
                .disabled=${!p(this.entity)||d(this.entity)}
                @click=${this.handleClick}
              >
                <ha-icon icon="mdi:volume-minus"></ha-icon
              ></mushroom-button>
            `:void 0}
        ${c?ut`
              <mushroom-button
                .action=${"volume_up"}
                .disabled=${!p(this.entity)||d(this.entity)}
                @click=${this.handleClick}
              >
                <ha-icon icon="mdi:volume-plus"></ha-icon
              ></mushroom-button>
            `:void 0}
      </mushroom-button-group>
    `}static get styles(){return Ce`
      :host {
        --slider-color: rgb(var(--rgb-state-media-player));
        --slider-bg-color: rgba(var(--rgb-state-media-player), 0.2);
      }
      mushroom-slider {
        flex: 1;
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
      }
    `}};y([wt({attribute:!1})],co.prototype,"hass",void 0),y([wt({attribute:!1})],co.prototype,"entity",void 0),y([wt({type:Boolean})],co.prototype,"fill",void 0),y([wt({attribute:!1})],co.prototype,"controls",void 0),co=y([Ot("mushroom-media-player-volume-control")],co);var lo={media_control:"mdi:play-pause",volume_control:"mdi:volume-high"};H({type:je,name:"Mushroom Media Card",description:"Card for media player entity"});var ho=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/media-player-card-editor-DJkaS4nF.js"),le()]),document.createElement(Y)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>c.includes(t.split(".")[0]));return{type:`custom:${je}`,entity:e[0]}}get hasControls(){var t,e;return Boolean(null===(t=this._config)||void 0===t||null===(t=t.media_controls)||void 0===t?void 0:t.length)||Boolean(null===(e=this._config)||void 0===e||null===(e=e.volume_controls)||void 0===e?void 0:e.length)}get _controls(){if(!this._config||!this._stateObj)return[];const t=this._stateObj,e=[];return((t,e)=>no(t,null!=e?e:[]).length>0)(t,this._config.media_controls)&&e.push("media_control"),((t,e)=>(null==e?void 0:e.includes("volume_buttons"))&&ge(t,1024)||(null==e?void 0:e.includes("volume_mute"))&&ge(t,8)||(null==e?void 0:e.includes("volume_set"))&&ge(t,4))(t,this._config.volume_controls)&&e.push("volume_control"),e}_onControlTap(t,e){e.stopPropagation(),this._activeControl=t}setConfig(t){super.setConfig(t),this.updateActiveControl(),this.updateVolume()}updated(t){super.updated(t),this.hass&&t.has("hass")&&(this.updateActiveControl(),this.updateVolume())}updateVolume(){this.volume=void 0;const t=this._stateObj;t&&(this.volume=t.attributes.volume_level)}onCurrentVolumeChange(t){null!=t.detail.value&&(this.volume=t.detail.value/100)}updateActiveControl(){const t=!!this._activeControl&&this._controls.includes(this._activeControl);this._activeControl=t?this._activeControl:this._controls[0]}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=function(t,e){var i,o=t.icon;if(!["unavailable","unknown","off"].includes(e.state)&&t.use_media_info)switch(null===(i=e.attributes.app_name)||void 0===i?void 0:i.toLowerCase()){case"spotify":return"mdi:spotify";case"google podcasts":return"mdi:google-podcast";case"plex":return"mdi:plex";case"soundcloud":return"mdi:soundcloud";case"youtube":return"mdi:youtube";case"oto music":return"mdi:music-circle";case"netflix":return"mdi:netflix";default:return}return o}(this._config,t),i=function(t,e,i){let o=Ke(i,e,t.name);return!["unavailable","unknown","off"].includes(e.state)&&t.use_media_info&&e.attributes.media_title&&(o=e.attributes.media_title),o}(this._config,t,this.hass),o=ze(this._config),n=w(t,o.icon_type);let r=function(t,e,i){let o=i.formatEntityState(e);return!["unavailable","unknown","off"].includes(e.state)&&t.use_media_info&&Zt(e)||o}(this._config,t,this.hass);if(null!=this.volume&&this._config.show_volume_level){r+=` ⸱ ${this.hass.formatEntityAttributeValue(t,"volume_level",this.volume)}`}const a=f(this.hass),c=(!this._config.collapsible_controls||X(t))&&this._controls.length;return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,e)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,i,r)};
          </mushroom-state-item>
          ${c?ut`
                <div class="actions" ?rtl=${a}>
                  ${this.renderActiveControl(t,o.layout)}
                  ${this.renderOtherControls()}
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i;const o={},s=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(s){const t=l(s);o["--icon-color"]=`rgb(${t})`,o["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!X(t)}
        style=${Nt(o)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon
      ></mushroom-shape-icon>
    `}renderOtherControls(){return ut`
      ${this._controls.filter(t=>t!=this._activeControl).map(t=>ut`
          <mushroom-button @click=${e=>this._onControlTap(t,e)}>
            <ha-icon .icon=${lo[t]}></ha-icon>
          </mushroom-button>
        `)}
    `}renderActiveControl(t,e){var i,o,s,n;const r=null!==(i=null===(o=this._config)||void 0===o?void 0:o.media_controls)&&void 0!==i?i:[],a=null!==(s=null===(n=this._config)||void 0===n?void 0:n.volume_controls)&&void 0!==s?s:[];switch(this._activeControl){case"media_control":return ut`
          <mushroom-media-player-media-control
            .hass=${this.hass}
            .entity=${t}
            .controls=${r}
            .fill=${"horizontal"!==e}
          >
          </mushroom-media-player-media-control>
        `;case"volume_control":{var c;const i={},o=null===(c=this._config)||void 0===c?void 0:c.icon_color;if(o){const t=l(o);i["--slider-color"]=`rgb(${t})`,i["--slider-bg-color"]=`rgba(${t}, 0.2)`}return ut`
          <mushroom-media-player-volume-control
            .hass=${this.hass}
            .entity=${t}
            .controls=${a}
            .fill=${"horizontal"!==e}
            style=${Nt(i)}
            @current-change=${this.onCurrentVolumeChange}
          ></mushroom-media-player-volume-control>
        `}default:return Qt}}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-media-player));
          --shape-color: rgba(var(--rgb-state-media-player), 0.2);
        }
        mushroom-media-player-media-control,
        mushroom-media-player-volume-control {
          flex: 1;
        }
      `]}};y([Xt()],ho.prototype,"_activeControl",void 0),y([Xt()],ho.prototype,"volume",void 0),ho=y([Ot(je)],ho);var uo=class extends re{onChange(t){const e=t.detail.value,i=this.entity.entity_id.split(".")[0];this.hass.callService(i,"set_value",{entity_id:this.entity.entity_id,value:e}).catch(()=>{void 0!==this._pendingState&&this._clearPreview()})}onSliderChange(t){const e=t.detail.value;e!==Number(this.entity.state)&&(this._pendingState=this.entity.state,this._setPreview(e)),this.onChange(t)}onCurrentChange(t){const e=t.detail.value;void 0!==e?(this._pendingState=void 0,this._setPreview(e)):this._clearPreview()}willUpdate(t){super.willUpdate(t),!t.has("entity")||void 0===this._pendingState||this.entity.state===this._pendingState&&p(this.entity)||this._clearPreview()}_setPreview(t){this._currentValue=t,this._dispatchCurrentChange(t)}_clearPreview(){this._pendingState=void 0,this._currentValue=void 0,this._dispatchCurrentChange(void 0)}_dispatchCurrentChange(t){this.dispatchEvent(new CustomEvent("current-change",{detail:{value:t}}))}render(){var t,e;const i=null!==(t=this._currentValue)&&void 0!==t?t:Number(this.entity.state),o=null!==(e=ot(this.entity,this.hass.entities[this.entity.entity_id]))&&void 0!==e?e:nt(this.entity.state);return"buttons"===this.displayMode?ut`
        <mushroom-input-number
          .locale=${this.hass.locale}
          .value=${isNaN(i)?void 0:i}
          .min=${this.entity.attributes.min}
          .max=${this.entity.attributes.max}
          .step=${this.entity.attributes.step}
          .disabled=${!p(this.entity)}
          .formatOptions=${o}
          @change=${this.onChange}
        ></mushroom-input-number>
      `:ut`
      <mushroom-slider
        .value=${isNaN(i)?void 0:i}
        .disabled=${!p(this.entity)}
        .inactive=${!X(this.entity)}
        .showActive=${!0}
        .min=${this.entity.attributes.min}
        .max=${this.entity.attributes.max}
        .step=${this.entity.attributes.step}
        @change=${this.onSliderChange}
        @current-change=${this.onCurrentChange}
      ></mushroom-slider>
    `}static get styles(){return Ce`
      :host {
        --slider-color: rgb(var(--rgb-state-number));
        --slider-outline-color: transparent;
        --slider-bg-color: rgba(var(--rgb-state-number), 0.2);
      }
      mushroom-slider {
        --main-color: var(--slider-color);
        --bg-color: var(--slider-bg-color);
        --main-outline-color: var(--slider-outline-color);
      }
    `}};y([wt({attribute:!1})],uo.prototype,"hass",void 0),y([wt({attribute:!1})],uo.prototype,"entity",void 0),y([wt({attribute:!1})],uo.prototype,"displayMode",void 0),y([Xt()],uo.prototype,"_currentValue",void 0),uo=y([Ot("mushroom-number-value-control")],uo),H({type:C,name:"Mushroom Number Card",description:"Card for number and input number entity"});var mo=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/number-card-editor-BYqB9nRD.js"),le()]),document.createElement(v)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>S.includes(t.split(".")[0]));return{type:`custom:${C}`,entity:e[0]}}get hasControls(){return!0}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}onCurrentValueChange(t){this.value=t.detail.value}render(){var t;if(!this._config||!this.hass||!this._config.entity)return Qt;const e=this._stateObj;if(!e)return this.renderNotFound(this._config);const i=Ke(this.hass,e,this._config.name),o=this._config.icon,n=ze(this._config),r=w(e,n.icon_type);let a=this.hass.formatEntityState(e);void 0!==this.value&&(a=this.hass.formatEntityState(e,this.value.toString()));const c=f(this.hass),h={},u=null===(t=this._config)||void 0===t?void 0:t.icon_color;if(u){const t=l(u);h["--slider-color"]=`rgb(${t})`,h["--slider-bg-color"]=`rgba(${t}, 0.2)`}return ut`
      <ha-card
        class=${pt({"fill-container":n.fill_container})}
      >
        <mushroom-card .appearance=${n} ?rtl=${c}>
          <mushroom-state-item
            ?rtl=${c}
            .appearance=${n}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${r?this.renderPicture(r):this.renderIcon(e,o)}
            ${this.renderBadge(e)}
            ${this.renderStateInfo(e,n,i,a)};
          </mushroom-state-item>
          <div class="actions" ?rtl=${c}>
            <mushroom-number-value-control
              .hass=${this.hass}
              .entity=${e}
              .displayMode=${this._config.display_mode}
              style=${Nt(h)}
              @current-change=${this.onCurrentValueChange}
            ></mushroom-number-value-control>
          </div>
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i;const o=X(t),s={},n=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(n){const t=l(n);s["--icon-color"]=`rgb(${t})`,s["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!o}
        style=${Nt(s)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-number));
          --shape-color: rgba(var(--rgb-state-number), 0.2);
        }
        mushroom-number-value-control {
          flex: 1;
        }
      `]}};function po(t,e){const i=t.state;return"unknown"===i?"var(--rgb-state-person-unknown)":"not_home"===i?"var(--rgb-state-person-not-home)":"home"===i?"var(--rgb-state-person-home)":e.some(t=>i===t.attributes.friendly_name)?"var(--rgb-state-person-zone)":"var(--rgb-state-person-home)"}y([Xt()],mo.prototype,"value",void 0),mo=y([Ot(C)],mo),H({type:P,name:"Mushroom Person Card",description:"Card for person entity"});var go=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/person-card-editor-D9_Da4un.js"),le()]),document.createElement(O)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>N.includes(t.split(".")[0]));return{type:`custom:${P}`,entity:e[0]}}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type),r=f(this.hass);return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${r}>
          <mushroom-state-item
            ?rtl=${r}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e)};
          </mushroom-state-item>
        </mushroom-card>
      </ha-card>
    `}renderStateBadge(t){const e=Object.values(this.hass.states).filter(t=>t.entity_id.startsWith("zone."));return ut`
      <mushroom-badge-icon
        slot="badge"
        .icon=${function(t,e){const i=t.state;if("unknown"===i)return"mdi:help";if("not_home"===i)return"mdi:home-export-outline";if("home"===i)return"mdi:home";const o=e.find(t=>i===t.attributes.friendly_name);return o&&o.attributes.icon?o.attributes.icon:"mdi:home"}(t,e)}
        style=${Nt({"--main-color":`rgb(${po(t,e)})`})}
      ></mushroom-badge-icon>
    `}renderBadge(t){return p(t)?this.renderStateBadge(t):super.renderBadge(t)}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
      `]}};function vo(t){return null!=t.state?t.state:void 0}go=y([Ot(P)],go);var fo=class extends re{_selectChanged(t){const e=t.detail.item.value,i=vo(this.entity);e&&e!==i&&this._setValue(e)}_setValue(t){const e=this.entity.entity_id.split(".")[0];this.hass.callService(e,"select_option",{entity_id:this.entity.entity_id,option:t})}render(){const t=vo(this.entity),e=(i=this.entity,null!==(o=i.attributes.options)&&void 0!==o?o:[]);var i,o;return ut`
      <ha-control-select-menu
        show-arrow
        hide-label
        .hass=${this.hass}
        .value=${null!=t?t:""}
        .options=${e.map(t=>({value:t,label:this.hass.formatEntityState(this.entity,t)}))}
        @wa-select=${this._selectChanged}
      ></ha-control-select-menu>
    `}static get styles(){return Ce`
      :host {
        display: flex;
        height: 100%;
        align-items: center;
      }
      ha-control-select-menu {
        width: 100%;
        --control-select-menu-height: var(--control-height);
        --control-select-menu-border-radius: var(--control-border-radius);
      }
    `}};y([wt()],fo.prototype,"hass",void 0),y([wt({attribute:!1})],fo.prototype,"entity",void 0),fo=y([Ot("mushroom-select-option-control")],fo),H({type:n,name:"Mushroom Select Card",description:"Card for select and input_select entities"});var _o=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/select-card-editor-CM6BryE8.js"),le()]),document.createElement(Kt)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>Ht.includes(t.split(".")[0]));return{type:`custom:${n}`,entity:e[0]}}get hasControls(){return!0}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){var t;if(!this._config||!this.hass||!this._config.entity)return Qt;const e=this._stateObj;if(!e)return this.renderNotFound(this._config);const i=Ke(this.hass,e,this._config.name),o=this._config.icon,n=ze(this._config),r=w(e,n.icon_type),a=f(this.hass),c=null===(t=this._config)||void 0===t?void 0:t.icon_color,h={};if(c){const t=l(c);h["--card-primary-color"]=`rgb(${t})`,h["--mdc-theme-primary"]=`rgb(${t})`}return ut`
      <ha-card
        class=${pt({"fill-container":n.fill_container})}
      >
        <mushroom-card .appearance=${n} ?rtl=${a}>
          <mushroom-state-item
            ?rtl=${a}
            .appearance=${n}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${r?this.renderPicture(r):this.renderIcon(e,o)}
            ${this.renderBadge(e)}
            ${this.renderStateInfo(e,n,i)};
          </mushroom-state-item>
          <div class="actions" ?rtl=${a}>
            <mushroom-select-option-control
              style=${Nt(h)}
              .hass=${this.hass}
              .entity=${e}
            ></mushroom-select-option-control>
          </div>
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i;const o=X(t),s={},n=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(n){const t=l(n);s["--icon-color"]=`rgb(${t})`,s["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!o}
        style=${Nt(s)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        .actions {
          overflow: visible;
          display: block;
        }
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-entity));
          --shape-color: rgba(var(--rgb-state-entity), 0.2);
        }
        mushroom-select-option-control {
          flex: 1;
          --card-primary-color: rgb(var(--rgb-state-entity));
          --mdc-theme-primary: rgb(var(--rgb-state-entity));
        }
      `]}};_o=y([Ot(n)],_o);var yo=new It(1e3);H({type:ke,name:"Mushroom Title Card",description:"Title and subtitle to separate sections"});var bo=["title","subtitle"],$o=class extends L{constructor(...t){super(...t),this._unsubRenderTemplates=/* @__PURE__ */new Map}static async getConfigElement(){return await Promise.all([import("./chunks/title-card-editor-BsBSylAA.js"),le()]),document.createElement(vt)}static async getStubConfig(t){return{type:`custom:${ke}`,title:"Hello, {{ user }} !"}}getCardSize(){return 1}setConfig(t){bo.forEach(e=>{var i;(null===(i=this._config)||void 0===i?void 0:i[e])!==t[e]&&this._tryDisconnectKey(e)}),this._config=_e({title_tap_action:{action:"none"},subtitle_tap_action:{action:"none"}},t)}connectedCallback(){super.connectedCallback(),this._tryConnect()}disconnectedCallback(){if(super.disconnectedCallback(),this._tryDisconnect(),this._config&&this._templateResults){const t=this._computeCacheKey();yo.set(t,this._templateResults)}}_computeCacheKey(){return(0,Ze.default)(this._config)}willUpdate(t){if(super.willUpdate(t),this._config&&!this._templateResults){const t=this._computeCacheKey();yo.has(t)?this._templateResults=yo.get(t):this._templateResults={}}}isTemplate(t){var e;const i=null===(e=this._config)||void 0===e?void 0:e[t];return"string"==typeof i&&i.includes("{")}getValue(t){var e,i;return this.isTemplate(t)?null===(e=this._templateResults)||void 0===e||null===(e=e[t])||void 0===e||null===(e=e.result)||void 0===e?void 0:e.toString():null===(i=this._config)||void 0===i?void 0:i[t]}_handleTitleAction(t){const e={tap_action:this._config.title_tap_action};K(this,this.hass,e,t.detail.action)}_handleSubtitleAction(t){const e={tap_action:this._config.subtitle_tap_action};K(this,this.hass,e,t.detail.action)}render(){if(!this._config||!this.hass)return Qt;const t=this.getValue("title"),e=this.getValue("subtitle");let i="";this._config.alignment&&(i=`align-${this._config.alignment}`);const o=Boolean(this._config.title_tap_action&&"none"!==this._config.title_tap_action.action),n=Boolean(this._config.subtitle_tap_action&&"none"!==this._config.subtitle_tap_action.action),r=f(this.hass);return ut`
      <ha-card class="header ${i}" ?rtl=${r}>
        ${t?ut`
              <div
                role=${D(o?"button":void 0)}
                tabindex=${D(o?"0":void 0)}
                class=${pt({actionable:o})}
                @action=${this._handleTitleAction}
                .actionHandler=${s()}
              >
                <h1 class="title">${t}${this.renderArrow()}</h1>
              </div>
            `:Qt}
        ${e?ut`
              <div
                role=${D(n?"button":void 0)}
                tabindex=${D(n?"0":void 0)}
                class=${pt({actionable:n})}
                @action=${this._handleSubtitleAction}
                .actionHandler=${s()}
              >
                <h2 class="subtitle">${e}${this.renderArrow()}</h2>
              </div>
            `:Qt}
      </ha-card>
    `}renderArrow(){return ut` <ha-icon
      .icon=${f(this.hass)?"mdi:chevron-left":"mdi:chevron-right"}
    ></ha-icon>`}updated(t){super.updated(t),this._config&&this.hass&&this._tryConnect()}async _tryConnect(){var t=this;bo.forEach(e=>{t._tryConnectKey(e)})}async _tryConnectKey(t){var e=this;if(void 0===e._unsubRenderTemplates.get(t)&&e.hass&&e._config&&e.isTemplate(t))try{var i;const o=kt(e.hass.connection,i=>{e._templateResults=_e(_e({},e._templateResults),{},{[t]:i})},{template:null!==(i=e._config[t])&&void 0!==i?i:"",entity_ids:e._config.entity_id,variables:{config:e._config,user:e.hass.user.name},strict:!0});e._unsubRenderTemplates.set(t,o),await o}catch(s){var o;const i={result:null!==(o=e._config[t])&&void 0!==o?o:"",listeners:{all:!1,domains:[],entities:[],time:!1}};e._templateResults=_e(_e({},e._templateResults),{},{[t]:i}),e._unsubRenderTemplates.delete(t)}}async _tryDisconnect(){var t=this;bo.forEach(e=>{t._tryDisconnectKey(e)})}async _tryDisconnectKey(t){const e=this._unsubRenderTemplates.get(t);if(e){this._unsubRenderTemplates.delete(t);try{await(await e)()}catch(i){if("not_found"!==i.code&&"template_error"!==i.code)throw i}}}static get styles(){return[super.styles,Ue,Ce`
        .header {
          display: block;
          padding: var(--title-padding);
          background: none;
          border: none;
          box-shadow: none;
          text-align: var(--card-text-align, inherit);
        }
        .header div * {
          margin: 0;
          white-space: pre-wrap;
        }
        .header div:not(:last-of-type) {
          margin-bottom: var(--title-spacing);
        }
        .actionable {
          cursor: pointer;
        }
        .header ha-icon {
          display: none;
        }
        .actionable ha-icon {
          display: inline-block;
          margin-left: 4px;
          transition: transform 180ms ease-in-out;
        }
        .actionable:hover ha-icon {
          transform: translateX(4px);
        }
        [rtl] .actionable ha-icon {
          margin-left: initial;
          margin-right: 4px;
        }
        [rtl] .actionable:hover ha-icon {
          transform: translateX(-4px);
        }
        .title {
          color: var(--title-color);
          font-size: var(--title-font-size);
          font-weight: var(--title-font-weight);
          line-height: var(--title-line-height);
          letter-spacing: var(--title-letter-spacing);
          --mdc-icon-size: var(--title-font-size);
        }
        .subtitle {
          color: var(--subtitle-color);
          font-size: var(--subtitle-font-size);
          font-weight: var(--subtitle-font-weight);
          line-height: var(--subtitle-line-height);
          letter-spacing: var(--subtitle-letter-spacing);
          --mdc-icon-size: var(--subtitle-font-size);
        }
        .align-start {
          text-align: start;
        }
        .align-end {
          text-align: end;
        }
        .align-center {
          text-align: center;
        }
        .align-justify {
          text-align: justify;
        }
      `]}};y([Xt()],$o.prototype,"_config",void 0),y([Xt()],$o.prototype,"_templateResults",void 0),y([Xt()],$o.prototype,"_unsubRenderTemplates",void 0),$o=y([Ot(ke)],$o);var Co=class extends re{constructor(...t){super(...t),this.fill=!1}_handleInstall(){this.hass.callService("update","install",{entity_id:this.entity.entity_id})}_handleSkip(t){t.stopPropagation(),this.hass.callService("update","skip",{entity_id:this.entity.entity_id})}get installDisabled(){if(!p(this.entity))return!0;const t=this.entity.attributes.latest_version&&this.entity.attributes.skipped_version===this.entity.attributes.latest_version;return!X(this.entity)&&!t||de(this.entity)}get skipDisabled(){return!p(this.entity)||(this.entity.attributes.latest_version&&this.entity.attributes.skipped_version===this.entity.attributes.latest_version||!X(this.entity)||de(this.entity))}render(){const t=f(this.hass);return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}>
        <mushroom-button
          .disabled=${this.skipDisabled}
          @click=${this._handleSkip}
        >
          <ha-icon icon="mdi:cancel"></ha-icon>
        </mushroom-button>
        <mushroom-button
          .disabled=${this.installDisabled}
          @click=${this._handleInstall}
        >
          <ha-icon icon="mdi:cellphone-arrow-down"></ha-icon>
        </mushroom-button>
      </mushroom-button-group>
    `}};y([wt({attribute:!1})],Co.prototype,"hass",void 0),y([wt({attribute:!1})],Co.prototype,"entity",void 0),y([wt({type:Boolean})],Co.prototype,"fill",void 0),Co=y([Ot("mushroom-update-buttons-control")],Co),H({type:lt,name:"Mushroom Update Card",description:"Card for update entity"});var wo=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/update-card-editor-CqXkeS90.js"),le()]),document.createElement(Rt)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>Se.includes(t.split(".")[0]));return{type:`custom:${lt}`,entity:e[0]}}get hasControls(){return!(!this._stateObj||!this._config)&&(Boolean(this._config.show_buttons_control)&&ge(this._stateObj,1))}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){if(!this._config||!this.hass||!this._config.entity)return Qt;const t=this._stateObj;if(!t)return this.renderNotFound(this._config);const e=Ke(this.hass,t,this._config.name),i=this._config.icon,o=ze(this._config),n=w(t,o.icon_type),r=f(this.hass),a=(!this._config.collapsible_controls||X(t))&&this._config.show_buttons_control&&ge(t,1);return ut`
      <ha-card
        class=${pt({"fill-container":o.fill_container})}
      >
        <mushroom-card .appearance=${o} ?rtl=${r}>
          <mushroom-state-item
            ?rtl=${r}
            .appearance=${o}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${n?this.renderPicture(n):this.renderIcon(t,i)}
            ${this.renderBadge(t)}
            ${this.renderStateInfo(t,o,e)};
          </mushroom-state-item>
          ${a?ut`
                <div class="actions" ?rtl=${r}>
                  <mushroom-update-buttons-control
                    .hass=${this.hass}
                    .entity=${t}
                    .fill=${"horizontal"!==o.layout}
                  ></mushroom-update-buttons-control>
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){const i=de(t),o=function(t,e){return e?be.installing:be[t]||"var(--rgb-grey)"}(t.state,i),s={"--icon-color":`rgb(${o})`,"--shape-color":`rgba(${o}, 0.2)`};return ut`
      <mushroom-shape-icon
        slot="icon"
        .disabled=${!p(t)}
        class=${pt({pulse:i})}
        style=${Nt(s)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon>
      </mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-entity));
          --shape-color: rgba(var(--rgb-state-entity), 0.2);
        }
        mushroom-shape-icon.pulse {
          --shape-animation: 1s ease 0s infinite normal none running pulse;
        }
        mushroom-update-buttons-control {
          flex: 1;
        }
      `]}};function xo(t){switch(t.state){case pe:case"on":return!0;default:return!1}}function ko(t){return t.state===Vt}wo=y([Ot(lt)],wo);var To=(t,e,i)=>Eo(t,e,i)&&(!e.isVisible||e.isVisible(t)),Eo=(t,e,i)=>e.isSupported(t)&&i.includes(e.command),So=[{icon:"mdi:power",serviceName:"turn_on",command:"on_off",isSupported:t=>ge(t,1),isVisible:t=>!X(t),isDisabled:()=>!1},{icon:"mdi:power",serviceName:"turn_off",command:"on_off",isSupported:t=>ge(t,2),isVisible:t=>X(t),isDisabled:()=>!1},{icon:"mdi:play",serviceName:"start",command:"start_pause",isSupported:t=>ge(t,ie),isVisible:t=>!xo(t),isDisabled:()=>!1},{icon:"mdi:pause",serviceName:"pause",command:"start_pause",isSupported:t=>ge(t,8192)&&ge(t,4),isVisible:t=>xo(t),isDisabled:()=>!1},{icon:"mdi:play-pause",serviceName:"start_pause",command:"start_pause",isSupported:t=>!ge(t,8192)&&ge(t,4),isDisabled:()=>!1},{icon:"mdi:stop",serviceName:"stop",command:"stop",isSupported:t=>ge(t,8),isDisabled:t=>function(t){switch(t.state){case Jt:case"off":case he:case Vt:return!0;default:return!1}}(t)},{icon:"mdi:target-variant",serviceName:"clean_spot",command:"clean_spot",isSupported:t=>ge(t,mt),isDisabled:()=>!1},{icon:"mdi:map-marker",serviceName:"locate",command:"locate",isSupported:t=>ge(t,512),isDisabled:t=>ko(t)},{icon:"mdi:home-map-marker",serviceName:"return_to_base",command:"return_home",isSupported:t=>ge(t,16),isDisabled:()=>!1}],Ao=class extends re{constructor(...t){super(...t),this.fill=!1}callService(t){t.stopPropagation();const e=t.target.entry;this.hass.callService("vacuum",e.serviceName,{entity_id:this.entity.entity_id})}render(){const t=f(this.hass);return ut`
      <mushroom-button-group .fill=${this.fill} ?rtl=${t}>
        ${So.filter(t=>To(this.entity,t,this.commands)).map(t=>ut`
            <mushroom-button
              .entry=${t}
              .disabled=${!p(this.entity)||t.isDisabled(this.entity)}
              @click=${this.callService}
            >
              <ha-icon .icon=${t.icon}></ha-icon>
            </mushroom-button>
          `)}
      </mushroom-button-group>
    `}};y([wt({attribute:!1})],Ao.prototype,"hass",void 0),y([wt({attribute:!1})],Ao.prototype,"entity",void 0),y([wt({attribute:!1})],Ao.prototype,"commands",void 0),y([wt({type:Boolean})],Ao.prototype,"fill",void 0),Ao=y([Ot("mushroom-vacuum-commands-control")],Ao),H({type:se,name:"Mushroom Vacuum Card",description:"Card for vacuum entity"});var Oo=class extends Fe{static async getConfigElement(){return await Promise.all([import("./chunks/vacuum-card-editor-C6_xOJgq.js"),le()]),document.createElement(St)}static async getStubConfig(t){const e=Object.keys(t.states).filter(t=>Gt.includes(t.split(".")[0]));return{type:`custom:${se}`,entity:e[0]}}get hasControls(){var t,e,i;return!(!this._stateObj||!this._config)&&(e=this._stateObj,i=null!==(t=this._config.commands)&&void 0!==t?t:[],So.some(t=>Eo(e,t,i)))}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}render(){var t,e;if(!this._config||!this.hass||!this._config.entity)return Qt;const i=this._stateObj;if(!i)return this.renderNotFound(this._config);const o=Ke(this.hass,i,this._config.name),n=this._config.icon,r=ze(this._config),a=w(i,r.icon_type),c=f(this.hass),l=null!==(t=null===(e=this._config)||void 0===e?void 0:e.commands)&&void 0!==t?t:[];return ut`
      <ha-card
        class=${pt({"fill-container":r.fill_container})}
      >
        <mushroom-card .appearance=${r} ?rtl=${c}>
          <mushroom-state-item
            ?rtl=${c}
            .appearance=${r}
            @action=${this._handleAction}
            .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
          >
            ${a?this.renderPicture(a):this.renderIcon(i,n)}
            ${this.renderBadge(i)}
            ${this.renderStateInfo(i,r,o)};
          </mushroom-state-item>
          ${((t,e)=>So.some(i=>To(t,i,e)))(i,l)?ut`
                <div class="actions" ?rtl=${c}>
                  <mushroom-vacuum-commands-control
                    .hass=${this.hass}
                    .entity=${i}
                    .commands=${l}
                    .fill=${"horizontal"!==r.layout}
                  >
                  </mushroom-vacuum-commands-control>
                </div>
              `:Qt}
        </mushroom-card>
      </ha-card>
    `}renderIcon(t,e){var i,o,s;const n={},r=null===(i=this._config)||void 0===i?void 0:i.icon_color;if(r){const t=l(r);n["--icon-color"]=`rgb(${t})`,n["--shape-color"]=`rgba(${t}, 0.2)`}return ut`
      <mushroom-shape-icon
        slot="icon"
        class=${pt({returning:ko(t)&&Boolean(null===(o=this._config)||void 0===o?void 0:o.icon_animation),cleaning:xo(t)&&Boolean(null===(s=this._config)||void 0===s?void 0:s.icon_animation)})}
        style=${Nt(n)}
        .disabled=${!X(t)}
      >
        <ha-state-icon
          .hass=${this.hass}
          .stateObj=${t}
          .icon=${e}
        ></ha-state-icon
      ></mushroom-shape-icon>
    `}static get styles(){return[super.styles,Ue,Ce`
        mushroom-state-item {
          cursor: pointer;
        }
        mushroom-shape-icon {
          --icon-color: rgb(var(--rgb-state-vacuum));
          --shape-color: rgba(var(--rgb-state-vacuum), 0.2);
        }
        .cleaning ha-state-icon {
          animation: 5s infinite linear cleaning;
        }
        .cleaning ha-state-icon {
          animation: 2s infinite linear returning;
        }
        mushroom-vacuum-commands-control {
          flex: 1;
        }
      `]}};Oo=y([Ot(se)],Oo);var jo=new It(1e3);!function(t){const e=window;e.customBadges=e.customBadges||[];const i=t.type.replace("-badge","").replace("mushroom-","");e.customBadges.push(_e(_e({},t),{},{preview:!0,documentationURL:`${_t.url}/blob/main/docs/badges/${i}.md`}))}({type:"mushroom-template-badge",name:"Mushroom Template",description:"Build your own badge using templates"});var Ro=["icon","color","label","content","picture"],Po=class extends re{constructor(...t){super(...t),this._unsubRenderTemplates=/* @__PURE__ */new Map}static async getConfigElement(){return await Promise.all([import("./chunks/template-badge-editor-BUbNrVF5.js"),le()]),document.createElement("mushroom-template-badge-editor")}static async getStubConfig(t){return{type:"custom:mushroom-template-badge",content:"Hello",icon:"mdi:mushroom",color:"red"}}connectedCallback(){super.connectedCallback(),this._tryConnect()}disconnectedCallback(){if(super.disconnectedCallback(),this._tryDisconnect(),this._config&&this._templateResults){const t=this._computeCacheKey();jo.set(t,this._templateResults)}}_computeCacheKey(){return(0,Ze.default)(this._config)}willUpdate(t){if(super.willUpdate(t),this._config&&!this._templateResults){const t=this._computeCacheKey();jo.has(t)?this._templateResults=jo.get(t):this._templateResults={}}}updated(t){super.updated(t),this._config&&this.hass&&this._tryConnect()}async _tryConnect(){var t=this;Ro.forEach(e=>{t._tryConnectKey(e)})}async _tryConnectKey(t){var e=this;if(void 0===e._unsubRenderTemplates.get(t)&&e.hass&&e._config&&e.isTemplate(t))try{var i;const o=kt(e.hass.connection,i=>{e._templateResults=_e(_e({},e._templateResults),{},{[t]:i})},{template:null!==(i=e._config[t])&&void 0!==i?i:"",entity_ids:e._config.entity_id,variables:{config:e._config,user:e.hass.user.name,entity:e._config.entity},strict:!0});e._unsubRenderTemplates.set(t,o),await o}catch(s){var o;const i={result:null!==(o=e._config[t])&&void 0!==o?o:"",listeners:{all:!1,domains:[],entities:[],time:!1}};e._templateResults=_e(_e({},e._templateResults),{},{[t]:i}),e._unsubRenderTemplates.delete(t)}}async _tryDisconnect(){var t=this;Ro.forEach(e=>{t._tryDisconnectKey(e)})}async _tryDisconnectKey(t){const e=this._unsubRenderTemplates.get(t);if(e){this._unsubRenderTemplates.delete(t);try{await(await e)()}catch(i){if("not_found"!==i.code&&"template_error"!==i.code)throw i}}}setConfig(t){Ro.forEach(e=>{var i,o;(null===(i=this._config)||void 0===i?void 0:i[e])===t[e]&&(null===(o=this._config)||void 0===o?void 0:o.entity)==t.entity||this._tryDisconnectKey(e)}),this._config=_e({tap_action:{action:"none"}},t)}get hasAction(){var t,e,i,o;return!(null===(t=this._config)||void 0===t?void 0:t.tap_action)||ct(null===(e=this._config)||void 0===e?void 0:e.tap_action)||ct(null===(i=this._config)||void 0===i?void 0:i.hold_action)||ct(null===(o=this._config)||void 0===o?void 0:o.double_tap_action)}render(){if(!this._config||!this.hass)return Qt;const t=this.getValue("icon"),e=this.getValue("color"),i=this.getValue("content"),o=this.getValue("label"),n=this.getValue("picture"),r=!!i,a=!!t||!!n,c={};e&&(c["--badge-color"]=u(e));const l=zt(t);return ut`
      <div
        style=${Nt(c)}
        class="badge ${pt({"no-info":!r,"no-icon":!a})}"
        @action=${this._handleAction}
        .actionHandler=${s({hasHold:ct(this._config.hold_action),hasDoubleClick:ct(this._config.double_tap_action)})}
        role=${D(this.hasAction?"button":void 0)}
        tabindex=${D(this.hasAction?"0":void 0)}
      >
        <ha-ripple .disabled=${!this.hasAction}></ha-ripple>
        ${n?ut`<img src=${n} aria-hidden="true" />`:l||(t?ut`
                  <ha-state-icon
                    .hass=${this.hass}
                    .icon=${t}
                  ></ha-state-icon>
                `:Qt)}
        ${i?ut`
              <span class="info">
                ${o?ut`<span class="label">${o}</span>`:Qt}
                <span class="content">${i}</span>
              </span>
            `:Qt}
      </div>
    `}_handleAction(t){K(this,this.hass,this._config,t.detail.action)}isTemplate(t){var e;const i=null===(e=this._config)||void 0===e?void 0:e[t];return"string"==typeof i&&i.includes("{")}getValue(t){var e,i;return this.isTemplate(t)?null===(e=this._templateResults)||void 0===e||null===(e=e[t])||void 0===e||null===(e=e.result)||void 0===e?void 0:e.toString():null===(i=this._config)||void 0===i?void 0:i[t]}static get styles(){return Ce`
      :host {
        -webkit-tap-highlight-color: transparent;
      }
      .badge {
        position: relative;
        --ha-ripple-color: var(--badge-color);
        --ha-ripple-hover-opacity: 0.04;
        --ha-ripple-pressed-opacity: 0.12;
        transition:
          box-shadow 180ms ease-in-out,
          border-color 180ms ease-in-out;
        display: flex;
        flex-direction: row;
        align-items: center;
        justify-content: center;
        gap: 8px;
        height: var(--ha-badge-size, 36px);
        min-width: var(--ha-badge-size, 36px);
        padding: 0px 8px;
        box-sizing: border-box;
        width: auto;
        border-radius: var(
          --ha-badge-border-radius,
          calc(var(--ha-badge-size, 36px) / 2)
        );
        background: var(
          --ha-card-background,
          var(--card-background-color, white)
        );
        -webkit-backdrop-filter: var(--ha-card-backdrop-filter, none);
        backdrop-filter: var(--ha-card-backdrop-filter, none);
        border-width: var(--ha-card-border-width, 1px);
        box-shadow: var(--ha-card-box-shadow, none);
        border-style: solid;
        border-color: var(
          --ha-card-border-color,
          var(--divider-color, #e0e0e0)
        );
        --mdc-icon-size: 18px;
        text-align: center;
      }
      .badge:focus-visible {
        --shadow-default: var(--ha-card-box-shadow, 0 0 0 0 transparent);
        --shadow-focus: 0 0 0 1px var(--badge-color);
        border-color: var(--badge-color);
        box-shadow: var(--shadow-default), var(--shadow-focus);
      }
      button,
      [role="button"] {
        cursor: pointer;
      }
      button:focus,
      [role="button"]:focus {
        outline: none;
      }
      .info {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        padding-right: 4px;
        padding-inline-end: 4px;
        padding-inline-start: initial;
      }
      .label {
        font-size: 10px;
        font-style: normal;
        font-weight: 500;
        line-height: 10px;
        letter-spacing: 0.1px;
        color: var(--secondary-text-color);
      }
      .content {
        font-size: 12px;
        font-style: normal;
        font-weight: 500;
        line-height: 16px;
        letter-spacing: 0.1px;
        color: var(--primary-text-color);
      }
      svg {
        width: var(--mdc-icon-size);
        height: var(--mdc-icon-size);
        display: flex;
      }
      ha-state-icon {
        color: var(--badge-color);
        line-height: 0;
      }
      img {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        object-fit: cover;
        overflow: hidden;
      }
      .badge.no-info {
        padding: 0;
      }
      .badge:not(.no-icon):not(.no-info) img {
        margin-left: -6px;
        margin-inline-start: -6px;
        margin-inline-end: initial;
      }
      .badge.no-icon .info {
        padding-right: 4px;
        padding-left: 4px;
        padding-inline-end: 4px;
        padding-inline-start: 4px;
      }
      ${W}
    `}};y([wt({attribute:!1})],Po.prototype,"hass",void 0),y([Xt()],Po.prototype,"_config",void 0),y([Xt()],Po.prototype,"_templateResults",void 0),y([Xt()],Po.prototype,"_unsubRenderTemplates",void 0),Po=y([Ot("mushroom-template-badge")],Po),console.info(`%c🍄 Mushroom 🍄 - ${Ee}`,"color: #ef5350; font-weight: 700;");