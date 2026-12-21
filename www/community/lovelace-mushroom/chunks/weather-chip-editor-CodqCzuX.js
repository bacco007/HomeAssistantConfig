import{Dt as a,Gt as e,_r as s,d as t,dr as o,fr as r,lr as n,mr as i,pr as h,rr as c,u as d}from"./shared-CAPj7gMA.js";var l=[{name:"entity",selector:{entity:{domain:["weather"]}}},{type:"grid",name:"",schema:[{name:"show_conditions",selector:{boolean:{}}},{name:"show_temperature",selector:{boolean:{}}}]},...d(["more-info","navigate","url","perform-action","assist","none"])],m=class extends h{constructor(...a){super(...a),this._translations=new t(this,"card.weather")}setConfig(a){this._config=a}render(){return this.hass&&this._config?s`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${l}
        .computeLabel=${this._translations.computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:i}_valueChanged(a){c(this,"config-changed",{config:a.detail.value})}};e([o({attribute:!1})],m.prototype,"hass",void 0),e([n()],m.prototype,"_config",void 0),m=e([r(a("weather"))],m);