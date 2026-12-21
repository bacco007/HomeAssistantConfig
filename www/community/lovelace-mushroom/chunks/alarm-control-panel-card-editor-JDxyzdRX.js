import{E as a,Gn as s,Gt as t,Ln as e,Nt as n,Rn as o,Rt as i,Wn as r,_r as l,d as c,fr as h,i as m,jt as d,l as _,lr as u,mr as f,o as g,r as p,rr as v,s as y,u as $,zn as b}from"./shared-CAPj7gMA.js";var x=b(a,b(p,g,_),r({states:s(e())})),z=[{name:"entity",selector:{entity:{domain:n}}},m,{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},...y(),{name:"states",selector:{select:{mode:"list",multiple:!0,options:["armed_home","armed_away","armed_night","armed_vacation","armed_custom_bypass"],translation_key:"states"}}},...$(["more-info","navigate","url","perform-action","assist","none"])],C=class extends i{constructor(...a){super(...a),this._translations=new c(this,"card.alarm-control-panel")}setConfig(a){o(a,x),this._config=a}render(){return this.hass&&this._config?l`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:f}_valueChanged(a){v(this,"config-changed",{config:a.detail.value})}};t([u()],C.prototype,"_config",void 0),C=t([h(d)],C);export{C as SwitchCardEditor};