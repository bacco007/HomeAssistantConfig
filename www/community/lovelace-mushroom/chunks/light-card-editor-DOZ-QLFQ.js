import{Bn as o,E as s,Gn as e,Gt as a,K as t,Kn as n,Rn as l,Rt as r,W as c,Wn as i,_r as h,d as _,fr as m,i as g,l as d,lr as u,mr as p,o as b,r as f,rr as w,s as y,u as v,zn as $}from"./shared-CAPj7gMA.js";var x=$(s,$(f,b,d),i({icon_color:e(n()),show_brightness_control:e(o()),show_color_temp_control:e(o()),show_color_control:e(o()),collapsible_controls:e(o()),use_light_color:e(o())})),z=[{name:"entity",selector:{entity:{domain:t}}},g,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...y(),{type:"grid",name:"",schema:[{name:"use_light_color",selector:{boolean:{}}},{name:"show_brightness_control",selector:{boolean:{}}},{name:"show_color_temp_control",selector:{boolean:{}}},{name:"show_color_control",selector:{boolean:{}}},{name:"collapsible_controls",selector:{boolean:{}}}]},...v()],C=class extends r{constructor(...o){super(...o),this._translations=new _(this,"card.light")}setConfig(o){l(o,x),this._config=o}render(){return this.hass&&this._config?h`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:p}_valueChanged(o){w(this,"config-changed",{config:o.detail.value})}};a([u()],C.prototype,"_config",void 0),C=a([m(c)],C);export{C as LightCardEditor};