import{C as e,Gt as t,Jt as a,Rn as i,S as o,T as n,_r as s,cn as r,d as l,dr as c,fr as h,lr as d,mr as p,mt as u,pr as m,rr as _,ur as f,vr as g,w as y}from"./shared-CAPj7gMA.js";var b=class extends m{constructor(...e){super(...e),this._featureContext=r(e=>({entity_id:e.entity,area_id:e.area})),this._schema=r(e=>[{name:"context",flatten:!0,type:"expandable",icon:"mdi:shape",schema:[{name:"entity",selector:{entity:{}}},{name:"area",selector:{area:{}}}]},{name:"content",flatten:!0,type:"expandable",icon:"mdi:text-short",schema:[{name:"primary",selector:{template:{}}},{name:"secondary",selector:{template:{}}},{name:"color",selector:{template:{}}},{name:"icon",selector:{template:{}}},{name:"picture",selector:{template:{}}}]},{name:"badge",type:"expandable",flatten:!0,icon:"mdi:square-rounded-badge-outline",schema:[{name:"badge_icon",selector:{template:{}}},{name:"badge_text",selector:{template:{}}},{name:"badge_color",selector:{template:{}}}]},{name:"layout",type:"expandable",flatten:!0,icon:"mdi:image-text",schema:[{name:"content_layout",required:!0,selector:{select:{mode:"box",translation_key:"content_layout",options:["horizontal","vertical"].map(e=>({value:e,image:{src:`/static/images/form/tile_content_layout_${e}.svg`,src_dark:`/static/images/form/tile_content_layout_${e}_dark.svg`,flip_rtl:!0}}))}}},{name:"multiline_secondary",selector:{boolean:{}}}]},{name:"interactions",type:"expandable",flatten:!0,icon:"mdi:gesture-tap",schema:[{name:"tap_action",selector:{ui_action:{default_action:e?"more-info":"none"}}},{name:"",type:"divider"},{name:"icon_tap_action",selector:{ui_action:{default_action:e?o(e):"none"}}},{name:"",type:"optional_actions",flatten:!0,schema:["hold_action","icon_hold_action","double_tap_action","icon_double_tap_action"].map(e=>({name:e,selector:{ui_action:{default_action:"none"}}}))}]}]),this._featuresSchema=r((e,t,a)=>[{name:"features_position",required:!0,selector:{select:{mode:"box",translation_key:"features_position",options:["bottom","inline"].map(t=>({value:t,description:a(`features_position.options_description.${t}`),image:{src:`/static/images/form/tile_features_position_${t}.svg`,src_dark:`/static/images/form/tile_features_position_${t}_dark.svg`,flip_rtl:!0},disabled:e&&"inline"===t}))}}},...t?[{name:"features",selector:{ui_card_features:{}},context:{entity_id:"entity",area_id:"area"}}]:[]]),this._translations=new l(this,"card.template"),this._done=()=>{this._legacyConfig=void 0},this._revertToLegacy=()=>{this._legacyConfig&&_(this,"config-changed",{config:this._legacyConfig})}}connectedCallback(){super.connectedCallback(),this.hass&&!this._supportsFeaturesSelector&&u()}get _supportsFeaturesSelector(){return a(this.hass.connection.haVersion,2027,1)}setConfig(t){i(t,y),n(t)?(this._legacyConfig=f({},t),this._legacyConfig.type="custom:mushroom-legacy-template-card"):delete this._legacyConfig,this._config=e(t)}get _computeLabel(){const{computeLabel:e}=this._translations;return t=>"features"===t.name?"":e(t)}render(){var e;if(!this.hass||!this._config)return p;const t=this._schema(this._config.entity),a=this._translations.localize,i=f(f({},this._config),{},{content_layout:this._config.vertical?"vertical":"horizontal"});i.features_position&&!i.vertical||(i.features_position="bottom");const o=this._supportsFeaturesSelector,n=this._featuresSchema("vertical"===i.content_layout,o,this._translations.localizeValue),r=this._featureContext(this._config);return s`
      ${this._legacyConfig?s`
            <ha-alert
              alert-type="info"
              .title=${a("migration.title")}
            >
              <div>
                ${a("migration.description",{link:s`
                    <a
                      href="https://github.com/piitaya/lovelace-mushroom/issues/1771"
                      target="_blank"
                      rel="noreferrer noopener"
                      >${a("migration.post")}</a
                    >
                  `})}
              </div>
              <div class="actions">
                <ha-button
                  appearance="plain"
                  size="small"
                  @click=${this._revertToLegacy}
                >
                  ${a("migration.revert")}
                </ha-button>
                <ha-button size="small" @click=${this._done}>
                  ${a("migration.ok")}
                </ha-button>
              </div>
            </ha-alert>
          `:p}
      <ha-form
        .hass=${this.hass}
        .data=${i}
        .schema=${t}
        .computeLabel=${this._computeLabel}
        .computeHelper=${this._translations.computeHelper}
        .localizeValue=${this._translations.localizeValue}
        @value-changed=${this._valueChanged}
      ></ha-form>
      <ha-expansion-panel outlined>
        <ha-icon slot="leading-icon" icon="mdi:list-box"></ha-icon>
        <h3 slot="header">
          ${this.hass.localize("ui.panel.lovelace.editor.card.generic.features")}
        </h3>
        <div class="content">
          <ha-form
            class="features-form"
            .hass=${this.hass}
            .data=${i}
            .schema=${n}
            .computeLabel=${this._computeLabel}
            .computeHelper=${this._translations.computeHelper}
            .localizeValue=${this._translations.localizeValue}
            @value-changed=${this._valueChanged}
          ></ha-form>
          ${o?p:s`
                <hui-card-features-editor
                  .hass=${this.hass}
                  .context=${r}
                  .features=${null!==(e=this._config.features)&&void 0!==e?e:[]}
                  @features-changed=${this._featuresChanged}
                  @edit-detail-element=${this._editDetailElement}
                ></hui-card-features-editor>
              `}
        </div>
      </ha-expansion-panel>
    `}_featuresChanged(e){if(e.stopPropagation(),!this._config||!this.hass)return;const t=e.detail.features,a=f(f({},this._config),{},{features:t});0===t.length&&delete a.features,_(this,"config-changed",{config:a})}_editDetailElement(e){const t=e.detail.subElementConfig.index,a=this._config.features[t],i=this._featureContext(this._config);_(this,"edit-sub-element",{config:a,saveConfig:e=>this._updateFeature(t,e),context:i,type:"feature"})}_updateFeature(e,t){const a=this._config.features.concat();a[e]=t;const i=f(f({},this._config),{},{features:a});_(this,"config-changed",{config:i})}_valueChanged(e){if(e.stopPropagation(),!this._config||!this.hass)return;const t=e.detail.value,a=f({features:this._config.features},t);a.content_layout&&(a.vertical="vertical"===a.content_layout,delete a.content_layout),a.vertical||delete a.vertical,a.features||delete a.features,_(this,"config-changed",{config:a})}static get styles(){return[g`
        ha-form {
          display: block;
          margin-bottom: 24px;
        }
        .features-form {
          margin-bottom: 8px;
        }
        ha-expansion-panel {
          display: block;
          --expansion-panel-content-padding: 0;
          border-radius: 6px;
          --ha-card-border-radius: 6px;
        }
        ha-expansion-panel .content {
          padding: 12px;
        }
        ha-expansion-panel > *[slot="header"] {
          margin: 0;
          font-size: inherit;
          font-weight: inherit;
        }
        ha-expansion-panel ha-icon {
          color: var(--secondary-text-color);
        }
        ha-alert {
          margin-bottom: 16px;
          display: block;
        }
        ha-alert a {
          color: var(--primary-color);
        }
        ha-alert .actions {
          display: flex;
          width: 100%;
          flex: 1;
          align-items: flex-end;
          flex-direction: row;
          justify-content: flex-end;
          gap: 8px;
          margin-top: 8px;
          border-radius: 8px;
        }
      `]}};t([c({attribute:!1})],b.prototype,"hass",void 0),t([d()],b.prototype,"_config",void 0),t([d()],b.prototype,"_legacyConfig",void 0),b=t([h("mushroom-template-card-editor")],b);export{b as MushroomTemplateCardEditor};