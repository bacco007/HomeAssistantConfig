import{E as a,F as s,Gn as e,Gt as t,Hn as o,Kn as n,L as i,Rn as r,Rt as l,Wn as d,_r as c,d as m,fr as h,i as _,l as u,lr as p,mr as f,o as y,r as g,rr as v,s as $,u as b,ur as x,zn as z}from"./shared-CAPj7gMA.js";var C=["slider","buttons"],L=z(a,z(g,y,u),d({icon_color:e(n()),display_mode:e(o(C))})),w=[{name:"entity",selector:{entity:{domain:i}}},_,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...$(),{name:"display_mode",selector:{select:{options:["default",...C],mode:"dropdown",translation_key:"display_mode"}}},...b()],G=class extends l{constructor(...a){super(...a),this._translations=new m(this,"card.number")}setConfig(a){r(a,L),this._config=a}render(){if(!this.hass||!this._config)return f;const a=x({},this._config);return a.display_mode||(a.display_mode="default"),c`
      <ha-form
        .hass=${this.hass}
        .data=${a}
        .schema=${w}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `}_valueChanged(a){const s=x({},a.detail.value);"default"===s.display_mode&&delete s.display_mode,v(this,"config-changed",{config:s})}};t([p()],G.prototype,"_config",void 0),G=t([h(s)],G);export{G as NumberCardEditor};