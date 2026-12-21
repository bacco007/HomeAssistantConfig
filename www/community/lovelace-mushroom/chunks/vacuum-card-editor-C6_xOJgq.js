import{Bn as a,E as s,Gn as e,Gt as n,Kn as o,Ln as t,Rn as i,Rt as c,Wn as r,_r as l,d as m,f as h,fr as _,i as d,l as u,lr as f,m as p,mr as g,o as v,r as y,rr as $,s as b,u as x,zn as z}from"./shared-CAPj7gMA.js";var C=z(s,z(y,v,u),r({icon_color:e(o()),icon_animation:e(a()),commands:e(t(o()))})),L=[{name:"entity",selector:{entity:{domain:p}}},d,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}},{name:"icon_animation",selector:{boolean:{}}}]},...b(),{name:"commands",selector:{select:{mode:"list",multiple:!0,options:["on_off","start_pause","stop","locate","clean_spot","return_home"],translation_key:"commands"}}},...x()],G=class extends c{constructor(...a){super(...a),this._translations=new m(this,"card.vacuum")}setConfig(a){i(a,C),this._config=a}render(){return this.hass&&this._config?l`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${L}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:g}_valueChanged(a){$(this,"config-changed",{config:a.detail.value})}};n([f()],G.prototype,"_config",void 0),G=n([_(h)],G);export{G as VacuumCardEditor};