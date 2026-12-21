import{Bn as a,E as s,Gn as e,Gt as o,Kn as t,Ln as n,Rn as l,Rt as r,Wn as i,_r as c,ct as h,d as m,fr as _,i as d,l as u,lr as p,mr as f,o as g,r as v,rr as y,s as b,u as $,ut as w,zn as x}from"./shared-CAPj7gMA.js";var z=x(s,x(v,g,u),i({show_temperature_control:e(a()),hvac_modes:e(n(t())),collapsible_controls:e(a())})),C=[{name:"entity",selector:{entity:{domain:w}}},d,{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},...b(),{type:"grid",name:"",schema:[{name:"hvac_modes",selector:{select:{options:["auto","heat_cool","heat","cool","dry","fan_only","off"],mode:"dropdown",multiple:!0,translation_key:"hvac_modes"}}},{name:"show_temperature_control",selector:{boolean:{}}},{name:"collapsible_controls",selector:{boolean:{}}}]},...$()],L=class extends r{constructor(...a){super(...a),this._translations=new m(this,"card.climate")}setConfig(a){l(a,z),this._config=a}render(){return this.hass&&this._config?c`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${C}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:f}_valueChanged(a){y(this,"config-changed",{config:a.detail.value})}};o([p()],L.prototype,"_config",void 0),L=o([_(h)],L);export{L as ClimateCardEditor};