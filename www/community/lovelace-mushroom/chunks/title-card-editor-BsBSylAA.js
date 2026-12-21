import{E as t,Gn as a,Gt as e,Kn as s,Rn as n,Rt as i,Wn as o,Xt as l,_r as r,a as c,b as h,d as _,fr as m,lr as u,mr as p,rr as d,zn as g}from"./shared-CAPj7gMA.js";var f=g(t,o({title:a(s()),subtitle:a(s()),alignment:a(s()),title_tap_action:a(l),subtitle_tap_action:a(l)})),b=["navigate","url","perform-action","none"],v=[{name:"title",selector:{template:{}}},{name:"subtitle",selector:{template:{}}},{name:"alignment",selector:{select:{options:c,mode:"dropdown",translation_key:"alignment"}}},{name:"title_tap_action",selector:{ui_action:{actions:b}}},{name:"subtitle_tap_action",selector:{ui_action:{actions:b}}}],$=class extends i{constructor(...t){super(...t),this._translations=new _(this,"card.title")}setConfig(t){n(t,f),this._config=t}render(){return this.hass&&this._config?r`
      <ha-form
        .hass=${this.hass}
        .data=${this._config}
        .schema=${v}
        .computeLabel=${this._translations.computeLabel}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `:p}_valueChanged(t){d(this,"config-changed",{config:t.detail.value})}};e([u()],$.prototype,"_config",void 0),$=e([m(h)],$);export{$ as TitleCardEditor};