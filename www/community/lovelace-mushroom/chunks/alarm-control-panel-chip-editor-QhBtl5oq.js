import{Dt as t,Ft as a,Gt as s,Nt as e,_r as n,d as o,dr as i,fr as r,i as c,lr as h,mr as l,pr as d,rr as m,u as f}from"./shared-CAPj7gMA.js";var p=[{name:"entity",selector:{entity:{domain:e}}},c,{name:"content_info",selector:{select:{options:a,mode:"dropdown",translation_key:"info"}}},{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},...f(["more-info","navigate","url","perform-action","assist","none"])],g=class extends d{constructor(...t){super(...t),this._translations=new o(this)}setConfig(t){this._config=t}render(){return this.hass&&this._config?n`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${p}
        .computeLabel=${this._translations.computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:l}_valueChanged(t){m(this,"config-changed",{config:t.detail.value})}};s([i({attribute:!1})],g.prototype,"hass",void 0),s([h()],g.prototype,"_config",void 0),g=s([r(t("alarm-control-panel"))],g);