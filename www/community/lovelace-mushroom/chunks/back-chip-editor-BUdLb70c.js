import{Ct as s,Dt as a,Gt as t,_r as e,d as r,dr as o,fr as i,lr as h,mr as n,pr as c,rr as d}from"./shared-CAPj7gMA.js";var l=[{name:"icon",selector:{icon:{placeholder:s}}}],f=class extends c{constructor(...s){super(...s),this._translations=new r(this)}setConfig(s){this._config=s}render(){return this.hass&&this._config?e`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${l}
        .computeLabel=${this._translations.computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:n}_valueChanged(s){d(this,"config-changed",{config:s.detail.value})}};t([o({attribute:!1})],f.prototype,"hass",void 0),t([h()],f.prototype,"_config",void 0),f=t([i(a("back"))],f);