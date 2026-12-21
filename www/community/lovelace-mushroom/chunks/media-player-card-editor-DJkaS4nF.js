import{B as e,Bn as s,E as o,Gn as a,Gt as t,Hn as n,Kn as l,Ln as i,R as r,Rn as c,Rt as m,Wn as _,_r as u,d as h,fr as d,i as p,l as f,lr as v,mr as g,o as y,r as b,rr as $,s as x,u as w,zn as z}from"./shared-CAPj7gMA.js";var C=["on_off","shuffle","previous","play_pause_stop","next","repeat"],L=["volume_mute","volume_set","volume_buttons"],R=z(o,z(b,y,f),_({icon_color:a(l()),use_media_info:a(s()),show_volume_level:a(s()),volume_controls:a(i(n(L))),media_controls:a(i(n(C))),collapsible_controls:a(s())})),k=[{name:"entity",selector:{entity:{domain:e}}},p,{type:"grid",name:"",schema:[{name:"icon",selector:{icon:{}},context:{icon_entity:"entity"}},{name:"icon_color",selector:{ui_color:{}}}]},...x(),{type:"grid",name:"",schema:[{name:"use_media_info",selector:{boolean:{}}},{name:"show_volume_level",selector:{boolean:{}}}]},{type:"grid",name:"",schema:[{name:"volume_controls",selector:{select:{options:L,mode:"list",multiple:!0,translation_key:"volume_controls"}}},{name:"media_controls",selector:{select:{options:C,mode:"list",multiple:!0,translation_key:"media_controls"}}},{name:"collapsible_controls",selector:{boolean:{}}}]},...w()],B=class extends m{constructor(...e){super(...e),this._translations=new h(this,"card.media-player")}setConfig(e){c(e,R),this._config=e}render(){return this.hass&&this._config?u`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${k}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:g}_valueChanged(e){$(this,"config-changed",{config:e.detail.value})}};t([v()],B.prototype,"_config",void 0),B=t([d(r)],B);export{B as MediaCardEditor};