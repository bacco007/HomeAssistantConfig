import{E as a,Gt as s,Rn as t,Rt as e,U as i,V as n,_r as o,d as r,fr as c,i as h,l,lr as d,mr as u,o as f,r as g,rr as m,s as _,u as p,zn as v}from"./shared-CAPj7gMA.js";var $=v(a,v(g,f,l)),y=[{name:"entity",selector:{entity:{domain:i}}},h,{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},..._(),...p()],x=class extends e{constructor(...a){super(...a),this._translations=new r(this)}setConfig(a){t(a,$),this._config=a}render(){return this.hass&&this._config?o`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${y}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:u}_valueChanged(a){m(this,"config-changed",{config:a.detail.value})}};s([d()],x.prototype,"_config",void 0),x=s([c(n)],x);export{x as LockCardEditor};