import{Bn as e,E as t,Gn as i,Gt as s,Hn as n,In as o,Kn as a,Kt as c,Ln as r,Rn as h,Rt as l,Un as d,Vn as p,Wn as u,Xt as _,Yt as g,_r as f,a as m,cr as y,d as v,dr as b,dt as C,fr as $,gr as E,hr as k,lr as x,mr as w,n as S,or as M,pr as A,pt as z,qn as I,rr as B,sr as j,t as q,ur as K,vr as G,yt as R,zn as U}from"./shared-CAPj7gMA.js";var V=class extends A{constructor(...e){super(...e),this._guiModeAvailable=!0,this._guiMode=!0,this._translations=new c(this)}render(){const e=this._translations.localize;return f`
      <div class="header">
        <div class="back-title">
          <ha-icon-button
            .label=${this.hass.localize("ui.common.back")}
            @click=${this._goBack}
          >
            <ha-icon icon="mdi:arrow-left"></ha-icon>
          </ha-icon-button>
          <span slot="title"
            >${e("editor.chip.sub_element_editor.title")}</span
          >
        </div>
        <ha-button
          slot="secondaryAction"
          .disabled=${!this._guiModeAvailable}
          @click=${this._toggleMode}
          appearance="plain"
        >
          ${this.hass.localize(this._guiMode?"ui.panel.lovelace.editor.edit_card.show_code_editor":"ui.panel.lovelace.editor.edit_card.show_visual_editor")}
        </ha-button>
      </div>
      ${"chip"===this.config.type?f`
            <mushroom-chip-element-editor
              class="editor"
              .hass=${this.hass}
              .value=${this.config.elementConfig}
              @config-changed=${this._handleConfigChanged}
              @GUImode-changed=${this._handleGUIModeChanged}
            ></mushroom-chip-element-editor>
          `:""}
    `}_goBack(){B(this,"go-back")}_toggleMode(){var e;null===(e=this._editorElement)||void 0===e||e.toggleMode()}_handleGUIModeChanged(e){e.stopPropagation(),this._guiMode=e.detail.guiMode,this._guiModeAvailable=e.detail.guiModeAvailable}_handleConfigChanged(e){this._guiModeAvailable=e.detail.guiModeAvailable}static get styles(){return G`
      .header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      .back-title {
        display: flex;
        align-items: center;
        font-size: 18px;
      }
      ha-icon {
        display: flex;
        align-items: center;
        justify-content: center;
      }
    `}};s([b({attribute:!1})],V.prototype,"config",void 0),s([x()],V.prototype,"_guiModeAvailable",void 0),s([x()],V.prototype,"_guiMode",void 0),s([y(".editor")],V.prototype,"_editorElement",void 0),V=s([$("mushroom-sub-element-editor")],V);var L,P={},D=M(class extends j{constructor(){super(...arguments),this.ot=P}render(e,t){return t()}update(e,[t,i]){if(Array.isArray(t)){if(Array.isArray(this.ot)&&this.ot.length===t.length&&t.every((e,t)=>e===this.ot[t]))return k}else if(this.ot===t)return k;return this.ot=Array.isArray(t)?Array.from(t):t,this.render(t,i)}}),{I:H}=E,N={},T=M(class extends j{constructor(){super(...arguments),this.key=w}render(e,t){return this.key=e,t}update(e,[t,i]){return t!==this.key&&(((e,t=N)=>{e._$AH=t})(e),this.key=t),i}}),O=new Set(["spacer"]),W=class extends l{constructor(...e){super(...e),this._attached=!1,this._renderEmptySortable=!1,this._selectorKey=0,this._translations=new c(this)}connectedCallback(){super.connectedCallback(),this._attached=!0}disconnectedCallback(){super.disconnectedCallback(),this._attached=!1}render(){if(!this.chips||!this.hass)return w;const e=this._translations.localize;return f`
      <h3>
        ${this.label||`${e("editor.chip.chip-picker.chips")} (${this.hass.localize("ui.panel.lovelace.editor.card.config.required")})`}
      </h3>
      <div class="chips">
        ${D([this.chips,this._renderEmptySortable],()=>this._renderEmptySortable?"":this.chips.map((t,i)=>f`
                  <div class="chip">
                    <div class="handle">
                      <ha-icon icon="mdi:drag"></ha-icon>
                    </div>
                    ${f`
                      <div class="special-row">
                        <div>
                          <span> ${this._renderChipLabel(t)}</span>
                          <span class="secondary">
                            ${this._renderChipSecondary(t)}
                          </span>
                        </div>
                      </div>
                    `}
                    ${O.has(t.type)?w:f`
                          <ha-icon-button
                            .label=${e("editor.chip.chip-picker.edit")}
                            class="edit-icon"
                            .index=${i}
                            @click=${this._editChip}
                          >
                            <ha-icon icon="mdi:pencil"></ha-icon>
                          </ha-icon-button>
                        `}
                    <ha-icon-button
                      .label=${e("editor.chip.chip-picker.clear")}
                      class="remove-icon"
                      .index=${i}
                      @click=${this._removeChip}
                    >
                      <ha-icon icon="mdi:close"></ha-icon>
                    </ha-icon-button>
                  </div>
                `))}
      </div>
      ${T(this._selectorKey,f`<ha-selector
          .hass=${this.hass}
          .label=${e("editor.chip.chip-picker.add")}
          .value=${""}
          .selector=${{select:{options:R.map(t=>({value:t,label:e(`editor.chip.chip-picker.types.${t}`)})),mode:"dropdown"}}}
          @value-changed=${this._addChips}
        ></ha-selector>`)}
    `}updated(e){super.updated(e);const t=e.has("_attached"),i=e.has("chips");if(i||t){var s;if(t&&!this._attached)return null===(s=this._sortable)||void 0===s||s.destroy(),void(this._sortable=void 0);this._sortable||!this.chips?i&&this._handleChipsChanged():this._createSortable()}}async _handleChipsChanged(){var e=this;e._renderEmptySortable=!0,await e.updateComplete;const t=e.shadowRoot.querySelector(".chips");for(;t.lastElementChild;)t.removeChild(t.lastElementChild);e._renderEmptySortable=!1}async _createSortable(){var e=this;if(!L){const e=await import("./sortable.core.esm-BXK6Z96U.js");(L=e.Sortable).mount(e.OnSpill),L.mount(e.AutoScroll())}e._sortable=new L(e.shadowRoot.querySelector(".chips"),{animation:150,fallbackClass:"sortable-fallback",handle:".handle",onEnd:async t=>e._chipMoved(t)})}async _addChips(e){var t,i=this;const s=null!==(t=e.detail.value)&&void 0!==t?t:"";if(""===s)return;let n;"conditional"===s&&await z();const o=q(s);n=o&&o.getStubConfig?await o.getStubConfig(i.hass):{type:s};const a=i.chips.concat(n);i._selectorKey++,B(i,"chips-changed",{chips:a})}_chipMoved(e){if(e.oldIndex===e.newIndex)return;const t=this.chips.concat();t.splice(e.newIndex,0,t.splice(e.oldIndex,1)[0]),B(this,"chips-changed",{chips:t})}_removeChip(e){const t=e.currentTarget.index,i=this.chips.concat();i.splice(t,1),B(this,"chips-changed",{chips:i})}_editChip(e){const t=e.currentTarget.index;B(this,"edit-detail-element",{subElementConfig:{index:t,type:"chip",elementConfig:this.chips[t]}})}_renderChipLabel(e){return(0,this._translations.localize)(`editor.chip.chip-picker.types.${e.type}`)}_renderChipSecondary(e){const t=this._translations.localize;var i,s;if("entity"in e&&e.entity)return`${null!==(i=null!==(s=this.getEntityName(e.entity))&&void 0!==s?s:e.entity)&&void 0!==i?i:""}`;if("chip"in e&&e.chip){const i=t(`editor.chip.chip-picker.types.${e.chip.type}`);return this._renderChipSecondary(e.chip)?`${this._renderChipSecondary(e.chip)} (via ${i})`:i}return""}getEntityName(e){if(!this.hass)return;const t=this.hass.states[e];return t?t.attributes.friendly_name:void 0}static get styles(){return[super.styles,g,G`
        .chip {
          display: flex;
          align-items: center;
        }

        ha-icon {
          display: flex;
        }

        ha-select {
          width: 100%;
        }

        .chip .handle {
          padding-right: 8px;
          cursor: move;
        }

        .chip .handle > * {
          pointer-events: none;
        }

        .special-row {
          height: 60px;
          font-size: 16px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          flex-grow: 1;
        }

        .special-row div {
          display: flex;
          flex-direction: column;
        }

        .remove-icon,
        .edit-icon {
          --mdc-icon-button-size: 36px;
          color: var(--secondary-text-color);
        }

        .secondary {
          font-size: 12px;
          color: var(--secondary-text-color);
        }
      `]}};s([b({attribute:!1})],W.prototype,"chips",void 0),s([b()],W.prototype,"label",void 0),s([x()],W.prototype,"_attached",void 0),s([x()],W.prototype,"_renderEmptySortable",void 0),s([x()],W.prototype,"_selectorKey",void 0),W=s([$("mushroom-chips-card-chips-editor")],W);var X=u({type:d("action"),icon:i(a()),icon_color:i(a()),tap_action:i(_),hold_action:i(_),double_tap_action:i(_)}),Y=u({type:d("back"),icon:i(a()),icon_color:i(a())}),F=u({type:d("entity"),entity:i(a()),name:i(S),content_info:i(a()),icon:i(a()),icon_color:i(a()),use_entity_picture:i(e()),tap_action:i(_),hold_action:i(_),double_tap_action:i(_)}),J=u({type:d("menu"),icon:i(a()),icon_color:i(a())}),Q=u({type:d("quickbar"),icon:i(a()),mode:i(n(["command","device","entity"]))}),Z=u({type:d("weather"),entity:i(a()),tap_action:i(_),hold_action:i(_),double_tap_action:i(_),show_temperature:i(e()),show_conditions:i(e())}),ee=u({type:d("conditional"),chip:i(o()),conditions:i(r(o()))}),te=u({type:d("light"),entity:i(a()),name:i(S),content_info:i(a()),icon:i(a()),use_light_color:i(e()),tap_action:i(_),hold_action:i(_),double_tap_action:i(_)}),ie=u({type:d("template"),entity:i(a()),tap_action:i(_),hold_action:i(_),double_tap_action:i(_),content:i(a()),icon:i(a()),icon_color:i(a()),picture:i(a()),entity_id:i(I([a(),r(a())]))}),se=u({type:d("spacer")}),ne=U(t,u({chips:r(p(e=>{if(e&&"object"==typeof e&&"type"in e)switch(e.type){case"action":return X;case"back":return Y;case"entity":return F;case"menu":return J;case"quickbar":return Q;case"weather":return Z;case"conditional":return ee;case"light":return te;case"template":return ie;case"spacer":return se}return u()})),alignment:i(a())})),oe=class extends l{constructor(...e){super(...e),this._translations=new v(this)}setConfig(e){h(e,ne),this._config=e}get _title(){return this._config.title||""}get _theme(){return this._config.theme||""}render(){var e;if(!this.hass||!this._config)return w;if(this._subElementEditorConfig)return f`
        <mushroom-sub-element-editor
          .hass=${this.hass}
          .config=${this._subElementEditorConfig}
          @go-back=${this._goBack}
          @config-changed=${this._handleSubElementChanged}
        >
        </mushroom-sub-element-editor>
      `;const t=this._translations.localize;return f`
      <div class="card-config">
        <ha-selector
          .hass=${this.hass}
          .label="${t("editor.card.chips.data.alignment")} (${this.hass.localize("ui.panel.lovelace.editor.card.config.optional")})"
          .value=${null!==(e=this._config.alignment)&&void 0!==e?e:""}
          .selector=${{select:{options:m,mode:"dropdown",translation_key:"alignment"}}}
          .localizeValue=${this._translations.localizeValue}
          @value-changed=${this._alignmentChanged}
        ></ha-selector>
      </div>
      <mushroom-chips-card-chips-editor
        .hass=${this.hass}
        .chips=${this._config.chips}
        @chips-changed=${this._valueChanged}
        @edit-detail-element=${this._editDetailElement}
      ></mushroom-chips-card-chips-editor>
    `}_alignmentChanged(e){if(e.stopPropagation(),!this._config)return;const t=e.detail.value,i=K({},this._config);t?i.alignment=t:delete i.alignment,B(this,"config-changed",{config:i})}_valueChanged(e){var t,i,s;if(!this._config||!this.hass)return;const n=e.target,o=n.configValue||(null===(t=this._subElementEditorConfig)||void 0===t?void 0:t.type),a=null!==(i=null!==(s=n.checked)&&void 0!==s?s:e.detail.value)&&void 0!==i?i:n.value;if("chip"===o||e.detail&&e.detail.chips){const t=e.detail.chips||this._config.chips.concat();"chip"===o&&(a?t[this._subElementEditorConfig.index]=a:(t.splice(this._subElementEditorConfig.index,1),this._goBack()),this._subElementEditorConfig.elementConfig=a),this._config=K(K({},this._config),{},{chips:t})}else o&&(a?this._config=K(K({},this._config),{},{[o]:a}):(this._config=K({},this._config),delete this._config[o]));B(this,"config-changed",{config:this._config})}_handleSubElementChanged(e){var t;if(e.stopPropagation(),!this._config||!this.hass)return;const i=null===(t=this._subElementEditorConfig)||void 0===t?void 0:t.type,s=e.detail.config;if("chip"===i){const e=this._config.chips.concat();s?e[this._subElementEditorConfig.index]=s:(e.splice(this._subElementEditorConfig.index,1),this._goBack()),this._config=K(K({},this._config),{},{chips:e})}else i&&(""===s?(this._config=K({},this._config),delete this._config[i]):this._config=K(K({},this._config),{},{[i]:s}));this._subElementEditorConfig=K(K({},this._subElementEditorConfig),{},{elementConfig:s}),B(this,"config-changed",{config:this._config})}_editDetailElement(e){this._subElementEditorConfig=e.detail.subElementConfig}_goBack(){this._subElementEditorConfig=void 0}};s([x()],oe.prototype,"_config",void 0),s([x()],oe.prototype,"_subElementEditorConfig",void 0),oe=s([$(C)],oe);export{oe as ChipsCardEditor};