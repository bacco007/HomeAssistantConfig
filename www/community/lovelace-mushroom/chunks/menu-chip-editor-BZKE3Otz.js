import{Dt as s,Gt as a,_r as t,d as e,dr as r,fr as o,lr as i,mr as n,pr as h,rr as c,xt as d}from"./shared-CAPj7gMA.js";var l=[{name:"icon",selector:{icon:{placeholder:d}}}],f=class extends h{constructor(...s){super(...s),this._translations=new e(this)}setConfig(s){this._config=s}render(){return this.hass&&this._config?t`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${l}
        .computeLabel=${this._translations.computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:n}_valueChanged(s){c(this,"config-changed",{config:s.detail.value})}};a([r({attribute:!1})],f.prototype,"hass",void 0),a([i()],f.prototype,"_config",void 0),f=a([o(s("menu"))],f);