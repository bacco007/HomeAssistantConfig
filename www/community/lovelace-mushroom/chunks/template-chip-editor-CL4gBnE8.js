import{Dt as e,Gt as t,_r as a,d as s,dr as r,fr as o,lr as n,mr as i,pr as c,rr as l,u as h}from"./shared-CAPj7gMA.js";var m=[{name:"entity",selector:{entity:{}}},{name:"icon",selector:{template:{}}},{name:"icon_color",selector:{template:{}}},{name:"picture",selector:{template:{}}},{name:"content",selector:{template:{}}},...h()],p=class extends c{constructor(...e){super(...e),this._translations=new s(this,"card.template")}setConfig(e){this._config=e}get _computeLabel(){const{computeLabel:e,computeHelper:t}=this._translations;return a=>{const s=e(a);return"entity"===a.name?`${s} (${t(a)})`:s}}render(){return this.hass&&this._config?a`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${m}
        .computeLabel=${this._computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:i}_valueChanged(e){l(this,"config-changed",{config:e.detail.value})}};t([r({attribute:!1})],p.prototype,"hass",void 0),t([n()],p.prototype,"_config",void 0),p=t([o(e("template"))],p);