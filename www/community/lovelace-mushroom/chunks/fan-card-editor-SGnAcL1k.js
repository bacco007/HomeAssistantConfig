import{Bn as o,E as a,Gn as e,Gt as s,Kn as n,Q as t,Rn as c,Rt as i,Wn as l,_r as r,d as h,et as _,fr as m,i as d,l as g,lr as p,mr as u,o as f,r as b,rr as w,s as y,u as v,zn as $}from"./shared-CAPj7gMA.js";var x=$(a,$(b,f,g),l({icon_color:e(n()),icon_animation:e(o()),show_percentage_control:e(o()),show_oscillate_control:e(o()),show_direction_control:e(o()),collapsible_controls:e(o())})),z=[{name:"entity",selector:{entity:{domain:_}}},d,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}},{name:"icon_animation",selector:{boolean:{}}}]},...y(),{type:"grid",name:"",schema:[{name:"show_percentage_control",selector:{boolean:{}}},{name:"show_oscillate_control",selector:{boolean:{}}},{name:"show_direction_control",selector:{boolean:{}}},{name:"collapsible_controls",selector:{boolean:{}}}]},...v()],C=class extends i{constructor(...o){super(...o),this._translations=new h(this,"card.fan")}setConfig(o){c(o,x),this._config=o}render(){return this.hass&&this._config?r`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:u}_valueChanged(o){w(this,"config-changed",{config:o.detail.value})}};s([p()],C.prototype,"_config",void 0),C=s([m(t)],C);export{C as FanCardEditor};