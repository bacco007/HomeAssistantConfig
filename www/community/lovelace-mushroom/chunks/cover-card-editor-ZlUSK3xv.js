import{Bn as o,E as s,Gn as a,Gt as t,Kn as e,Rn as n,Rt as i,Wn as r,_r as c,at as l,d as h,fr as _,i as m,l as d,lr as u,mr as g,o as p,r as f,rr as b,s as v,st as w,u as y,zn as $}from"./shared-CAPj7gMA.js";var x=$(s,$(f,p,d),r({icon_color:a(e()),show_buttons_control:a(o()),show_position_control:a(o()),show_tilt_position_control:a(o())})),z=[{name:"entity",selector:{entity:{domain:w}}},m,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...v(),{type:"grid",name:"",schema:[{name:"show_position_control",selector:{boolean:{}}},{name:"show_tilt_position_control",selector:{boolean:{}}},{name:"show_buttons_control",selector:{boolean:{}}}]},...y()],C=class extends i{constructor(...o){super(...o),this._translations=new h(this,"card.cover")}setConfig(o){n(o,x),this._config=o}render(){return this.hass&&this._config?c`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:g}_valueChanged(o){b(this,"config-changed",{config:o.detail.value})}};t([u()],C.prototype,"_config",void 0),C=t([_(l)],C);export{C as CoverCardEditor};