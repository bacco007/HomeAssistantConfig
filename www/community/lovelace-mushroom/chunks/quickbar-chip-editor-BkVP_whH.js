import{Dt as a,Gt as e,_r as s,bt as t,d as o,dr as i,fr as r,lr as n,mr as l,pr as c,rr as h,vt as d}from"./shared-CAPj7gMA.js";var m=[{name:"icon",selector:{icon:{placeholder:d}}},{name:"mode",selector:{select:{options:[{value:t.Entity,label:"Entity"},{value:t.Device,label:"Device"},{value:t.Command,label:"Command"}]}}}],u=class extends c{constructor(...a){super(...a),this._translations=new o(this)}setConfig(a){this._config=a}render(){return this.hass&&this._config?s`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${m}
        .computeLabel=${this._translations.computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:l}_valueChanged(a){h(this,"config-changed",{config:a.detail.value})}};e([i({attribute:!1})],u.prototype,"hass",void 0),e([n()],u.prototype,"_config",void 0),u=e([r(a("quickbar"))],u);