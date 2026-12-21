import{Dt as t,Ft as e,Gt as a,_r as s,d as o,dr as n,fr as i,i as r,lr as c,mr as l,pr as h,rr as d,u as _}from"./shared-CAPj7gMA.js";var m=[{name:"entity",selector:{entity:{}}},r,{name:"content_info",selector:{select:{options:e,mode:"dropdown",translation_key:"info"}}},{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},{name:"use_entity_picture",selector:{boolean:{}}},..._()],u=class extends h{constructor(...t){super(...t),this._translations=new o(this)}setConfig(t){this._config=t}render(){return this.hass&&this._config?s`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${m}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:l}_valueChanged(t){d(this,"config-changed",{config:t.detail.value})}};a([n({attribute:!1})],u.prototype,"hass",void 0),a([c()],u.prototype,"_config",void 0),u=a([i(t("entity"))],u);