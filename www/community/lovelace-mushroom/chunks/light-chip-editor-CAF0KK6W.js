import{Dt as t,Ft as a,Gt as e,K as s,_r as o,d as i,dr as n,fr as r,i as c,lr as l,mr as h,pr as d,rr as m,u as g}from"./shared-CAPj7gMA.js";var _=[{name:"entity",selector:{entity:{domain:s}}},c,{name:"content_info",selector:{select:{options:a,mode:"dropdown",translation_key:"info"}}},{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"use_light_color",selector:{boolean:{}}}]},...g()],u=class extends d{constructor(...t){super(...t),this._translations=new i(this,"card.light")}setConfig(t){this._config=t}render(){return this.hass&&this._config?o`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${_}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:h}_valueChanged(t){m(this,"config-changed",{config:t.detail.value})}};e([n({attribute:!1})],u.prototype,"hass",void 0),e([l()],u.prototype,"_config",void 0),u=e([r(t("light"))],u);