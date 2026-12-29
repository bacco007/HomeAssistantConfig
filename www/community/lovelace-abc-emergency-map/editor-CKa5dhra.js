import{i as e,N as t,a as o,b as i,A as r,f as s,r as a,c as n,v as l,d as c,e as d,g as h,_ as u,n as p,h as g,t as f}from"./abc-emergency-map-card-sOPS2EKn.js";const v=[0,0,0,1],m=[255,255,255,1];function _(e,t){const o=e[3]+t[3]*(1-e[3]),i=i=>o?(e[i]*e[3]+t[i]*t[3]*(1-e[3]))/o:0;return[i(0),i(1),i(2),o]}function b(e){const t=e=>e<=10.31475?e/3294.6:((e/255+.055)/1.055)**2.4;return.2126*t(e[0])+.7152*t(e[1])+.0722*t(e[2])}function y(e,t){const o=b(_(e,t))+.05,i=b(t)+.05;return Math.max(o,i)/Math.min(o,i)}function x(e){const t=e.shadowRoot?.querySelector(".editor-container");if(!t)return;if(!t.querySelector(".native-select"))return;const o=document.createElement("canvas");o.width=o.height=1;const i=o.getContext?.("2d",{willReadFrequently:!0});if(!i)return;const r=new Map,s=e=>{if(e=e.trim(),r.has(e))return r.get(e);if(/^(currentcolor|inherit|initial|unset|revert(-layer)?)$/i.test(e)||!CSS.supports("color",e))return;i.fillStyle="#010203",i.fillStyle=e;const t=i.fillStyle;if(i.fillStyle="#040506",i.fillStyle=e,t!==i.fillStyle)return;i.clearRect(0,0,1,1),i.fillRect(0,0,1,1);const[o,s,a,n]=i.getImageData(0,0,1,1).data,l=[o,s,a,n/255];return r.set(e,l),l},a=e=>{const t=[];for(let o=e;o;){const e=s(getComputedStyle(o).backgroundColor);if(e&&t.push(e),1===e?.[3])break;const i=o.getRootNode();o=o.assignedSlot??o.parentElement??(i instanceof ShadowRoot?i.host:null)}const o=getComputedStyle(e).colorScheme,i="dark"===o||o.includes("dark")&&matchMedia("(prefers-color-scheme: dark)").matches;return t.reduceRight((e,t)=>_(t,e),i?v:m)},n=getComputedStyle(t),l=a(t),c=s(n.getPropertyValue("--primary-text-color")),d=s(n.getPropertyValue("--secondary-text-color")),h=(e,t,o=4.5)=>e&&y(e,t)>=o?e:(e=>y(v,e)>=y(m,e)?v:m)(t),u=(e,t,o)=>{return e.style.setProperty(t,`rgb(${(i=o)[0]} ${i[1]} ${i[2]} / ${i[3]})`);var i};u(t,"--editor-label",h(c,l)),u(t,"--editor-help",h(d,l)),u(t,"--editor-focus",h(c,l,3));for(const e of t.querySelectorAll(".native-field:not(.color-row *)")){const t=e.querySelector(".native-control");if(!t)continue;const o=getComputedStyle(t),i=a(e),r=_(s(o.backgroundColor)??[0,0,0,0],i),n=s(o.getPropertyValue("--mdc-text-field-ink-color"))??c,l=s(o.getPropertyValue("--mdc-text-field-label-ink-color"))??d;u(e,"--editor-ink",h(n,r)),u(e,"--editor-placeholder",h(l,r)),u(e,"--editor-focus",h(c,i,3));u(e,"--editor-boundary",[c,v,m].find(e=>e&&y(e,i)>=3&&y(e,r)>=3)??h(c,i,3))}}const w=[{value:"none",en:"No basemap (default)",fr:"Aucun fond de carte (par défaut)"},{value:"osm",en:"OpenStreetMap",fr:"OpenStreetMap"},{value:"cartodb",en:"CARTO (requires API key)",fr:"CARTO (clé d’API requise)"},{value:"mapbox",en:"Mapbox (requires API key)",fr:"Mapbox (clé d’API requise)"},{value:"homeassistant",en:"Home Assistant (experimental)",fr:"Home Assistant (expérimental)"},{value:"custom",en:"Custom URL",fr:"URL personnalisée"}],$=[{value:"auto",en:"Auto (from Home Assistant)",fr:"Auto (selon Home Assistant)"},{value:"light",en:"Always Light",fr:"Toujours clair"},{value:"dark",en:"Always Dark",fr:"Toujours sombre"}],C=[{value:"australian",en:"Australian Warning System (Default)",fr:"Australie (par défaut)"},{value:"us_nws",en:"US National Weather Service",fr:"États-Unis (NWS)"},{value:"eu_meteo",en:"European Meteorological",fr:"Europe (services météo)"},{value:"high_contrast",en:"High Contrast (Accessibility)",fr:"Contraste élevé (accessibilité)"},{value:"custom",en:"Custom Colors",fr:"Couleurs personnalisées"}],k=[{level:"extreme",en:"Emergency Warning",fr:"Alerte d’urgence"},{level:"severe",en:"Watch and Act",fr:"Surveillez la situation et agissez"},{level:"moderate",en:"Advice",fr:"Conseils"},{level:"minor",en:"Information",fr:"Information"}],S={"hide-markers-no-effect":{message:{en:'"Hide Markers for Polygons" has no effect when "Show Warning Areas" is off.',fr:"L’option « Masquer les repères si un périmètre est tracé » n’a aucun effet quand l’option « Afficher les périmètres d’alerte » est désactivée."},suggestion:{en:"Without warning areas, incidents can only appear as markers. Turn off the first option or turn on the second.",fr:"Sans périmètres, les incidents ne peuvent s’afficher que sous forme de repères. Désactivez la première option ou activez la seconde."}}};let A=class extends e{constructor(){super(...arguments),this._nativeSourceSubscription=new t,this._fieldThemeTargets=[]}static{this.styles=o`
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

    .native-select::before {
      content: "";
      position: absolute;
      inset-inline-end: 12px;
      top: calc(50% - 2px);
      border: 5px solid transparent;
      border-bottom: 0;
      border-top-color: var(--editor-ink, currentColor);
      pointer-events: none;
    }

    select.native-control {
      appearance: none;
      font-size: 14px;
      padding-inline: 12px 28px;
      min-width: 0;
    }

    .native-field:not(.color-row *) .native-control {
      color: var(--editor-ink, var(--primary-text-color));
    }

    .native-field:not(.color-row *) .native-control::placeholder,
    .native-field:not(.color-row *) .native-control:disabled {
      color: var(--editor-placeholder, var(--editor-ink, currentColor));
    }

    .native-field:not(.color-row *)::after {
      border-bottom-color: var(--editor-boundary, currentColor);
      outline-color: var(--editor-focus, currentColor);
    }

    @media (forced-colors: active) {
      .native-select::before {
        forced-color-adjust: none;
        border-top-color: ButtonText;
      }
      .native-field:not(.color-row *)::after {
        border-bottom-color: ButtonText;
        outline-color: Highlight;
      }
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

    .editor-container .form-row:has(.input-with-unit) .input-label,
    .native-control-label {
      display: block;
      margin-bottom: 6px;
      color: var(--editor-label, var(--primary-text-color));
      font-size: 14px;
    }

    .editor-container .form-row:has(.input-with-unit) .toggle-description,
    .editor-container .form-row:has(.input-with-unit) .unit-label {
      color: var(--editor-help, var(--secondary-text-color));
    }

    .native-control-help {
      margin-top: 4px;
      color: var(--editor-help, var(--secondary-text-color));
      font-size: 12px;
    }

    .native-control-help a {
      color: inherit;
    }

    /* Without a usable text colour the ring takes the link's own colour, which is
       that of the help text. */
    .native-control-help a:focus-visible {
      outline: 2px solid;
      outline-color: var(--editor-focus, var(--field-ring));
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
  `}setConfig(e){this._config=e}connectedCallback(){super.connectedCallback(),this._ensureNativeSourceSubscription(),this._bindFieldThemeObserver()}disconnectedCallback(){super.disconnectedCallback(),this._fieldThemeObserver?.disconnect(),this._fieldThemeObserver=void 0,this._fieldThemeTargets=[],this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0}updated(){this._bindFieldThemeObserver(),this._refreshFieldTheme(),this._connectEditorAccessibility()}async _connectEditorAccessibility(){const e=this.shadowRoot?.querySelectorAll("ha-switch[aria-describedby], ha-select, ha-slider[aria-valuetext]");e&&await Promise.all([...e].map(async e=>{if(customElements.get(e.localName)||await customElements.whenDefined(e.localName),await e.updateComplete,!e.isConnected)return;const t=e.shadowRoot;if("ha-switch"===e.localName){const o=e.getAttribute("aria-describedby"),i=o?this.shadowRoot?.getElementById(o):void 0,r=t?.querySelector('input[role="switch"]');r&&i&&"ariaDescribedByElements"in r&&(r.ariaDescribedByElements=[i])}else if("ha-slider"===e.localName){const o=t?.querySelector('[role="slider"]'),i=this.shadowRoot?.getElementById(e.getAttribute("aria-describedby")??"");if(o&&i&&"ariaDescribedByElements"in o){const t=e.closest(".slider-row")?.querySelector(".slider-value");o.ariaDescribedByElements=t&&"0"===o.getAttribute("aria-valuenow")?[t,i]:[i]}}else for(const e of t?.querySelectorAll(".mdc-select__dropdown-icon-graphic")??[])e.setAttribute("aria-hidden","true")}))}_refreshFieldTheme(){this._updateColorInputInk(),x(this)}_bindFieldThemeObserver(){const e=[this],t=this.getRootNode();for(let o=this.assignedSlot??this.parentElement??(t instanceof ShadowRoot?t.host:null);o;){e.push(o);const t=o.getRootNode();o=o.assignedSlot??o.parentElement??(t instanceof ShadowRoot?t.host:null)}const o=[...new Set(e)];if(o.length!==this._fieldThemeTargets.length||!o.every((e,t)=>e===this._fieldThemeTargets[t])){this._fieldThemeObserver?.disconnect(),this._fieldThemeObserver??=new MutationObserver(()=>this._refreshFieldTheme()),this._fieldThemeTargets=o;for(const e of o)this._fieldThemeObserver.observe(e,{attributes:!0,attributeFilter:["style","class"]})}}_updateColorInputInk(){for(const e of this.shadowRoot?.querySelectorAll(".color-input")??[]){const t=getComputedStyle(e).backgroundColor,o=/^rgba?\(\s*([\d.]+)[, ]+([\d.]+)[, ]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$/.exec(t);if(!o){e.style.removeProperty("color"),e.style.removeProperty("caret-color");continue}const i=o[4];if(1!==(i?.endsWith("%")?Number(i.slice(0,-1))/100:void 0===i?1:Number(i))){e.style.removeProperty("color"),e.style.removeProperty("caret-color");continue}const r=e=>{const t=e/255;return t<=.04045?t/12.92:((t+.055)/1.055)**2.4},s=.2126*r(Number(o[1]))+.7152*r(Number(o[2]))+.0722*r(Number(o[3])),a=(s+.05)/.05>=1.05/(s+.05)?"#000":"#fff";e.style.color=a,e.style.caretColor=a}}render(){if(!this.hass||!this._config)return i``;const e=this._tileProviderHelp();return i`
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
            <div class="native-field native-select"><select id="tile-provider" class="native-control" aria-describedby=${e?"tile-provider-help":r}
              @change=${this._tileProviderChanged}>
              ${w.map(e=>i`<option value=${e.value} ?selected=${(this._config?.tile_provider||"none")===e.value}>${this._t(e.en,e.fr)}</option>`)}
            </select></div>
            ${e?i`<div class="native-control-help" id="tile-provider-help">${e}</div>`:r}
          </div>

          ${"cartodb"===this._config.tile_provider?this._renderApiKey("carto_api_key",this._t("CARTO API Key","Clé d’API CARTO"),[s(this.hass?.locale)?i`Obtenez une clé gratuite sur <a href="https://carto.com/basemaps/apikey/" target="_blank" rel="noopener noreferrer">carto.com/basemaps/apikey</a>.`:i`Get a free key at <a href="https://carto.com/basemaps/apikey/" target="_blank" rel="noopener noreferrer">carto.com/basemaps/apikey</a>.`,this._keyVisibility(),this._t('If the map shows "API KEY REQUIRED", CARTO did not accept the key.',"Si le fond de carte affiche « API KEY REQUIRED », CARTO n’a pas accepté la clé.")]):r}

          ${"mapbox"===this._config.tile_provider?this._renderApiKey("api_key",this._t("Mapbox API Key","Clé d’API Mapbox"),[s(this.hass?.locale)?i`Utilisez comme clé un jeton public (commençant par «\u00a0pk.\u00a0») obtenu sur <a href="https://console.mapbox.com/account/access-tokens/" target="_blank" rel="noopener noreferrer">console.mapbox.com</a>.`:i`Use a public token (starts with "pk.") from <a href="https://console.mapbox.com/account/access-tokens/" target="_blank" rel="noopener noreferrer">console.mapbox.com</a> as the key.`,this._keyVisibility()]):r}

          ${"custom"===this._config.tile_provider?i`
                <div class="form-row">
                  <ha-textfield
                    label=${this._t("Custom Tile URL","URL des tuiles personnalisées")}
                    .value=${this._config.tile_url||""}
                    @input=${this._valueChanged}
                    .configKey=${"tile_url"}
                    placeholder="https://{s}.tile.example.com/{z}/{x}/{y}.png"
                  ></ha-textfield>
                </div>
              `:r}

          <div class="form-row">
            <label class="native-control-label" for="theme-mode">${this._t("Theme Mode","Mode du thème")}</label>
            <div class="native-field native-select"><select id="theme-mode" class="native-control"
              @change=${this._darkModeChanged}>
              ${$.map(e=>i`<option value=${e.value}
                ?selected=${this._normalizeDarkMode(this._config?.dark_mode)===e.value}>${this._t(e.en,e.fr)}</option>`)}
            </select></div>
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

          ${this._config.show_history?this._renderSlider(this._t("History Hours","Heures à afficher"),"hours_to_show",this._config.hours_to_show??24,1,168):r}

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
              ${C.map(e=>i`
                  <mwc-list-item .value=${e.value}>
                    ${this._t(e.en,e.fr)}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${"custom"===this._getEffectivePreset()?this._renderCustomColors():r}

          <!-- Color Preview -->
          <div class="color-preview-row">
            ${k.map(({level:e,en:t,fr:o})=>{const r=this._t(t,o),s=this._getEffectiveColor(e),n=a(s,"#000000");return i`
                <div
                  class="color-preview-swatch"
                  role="img"
                  aria-label=${r}
                  style="background: ${s}; color: ${n};"
                >
                  ${r.charAt(0)}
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
            <div class="source-options" role="group" aria-label=${s(this.hass?.locale)?"Sources de géolocalisation Home Assistant":"Native Home Assistant geolocation sources"}>
              ${0===this._getNativeSourceOptions().length&&0===(this._config?.native_geo_location_sources??[]).length?i`<div class="help-text">${this._t("No native source values are available yet.","Aucune source de géolocalisation disponible pour le moment.")}</div>`:r}
              ${this._getMissingNativeSources().map(e=>i`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${!0}
                        @change=${t=>this._nativeGeoLocationSourceChanged(t,e)}
                      />
                      <span>${e} (${s(this.hass?.locale)?"Introuvable dans Home Assistant. Décochez pour retirer cette source de la sélection.":"Not found in Home Assistant. Untick to remove."})</span>
                    </label>
                  `)}
              ${this._getNativeSourceOptions().map(({source:e,entityCount:t})=>i`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${(this._config?.native_geo_location_sources??[]).includes(e)}
                        @change=${t=>this._nativeGeoLocationSourceChanged(t,e)}
                      />
                      <span>${e} (${n(t,this.hass?.locale)} ${s(this.hass?.locale)?1===t?"entité":"entités":1===t?"entity":"entities"})</span>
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

          ${this._config.geometry_transitions?this._renderSlider(this._t("Transition Duration (ms)","Durée de la transition (ms)"),"transition_duration",this._config.transition_duration??500,100,2e3):r}
        </div>
      </div>
    `}_tileProviderHelp(){switch(this._config?.tile_provider||"none"){case"none":return this._t("No basemap is loaded until you choose one.","Aucun fond de carte n’est chargé tant que vous n’en choisissez pas un.");case"osm":return this._t("OpenStreetMap use is subject to its usage policy.","L’utilisation d’OpenStreetMap est soumise à sa politique d’usage.");case"homeassistant":return this._t("Experimental: uses an internal Home Assistant API (2026.9 or later). Tiles stay light in dark mode. Tile problems affect only the background map.","Expérimental : utilise une API interne de Home Assistant (2026.9 ou version ultérieure). Les tuiles restent claires en mode sombre. Un problème de tuiles ne concerne que le fond de carte.");default:return}}_t(e,t){return s(this.hass?.locale)?t:e}_keyVisibility(){return this._t("Anyone who can open this dashboard can see the key.","Toute personne ayant accès à ce tableau de bord peut voir la clé.")}_renderApiKey(e,t,o){return i`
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
        <div class="native-control-help" id="${e}-help">${o.map(e=>i`<div>${e}</div>`)}</div>
      </div>
    `}_apiKeyChanged(e,t){const o=e.target;o.value=o.value.trim();const i=o.value||void 0;i!==(this._config?.[t]||void 0)&&this._updateConfig({[t]:i})}_renderToggle(e,t,o,r){return i`
      <div class="toggle-row">
        <div>
          <div class="toggle-label">${e}</div>
          <div class="toggle-description" id="${o}-help">${t}</div>
        </div>
        <ha-switch
          aria-label="${e}"
          aria-describedby="${o}-help"
          .checked=${r}
          @change=${e=>this._toggleChanged(e,o)}
        ></ha-switch>
      </div>
    `}_renderSlider(e,t,o,r,s){return i`
      <div class="slider-row">
        <div class="slider-header">
          <span class="slider-label">${e}</span>
          <span class="slider-value">${o}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${o}
          .min=${r}
          .max=${s}
          .step=${1}
          pin
          @change=${e=>this._sliderChanged(e,t)}
        ></ha-slider>
      </div>
    `}_renderOptionalSlider(e,t,o,r,s,a){const n=r??0,l=0===n?this._t("Always","Toujours"):String(n);return i`
      <div class="slider-row">
        <div class="slider-header">
          <div>
            <span class="slider-label">${e}</span>
            <div class="toggle-description"><span id="${o}-help">${t.split(" (")[0]}</span>${t.slice(t.split(" (")[0].length)}</div>
          </div>
          <span class="slider-value">${l}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${n}
          aria-describedby="${o}-help"
          aria-valuetext=${l}
          .valueFormatter=${e=>0===e?this._t("Always","Toujours"):String(e)}
          .min=${s}
          .max=${a}
          .step=${1}
          pin
          @change=${e=>this._optionalSliderChanged(e,o)}
        ></ha-slider>
      </div>
    `}_renderConfigWarnings(){if(!this._config)return r;const e=l(this._config);return 0===e.length?r:i`
      ${e.map(e=>{const t=S[e.id],o=t?this._t(t.message.en,t.message.fr):e.message,s=t?this._t(t.suggestion.en,t.suggestion.fr):e.suggestion;return i`
          <div class="config-warning severity-${e.severity}">
            <div class="config-warning-message">${o}</div>
            ${s?i`<div class="config-warning-suggestion">${s}</div>`:r}
          </div>
        `})}
    `}_optionalSliderChanged(e,t){const o=Number(e.target.value);this._updateConfig({[t]:0===o?void 0:o})}_renderNumberInputWithUnit(e,t,o,r,s,a,n,l=100){return i`
      <div class="form-row">
        <div class="input-header">
          <label class="input-label" for=${o}>${e}</label>
          <div class="toggle-description" id="${o}-help">${t}</div>
        </div>
        <div class="input-with-unit">
          <div class="native-field"><input
            id=${o}
            class="native-control"
            type="number"
            aria-describedby="${o}-help ${o}-unit"
            .value=${String(r??"")}
            min=${a}
            max=${n}
            step=${l}
            @change=${e=>this._numberInputChanged(e,o)}
            placeholder=${this._t("Disabled","Désactivé")}
          /></div>
          <span class="unit-label" id="${o}-unit">${s}</span>
        </div>
      </div>
    `}_numberInputChanged(e,t){const o=e.target.value.trim();if(""===o||"0"===o)this._updateConfig({[t]:void 0});else{const e=Number(o);!isNaN(e)&&e>0&&this._updateConfig({[t]:e})}}_valueChanged(e){const t=e.target,o=t.configKey,i=t.value;o&&this._updateConfig({[o]:i||void 0})}_entityChanged(e){this._updateConfig({entity:e.detail.value||void 0})}_tileProviderChanged(e){const t=e.currentTarget.value;w.some(e=>e.value===t)&&this._updateConfig({tile_provider:t})}_normalizeDarkMode(e){return void 0===e?"auto":"boolean"==typeof e?e?"dark":"light":e}_darkModeChanged(e){this._updateConfig({dark_mode:e.target.value})}_toggleChanged(e,t){const o=e.target;this._updateConfig({[t]:o.checked})}_sliderChanged(e,t){const o=e.target;this._updateConfig({[t]:Number(o.value)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new c(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,e=>{const t=e.data?.entity_id;t&&(this._nativeSourceIndex?.apply({entity_id:t,new_state:e.data?.new_state??null}),t.startsWith("geo_location.")&&this.requestUpdate())}))}_getMissingNativeSources(){const e=new Set(this._getNativeSourceOptions().map(({source:e})=>e));return(this._config?.native_geo_location_sources??[]).filter(t=>!e.has(t))}_getNativeSourceOptions(){if(!this.hass?.states)return[];this._ensureNativeSourceSubscription();const e=new Map;for(const t of this._nativeSourceIndex?.getSourceNames()??[])e.set(t,this._nativeSourceIndex?.getEntityIds([t]).length??0);return[...e.entries()].map(([e,t])=>({source:e,entityCount:t})).sort((e,t)=>e.source.localeCompare(t.source,this.hass?.locale?.language))}_nativeGeoLocationSourceChanged(e,t){const o=e.currentTarget.checked,i=new Set(this._config?.native_geo_location_sources??[]);o?i.add(t):i.delete(t),this._updateConfig({native_geo_location_sources:i.size?[...i]:void 0})}_geoLocationSourcesChanged(e){const t=e.target.value.trim();if(!t)return void this._updateConfig({geo_location_sources:void 0});const o=t.split(",").map(e=>e.trim()).filter(e=>e.length>0);this._updateConfig({geo_location_sources:o.length>0?o:void 0})}_getEffectivePreset(){return this._config?.alert_colors&&Object.keys(this._config.alert_colors).length>0?"custom":this._config?.alert_color_preset||"australian"}_getEffectiveColor(e){if(this._config?.alert_colors?.[e])return this._config.alert_colors[e];const t=this._config?.alert_color_preset||"australian";return d[t]?.[e]||h[e]}_alertColorPresetChanged(e){const t=e.target.value;if("custom"===t){const e={};for(const{level:t}of k)e[t]=this._getEffectiveColor(t);this._updateConfig({alert_color_preset:void 0,alert_colors:e})}else this._updateConfig({alert_color_preset:t,alert_colors:void 0})}_renderCustomColors(){return i`
      <div class="form-row">
        ${k.map(({level:e,en:t,fr:o})=>{const r=this._t(t,o),s=this._config?.alert_colors?.[e]||h[e];return i`
            <div class="color-row">
              <input
                type="color"
                class="color-picker"
                aria-label=${this._t(`${r}: color`,`${r} : couleur`)}
                .value=${s}
                @input=${t=>this._customColorChanged(t,e)}
              />
              <span class="color-label">${r}</span>
              <div class="native-field"><input
                type="text"
                class="native-control color-input"
                aria-label=${this._t(`${r}: hex code`,`${r} : code hexadécimal`)}
                .value=${s}
                @input=${t=>this._customColorTextChanged(t,e)}
                placeholder="#000000"
                spellcheck="false"
                autocomplete="off"
              /></div>
            </div>
          `})}
      </div>
    `}_customColorChanged(e,t){this._updateAlertColor(t,e.target.value)}_customColorTextChanged(e,t){const o=e.target.value.trim();/^#[0-9A-Fa-f]{6}$/.test(o)&&this._updateAlertColor(t,o)}_updateAlertColor(e,t){this._updateConfig({alert_colors:{...this._config?.alert_colors||{},[e]:t}})}_updateConfig(e){if(!this._config)return;const t={...this._config,...e};this._config=t;const o=new CustomEvent("config-changed",{detail:{config:t},bubbles:!0,composed:!0});this.dispatchEvent(o)}};u([p({attribute:!1})],A.prototype,"hass",void 0),u([g()],A.prototype,"_config",void 0),A=u([f("abc-emergency-map-card-editor")],A);export{A as ABCEmergencyMapCardEditor};
//# sourceMappingURL=editor-CKa5dhra.js.map
