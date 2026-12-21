import{E as a,Gn as s,Gt as e,Kn as t,Rn as n,Rt as o,Wn as i,_r as r,d as c,fr as l,i as h,j as m,k as u,l as _,lr as d,mr as f,o as g,r as p,rr as v,s as y,u as $,zn as x}from"./shared-CAPj7gMA.js";var z=x(a,x(p,g,_),i({icon_color:s(t())})),C=[{name:"entity",selector:{entity:{domain:m}}},h,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...y(),...$(["more-info","navigate","url","perform-action","assist","none"])],b=class extends o{constructor(...a){super(...a),this._translations=new c(this)}setConfig(a){n(a,z),this._config=a}render(){return this.hass&&this._config?r`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${C}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:f}_valueChanged(a){v(this,"config-changed",{config:a.detail.value})}};e([d()],b.prototype,"_config",void 0),b=e([l(u)],b);export{b as SelectCardEditor};