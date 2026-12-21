import{Gn as e,Gt as t,In as a,Kn as n,Ln as s,Rn as o,Wn as i,_r as c,d as r,dr as l,fr as m,l as p,lr as h,mr as d,pr as u,qn as _,rr as f,zn as g}from"./shared-CAPj7gMA.js";var b=g(i({type:n(),visibility:a()}),p,i({entity:e(n()),area:e(n()),icon:e(n()),color:e(n()),label:e(n()),content:e(n()),picture:e(n()),entity_id:e(_([n(),s(n())]))})),y=[{name:"context",flatten:!0,type:"expandable",icon:"mdi:shape",schema:[{name:"entity",selector:{entity:{}}},{name:"area",selector:{area:{}}}]},{name:"content",flatten:!0,type:"expandable",icon:"mdi:text-short",schema:[{name:"label",selector:{template:{}}},{name:"content",selector:{template:{}}},{name:"color",selector:{template:{}}},{name:"icon",selector:{template:{}}},{name:"picture",selector:{template:{}}}]},{name:"interactions",type:"expandable",flatten:!0,icon:"mdi:gesture-tap",schema:[{name:"tap_action",selector:{ui_action:{default_action:"none"}}},{name:"",type:"optional_actions",flatten:!0,schema:["hold_action","double_tap_action"].map(e=>({name:e,selector:{ui_action:{default_action:"none"}}}))}]}],v=class extends u{constructor(...e){super(...e),this._translations=new r(this,"badge.template")}setConfig(e){o(e,b),this._config=e}render(){return this.hass&&this._config?c`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${y}
        .computeLabel=${this._translations.computeLabel}
        .computeHelper=${this._translations.computeHelper}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:d}_valueChanged(e){f(this,"config-changed",{config:e.detail.value})}};t([l({attribute:!1})],v.prototype,"hass",void 0),t([h()],v.prototype,"_config",void 0),v=t([m("mushroom-template-badge-editor")],v);export{v as MushroomTemplateBadgeEditor};