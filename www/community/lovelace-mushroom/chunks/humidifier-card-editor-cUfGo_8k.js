import{Bn as a,E as s,Gn as e,Gt as o,Kn as t,Rn as n,Rt as i,Wn as r,Y as c,Z as l,_r as h,d as _,fr as m,i as d,l as u,lr as g,mr as f,o as p,r as y,rr as b,s as v,u as $,zn as w}from"./shared-CAPj7gMA.js";var x=w(s,w(y,p,u),r({icon_color:e(t()),show_target_humidity_control:e(a()),collapsible_controls:e(a())})),z=[{name:"entity",selector:{entity:{domain:l}}},d,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...v(),{type:"grid",name:"",schema:[{name:"show_target_humidity_control",selector:{boolean:{}}},{name:"collapsible_controls",selector:{boolean:{}}}]},...$()],C=class extends i{constructor(...a){super(...a),this._translations=new _(this,"card.humidifier")}setConfig(a){n(a,x),this._config=a}render(){return this.hass&&this._config?h`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:f}_valueChanged(a){b(this,"config-changed",{config:a.detail.value})}};o([g()],C.prototype,"_config",void 0),C=o([m(c)],C);export{C as HumidifierCardEditor};