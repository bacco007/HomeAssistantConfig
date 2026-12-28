import{i as e,N as t,a as i,b as o,A as s,f as r,r as a,c as n,v as l,d as c,e as d,g as h,_ as u,n as p,h as g,t as f}from"./abc-emergency-map-card-DrBqECL8.js";const v=[{value:"none",en:"No basemap (default)",fr:"Aucun fond de carte (par défaut)"},{value:"osm",en:"OpenStreetMap",fr:"OpenStreetMap"},{value:"cartodb",en:"CARTO (requires API key)",fr:"CARTO (clé d’API requise)"},{value:"mapbox",en:"Mapbox (requires API key)",fr:"Mapbox (clé d’API requise)"},{value:"homeassistant",en:"Home Assistant (experimental)",fr:"Home Assistant (expérimental)"},{value:"custom",en:"Custom URL",fr:"URL personnalisée"}],m=[{value:"auto",en:"Auto (from Home Assistant)",fr:"Auto (selon Home Assistant)"},{value:"light",en:"Always Light",fr:"Toujours clair"},{value:"dark",en:"Always Dark",fr:"Toujours sombre"}],_=[{value:"australian",en:"Australian Warning System (Default)",fr:"Australie (par défaut)"},{value:"us_nws",en:"US National Weather Service",fr:"États-Unis (NWS)"},{value:"eu_meteo",en:"European Meteorological",fr:"Europe (services météo)"},{value:"high_contrast",en:"High Contrast (Accessibility)",fr:"Contraste élevé (accessibilité)"},{value:"custom",en:"Custom Colors",fr:"Couleurs personnalisées"}],b=[{level:"extreme",en:"Emergency Warning",fr:"Alerte d’urgence"},{level:"severe",en:"Watch and Act",fr:"Surveillez la situation et agissez"},{level:"moderate",en:"Advice",fr:"Conseils"},{level:"minor",en:"Information",fr:"Information"}],x={"hide-markers-no-effect":{message:{en:'"Hide Markers for Polygons" has no effect when "Show Warning Areas" is off.',fr:"L’option « Masquer les repères si un périmètre est tracé » n’a aucun effet quand l’option « Afficher les périmètres d’alerte » est désactivée."},suggestion:{en:"Without warning areas, incidents can only appear as markers. Turn off the first option or turn on the second.",fr:"Sans périmètres, les incidents ne peuvent s’afficher que sous forme de repères. Désactivez la première option ou activez la seconde."}}};let y=class extends e{constructor(){super(...arguments),this._nativeSourceSubscription=new t,this._fieldThemeTargets=[]}static{this.styles=i`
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

    /* One colour for the field lines and all focus rings (#351, #348): the dialog's
       text colour, because the outline, divider and field line colours of a theme can
       be too faint. A text colour with an alpha of 0.5 or less is replaced by
       #767676 (118), which is at least 3:1 on light and on dark dialogs. When the
       text colour is not a colour, is empty or is currentColor, each user gets its
       own colour instead. For that, a var() of --field-ring must not be in a
       shorthand with the width and the style. */
    :host {
      --field-ring: var(--primary-text-color);
    }

    @supports (color: rgb(from red calc(r * clamp(0, (alpha - 0.5) * 1000000, 1)) g b / alpha)) {
      :host {
        --field-ring-on: clamp(0, (alpha - 0.5) * 1000000, 1);
        --field-ring: rgb(from var(--primary-text-color) calc(118 + (r - 118) * var(--field-ring-on))
          calc(118 + (g - 118) * var(--field-ring-on)) calc(118 + (b - 118) * var(--field-ring-on)) / max(alpha, 1 - var(--field-ring-on)));
      }
    }

    /* Filled, with one line at the bottom, like the Home Assistant fields beside them. */
    .native-field {
      position: relative;
      width: 100%;
    }

    .native-field::after {
      content: "";
      position: absolute;
      inset: 0;
      pointer-events: none;
      color: #767676;
      border-bottom: 1px solid;
      border-bottom-color: color-mix(in srgb, var(--field-ring) 70%, currentColor);
    }

    .native-field:hover::after,
    .native-field:focus-within::after {
      border-bottom-width: 2px;
      border-bottom-color: var(--field-ring);
    }

    .native-field:focus-within::after {
      border-radius: 4px 4px 0 0;
      outline: 2px solid;
      outline-color: var(--field-ring);
      outline-offset: 2px;
    }

    .native-field:has(:disabled)::after {
      border-bottom-style: dotted;
    }

    .native-control {
      display: block;
      box-sizing: border-box;
      width: 100%;
      height: 56px;
      padding: 0 16px;
      border: 0;
      border-radius: 4px 4px 0 0;
      outline: none;
      /* The ink that belongs to the field fill: a theme can set both. */
      color: var(--mdc-text-field-ink-color, var(--primary-text-color));
      background: var(--mdc-text-field-fill-color, var(--secondary-background-color, #f5f5f5));
      font: inherit;
    }

    @media (forced-colors: active) {
      .color-row .color-input {
        color: FieldText;
        caret-color: FieldText;
        background: Field;
      }
    }

    /* Chromium indents the text of a list by 4px. */
    select.native-control {
      padding-inline: 12px;
    }

    .native-control:disabled {
      color: var(--mdc-text-field-label-ink-color, var(--secondary-text-color));
      cursor: not-allowed;
    }

    .native-control::placeholder {
      color: var(--mdc-text-field-label-ink-color, var(--secondary-text-color));
      opacity: 1;
    }

    /* The open list is not on the dialog, so a translucent theme colour cannot fill it.
       Its fill is computed from the text colour, as for the incident count (#336). */
    .native-control option {
      color: CanvasText;
      background: Canvas;
    }

    @supports (color: color(from red srgb-linear clamp(0, (0.5 - r) * 1000000, 1) g b / 1)) {
      .native-control option {
        --option-luminance: (0.2126 * r + 0.7152 * g + 0.0722 * b);
        --option-fill: calc(clamp(0, (0.179 - var(--option-luminance)) * 1000000, 1) +
          clamp(0, (var(--option-luminance) - 0.228) * 1000000, 0.0116122));
        color: rgb(from var(--primary-text-color, #141414) r g b / 1);
        background: color(from currentColor srgb-linear var(--option-fill) var(--option-fill) var(--option-fill) / 1);
      }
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

    .native-control-help a {
      color: inherit;
    }

    /* Without a usable text colour the ring takes the link's own colour, which is
       that of the help text. */
    .native-control-help a:focus-visible {
      outline: 2px solid;
      outline-color: var(--field-ring);
      outline-offset: 2px;
      border-radius: 2px;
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
      gap: 12px;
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

    /* A slider after a switch keeps the switch rows' distance. */
    .toggle-row + .slider-row {
      margin-top: 8px;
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
      color: var(--primary-text-color);
    }

    ha-slider {
      width: 100%;
    }

    /* The caption above is the visible label; this one stays as the accessible name. */
    ha-slider::part(label) {
      position: absolute;
      width: 1px;
      height: 1px;
      overflow: hidden;
      clip-path: inset(50%);
      white-space: nowrap;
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
      text-wrap: balance;
    }

    /* The hex fields are the filled fields above, in a compact size (#348). */
    .color-row .native-field {
      width: 88px;
      flex: none;
    }

    .color-row .native-control {
      height: 32px;
      padding: 0 8px;
      font-family: monospace;
      font-size: 12px;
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

    /* The ring of the fields (#348). The colour of the picker shows nothing but
       the ring when the text colour is unusable. */
    .color-picker:focus-visible {
      color: #767676;
      outline: 2px solid;
      outline-color: var(--field-ring);
      outline-offset: 2px;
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

    .unit-label {
      font-size: 14px;
      color: var(--secondary-text-color);
      min-width: 50px;
    }
  `}setConfig(e){this._config=e}connectedCallback(){super.connectedCallback(),this._ensureNativeSourceSubscription(),this._bindFieldThemeObserver()}disconnectedCallback(){super.disconnectedCallback(),this._fieldThemeObserver?.disconnect(),this._fieldThemeObserver=void 0,this._fieldThemeTargets=[],this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0}updated(){this._bindFieldThemeObserver(),this._updateColorInputInk()}_bindFieldThemeObserver(){const e=[];for(let t=this.parentElement??this;t;){e.push(t);const i=t.getRootNode();t=t.parentElement??(i instanceof ShadowRoot?i.host:null)}const t=[...new Set(e)];if(t.length!==this._fieldThemeTargets.length||!t.every((e,t)=>e===this._fieldThemeTargets[t])){this._fieldThemeObserver?.disconnect(),this._fieldThemeObserver??=new MutationObserver(()=>this._updateColorInputInk()),this._fieldThemeTargets=t;for(const e of t)this._fieldThemeObserver.observe(e,{attributes:!0,attributeFilter:["style","class"]})}}_updateColorInputInk(){for(const e of this.shadowRoot?.querySelectorAll(".color-input")??[]){const t=getComputedStyle(e).backgroundColor,i=/^rgba?\(\s*([\d.]+)[, ]+([\d.]+)[, ]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$/.exec(t);if(!i){e.style.removeProperty("color"),e.style.removeProperty("caret-color");continue}const o=i[4];if(1!==(o?.endsWith("%")?Number(o.slice(0,-1))/100:void 0===o?1:Number(o))){e.style.removeProperty("color"),e.style.removeProperty("caret-color");continue}const s=e=>{const t=e/255;return t<=.04045?t/12.92:((t+.055)/1.055)**2.4},r=.2126*s(Number(i[1]))+.7152*s(Number(i[2]))+.0722*s(Number(i[3])),a=(r+.05)/.05>=1.05/(r+.05)?"#000":"#fff";e.style.color=a,e.style.caretColor=a}}render(){if(!this.hass||!this._config)return o``;const e=this._tileProviderHelp();return o`
      <div class="editor-container">
        <!-- Basic Settings -->
        <div class="section">
          <div class="section-title">${this._t("Basic Settings","Paramètres généraux")}</div>

          <div class="form-row">
            <ha-textfield
              label=${this._t("Title","Titre")}
              .value=${this._config.title||""}
              @input=${this._valueChanged}
              .configKey=${"title"}
            ></ha-textfield>
          </div>

          <div class="form-row">
            <ha-entity-picker
              .hass=${this.hass}
              .value=${this._config.entity||""}
              .label=${this._t("Primary Entity (optional)","Entité principale (facultatif)")}
              .includeDomains=${["person","device_tracker","geo_location"]}
              @value-changed=${this._entityChanged}
              allow-custom-entity
            ></ha-entity-picker>
          </div>
        </div>

        <!-- Map Settings -->
        <div class="section">
          <div class="section-title">${this._t("Map Settings","Fond de carte et cadrage")}</div>

          ${this._renderSlider(this._t("Default Zoom","Zoom par défaut"),"default_zoom",this._config.default_zoom??10,1,20)}

          <div class="form-row">
            <label class="native-control-label" for="tile-provider">${this._t("Tile Provider","Fournisseur du fond de carte")}</label>
            <div class="native-field"><select id="tile-provider" class="native-control" aria-describedby=${e?"tile-provider-help":s}
              @change=${this._tileProviderChanged}>
              ${v.map(e=>o`<option value=${e.value} ?selected=${(this._config?.tile_provider||"none")===e.value}>${this._t(e.en,e.fr)}</option>`)}
            </select></div>
            ${e?o`<div class="native-control-help" id="tile-provider-help">${e}</div>`:s}
          </div>

          ${"cartodb"===this._config.tile_provider?this._renderApiKey("carto_api_key",this._t("CARTO API Key","Clé d’API CARTO"),[r(this.hass?.locale)?o`Obtenez une clé gratuite sur <a href="https://carto.com/basemaps/apikey/" target="_blank" rel="noopener noreferrer">carto.com/basemaps/apikey</a>.`:o`Get a free key at <a href="https://carto.com/basemaps/apikey/" target="_blank" rel="noopener noreferrer">carto.com/basemaps/apikey</a>.`,this._keyVisibility(),this._t('If the map shows "API KEY REQUIRED", CARTO did not accept the key.',"Si le fond de carte affiche « API KEY REQUIRED », CARTO n’a pas accepté la clé.")]):s}

          ${"mapbox"===this._config.tile_provider?this._renderApiKey("api_key",this._t("Mapbox API Key","Clé d’API Mapbox"),[r(this.hass?.locale)?o`Utilisez comme clé un jeton public (commençant par «\u00a0pk.\u00a0») obtenu sur <a href="https://console.mapbox.com/account/access-tokens/" target="_blank" rel="noopener noreferrer">console.mapbox.com</a>.`:o`Use a public token (starts with "pk.") from <a href="https://console.mapbox.com/account/access-tokens/" target="_blank" rel="noopener noreferrer">console.mapbox.com</a> as the key.`,this._keyVisibility()]):s}

          ${"custom"===this._config.tile_provider?o`
                <div class="form-row">
                  <ha-textfield
                    label=${this._t("Custom Tile URL","URL des tuiles personnalisées")}
                    .value=${this._config.tile_url||""}
                    @input=${this._valueChanged}
                    .configKey=${"tile_url"}
                    placeholder="https://{s}.tile.example.com/{z}/{x}/{y}.png"
                  ></ha-textfield>
                </div>
              `:s}

          <div class="form-row">
            <ha-select
              label=${this._t("Theme Mode","Mode du thème")}
              .value=${this._normalizeDarkMode(this._config.dark_mode)}
              @selected=${this._darkModeChanged}
              @closed=${e=>e.stopPropagation()}
            >
              ${m.map(e=>o`
                  <mwc-list-item .value=${e.value}>
                    ${this._t(e.en,e.fr)}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${this._renderToggle(this._t("Auto-fit Bounds","Cadrage automatique"),this._t("Automatically zoom to show all entities","Ajuster la vue pour afficher toutes les entités"),"auto_fit",this._config.auto_fit??!0)}
        </div>

        <!-- Display Options -->
        <div class="section">
          <div class="section-title">${this._t("Display Options","Éléments affichés")}</div>

          ${this._renderToggle(this._t("Show Zones","Afficher les zones"),this._t("Display Home Assistant zones on map","Zones définies dans Home Assistant"),"show_zones",this._config.show_zones??!0)}

          ${this._renderToggle(this._t("Show Warning Areas","Afficher les périmètres d’alerte"),this._t("Draw incident boundaries, such as fire and flood areas","Contours des incidents : feux, inondations, etc."),"show_warning_levels",this._config.show_warning_levels??!0)}

          ${this._renderToggle(this._t("Hide Markers for Polygons","Masquer les repères si un périmètre est tracé"),this._t("Don't show point markers for incidents with polygon boundaries","Le périmètre tracé remplace alors le repère de l’incident"),"hide_markers_for_polygons",this._config.hide_markers_for_polygons??!0)}

          ${this._renderOptionalSlider(this._t("Marker Minimum Zoom","Zoom minimal des repères"),this._t("Only show markers when zoomed in (0 = always visible)","Masquer les repères en dessous de ce niveau de zoom (0 = toujours visibles)"),"marker_min_zoom",this._config.marker_min_zoom,0,20)}

          ${this._renderNumberInputWithUnit(this._t("Polygon Size Threshold","Seuil de taille pour le repère"),this._t("Show markers for polygons larger than this (0 = disabled)","Ajouter un repère si le périmètre atteint cette dimension (0 = désactivé)"),"marker_polygon_threshold",this._config.marker_polygon_threshold,this._t("meters","mètres"),0,1e5,500)}

          ${this._renderConfigWarnings()}

          ${this._renderToggle(this._t("Group Markers","Regrouper les repères"),this._t("Keep warnings at the same place reachable with linked controls below and above the map","Les alertes situées au même endroit restent accessibles grâce aux boutons placés au-dessus et en dessous de la carte"),"group_markers",this._config.group_markers??!1)}

          ${this._renderToggle(this._t("Show History Trails","Afficher les trajets"),this._t("Display movement history for entities","Historique des déplacements des entités"),"show_history",this._config.show_history??!1)}

          ${this._config.show_history?this._renderSlider(this._t("History Hours","Heures à afficher"),"hours_to_show",this._config.hours_to_show??24,1,168):s}

          ${this._renderToggle(this._t("Show Incident Count","Afficher le nombre d’incidents"),this._t("Show the number of incidents on the map","Compteur affiché sur la carte"),"show_badge",this._config.show_badge??!0)}
        </div>

        <!-- Alert Colors -->
        <div class="section">
          <div class="section-title">${this._t("Alert Colors","Couleurs des niveaux d’alerte")}</div>

          <div class="form-row">
            <ha-select
              label=${this._t("Color Preset","Palette de couleurs")}
              .value=${this._getEffectivePreset()}
              @selected=${this._alertColorPresetChanged}
              @closed=${e=>e.stopPropagation()}
            >
              ${_.map(e=>o`
                  <mwc-list-item .value=${e.value}>
                    ${this._t(e.en,e.fr)}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${"custom"===this._getEffectivePreset()?this._renderCustomColors():s}

          <!-- Color Preview -->
          <div class="color-preview-row">
            ${b.map(({level:e,en:t,fr:i})=>{const s=this._t(t,i),r=this._getEffectiveColor(e),n=a(r,"#000000");return o`
                <div
                  class="color-preview-swatch"
                  role="img"
                  aria-label=${s}
                  style="background: ${r}; color: ${n};"
                  title="${s}"
                >
                  ${s.charAt(0)}
                </div>
              `})}
          </div>
        </div>

        <!-- Dynamic Entity Sources -->
        <div class="section">
          <div class="section-title">${this._t("Dynamic Entity Sources (ABC Emergency)","Sources des incidents (ABC Emergency)")}</div>

          <div class="form-row">
            <ha-textfield
              label=${this._t("Geo-Location Sources (comma-separated)","Capteurs, séparés par des virgules")}
              .value=${(this._config.geo_location_sources??[]).join(", ")}
              @input=${this._geoLocationSourcesChanged}
              placeholder="sensor.abc_emergency_treehouse_incidents_total"
              helper=${this._t("Sensors exposing entity_ids attribute for dynamic geo_location discovery","Capteurs dont l’attribut entity_ids liste des entités geo_location")}
            ></ha-textfield>
          </div>

          <div class="form-row">
            <div class="help-text" id="native-source-help">${this._t("Native Home Assistant source values from geo_location attributes.source. If two integrations use the same value, all matching entities appear.","Sources de géolocalisation : valeurs de l’attribut « source » des entités geo_location. Si deux intégrations utilisent la même valeur, toutes leurs entités s’affichent.")}</div>
            <div class="source-options" role="group" aria-label=${r(this.hass?.locale)?"Sources de géolocalisation Home Assistant":"Native Home Assistant geolocation sources"}>
              ${0===this._getNativeSourceOptions().length&&0===(this._config?.native_geo_location_sources??[]).length?o`<div class="help-text">${this._t("No native source values are available yet.","Aucune source de géolocalisation disponible pour le moment.")}</div>`:s}
              ${this._getMissingNativeSources().map(e=>o`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${!0}
                        @change=${t=>this._nativeGeoLocationSourceChanged(t,e)}
                      />
                      <span>${e} (${r(this.hass?.locale)?"Introuvable dans Home Assistant. Décochez pour retirer cette source de la sélection.":"Not found in Home Assistant. Untick to remove."})</span>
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
                      <span>${e} (${n(t,this.hass?.locale)} ${r(this.hass?.locale)?1===t?"entité":"entités":1===t?"entity":"entities"})</span>
                    </label>
                  `)}
            </div>
          </div>

          <div class="source-help">
            <div class="help-text">
              ${this._t("Legacy sensor/binary_sensor sources above remain supported. They expose lists of geo_location entities:","Le champ des capteurs ci-dessus reste compatible avec les anciennes sources sensor et binary_sensor. Elles fournissent des listes d’entités geo_location :")}
            </div>
            <ul class="help-list">
              <li><code>sensor.*_incidents_total</code> - ${this._t("All incidents","Tous les incidents")}</li>
              <li><code>sensor.*_bushfires</code> - ${this._t("Bushfire incidents","Feux de brousse")}</li>
              <li><code>sensor.*_watch_and_acts</code> - ${this._t("Watch and Act level","Niveau « Surveillez la situation et agissez »")}</li>
              <li><code>binary_sensor.*_inside_polygon</code> - ${this._t("Containing incidents","Incidents dont le périmètre contient le lieu surveillé")}</li>
            </ul>
          </div>
        </div>

        <!-- Animation Settings -->
        <div class="section">
          <div class="section-title">${this._t("Animation Settings","Animations")}</div>

          ${this._renderToggle(this._t("Enable Animations","Animer les incidents"),this._t("Pulse/glow effects for incidents","Effets de pulsation et de halo"),"animations_enabled",this._config.animations_enabled??!0)}

          ${this._renderToggle(this._t("Geometry Transitions","Animer les changements de périmètre"),this._t("Smooth polygon boundary transitions","Transition progressive entre deux contours"),"geometry_transitions",this._config.geometry_transitions??!0)}

          ${this._config.geometry_transitions?this._renderSlider(this._t("Transition Duration (ms)","Durée de la transition (ms)"),"transition_duration",this._config.transition_duration??500,100,2e3):s}
        </div>
      </div>
    `}_tileProviderHelp(){switch(this._config?.tile_provider||"none"){case"none":return this._t("No basemap is loaded until you choose one.","Aucun fond de carte n’est chargé tant que vous n’en choisissez pas un.");case"osm":return this._t("OpenStreetMap use is subject to its usage policy.","L’utilisation d’OpenStreetMap est soumise à sa politique d’usage.");case"homeassistant":return this._t("Experimental: uses an internal Home Assistant API (2026.9 or later). Tiles stay light in dark mode. Tile problems affect only the background map.","Expérimental : utilise une API interne de Home Assistant (2026.9 ou version ultérieure). Les tuiles restent claires en mode sombre. Un problème de tuiles ne concerne que le fond de carte.");default:return}}_t(e,t){return r(this.hass?.locale)?t:e}_keyVisibility(){return this._t("Anyone who can open this dashboard can see the key.","Toute personne ayant accès à ce tableau de bord peut voir la clé.")}_renderApiKey(e,t,i){return o`
      <div class="form-row">
        <label class="native-control-label" for=${e}>${t}</label>
        <div class="native-field"><input
          id=${e}
          class="native-control"
          type="text"
          autocomplete="off"
          autocapitalize="off"
          spellcheck="false"
          aria-describedby="${e}-help"
          .value=${String(this._config?.[e]??"")}
          @change=${t=>this._apiKeyChanged(t,e)}
          @keydown=${t=>{"Enter"!==t.key||t.isComposing||this._apiKeyChanged(t,e)}}
        /></div>
        <div class="native-control-help" id="${e}-help">${i.map(e=>o`<div>${e}</div>`)}</div>
      </div>
    `}_apiKeyChanged(e,t){const i=e.target;i.value=i.value.trim();const o=i.value||void 0;o!==(this._config?.[t]||void 0)&&this._updateConfig({[t]:o})}_renderToggle(e,t,i,s){return o`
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
    `}_renderSlider(e,t,i,s,r){return o`
      <div class="slider-row">
        <div class="slider-header">
          <span class="slider-label">${e}</span>
          <span class="slider-value">${i}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${i}
          .min=${s}
          .max=${r}
          .step=${1}
          pin
          @change=${e=>this._sliderChanged(e,t)}
        ></ha-slider>
      </div>
    `}_renderOptionalSlider(e,t,i,s,r,a){const n=s??0,l=0===n?this._t("Always","Toujours"):String(n);return o`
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
          .min=${r}
          .max=${a}
          .step=${1}
          pin
          @change=${e=>this._optionalSliderChanged(e,i)}
        ></ha-slider>
      </div>
    `}_renderConfigWarnings(){if(!this._config)return s;const e=l(this._config);return 0===e.length?s:o`
      ${e.map(e=>{const t=x[e.id],i=t?this._t(t.message.en,t.message.fr):e.message,r=t?this._t(t.suggestion.en,t.suggestion.fr):e.suggestion;return o`
          <div class="config-warning severity-${e.severity}">
            <div class="config-warning-message">${i}</div>
            ${r?o`<div class="config-warning-suggestion">${r}</div>`:s}
          </div>
        `})}
    `}_optionalSliderChanged(e,t){const i=Number(e.target.value);this._updateConfig({[t]:0===i?void 0:i})}_renderNumberInputWithUnit(e,t,i,s,r,a,n,l=100){return o`
      <div class="form-row">
        <div class="input-header">
          <label class="input-label" for=${i}>${e}</label>
          <div class="toggle-description" id="${i}-help">${t}</div>
        </div>
        <div class="input-with-unit">
          <div class="native-field"><input
            id=${i}
            class="native-control"
            type="number"
            aria-describedby="${i}-help ${i}-unit"
            .value=${String(s??"")}
            min=${a}
            max=${n}
            step=${l}
            @change=${e=>this._numberInputChanged(e,i)}
            placeholder=${this._t("Disabled","Désactivé")}
          /></div>
          <span class="unit-label" id="${i}-unit">${r}</span>
        </div>
      </div>
    `}_numberInputChanged(e,t){const i=e.target.value.trim();if(""===i||"0"===i)this._updateConfig({[t]:void 0});else{const e=Number(i);!isNaN(e)&&e>0&&this._updateConfig({[t]:e})}}_valueChanged(e){const t=e.target,i=t.configKey,o=t.value;i&&this._updateConfig({[i]:o||void 0})}_entityChanged(e){this._updateConfig({entity:e.detail.value||void 0})}_tileProviderChanged(e){const t=e.currentTarget.value;v.some(e=>e.value===t)&&this._updateConfig({tile_provider:t})}_normalizeDarkMode(e){return void 0===e?"auto":"boolean"==typeof e?e?"dark":"light":e}_darkModeChanged(e){this._updateConfig({dark_mode:e.target.value})}_toggleChanged(e,t){const i=e.target;this._updateConfig({[t]:i.checked})}_sliderChanged(e,t){const i=e.target;this._updateConfig({[t]:Number(i.value)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new c(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,e=>{const t=e.data?.entity_id;t&&(this._nativeSourceIndex?.apply({entity_id:t,new_state:e.data?.new_state??null}),t.startsWith("geo_location.")&&this.requestUpdate())}))}_getMissingNativeSources(){const e=new Set(this._getNativeSourceOptions().map(({source:e})=>e));return(this._config?.native_geo_location_sources??[]).filter(t=>!e.has(t))}_getNativeSourceOptions(){if(!this.hass?.states)return[];this._ensureNativeSourceSubscription();const e=new Map;for(const t of this._nativeSourceIndex?.getSourceNames()??[])e.set(t,this._nativeSourceIndex?.getEntityIds([t]).length??0);return[...e.entries()].map(([e,t])=>({source:e,entityCount:t})).sort((e,t)=>e.source.localeCompare(t.source,this.hass?.locale?.language))}_nativeGeoLocationSourceChanged(e,t){const i=e.currentTarget.checked,o=new Set(this._config?.native_geo_location_sources??[]);i?o.add(t):o.delete(t),this._updateConfig({native_geo_location_sources:o.size?[...o]:void 0})}_geoLocationSourcesChanged(e){const t=e.target.value.trim();if(!t)return void this._updateConfig({geo_location_sources:void 0});const i=t.split(",").map(e=>e.trim()).filter(e=>e.length>0);this._updateConfig({geo_location_sources:i.length>0?i:void 0})}_getEffectivePreset(){return this._config?.alert_colors&&Object.keys(this._config.alert_colors).length>0?"custom":this._config?.alert_color_preset||"australian"}_getEffectiveColor(e){if(this._config?.alert_colors?.[e])return this._config.alert_colors[e];const t=this._config?.alert_color_preset||"australian";return d[t]?.[e]||h[e]}_alertColorPresetChanged(e){const t=e.target.value;if("custom"===t){const e={};for(const{level:t}of b)e[t]=this._getEffectiveColor(t);this._updateConfig({alert_color_preset:void 0,alert_colors:e})}else this._updateConfig({alert_color_preset:t,alert_colors:void 0})}_renderCustomColors(){return o`
      <div class="form-row">
        ${b.map(({level:e,en:t,fr:i})=>{const s=this._t(t,i),r=this._config?.alert_colors?.[e]||h[e];return o`
            <div class="color-row">
              <input
                type="color"
                class="color-picker"
                aria-label=${this._t(`${s}: color`,`${s} : couleur`)}
                .value=${r}
                @input=${t=>this._customColorChanged(t,e)}
              />
              <span class="color-label">${s}</span>
              <div class="native-field"><input
                type="text"
                class="native-control color-input"
                aria-label=${this._t(`${s}: hex code`,`${s} : code hexadécimal`)}
                .value=${r}
                @input=${t=>this._customColorTextChanged(t,e)}
                placeholder="#000000"
                spellcheck="false"
                autocomplete="off"
              /></div>
            </div>
          `})}
      </div>
    `}_customColorChanged(e,t){this._updateAlertColor(t,e.target.value)}_customColorTextChanged(e,t){const i=e.target.value.trim();/^#[0-9A-Fa-f]{6}$/.test(i)&&this._updateAlertColor(t,i)}_updateAlertColor(e,t){this._updateConfig({alert_colors:{...this._config?.alert_colors||{},[e]:t}})}_updateConfig(e){if(!this._config)return;const t={...this._config,...e};this._config=t;const i=new CustomEvent("config-changed",{detail:{config:t},bubbles:!0,composed:!0});this.dispatchEvent(i)}};u([p({attribute:!1})],y.prototype,"hass",void 0),u([g()],y.prototype,"_config",void 0),y=u([f("abc-emergency-map-card-editor")],y);export{y as ABCEmergencyMapCardEditor};
//# sourceMappingURL=editor-BqQhaHEe.js.map
