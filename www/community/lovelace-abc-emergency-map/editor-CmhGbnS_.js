import{i as e,N as t,a as i,b as o,A as s,f as a,c as r,v as n,d as l,e as c,g as d,_ as p,n as g,r as h,t as u}from"./abc-emergency-map-card-C6f1hj6r.js";const v=[{value:"none",label:"No basemap (default)"},{value:"osm",label:"OpenStreetMap (explicit; usage policy applies)"},{value:"cartodb",label:"CartoDB"},{value:"mapbox",label:"Mapbox (requires API key)"},{value:"homeassistant",label:"Home Assistant (experimental)"},{value:"custom",label:"Custom URL"}],_=[{value:"auto",label:"Auto (from Home Assistant)"},{value:"light",label:"Always Light"},{value:"dark",label:"Always Dark"}],m=[{value:"australian",label:"Australian Warning System (Default)"},{value:"us_nws",label:"US National Weather Service"},{value:"eu_meteo",label:"European Meteorological"},{value:"high_contrast",label:"High Contrast (Accessibility)"},{value:"custom",label:"Custom Colors"}],f=[{level:"extreme",label:"Emergency Warning"},{level:"severe",label:"Watch and Act"},{level:"moderate",label:"Advice"},{level:"minor",label:"Information"}];let b=class extends e{constructor(){super(...arguments),this._nativeSourceSubscription=new t}static{this.styles=i`
    .editor-container {
      padding: 16px;
    }

    .section {
      margin-bottom: 24px;
    }

    .section-title {
      font-weight: 500;
      margin-bottom: 12px;
      color: var(--primary-text-color);
      border-bottom: 1px solid var(--divider-color);
      padding-bottom: 8px;
    }

    .form-row {
      margin-bottom: 16px;
    }

    .form-row-inline {
      display: flex;
      gap: 16px;
      margin-bottom: 16px;
    }

    .form-row-inline > * {
      flex: 1;
    }

    ha-textfield,
    ha-select {
      width: 100%;
    }

    .native-control {
      box-sizing: border-box;
      width: 100%;
      min-height: 40px;
      padding: 8px 12px;
      border: 1px solid var(--outline-color, #777);
      border-radius: 4px;
      color: var(--primary-text-color);
      background: var(--card-background-color, #fff);
      font: inherit;
    }

    .native-control:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: 2px;
    }

    .native-control-label {
      display: block;
      margin-bottom: 6px;
      color: var(--primary-text-color);
      font-size: 14px;
    }

    .native-control-help {
      margin-top: 4px;
      color: var(--secondary-text-color);
      font-size: 12px;
    }

    ha-entity-picker {
      width: 100%;
    }

    .source-options {
      display: grid;
      gap: 8px;
    }

    .source-option {
      display: flex;
      align-items: center;
      gap: 10px;
      min-height: 40px;
      color: var(--primary-text-color);
    }

    .toggle-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 8px 0;
    }

    .toggle-label {
      font-size: 14px;
    }

    .toggle-description {
      font-size: 12px;
      color: var(--secondary-text-color);
    }

    .slider-row {
      margin-bottom: 16px;
    }

    .slider-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }

    .slider-label {
      font-size: 14px;
    }

    .slider-value {
      font-size: 14px;
      font-weight: 500;
      color: var(--primary-color);
    }

    ha-slider {
      width: 100%;
    }

    .source-help {
      padding: 12px;
      background: var(--card-background-color, #f5f5f5);
      border-radius: 4px;
      margin-top: 8px;
    }

    .help-text {
      font-size: 12px;
      color: var(--secondary-text-color);
      margin-bottom: 8px;
    }

    .help-list {
      margin: 0;
      padding-left: 20px;
      font-size: 12px;
      color: var(--secondary-text-color);
    }

    .help-list li {
      margin-bottom: 4px;
    }

    .help-list code {
      background: var(--code-background-color, rgba(0,0,0,0.1));
      padding: 2px 4px;
      border-radius: 2px;
      font-family: monospace;
      font-size: 11px;
    }

    .color-row {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;
    }

    .color-swatch {
      width: 32px;
      height: 32px;
      border-radius: 4px;
      border: 1px solid var(--divider-color);
      flex-shrink: 0;
    }

    .color-label {
      flex: 1;
      font-size: 14px;
    }

    .color-input {
      width: 80px;
      padding: 4px 8px;
      border: 1px solid var(--divider-color);
      border-radius: 4px;
      font-family: monospace;
      font-size: 12px;
      background: var(--card-background-color);
      color: var(--primary-text-color);
    }

    .color-input:focus {
      outline: none;
      border-color: var(--primary-color);
    }

    .color-picker-wrapper {
      position: relative;
    }

    .color-picker {
      width: 32px;
      height: 32px;
      padding: 0;
      border: none;
      border-radius: 4px;
      cursor: pointer;
    }

    .color-preview-row {
      display: flex;
      gap: 8px;
      margin-top: 12px;
      padding: 8px;
      background: var(--card-background-color);
      border-radius: 4px;
    }

    .color-preview-swatch {
      flex: 1;
      height: 24px;
      border-radius: 4px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 10px;
      font-weight: 500;
    }

    .config-warning {
      padding: 12px;
      margin: 8px 0;
      border-radius: 4px;
      font-size: 13px;
    }

    .config-warning.severity-warning {
      background-color: rgba(255, 152, 0, 0.1);
      border-left: 4px solid #ff9800;
    }

    .config-warning.severity-info {
      background-color: rgba(33, 150, 243, 0.1);
      border-left: 4px solid #2196f3;
    }

    .config-warning-message {
      color: var(--primary-text-color);
      margin-bottom: 4px;
    }

    .config-warning-suggestion {
      color: var(--secondary-text-color);
      font-size: 12px;
    }

    .input-header {
      margin-bottom: 8px;
    }

    .input-label {
      font-size: 14px;
    }

    .input-with-unit {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .input-with-unit ha-textfield {
      flex: 1;
    }

    .unit-label {
      font-size: 14px;
      color: var(--secondary-text-color);
      min-width: 50px;
    }
  `}setConfig(e){this._config=e}disconnectedCallback(){super.disconnectedCallback(),this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0}connectedCallback(){super.connectedCallback(),this._ensureNativeSourceSubscription()}render(){return this.hass&&this._config?o`
      <div class="editor-container">
        <!-- Basic Settings -->
        <div class="section">
          <div class="section-title">Basic Settings</div>

          <div class="form-row">
            <ha-textfield
              label="Title"
              .value=${this._config.title||""}
              @input=${this._valueChanged}
              .configKey=${"title"}
            ></ha-textfield>
          </div>

          <div class="form-row">
            <ha-entity-picker
              .hass=${this.hass}
              .value=${this._config.entity||""}
              .label=${"Primary Entity (optional)"}
              .includeDomains=${["person","device_tracker","geo_location"]}
              @value-changed=${this._entityChanged}
              allow-custom-entity
            ></ha-entity-picker>
          </div>
        </div>

        <!-- Map Settings -->
        <div class="section">
          <div class="section-title">Map Settings</div>

          ${this._renderSlider("Default Zoom","default_zoom",this._config.default_zoom??10,1,20)}

          <div class="form-row">
            <label class="native-control-label" for="tile-provider">Tile Provider</label>
            <select id="tile-provider" class="native-control" aria-describedby="tile-provider-help"
              @change=${this._tileProviderChanged}>
              ${v.map(e=>o`<option value=${e.value} ?selected=${(this._config?.tile_provider||"none")===e.value}>${"osm"===e.value?"OpenStreetMap":"homeassistant"===e.value&&a(this.hass?.locale)?"Home Assistant (expérimental)":e.label}</option>`)}
            </select>
            <div class="native-control-help" id="tile-provider-help">Select a basemap explicitly. OpenStreetMap use is subject to its usage policy.</div>
            ${"homeassistant"===this._config.tile_provider?o`<div class="native-control-help">${a(this.hass?.locale)?"Expérimental : utilise une API interne de Home Assistant (2026.9 ou version ultérieure). Les tuiles restent claires en mode sombre. Si elles ne sont pas disponibles, seuls les incidents sont affichés.":"Experimental: uses an internal Home Assistant API (2026.9 or later). Tiles stay light in dark mode. Incidents remain visible if tiles are unavailable."}</div>`:s}
          </div>

          ${"mapbox"===this._config.tile_provider?o`
                <div class="form-row">
                  <ha-textfield
                    label="Mapbox API Key"
                    .value=${this._config.api_key||""}
                    @input=${this._valueChanged}
                    .configKey=${"api_key"}
                    type="password"
                  ></ha-textfield>
                </div>
              `:s}

          ${"custom"===this._config.tile_provider?o`
                <div class="form-row">
                  <ha-textfield
                    label="Custom Tile URL"
                    .value=${this._config.tile_url||""}
                    @input=${this._valueChanged}
                    .configKey=${"tile_url"}
                    placeholder="https://{s}.tile.example.com/{z}/{x}/{y}.png"
                  ></ha-textfield>
                </div>
              `:s}

          <div class="form-row">
            <ha-select
              label="Theme Mode"
              .value=${this._normalizeDarkMode(this._config.dark_mode)}
              @selected=${this._darkModeChanged}
              @closed=${e=>e.stopPropagation()}
            >
              ${_.map(e=>o`
                  <mwc-list-item .value=${e.value}>
                    ${e.label}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${this._renderToggle("Auto-fit Bounds","Automatically zoom to show all entities","auto_fit",this._config.auto_fit??!0)}
        </div>

        <!-- Display Options -->
        <div class="section">
          <div class="section-title">Display Options</div>

          ${this._renderToggle("Show Zones","Display Home Assistant zones on map","show_zones",this._config.show_zones??!0)}

          ${this._renderToggle("Show Warning Levels","Display ABC Emergency incident polygons","show_warning_levels",this._config.show_warning_levels??!0)}

          ${this._renderToggle("Hide Markers for Polygons","Don't show point markers for incidents with polygon boundaries","hide_markers_for_polygons",this._config.hide_markers_for_polygons??!0)}

          ${this._renderOptionalSlider("Marker Minimum Zoom","Only show markers when zoomed in (0 = always visible)","marker_min_zoom",this._config.marker_min_zoom,0,20)}

          ${this._renderNumberInputWithUnit("Polygon Size Threshold","Show markers for polygons larger than this (0 = disabled)","marker_polygon_threshold",this._config.marker_polygon_threshold,"meters",0,1e5,500)}

          ${this._renderConfigWarnings()}

          ${this._renderToggle("Group Markers","Keep warnings at the same place reachable with linked controls below and above the map","group_markers",this._config.group_markers??!1)}

          ${this._renderToggle("Show History Trails","Display movement history for entities","show_history",this._config.show_history??!1)}

          ${this._config.show_history?this._renderSlider("History Hours","hours_to_show",this._config.hours_to_show??24,1,168):s}

          ${this._renderToggle("Show Badge","Display incident count badge in header","show_badge",this._config.show_badge??!0)}
        </div>

        <!-- Alert Colors -->
        <div class="section">
          <div class="section-title">Alert Colors</div>

          <div class="form-row">
            <ha-select
              label="Color Preset"
              .value=${this._getEffectivePreset()}
              @selected=${this._alertColorPresetChanged}
              @closed=${e=>e.stopPropagation()}
            >
              ${m.map(e=>o`
                  <mwc-list-item .value=${e.value}>
                    ${e.label}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${"custom"===this._getEffectivePreset()?this._renderCustomColors():s}

          <!-- Color Preview -->
          <div class="color-preview-row">
            ${f.map(({level:e,label:t})=>{const i=this._getEffectiveColor(e),s=this._getContrastColor(i);return o`
                <div
                  class="color-preview-swatch"
                  style="background: ${i}; color: ${s};"
                  title="${t}"
                >
                  ${e.charAt(0).toUpperCase()}
                </div>
              `})}
          </div>
        </div>

        <!-- Dynamic Entity Sources -->
        <div class="section">
          <div class="section-title">Dynamic Entity Sources (ABC Emergency)</div>

          <div class="form-row">
            <ha-textfield
              label="Geo-Location Sources (comma-separated)"
              .value=${(this._config.geo_location_sources??[]).join(", ")}
              @input=${this._geoLocationSourcesChanged}
              placeholder="sensor.abc_emergency_treehouse_incidents_total"
              helper="Sensors exposing entity_ids attribute for dynamic geo_location discovery"
            ></ha-textfield>
          </div>

          <div class="form-row">
            <div class="help-text" id="native-source-help">${a(this.hass?.locale)?"Sources natives Home Assistant : valeurs d’attribut geo_location attributes.source. Si deux intégrations utilisent la même valeur, toutes les entités correspondantes apparaissent.":"Native Home Assistant source values from geo_location attributes.source. If two integrations use the same value, all matching entities appear."}</div>
            <div class="source-options" role="group" aria-label=${a(this.hass?.locale)?"Sources de géolocalisation Home Assistant":"Native Home Assistant geolocation sources"}>
              ${0===this._getNativeSourceOptions().length&&0===(this._config?.native_geo_location_sources??[]).length?o`<div class="help-text">${a(this.hass?.locale)?"Aucune source native disponible pour le moment.":"No native source values are available yet."}</div>`:s}
              ${this._getMissingNativeSources().map(e=>o`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${!0}
                        @change=${t=>this._nativeGeoLocationSourceChanged(t,e)}
                      />
                      <span>${e} (${a(this.hass?.locale)?"Introuvable dans Home Assistant. Décochez pour retirer cette source de la sélection.":"Not found in Home Assistant. Untick to remove."})</span>
                    </label>
                  `)}
              ${this._getNativeSourceOptions().map(({source:e,entityCount:t})=>o`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${(this._config?.native_geo_location_sources??[]).includes(e)}
                        @change=${t=>this._nativeGeoLocationSourceChanged(t,e)}
                      />
                      <span>${e} (${r(t,this.hass?.locale)} ${a(this.hass?.locale)?1===t?"entité":"entités":1===t?"entity":"entities"})</span>
                    </label>
                  `)}
            </div>
          </div>

          <div class="source-help">
            <div class="help-text">
              Legacy sensor/binary_sensor sources above remain supported. They expose lists of geo_location entities:
            </div>
            <ul class="help-list">
              <li><code>sensor.*_incidents_total</code> - All incidents</li>
              <li><code>sensor.*_bushfires</code> - Bushfire incidents</li>
              <li><code>sensor.*_watch_and_acts</code> - Watch and Act level</li>
              <li><code>binary_sensor.*_inside_polygon</code> - Containing incidents</li>
            </ul>
          </div>
        </div>

        <!-- Animation Settings -->
        <div class="section">
          <div class="section-title">Animation Settings</div>

          ${this._renderToggle("Enable Animations","Pulse/glow effects for incidents","animations_enabled",this._config.animations_enabled??!0)}

          ${this._renderToggle("Geometry Transitions","Smooth polygon boundary transitions","geometry_transitions",this._config.geometry_transitions??!0)}

          ${this._config.geometry_transitions?this._renderSlider("Transition Duration (ms)","transition_duration",this._config.transition_duration??500,100,2e3):s}
        </div>
      </div>
    `:o``}_renderToggle(e,t,i,s){return o`
      <div class="toggle-row">
        <div>
          <div class="toggle-label">${e}</div>
          <div class="toggle-description">${t}</div>
        </div>
        <ha-switch
          aria-label="${e}"
          .checked=${s}
          @change=${e=>this._toggleChanged(e,i)}
        ></ha-switch>
      </div>
    `}_renderSlider(e,t,i,s,a){return o`
      <div class="slider-row">
        <div class="slider-header">
          <span class="slider-label">${e}</span>
          <span class="slider-value">${i}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${i}
          .min=${s}
          .max=${a}
          .step=${1}
          pin
          @change=${e=>this._sliderChanged(e,t)}
        ></ha-slider>
      </div>
    `}_renderOptionalSlider(e,t,i,s,a,r){const n=s??0,l=0===n?"Always":String(n);return o`
      <div class="slider-row">
        <div class="slider-header">
          <div>
            <span class="slider-label">${e}</span>
            <div class="toggle-description">${t}</div>
          </div>
          <span class="slider-value">${l}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${n}
          .min=${a}
          .max=${r}
          .step=${1}
          pin
          @change=${e=>this._optionalSliderChanged(e,i)}
        ></ha-slider>
      </div>
    `}_renderConfigWarnings(){if(!this._config)return s;const e=n(this._config);return 0===e.length?s:o`
      ${e.map(e=>o`
          <div class="config-warning severity-${e.severity}">
            <div class="config-warning-message">${e.message}</div>
            ${e.suggestion?o`<div class="config-warning-suggestion">
                  ${e.suggestion}
                </div>`:s}
          </div>
        `)}
    `}_optionalSliderChanged(e,t){const i=Number(e.target.value);this._updateConfig({[t]:0===i?void 0:i})}_renderNumberInputWithUnit(e,t,i,s,a,r,n,l=100){return o`
      <div class="form-row">
        <div class="input-header">
          <span class="input-label">${e}</span>
          <div class="toggle-description">${t}</div>
        </div>
        <div class="input-with-unit">
          <ha-textfield
            type="number"
            .value=${String(s??"")}
            .min=${String(r)}
            .max=${String(n)}
            .step=${String(l)}
            @change=${e=>this._numberInputChanged(e,i)}
            placeholder="Disabled"
          ></ha-textfield>
          <span class="unit-label">${a}</span>
        </div>
      </div>
    `}_numberInputChanged(e,t){const i=e.target.value.trim();if(""===i||"0"===i)this._updateConfig({[t]:void 0});else{const e=Number(i);!isNaN(e)&&e>0&&this._updateConfig({[t]:e})}}_valueChanged(e){const t=e.target,i=t.configKey,o=t.value;i&&this._updateConfig({[i]:o||void 0})}_entityChanged(e){this._updateConfig({entity:e.detail.value||void 0})}_tileProviderChanged(e){const t=e.currentTarget.value;v.some(e=>e.value===t)&&this._updateConfig({tile_provider:t})}_normalizeDarkMode(e){return void 0===e?"auto":"boolean"==typeof e?e?"dark":"light":e}_darkModeChanged(e){this._updateConfig({dark_mode:e.target.value})}_toggleChanged(e,t){const i=e.target;this._updateConfig({[t]:i.checked})}_sliderChanged(e,t){const i=e.target;this._updateConfig({[t]:Number(i.value)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new l(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,e=>{const t=e.data?.entity_id;t&&(this._nativeSourceIndex?.apply({entity_id:t,new_state:e.data?.new_state??null}),t.startsWith("geo_location.")&&this.requestUpdate())}))}_getMissingNativeSources(){const e=new Set(this._getNativeSourceOptions().map(({source:e})=>e));return(this._config?.native_geo_location_sources??[]).filter(t=>!e.has(t))}_getNativeSourceOptions(){if(!this.hass?.states)return[];this._ensureNativeSourceSubscription();const e=new Map;for(const t of this._nativeSourceIndex?.getSourceNames()??[])e.set(t,this._nativeSourceIndex?.getEntityIds([t]).length??0);return[...e.entries()].map(([e,t])=>({source:e,entityCount:t})).sort((e,t)=>e.source.localeCompare(t.source,this.hass?.locale?.language))}_nativeGeoLocationSourceChanged(e,t){const i=e.currentTarget.checked,o=new Set(this._config?.native_geo_location_sources??[]);i?o.add(t):o.delete(t),this._updateConfig({native_geo_location_sources:o.size?[...o]:void 0})}_geoLocationSourcesChanged(e){const t=e.target.value.trim();if(!t)return void this._updateConfig({geo_location_sources:void 0});const i=t.split(",").map(e=>e.trim()).filter(e=>e.length>0);this._updateConfig({geo_location_sources:i.length>0?i:void 0})}_getEffectivePreset(){return this._config?.alert_colors&&Object.keys(this._config.alert_colors).length>0?"custom":this._config?.alert_color_preset||"australian"}_getEffectiveColor(e){if(this._config?.alert_colors?.[e])return this._config.alert_colors[e];const t=this._config?.alert_color_preset||"australian";return c[t]?.[e]||d[e]}_getContrastColor(e){const t=e.replace("#","");return(.299*parseInt(t.substring(0,2),16)+.587*parseInt(t.substring(2,4),16)+.114*parseInt(t.substring(4,6),16))/255>.5?"#000000":"#ffffff"}_alertColorPresetChanged(e){const t=e.target.value;if("custom"===t){const e={};for(const{level:t}of f)e[t]=this._getEffectiveColor(t);this._updateConfig({alert_color_preset:void 0,alert_colors:e})}else this._updateConfig({alert_color_preset:t,alert_colors:void 0})}_renderCustomColors(){return o`
      <div class="form-row">
        ${f.map(({level:e,label:t})=>{const i=this._config?.alert_colors?.[e]||d[e];return o`
            <div class="color-row">
              <input
                type="color"
                class="color-picker"
                .value=${i}
                @input=${t=>this._customColorChanged(t,e)}
              />
              <span class="color-label">${t}</span>
              <input
                type="text"
                class="color-input"
                .value=${i}
                @input=${t=>this._customColorTextChanged(t,e)}
                placeholder="#000000"
              />
            </div>
          `})}
      </div>
    `}_customColorChanged(e,t){this._updateAlertColor(t,e.target.value)}_customColorTextChanged(e,t){const i=e.target.value.trim();/^#[0-9A-Fa-f]{6}$/.test(i)&&this._updateAlertColor(t,i)}_updateAlertColor(e,t){this._updateConfig({alert_colors:{...this._config?.alert_colors||{},[e]:t}})}_updateConfig(e){if(!this._config)return;const t={...this._config,...e};this._config=t;const i=new CustomEvent("config-changed",{detail:{config:t},bubbles:!0,composed:!0});this.dispatchEvent(i)}};p([g({attribute:!1})],b.prototype,"hass",void 0),p([h()],b.prototype,"_config",void 0),b=p([u("abc-emergency-map-card-editor")],b);export{b as ABCEmergencyMapCardEditor};
//# sourceMappingURL=editor-CmhGbnS_.js.map
