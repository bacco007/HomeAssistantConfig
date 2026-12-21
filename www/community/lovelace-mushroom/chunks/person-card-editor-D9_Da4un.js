import{E as a,Gt as s,M as t,P as e,Rn as n,Rt as i,_r as o,d as r,fr as c,i as h,l,lr as f,mr as m,o as u,r as d,rr as g,s as _,u as p,zn as v}from"./shared-CAPj7gMA.js";var $=v(a,v(d,u,l)),y=[{name:"entity",selector:{entity:{domain:e}}},h,{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},..._(),...p(["more-info","navigate","url","perform-action","assist","none"])],x=class extends i{constructor(...a){super(...a),this._translations=new r(this)}setConfig(a){n(a,$),this._config=a}render(){return this.hass&&this._config?o`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${y}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:m}_valueChanged(a){g(this,"config-changed",{config:a.detail.value})}};s([f()],x.prototype,"_config",void 0),x=s([c(t)],x);export{x as SwitchCardEditor};