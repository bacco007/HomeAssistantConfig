import{Bn as e,E as a,Gn as t,Gt as s,Kn as o,Ln as n,Rn as r,Rt as l,Wn as i,_r as c,c as m,d as p,fr as d,l as h,lr as _,mr as u,o as g,q as y,qn as f,rr as b,u as v,zn as $}from"./shared-CAPj7gMA.js";var H=$(a,$(g,h),i({entity:t(o()),icon:t(o()),icon_color:t(o()),primary:t(o()),secondary:t(o()),badge_icon:t(o()),badge_color:t(o()),picture:t(o()),multiline_secondary:t(e()),entity_id:t(f([o(),n(o())]))})),z=[{name:"entity",selector:{entity:{}}},{name:"icon",selector:{template:{}}},{name:"icon_color",selector:{template:{}}},{name:"primary",selector:{template:{}}},{name:"secondary",selector:{template:{}}},{name:"badge_icon",selector:{template:{}}},{name:"badge_color",selector:{template:{}}},{name:"picture",selector:{template:{}}},{type:"grid",name:"",schema:[{name:"layout",selector:{select:{options:m,mode:"dropdown",translation_key:"layout"}}},{name:"fill_container",selector:{boolean:{}}},{name:"multiline_secondary",selector:{boolean:{}}}]},...v()],C=class extends l{constructor(...e){super(...e),this._translations=new p(this,"card.legacy-template")}setConfig(e){r(e,H),this._config=e}get _computeHelper(){const{computeHelper:e}=this._translations;return a=>"entity"===a.name?e(a):void 0}render(){return this.hass&&this._config?c`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${z}
        .computeLabel=${this._translations.computeLabel}
        .computeHelper=${this._computeHelper}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:u}_valueChanged(e){b(this,"config-changed",{config:e.detail.value})}};s([_()],C.prototype,"_config",void 0),C=s([d(y)],C);export{C as TemplateCardEditor};