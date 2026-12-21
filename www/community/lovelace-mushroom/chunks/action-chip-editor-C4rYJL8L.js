import{Dt as a,Gt as s,St as t,_r as e,d as o,dr as r,fr as i,lr as n,mr as c,pr as h,rr as l,u as d}from"./shared-CAPj7gMA.js";var g=[{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{placeholder:t}}},{name:"icon_color",selector:{ui_color:{}}}]},...d(["navigate","url","perform-action","assist","none"])],m=class extends h{constructor(...a){super(...a),this._translations=new o(this)}setConfig(a){this._config=a}render(){return this.hass&&this._config?e`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${g}
        .computeLabel=${this._translations.computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:c}_valueChanged(a){l(this,"config-changed",{config:a.detail.value})}};s([r({attribute:!1})],m.prototype,"hass",void 0),s([n()],m.prototype,"_config",void 0),m=s([i(a("action"))],m);