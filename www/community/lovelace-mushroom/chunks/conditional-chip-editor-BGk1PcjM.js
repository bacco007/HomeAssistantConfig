import{Dt as i,Gt as t,Jt as a,Kt as o,_r as e,cr as s,dr as d,fr as n,lr as c,mr as h,pr as r,rr as l,t as g,ur as p,vr as _,yt as u}from"./shared-CAPj7gMA.js";var v={ui_condition:{}},f=class extends r{constructor(...i){super(...i),this._GUImode=!0,this._guiModeAvailable=!0,this._cardTab=!1,this._translations=new o(this)}setConfig(i){this._config=i}focusYamlEditor(){var i;null===(i=this._cardEditorEl)||void 0===i||i.focusYamlEditor()}render(){var i;if(!this.hass||!this._config)return h;const t=this._translations.localize;return e`
      <ha-tab-group @wa-tab-show=${this._selectTab}>
        <ha-tab-group-tab
          slot="nav"
          panel="conditions"
          .active=${!this._cardTab}
        >
          ${this.hass.localize("ui.panel.lovelace.editor.card.conditional.conditions")}
        </ha-tab-group-tab>
        <ha-tab-group-tab slot="nav" panel="chip" .active=${this._cardTab}>
          ${t("editor.chip.conditional.chip")}
        </ha-tab-group-tab>
      </ha-tab-group>
      ${this._cardTab?e`
            <div class="card">
              ${void 0!==(null===(i=this._config.chip)||void 0===i?void 0:i.type)?e`
                    <div class="card-options">
                      <ha-button
                        @click=${this._toggleMode}
                        .disabled=${!this._guiModeAvailable}
                        class="gui-mode-button"
                        appearance="plain"
                      >
                        ${this.hass.localize(!this._cardEditorEl||this._GUImode?"ui.panel.lovelace.editor.edit_card.show_code_editor":"ui.panel.lovelace.editor.edit_card.show_visual_editor")}
                      </ha-button>
                      <ha-button @click=${this._handleReplaceChip}
                        >${this.hass.localize("ui.panel.lovelace.editor.card.conditional.change_type")}</ha-button
                      >
                    </div>
                    <mushroom-chip-element-editor
                      class="editor"
                      .hass=${this.hass}
                      .value=${this._config.chip}
                      @config-changed=${this._handleChipChanged}
                      @GUImode-changed=${this._handleGUIModeChanged}
                    ></mushroom-chip-element-editor>
                  `:e`<ha-selector
                    .hass=${this.hass}
                    .label=${t("editor.chip.chip-picker.select")}
                    .value=${""}
                    .selector=${{select:{options:u.map(i=>({value:i,label:t(`editor.chip.chip-picker.types.${i}`)})),mode:"dropdown"}}}
                    @value-changed=${this._handleChipPicked}
                  ></ha-selector>`}
            </div>
          `:a(this.hass.connection.haVersion,2027,1)?e`
              <ha-selector
                .hass=${this.hass}
                .selector=${v}
                .value=${this._config.conditions}
                @value-changed=${this._conditionChanged}
              ></ha-selector>
            `:e`
              <ha-card-conditions-editor
                .hass=${this.hass}
                .conditions=${this._config.conditions}
                @value-changed=${this._conditionChanged}
              ></ha-card-conditions-editor>
            `}
    `}_selectTab(i){this._cardTab="chip"===i.detail.name}_toggleMode(){var i;null===(i=this._cardEditorEl)||void 0===i||i.toggleMode()}_setMode(i){this._GUImode=i,this._cardEditorEl&&(this._cardEditorEl.GUImode=i)}_handleGUIModeChanged(i){i.stopPropagation(),this._GUImode=i.detail.guiMode,this._guiModeAvailable=i.detail.guiModeAvailable}async _handleChipPicked(i){var t,a=this;const o=null!==(t=i.detail.value)&&void 0!==t?t:"";if(""===o)return;let e;const s=g(o);e=s&&s.getStubConfig?await s.getStubConfig(a.hass):{type:o},i.target.value="",i.stopPropagation(),a._config&&(a._setMode(!0),a._guiModeAvailable=!0,a._config=p(p({},a._config),{},{chip:e}),l(a,"config-changed",{config:a._config}))}_handleChipChanged(i){i.stopPropagation(),this._config&&(this._config=p(p({},this._config),{},{chip:i.detail.config}),this._guiModeAvailable=i.detail.guiModeAvailable,l(this,"config-changed",{config:this._config}))}_handleReplaceChip(){this._config&&(this._config=p(p({},this._config),{},{chip:void 0}),l(this,"config-changed",{config:this._config}))}_conditionChanged(i){if(i.stopPropagation(),!this._config)return;const t=i.detail.value;this._config=p(p({},this._config),{},{conditions:t}),l(this,"config-changed",{config:this._config})}static get styles(){return _`
      ha-tab-group-tab {
        flex: 1;
      }
      ha-tab-group-tab::part(base) {
        width: 100%;
        justify-content: center;
      }
      .card {
        margin-top: 8px;
        border: 1px solid var(--divider-color);
        padding: 12px;
      }
      .card ha-select {
        width: 100%;
        margin-top: 0px;
      }
      @media (max-width: 450px) {
        .card {
          margin: 8px -12px 0;
        }
      }
      .card .card-options {
        display: flex;
        justify-content: flex-end;
        width: 100%;
      }
      .gui-mode-button {
        margin-right: auto;
      }
    `}};t([d({attribute:!1})],f.prototype,"hass",void 0),t([d({attribute:!1})],f.prototype,"lovelace",void 0),t([c()],f.prototype,"_config",void 0),t([c()],f.prototype,"_GUImode",void 0),t([c()],f.prototype,"_guiModeAvailable",void 0),t([c()],f.prototype,"_cardTab",void 0),t([s("mushroom-chip-element-editor")],f.prototype,"_cardEditorEl",void 0),f=t([n(i("conditional"))],f);