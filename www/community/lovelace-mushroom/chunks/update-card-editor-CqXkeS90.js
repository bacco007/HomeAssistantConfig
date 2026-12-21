import{Bn as a,E as s,Gn as t,Gt as e,Rn as o,Rt as n,Wn as i,_r as r,d as l,fr as c,g as h,i as m,l as _,lr as u,mr as d,o as g,r as f,rr as p,s as b,u as v,y,zn as $}from"./shared-CAPj7gMA.js";var w=$(s,$(f,g,_),i({show_buttons_control:t(a()),collapsible_controls:t(a())})),x=[{name:"entity",selector:{entity:{domain:y}}},m,{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},...b(),{type:"grid",name:"",schema:[{name:"show_buttons_control",selector:{boolean:{}}},{name:"collapsible_controls",selector:{boolean:{}}}]},...v(["more-info","navigate","url","perform-action","assist","none"])],z=class extends n{constructor(...a){super(...a),this._translations=new l(this,"card.update")}setConfig(a){o(a,w),this._config=a}render(){return this.hass&&this._config?r`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${x}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:d}_valueChanged(a){p(this,"config-changed",{config:a.detail.value})}};e([u()],z.prototype,"_config",void 0),z=e([c(h)],z);export{z as UpdateCardEditor};