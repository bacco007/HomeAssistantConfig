// clock_pv_forecast_card.js


const LitElement = Object.getPrototypeOf(customElements.get("ha-panel-lovelace"));
const html = LitElement.prototype.html;
const css = LitElement.prototype.css;

const CARD_VERSION = "2.1.0";
console.info(`📦 clock-pv-forecast-card v${CARD_VERSION} loaded`);

// All supported forecast entity keys, in day order (today = offset 0).
const FORECAST_KEYS = ['entity_today', 'entity_tomorrow', ...Array.from({ length: 11 }, (_, i) => `entity_day${i + 3}`)];

const translations = {
  en: { forecast: "Forecast", remaining: "Remaining", last_updated: "Last updated", today: "Today", tomorrow: "Tomorrow", error_config: "Configuration Error", error_entity: "At least one forecast entity must be defined", unavailable: "Unavailable", unknown: "Unknown", actual: "Actual", config_required: "Configuration is required" },
  de: { forecast: "Prognose", remaining: "Rest", last_updated: "Zuletzt aktualisiert", today: "Heute", tomorrow: "Morgen", error_config: "Konfigurationsfehler", error_entity: "Mindestens eine Prognose-Entität muss definiert sein", unavailable: "Nicht verfügbar", unknown: "Unbekannt", actual: "Ist", config_required: "Konfiguration erforderlich" },
  fr: { forecast: "Prévisions", remaining: "Restant", last_updated: "Dernière mise à jour", today: "Aujourd'hui", tomorrow: "Demain", error_config: "Erreur de configuration", error_entity: "Au moins une entité de prévision doit être définie", unavailable: "Indisponible", unknown: "Inconnu", actual: "Réel", config_required: "Configuration requise" },
  es: { forecast: "Pronóstico", remaining: "Restante", last_updated: "Última actualización", today: "Hoy", tomorrow: "Mañana", error_config: "Error de configuración", error_entity: "Debe definirse al menos una entidad de pronóstico", unavailable: "No disponible", unknown: "Desconocido", actual: "Real", config_required: "Se requiere configuración" },
  it: { forecast: "Previsione", remaining: "Rimanente", last_updated: "Ultimo aggiornamento", today: "Oggi", tomorrow: "Domani", error_config: "Errore di configurazione", error_entity: "Deve essere definita almeno un'entità di previsione", unavailable: "Non disponibile", unknown: "Sconosciuto", actual: "Effettivo", config_required: "Configurazione richiesta" },
  nl: { forecast: "Verwachting", remaining: "Resterend", last_updated: "Laatst bijgewerkt", today: "Vandaag", tomorrow: "Morgen", error_config: "Configuratiefout", error_entity: "Ten minste één prognose-entiteit moet worden gedefinieerd", unavailable: "Niet beschikbaar", unknown: "Onbekend", actual: "Werkelijk", config_required: "Configuratie vereist" }
};

class ClockPvForecastCard extends LitElement {
  static properties = { hass: {}, config: {} };

  static getConfigElement() {
    return document.createElement("clock-pv-forecast-card-editor");
  }

  static getStubConfig() {
    return {
      entity_today: "sensor.energy_production_today",
      entity_tomorrow: "sensor.energy_production_tomorrow",
      max_value: 50,
      display_mode: "weekday",
      bar_style: "gradient",
      bar_type: "smooth"
    };
  }

  // Masonry view: 1 unit = 50px. Each row is roughly 22px high plus padding/header.
  getCardSize() {
    if (!this.config) return 1;
    let rows = FORECAST_KEYS.filter(k => this.config[k]).length;
    if (this.config.entity_remaining && this.config.remaining_indicator === 'bar') rows++;
    if (this.config.entity_actual_today && this.config.actual_indicator === 'bar') rows++;
    const header = this.config.title ? 60 : 0;
    return Math.max(1, Math.ceil((rows * 22 + 32 + header) / 50));
  }

  // Sections view (HA 2024.11+): full width by default, height follows the content.
  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  constructor() {
    super();
    this._weekdayCache = {};
    this._dateCache = {};
    this._cacheDate = new Date().toDateString();
    this._configError = null;
  }

  _localize(key) {
    const lang = this.hass?.locale?.language || 'en';
    const dict = translations[lang] || translations[lang.split('-')[0]] || translations['en'];
    return dict[key] || translations['en'][key];
  }

  setConfig(config) {
    if (!config) { this._configError = "config_missing"; return; }
    this.config = {
      animation_duration: '1s',
      bar_color_start: '#3498db',
      bar_color_end: '#2ecc71',
      bar_style: 'gradient',
      bar_type: 'smooth',
      color_thresholds: [{ value: 0, color: '#e74c3c' }, { value: 10, color: '#f1c40f' }, { value: 20, color: '#2ecc71' }],
      remaining_color_start: '#999999',
      remaining_color_end: '#cccccc',
      remaining_threshold: null,
      remaining_low_color_start: '#e74c3c',
      remaining_low_color_end: '#e67e22',
      remaining_blink: false,
      max_value: 100,
      weekday_format: 'short',
      display_mode: 'weekday',
      date_format: 'short',
      relative_plus_one: false,
      day_column_width: '',
      entity_remaining: null,
      remaining_label: null,
      remaining_indicator: 'bar',
      remaining_inverted: false,
      marker_color: '#2c3e50',
      gradient_fixed: false,
      show_tooltips: false,
      scale_mode: 'fixed',
      forecast_attribute: null,
      show_attribute_value: false,
      attribute_color: '#f39c12',
      bar_shape: 'rounded',
      title: null,
      value_attribute: null,
      entity_actual_today: null,
      actual_label: null,
      actual_indicator: 'bar',
      actual_color: '#8e44ad',
      value_font_size: null,
      day_font_size: null,
      ...config
    };

    const hasEntity = FORECAST_KEYS.some(key => this._entityId(key));
    this._configError = hasEntity ? null : "entity_missing";

    if (!this.config.day_column_width) {
      if (this.config.display_mode === 'date') this.config.day_column_width = '3.5em';
      else if (this.config.display_mode === 'date_weekday') this.config.day_column_width = '6em';
      else if (this.config.display_mode === 'relative') this.config.day_column_width = '2.5em';
      else {
        const map = { narrow: '1.5em', short: '2.5em', long: '5em' };
        this.config.day_column_width = map[this.config.weekday_format] || '2.5em';
      }
    }

    this._weekdayCache = {};
    this._dateCache = {};
  }

  // Entity config values may be a plain entity id ("sensor.x") or, in YAML,
  // an object { entity: "sensor.x", attribute: "attr_name" } (issue #40).
  _entityId(key) {
    const v = this.config?.[key];
    if (!v) return null;
    if (typeof v === 'string') return v;
    return typeof v === 'object' && v.entity ? v.entity : null;
  }

  _valueAttribute(key) {
    const v = this.config?.[key];
    if (v && typeof v === 'object' && v.attribute) return v.attribute;
    return this.config?.value_attribute || null;
  }

  // Numeric value of an entity: the configured attribute if present and numeric, otherwise the state.
  _numericValue(stateObj, attribute) {
    if (!stateObj) return NaN;
    if (attribute && stateObj.attributes) {
      const attrVal = parseFloat(stateObj.attributes[attribute]);
      if (!isNaN(attrVal)) return attrVal;
    }
    return parseFloat(stateObj.state);
  }

  _allEntityIds() {
    return [...FORECAST_KEYS, 'entity_remaining', 'entity_actual_today']
      .map(k => this._entityId(k))
      .filter(Boolean);
  }

  shouldUpdate(changedProperties) {
    if (changedProperties.has('config')) return true;
    // Day labels change at midnight even if no entity changes.
    if (this._cacheDate !== new Date().toDateString()) return true;
    if (changedProperties.has('hass')) {
      const oldHass = changedProperties.get('hass');
      if (!oldHass || !this.config) return true;
      if (oldHass.locale?.language !== this.hass.locale?.language) {
        this._weekdayCache = {};
        this._dateCache = {};
        return true;
      }
      for (const e of this._allEntityIds()) {
        if (oldHass.states[e] !== this.hass.states[e]) return true;
      }
    }
    return false;
  }

  _checkCacheDate() {
    const today = new Date().toDateString();
    if (this._cacheDate !== today) {
      this._weekdayCache = {};
      this._dateCache = {};
      this._cacheDate = today;
    }
  }

  render() {
    this._checkCacheDate();
    if (this._configError) {
      const errorTitle = this._localize('error_config');
      const errorMsg = this._configError === 'config_missing' ? this._localize('config_required') : this._localize('error_entity');
      return html`
        <ha-card style="padding: 16px; background-color: var(--error-color, #e74c3c); color: var(--text-primary-color, white);">
            <div style="font-weight: bold; margin-bottom: 8px;">⚠️ ${errorTitle}</div>
            <div>${errorMsg}</div>
        </ha-card>`;
    }

    const forecast = [];
    FORECAST_KEYS.forEach((key, offset) => {
      const entity = this._entityId(key);
      if (entity) forecast.push({ offset, entity, attribute: this._valueAttribute(key) });
    });

    const maxValue = this._getForecastMaxValue();

    const fontVars = [
      this.config.value_font_size ? `--pv-value-font-size: ${this.config.value_font_size}` : '',
      this.config.day_font_size ? `--pv-day-font-size: ${this.config.day_font_size}` : ''
    ].filter(Boolean).join('; ');

    return html`
      <ha-card .header=${this.config.title || undefined}>
        <div class="forecast-rows" role="table" aria-label="${this._localize('forecast')}" style="${fontVars}">
          ${this.config.entity_actual_today && this.config.actual_indicator === 'bar' ? this._renderActualBar(maxValue) : ''}
          ${this.config.entity_remaining && this.config.remaining_indicator === 'bar' ? this._renderRemainingBar(maxValue) : ''}
          ${forecast.map(item => this._renderForecastRow(item, maxValue))}
        </div>
      </ha-card>
    `;
  }

  _getThresholdColor(value) {
    const thresholds = this.config.color_thresholds || [];
    const sorted = [...thresholds].sort((a, b) => b.value - a.value);
    for (const t of sorted) {
      if (value >= t.value) return t.color;
    }
    return this.config.bar_color_start;
  }

  _renderForecastRow(item, maxValue) {
    const entityState = this.hass.states[item.entity];
    const value = this._numericValue(entityState, item.attribute);

    // A valid attribute value is used even if the state itself is unavailable (issue #40).
    if (!entityState || (isNaN(value) && ['unavailable', 'unknown'].includes(entityState.state))) {
      return this._renderErrorRow(item, this.hass.localize(`state.default.${entityState?.state}`) || this._localize(entityState?.state || 'unavailable'));
    }
    if (isNaN(value)) return this._renderErrorRow(item, this._localize('unknown'));

    const dayLabel = this._getDayLabel(item.offset);

    const rowMax = this.config.scale_mode === 'daily' ? (value > 0 ? value : 1) : maxValue;
    const barWidthVal = this._barWidth(value, rowMax);

    let backgroundValue;
    if (this.config.bar_style === 'solid') {
      backgroundValue = this._getThresholdColor(value);
    } else if (this.config.bar_style === 'tiered') {
      // Tiers are relative to the row scale so that colors match the kWh values,
      // also in 'daily' mode (in fixed/auto mode rowMax equals the global maxValue).
      backgroundValue = this._getTieredBackground(rowMax);
    } else {
      backgroundValue = `linear-gradient(to right, ${this.config.bar_color_start}, ${this.config.bar_color_end})`;
    }

    const barStyle = `--bar-width: ${barWidthVal}%; --bar-bg: ${backgroundValue}; --animation-time: ${this.config.animation_duration}`;
    const barTypeClass = this.config.bar_type ? `type-${this.config.bar_type}` : 'type-smooth';
    const barShapeClass = `shape-${this.config.bar_shape || 'rounded'}`;
    const isFixedGradient = this.config.gradient_fixed || this.config.bar_style === 'tiered';

    let attributeMarker = '';

    if (this.config.forecast_attribute && entityState.attributes[this.config.forecast_attribute] !== undefined) {
      const attrVal = parseFloat(entityState.attributes[this.config.forecast_attribute]);
      if (!isNaN(attrVal)) {
        const attrPos = this._barWidth(attrVal, rowMax);
        attributeMarker = html`<div class="attribute-marker" style="left: ${attrPos}%; --attr-color: ${this.config.attribute_color || '#f39c12'};"></div>`;
      }
    }

    let remainingDot = '';
    let remainingText = '';
    const remainingEntity = this._entityId('entity_remaining');

    if (item.offset === 0 && this.config.remaining_indicator === 'marker' && remainingEntity) {
      const remainingState = this.hass.states[remainingEntity];
      const remaining = this._numericValue(remainingState, this._valueAttribute('entity_remaining'));
      if (remainingState) {
        if (!isNaN(remaining) && remaining >= 0 && value > 0) {
          let positionPercent;

          if (this.config.remaining_inverted) {
            const ratio = Math.min(remaining / value, 1.0);
            positionPercent = ratio * barWidthVal;
          } else {
            const consumed = Math.max(0, value - remaining);
            const ratio = consumed / value;
            positionPercent = ratio * barWidthVal;
          }

          remainingDot = html`
            <div class="remaining-dot" 
                 style="left: ${positionPercent}%; --marker-color: ${this.config.marker_color}"
                 title="${this._localize('remaining')}: ${this._formatValue(remaining, remainingEntity)}">
            </div>`;

          remainingText = html`
            <div class="remaining-text-inside" 
                 style="left: ${positionPercent}%;">
              ${this._formatValue(remaining, remainingEntity)}
            </div>`;
        }
      }
    }

    // Actual production today as a marker inside today's bar (issue #39).
    let actualMarker = '';
    const actualEntity = this._entityId('entity_actual_today');
    if (item.offset === 0 && this.config.actual_indicator === 'marker' && actualEntity) {
      const actual = this._numericValue(this.hass.states[actualEntity], this._valueAttribute('entity_actual_today'));
      if (!isNaN(actual) && actual >= 0) {
        const actualPos = this._barWidth(actual, rowMax);
        actualMarker = html`
          <div class="actual-marker" style="left: ${actualPos}%; --actual-color: ${this.config.actual_color}"
               title="${this.config.actual_label || this._localize('actual')}: ${this._formatValue(actual, actualEntity)}"></div>`;
      }
    }

    let displayValue = this._formatValue(value, item.entity);
    if (this.config.show_attribute_value && this.config.forecast_attribute && entityState.attributes[this.config.forecast_attribute] !== undefined) {
      const attrVal = parseFloat(entityState.attributes[this.config.forecast_attribute]);
      if (!isNaN(attrVal)) {
        displayValue += ` (${this._formatNumberOnly(attrVal)})`;
      }
    }

    return html`
      <div class="forecast-row" role="row">
        <div class="day" role="cell" style="min-width: ${this.config.day_column_width}">${dayLabel}</div>
        <div class="bar-container ${barShapeClass} ${isFixedGradient ? 'fixed-gradient' : ''}" role="cell">
          <div class="bar ${barTypeClass} ${barShapeClass}" style="${barStyle}"></div>
          ${attributeMarker}
          ${actualMarker}
          ${remainingDot}${remainingText}
          ${this.config.show_tooltips ? this._renderTooltip(value, item.entity, dayLabel) : ''}
        </div>
        <div class="value" role="cell">${displayValue}</div>
      </div>`;
  }

  _getTieredBackground(max) {
    if (max <= 0) return this.config.bar_color_start;

    // Sort thresholds: e.g. [{0, red}, {10, yellow}, {20, green}]
    // We need to fill the bar from 0 to 100% (where 100% = max)
    // Range 0 -> 10 (value) : 0% -> 10/max % : Color Red
    // Range 10 -> 20 (value) : 10/max % -> 20/max % : Color Yellow
    // Range 20 -> max (value) : 20/max % -> 100% : Color Green

    let thresholds = this.config.color_thresholds || [];
    // Ensure we have a sorted list
    thresholds = [...thresholds].sort((a, b) => a.value - b.value);

    // If no thresholds, fallback
    if (thresholds.length === 0) return this.config.bar_color_start;

    let gradientStops = [];

    // Iterate thresholds
    for (let i = 0; i < thresholds.length; i++) {
      const current = thresholds[i];
      const next = thresholds[i + 1]; // undefined if last

      const startVal = current.value;
      const endVal = next ? next.value : max; // if last, go to max

      // Convert to percentages relative to max
      const startP = Math.max(0, Math.min((startVal / max) * 100, 100));
      const endP = Math.max(0, Math.min((endVal / max) * 100, 100));

      // If range is valid (start < end)
      if (endP > startP) {
        gradientStops.push(`${current.color} ${startP}%`);
        gradientStops.push(`${current.color} ${endP}%`);
      }
    }

    if (gradientStops.length === 0) return this.config.bar_color_start;

    return `linear-gradient(to right, ${gradientStops.join(', ')})`;
  }

  _renderErrorRow(item, errorMessage) {
    const dayLabel = this._getDayLabel(item.offset);
    return html`
        <div class="forecast-row error" role="row">
            <div class="day" role="cell" style="min-width: ${this.config.day_column_width}">${dayLabel}</div>
            <div class="bar-container error" role="cell">
                <div class="error-text">${errorMessage}</div>
            </div>
            <div class="value error" role="cell">--</div>
        </div>`;
  }

  _renderRemainingBar(maxValue) {
    const remainingEntity = this._entityId('entity_remaining');
    const entityState = this.hass.states[remainingEntity];
    const remainingLabel = this.config.remaining_label || this._localize('remaining');
    const remaining = this._numericValue(entityState, this._valueAttribute('entity_remaining'));

    if (!entityState || (isNaN(remaining) && ['unavailable', 'unknown'].includes(entityState.state))) {
      return this._errorBar(remainingLabel, this.hass.localize(`state.default.${entityState?.state}`) || this._localize('unavailable'));
    }
    if (isNaN(remaining)) return this._errorBar(remainingLabel, this._localize('unknown'));

    const belowThreshold = this.config.remaining_threshold !== null && remaining <= this.config.remaining_threshold;
    const start = belowThreshold ? this.config.remaining_low_color_start : this.config.remaining_color_start;
    const end = belowThreshold ? this.config.remaining_low_color_end : this.config.remaining_color_end;

    const barStyle = `--bar-width: ${this._barWidth(remaining, maxValue)}%; --bar-bg: linear-gradient(to left, ${start}, ${end}); --animation-time: ${this.config.animation_duration}`;
    const blinkClass = belowThreshold && this.config.remaining_blink ? 'blink' : '';
    const barTypeClass = this.config.bar_type ? `type-${this.config.bar_type}` : 'type-smooth';
    const barShapeClass = `shape-${this.config.bar_shape || 'rounded'}`;

    return html`
        <div class="forecast-row">
            <div class="day" style="min-width: ${this.config.day_column_width}">${remainingLabel}</div>
            <div class="bar-container rtl ${barShapeClass} ${(this.config.gradient_fixed || this.config.bar_style === 'tiered') ? 'fixed-gradient' : ''}">
                <div class="bar ${blinkClass} ${barTypeClass} ${barShapeClass}" style="${barStyle}"></div>
                ${this.config.show_tooltips ? this._renderTooltip(remaining, remainingEntity, remainingLabel) : ''}
            </div>
            <div class="value">${this._formatValue(remaining, remainingEntity)}</div>
        </div>`;
  }

  // Actual production today as its own row, filled left-to-right (issue #39).
  _renderActualBar(maxValue) {
    const actualEntity = this._entityId('entity_actual_today');
    const entityState = this.hass.states[actualEntity];
    const label = this.config.actual_label || this._localize('actual');
    const actual = this._numericValue(entityState, this._valueAttribute('entity_actual_today'));

    if (!entityState || (isNaN(actual) && ['unavailable', 'unknown'].includes(entityState.state))) {
      return this._errorBar(label, this.hass.localize(`state.default.${entityState?.state}`) || this._localize('unavailable'));
    }
    if (isNaN(actual)) return this._errorBar(label, this._localize('unknown'));

    const barStyle = `--bar-width: ${this._barWidth(actual, maxValue)}%; --bar-bg: ${this.config.actual_color}; --animation-time: ${this.config.animation_duration}`;
    const barTypeClass = this.config.bar_type ? `type-${this.config.bar_type}` : 'type-smooth';
    const barShapeClass = `shape-${this.config.bar_shape || 'rounded'}`;

    return html`
        <div class="forecast-row" role="row">
            <div class="day" role="cell" style="min-width: ${this.config.day_column_width}">${label}</div>
            <div class="bar-container ${barShapeClass}" role="cell">
                <div class="bar ${barTypeClass} ${barShapeClass}" style="${barStyle}"></div>
                ${this.config.show_tooltips ? this._renderTooltip(actual, actualEntity, label) : ''}
            </div>
            <div class="value" role="cell">${this._formatValue(actual, actualEntity)}</div>
        </div>`;
  }

  _errorBar(label, msg) {
    return html`
        <div class="forecast-row error">
            <div class="day" style="min-width: ${this.config.day_column_width}">${label}</div>
            <div class="bar-container error">
                <div class="error-text">${msg}</div>
            </div>
            <div class="value error">--</div>
        </div>`;
  }

  _renderTooltip(value, entity, dayLabel) {
    const state = this.hass.states[entity];
    let lastUpdated = this._localize('unknown');
    if (state?.last_updated) lastUpdated = new Date(state.last_updated).toLocaleString(this.hass.locale?.language || undefined);

    return html`
        <div class="tooltip">
            <div class="tooltip-content">
                <strong>${dayLabel}</strong><br>
                ${this._localize('forecast')}: ${this._formatValue(value, entity)}<br>
                <small>${this._localize('last_updated')}: ${lastUpdated}</small>
            </div>
        </div>`;
  }

  _formatNumberOnly(value) { return new Intl.NumberFormat(this.hass.locale?.language || 'en', { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(value); }
  _formatValue(value, entity) { const unit = this.hass.states[entity]?.attributes?.unit_of_measurement || 'kWh'; return `${this._formatNumberOnly(value)} ${unit}`; }

  _getDayLabel(offset) {
    if (this.config.display_mode === 'date') return this._getDateLabel(offset);
    if (this.config.display_mode === 'date_weekday') return `${this._getDateLabel(offset)} (${this._getWeekdayName(offset)})`;
    if (this.config.display_mode === 'relative') return this._getRelativeLabel(offset);
    return this._getWeekdayName(offset);
  }

  _getWeekdayName(offset) {
    const locale = this.hass.locale?.language || 'en';
    const cacheKey = `weekday-${offset}-${locale}-${this.config.weekday_format}`;
    if (!this._weekdayCache[cacheKey]) {
      const date = new Date(); date.setDate(date.getDate() + offset);
      this._weekdayCache[cacheKey] = date.toLocaleDateString(locale, { weekday: this.config.weekday_format });
    }
    return this._weekdayCache[cacheKey];
  }

  _getDateLabel(offset) {
    const locale = this.hass.locale?.language || 'en';
    const cacheKey = `date-${offset}-${locale}-${this.config.date_format}`;
    if (!this._dateCache[cacheKey]) {
      const date = new Date(); date.setDate(date.getDate() + offset);
      this._dateCache[cacheKey] = date.toLocaleDateString(locale, { day: 'numeric', month: this.config.date_format === 'numeric' ? 'numeric' : 'short' });
    }
    return this._dateCache[cacheKey];
  }

  _getRelativeLabel(offset) {
    if (offset === 0) return this._localize('today');
    if (offset === 1) return this.config.relative_plus_one ? '+1d' : this._localize('tomorrow');
    return `+${offset}d`;
  }

  _getForecastMaxValue() {
    if (!this.hass || !this.config) return 100;

    const configMax = parseFloat(this.config.max_value);
    const values = FORECAST_KEYS
      .filter(key => this._entityId(key))
      .map(key => this._numericValue(this.hass.states[this._entityId(key)], this._valueAttribute(key)))
      .filter(v => !isNaN(v));

    const dataMax = values.length > 0 ? Math.max(...values) : 0;

    if (this.config.scale_mode === 'auto') {
      return dataMax > 0 ? this._roundUp5(dataMax) : 100;
    }

    if (!isNaN(configMax) && configMax > 0) {
      return Math.max(configMax, dataMax);
    }

    if (dataMax > 0) return this._roundUp5(dataMax);

    return 100;
  }

  _roundUp5(value) {
    if (value <= 0) return 5;  // fallback
    return Math.ceil(value / 5) * 5;
  }

  _barWidth(val, max) {
    if (max <= 0) return 0;
    return Math.min((val / max) * 100, 100);
  }


  static styles = css`
    .forecast-rows { display: grid; grid-template-columns: max-content 1fr auto; row-gap: 0.4em; column-gap: 0.8em; padding: 1em; isolation: isolate; align-items: center; }
    .forecast-row { display: contents; }
    .forecast-row.error > * { opacity: 0.6; }
    .day { text-align: right; font-weight: bold; color: var(--primary-text-color); white-space: nowrap; font-size: var(--pv-day-font-size, inherit); }
    .bar-container { width: 100%; height: 14px; background: var(--divider-color, #eee); border-radius: 7px; position: relative; overflow: visible; container-type: inline-size; }
    .bar-container.rtl { direction: rtl; }
    .bar-container.error { display: flex; align-items: center; justify-content: center; overflow: hidden; }
    
    .bar { height: 100%; border-radius: 7px; width: 0%; background: var(--bar-bg); animation: fill-bar var(--animation-time) ease-out forwards; }
    .bar-container.shape-sharp, .bar.shape-sharp { border-radius: 0; }
    .bar-container.fixed-gradient .bar { background-size: 100cqi; }
    .bar.blink { animation: fill-bar var(--animation-time) ease-out forwards, blink 1s infinite; }
    
    /* Bar Types */
    .bar.type-segmented {
      -webkit-mask-image: repeating-linear-gradient(to right, black 0, black 8px, transparent 8px, transparent 10px);
      mask-image: repeating-linear-gradient(to right, black 0, black 8px, transparent 8px, transparent 10px);
    }
    .bar.type-digital {
      -webkit-mask-image: repeating-linear-gradient(to right, black 0, black 3px, transparent 3px, transparent 4px);
      mask-image: repeating-linear-gradient(to right, black 0, black 3px, transparent 3px, transparent 4px);
    }

    .attribute-marker { position: absolute; top: 0; bottom: 0; width: 4px; background: var(--attr-color, #f39c12); opacity: 0.8; z-index: 5; transform: translateX(-50%); box-shadow: 0 0 4px rgba(0,0,0,0.4); border-radius: 2px; }
    .actual-marker { position: absolute; top: -2px; bottom: -2px; width: 3px; background: var(--actual-color, #8e44ad); z-index: 4; transform: translateX(-50%); border-radius: 2px; box-shadow: 0 0 3px rgba(0,0,0,0.4); }
    .remaining-dot { position: absolute; top: 50%; transform: translate(-50%, -50%); width: 10px; height: 10px; border-radius: 50%; background: var(--marker-color, #2c3e50); border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3); z-index: 2; cursor: help; }
    .remaining-text-inside { position: absolute; bottom: 100%; left: 0; transform: translate(-50%, -2px); background: rgba(0, 0, 0, 0.7); color: white; border-radius: 3px; font-size: 0.65em; font-weight: bold; padding: 1px 4px; z-index: 10; pointer-events: none; white-space: nowrap; }
    .value { min-width: 4.5em; text-align: right; font-size: var(--pv-value-font-size, 0.85em); font-weight: bold; white-space: nowrap; color: var(--secondary-text-color); }
    .value.error { color: var(--error-color, #e74c3c); }
    .error-text { font-size: 0.7em; color: var(--error-color, #e74c3c); text-align: center; }
    .tooltip { position: absolute; top: -60px; left: 50%; transform: translateX(-50%); background: var(--card-background-color, white); border: 1px solid var(--divider-color, #eee); border-radius: 4px; padding: 8px; font-size: 0.8em; box-shadow: 0 2px 8px rgba(0,0,0,0.15); opacity: 0; pointer-events: none; transition: opacity 0.2s; z-index: 20; white-space: nowrap; color: var(--primary-text-color); }
    .bar-container:hover .tooltip { opacity: 1; }
    .tooltip-content { text-align: center; }
    @keyframes fill-bar { to { width: var(--bar-width); } }
    @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
    @media (max-width: 480px) { .forecast-rows { row-gap: 0.2em; padding: 0.5em; } .remaining-dot { width: 8px; height: 8px; border-width: 1px; } .remaining-text-inside { font-size: 0.6em; } .value { font-size: var(--pv-value-font-size, 0.75em); width: 3.5em; } .day { font-size: var(--pv-day-font-size, 0.85em); } .tooltip { top: -50px; font-size: 0.7em; } }
    @media (max-width: 320px) { .forecast-rows { row-gap: 0.1em; column-gap: 0.4em; padding: 0.3em; } .remaining-dot { width: 6px; height: 6px; border-width: 1px; } .remaining-text-inside { font-size: 0.55em; } }
  `;
}

//
// EDITOR CLASS (FULL OPTIONS)
//
const ENTITY_CONFIG_KEYS = [...FORECAST_KEYS, 'entity_remaining', 'entity_actual_today'];

class ClockPvForecastCardEditor extends LitElement {
  static properties = { hass: {}, _config: {} };

  setConfig(config) {
    this._config = { ...config };

    // SMART INITIALIZATION: Don't overwrite what the user is currently typing
    if (this._manualTiers === undefined) {
      if (this._config.color_thresholds) {
        this._manualTiers = this._config.color_thresholds
          .map(t => `${t.value}:${t.color}`)
          .join(', ');
      } else {
        this._manualTiers = '';
      }
    }
  }

  _valueChanged(ev) {
    if (!this._config || !this.hass) return;
    let config = { ...ev.detail.value };

    // Entities written in YAML as { entity, attribute } are shown as plain ids in the form.
    // Keep the object form as long as the entity itself was not changed.
    for (const key of ENTITY_CONFIG_KEYS) {
      const orig = this._config[key];
      if (orig && typeof orig === 'object' && config[key] === orig.entity) config[key] = orig;
    }

    // Update our local buffer
    this._manualTiers = config.color_thresholds_manual || '';

    // Parse it ONLY for the config sync
    if (this._manualTiers.trim()) {
      config.color_thresholds = this._manualTiers
        .split(',')
        .map(s => {
          const parts = s.split(':');
          if (parts.length < 2) return null;
          const v = parseFloat(parts[0].trim());
          const c = parts[1].trim();
          return isNaN(v) ? null : { value: v, color: c };
        })
        .filter(t => t !== null);
    } else {
      // Field cleared: fall back to the built-in default tiers.
      delete config.color_thresholds;
    }

    // The helper field only lives in the editor; it is not written to the card config.
    delete config.color_thresholds_manual;

    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config } }));
  }

  _computeLabel = (schema) => {
    const labelMap = {
      entity_today: "Today's Forecast (Required)",
      entity_tomorrow: "Tomorrow's Forecast",
      ...Object.fromEntries(Array.from({ length: 11 }, (_, i) => [`entity_day${i + 3}`, `Day ${i + 3} Entity`])),

      title: "Card Title (Optional)",
      value_attribute: "Value Attribute (optional, e.g. a Solcast site id)",
      value_font_size: "Value Font Size (e.g. 0.85em, 12px)",
      day_font_size: "Day Label Font Size (e.g. 1em)",
      entity_actual_today: "Actual Production Today Entity",
      actual_label: "Actual Label (Optional)",
      actual_indicator: "Actual Indicator Type",
      actual_color: "Actual Color (Hex)",

      entity_remaining: "Remaining Energy Entity",
      remaining_indicator: "Indicator Type",
      remaining_inverted: "Invert (Countdown Mode)",
      remaining_label: "Remaining Label (Optional)",
      remaining_threshold: "Low Threshold (kWh)",
      remaining_blink: "Blink if Low",
      scale_mode: "Scaling Mode",
      max_value: "Max Value (kWh)",
      forecast_attribute: "Info Attribute (e.g. estimate10 for solcast users)",
      show_attribute_value: "Show Attribute Value Text",
      attribute_color: "Attribute Color (Hex)",
      display_mode: "Display Mode",
      bar_style: "Bar Color Style",
      bar_type: "Bar Shape Type",
      bar_shape: "Corner Style",
      show_tooltips: "Show Tooltips",
      gradient_fixed: "Fixed Gradient (0-100%)",
      animation_duration: "Animation Duration (e.g. 1s)",

      weekday_format: "Weekday Format (short/long)",
      date_format: "Date Format",
      relative_plus_one: "Relative: Use '+1d' for tomorrow",

      bar_color_start: "Bar Color Start (Hex)",
      bar_color_end: "Bar Color End (Hex)",
      marker_color: "Marker Color (Hex)",
      remaining_color_start: "Remaining Color Start",
      remaining_color_end: "Remaining Color End",
      remaining_low_color_start: "Low Warning Color Start",
      remaining_low_color_end: "Low Warning Color End",

      color_thresholds_manual: "Color Tiers (0:red, 10:yellow)"
    };
    return labelMap[schema.name] || schema.name;
  }

  render() {
    if (!this.hass || !this._config) return html``;

    // Ensure the form shows our current typing buffer
    const formData = {
      ...this._config,
      color_thresholds_manual: this._manualTiers
    };
    for (const key of ENTITY_CONFIG_KEYS) {
      const v = formData[key];
      if (v && typeof v === 'object') formData[key] = v.entity;
    }

    const entitiesSchema = [
      { name: "title", selector: { text: {} } },
      { name: "entity_today", selector: { entity: {} } },
      { name: "entity_tomorrow", selector: { entity: {} } },
      ...Array.from({ length: 11 }, (_, i) => ({ name: `entity_day${i + 3}`, selector: { entity: {} } })),
      { name: "value_attribute", selector: { text: {} } },
    ];

    const displaySchema = [
      { name: "max_value", selector: { number: { mode: "box", min: 1 } } },
      {
        name: "scale_mode",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "fixed", label: "Fixed (Max Value)" },
              { value: "auto", label: "Auto-Scale (Data max)" },
              { value: "daily", label: "Daily (Each bar 100%)" }
            ]
          }
        }
      },
      {
        name: "display_mode",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "weekday", label: "Weekday" },
              { value: "date", label: "Date" },
              { value: "date_weekday", label: "Date + Weekday" },
              { value: "relative", label: "Relative" }
            ]
          }
        }
      },
      {
        name: "weekday_format",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "short", label: "Short (Mon)" },
              { value: "long", label: "Long (Monday)" },
              { value: "narrow", label: "Narrow (M)" }
            ]
          }
        }
      },
      {
        name: "date_format",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "short", label: "Short (12. Jun)" },
              { value: "numeric", label: "Numeric (12.6.)" }
            ]
          }
        }
      },
      { name: "relative_plus_one", selector: { boolean: {} } },
      { name: "show_tooltips", selector: { boolean: {} } },
      { name: "animation_duration", selector: { text: {} } },
      { name: "value_font_size", selector: { text: {} } },
      { name: "day_font_size", selector: { text: {} } },
    ];

    const stylingSchema = [
      {
        name: "bar_style",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "gradient", label: "Gradient" },
              { value: "solid", label: "Solid (Thresholds)" },
              { value: "tiered", label: "Tiered (Thresholds)" }
            ]
          }
        }
      },
      { name: "color_thresholds_manual", selector: { text: {} } },
      {
        name: "bar_shape",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "rounded", label: "Rounded (Soft)" },
              { value: "sharp", label: "Rectangular (Sharp)" }
            ]
          }
        }
      },
      {
        name: "bar_type",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "smooth", label: "Smooth (Default)" },
              { value: "segmented", label: "Segmented (Blocks)" },
              { value: "digital", label: "Digital (Lines)" }
            ]
          }
        }
      },
      { name: "bar_color_start", selector: { text: {} } },
      { name: "bar_color_end", selector: { text: {} } },
      { name: "gradient_fixed", selector: { boolean: {} } },
      { name: "forecast_attribute", selector: { text: {} } },
      { name: "show_attribute_value", selector: { boolean: {} } },
      { name: "attribute_color", selector: { text: {} } },
    ];

    const actualSchema = [
      { name: "entity_actual_today", selector: { entity: {} } },
      { name: "actual_label", selector: { text: {} } },
      {
        name: "actual_indicator",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "bar", label: "Bar (Row)" },
              { value: "marker", label: "Marker (Line in today's bar)" }
            ]
          }
        }
      },
      { name: "actual_color", selector: { text: {} } },
    ];

    const remainingSchema = [
      { name: "entity_remaining", selector: { entity: {} } },
      { name: "remaining_label", selector: { text: {} } },
      {
        name: "remaining_indicator",
        selector: {
          select: {
            mode: "dropdown", options: [
              { value: "bar", label: "Bar (Row)" },
              { value: "marker", label: "Marker (Dot)" }
            ]
          }
        }
      },
      { name: "remaining_inverted", selector: { boolean: {} } },
      { name: "remaining_threshold", selector: { number: { mode: "box", min: 0 } } },
      { name: "remaining_blink", selector: { boolean: {} } },
      { name: "marker_color", selector: { text: {} } },
      { name: "remaining_color_start", selector: { text: {} } },
      { name: "remaining_color_end", selector: { text: {} } },
      { name: "remaining_low_color_start", selector: { text: {} } },
      { name: "remaining_low_color_end", selector: { text: {} } }
    ];

    return html`
      <div class="editor-container">
        <div class="section">
          <div class="section-header">Forecast Entities</div>
          <ha-form
            .hass=${this.hass}
            .data=${formData}
            .schema=${entitiesSchema}
            .computeLabel=${this._computeLabel}
            @value-changed=${this._valueChanged}
          ></ha-form>
        </div>

        <div class="section">
          <div class="section-header">Display Settings</div>
          <ha-form
            .hass=${this.hass}
            .data=${formData}
            .schema=${displaySchema}
            .computeLabel=${this._computeLabel}
            @value-changed=${this._valueChanged}
          ></ha-form>
        </div>

        <div class="section">
          <div class="section-header">Bar Styling</div>
          <ha-form
            .hass=${this.hass}
            .data=${formData}
            .schema=${stylingSchema}
            .computeLabel=${this._computeLabel}
            @value-changed=${this._valueChanged}
          ></ha-form>
          <div class="tip">
            Format: <strong>value:color</strong> (e.g. 0:red, 10:#f1c40f)
          </div>
        </div>

        <div class="section">
          <div class="section-header">Actual Production Today</div>
          <ha-form
            .hass=${this.hass}
            .data=${formData}
            .schema=${actualSchema}
            .computeLabel=${this._computeLabel}
            @value-changed=${this._valueChanged}
          ></ha-form>
        </div>

        <div class="section">
          <div class="section-header">Remaining Energy</div>
          <ha-form
            .hass=${this.hass}
            .data=${formData}
            .schema=${remainingSchema}
            .computeLabel=${this._computeLabel}
            @value-changed=${this._valueChanged}
          ></ha-form>
        </div>
      </div>

      <style>
        .editor-container {
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .section-header {
          font-weight: bold;
          font-size: 1.1em;
          margin-bottom: 12px;
          padding-bottom: 4px;
          border-bottom: 1px solid var(--divider-color);
          color: var(--primary-color);
        }
        .section {
          background: var(--secondary-background-color);
          padding: 12px;
          border-radius: 8px;
        }
        .tip {
          margin-top: 8px;
          font-size: 0.85em;
          color: var(--secondary-text-color);
          opacity: 0.8;
          padding-left: 4px;
        }
      </style>
    `;
  }
}

// Guard against double registration (e.g. resource added twice).
if (!customElements.get('clock-pv-forecast-card-editor')) {
  customElements.define('clock-pv-forecast-card-editor', ClockPvForecastCardEditor);
}
if (!customElements.get('clock-pv-forecast-card')) {
  customElements.define('clock-pv-forecast-card', ClockPvForecastCard);
}
window.customCards = window.customCards || [];
if (!window.customCards.some(c => c.type === 'clock-pv-forecast-card')) {
  window.customCards.push({
    type: 'clock-pv-forecast-card',
    name: 'Clock PV Forecast Card',
    description: 'A solar forecast card displaying PV yield predictions',
    preview: false,
    documentationURL: 'https://github.com/dropqube/pv-forecast-card'
  });
}
