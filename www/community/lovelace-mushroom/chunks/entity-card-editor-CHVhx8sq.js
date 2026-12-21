import{E as a,Gn as s,Gt as t,Kn as e,Rn as n,Rt as o,Wn as i,_r as r,d as c,fr as l,i as h,l as _,lr as m,mr as u,o as d,r as g,rr as f,s as p,tt as v,u as y,zn as $}from"./shared-CAPj7gMA.js";var x=$(a,$(g,d,_),i({icon_color:s(e())})),z=[{name:"entity",selector:{entity:{}}},h,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...p(),...y()],C=class extends o{constructor(...a){super(...a),this._translations=new c(this)}setConfig(a){n(a,x),this._config=a}render(){return this.hass&&this._config?r`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:u}_valueChanged(a){f(this,"config-changed",{config:a.detail.value})}};t([m()],C.prototype,"_config",void 0),C=t([l(v)],C);export{C as EntityCardEditor};