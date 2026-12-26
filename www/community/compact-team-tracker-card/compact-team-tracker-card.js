console.log("!!! TEAM TRACKER v2.2.0 !!!");

const LitElement = Object.getPrototypeOf(customElements.get("ha-panel-lovelace"));
const html = LitElement.prototype.html;
const css = LitElement.prototype.css;

// --- HAPTIC FEEDBACK HELPER ---
function triggerHaptic(element, detail = "light") {
  const event = new CustomEvent("haptic", {
    detail,
    bubbles: true,
    composed: true,
  });
  element.dispatchEvent(event);
}

// --- AUTO-PRELOAD FÜR LAZY LOADING ---
async function preloadHAComponents() {
  if (customElements.get("ha-entity-picker")) return;
  if (window.loadCardHelpers) {
    try {
      const helpers = await window.loadCardHelpers();
      const card = helpers.createCardElement({ type: "entities", entities: [] });
      if (card.constructor.getConfigElement) {
        await card.constructor.getConfigElement();
      }
    } catch (e) {
      console.warn("Team Tracker: Lazy-Loading der HA-Komponenten fehlgeschlagen", e);
    }
  }
}

// --- ÜBERSETZUNGEN ---
const LANG = {
  de: {
    manage_teams: "Team Tracker Entitäten verwalten",
    add_team: "Neue hinzufügen ...",
    blur_result: "Spoiler-Schutz (Ergebnis verbergen)",
    priority_label: "Priorität / Favorit",
    prio_picker: "Haupt-Sensor auswählen",
    prio_help: "Diese Entität wird bei gleichen Veranstaltungen bevorzugt und seine Farbe hat immer Vorrang.",
    layout_section: "Erscheinungsbild",
    ultra_layout: "Ultra-Compact-Layout",
    slider_layout: "Als Slider anzeigen",
    slider_control: "Slider wechseln per",
    slider_swipe: "Wischgeste",
    slider_arrows: "Pfeiltasten",
    future_days: "Zukunftsanzeige (Tage)",
    no_events_in_window: "Für die nächsten {days} Tage sind keine Veranstaltungen geplant.",
    remember_slide: "Aktiven Slide merken",
    show_league: "Kopfzeile anzeigen",
    show_event_name: "Eventname anzeigen",
    logo_shadow: "Wappen/Profilbild hervorheben",
    show_location: "Veranstaltungsort anzeigen",
    show_tv_network: "TV-Sender anzeigen",
    home_position_label: "Heim-Position",
    home_left: "Links (Europäischer Standard)",
    home_right: "Rechts (US / Away @ Home)",
    delimiter_label: "Trennzeichen",
    delimiter_colon: "Doppelpunkt ( : )",
    delimiter_dash: "Bindestrich ( - )",
    delimiter_none: "Keines (   )",
    time_format_label: "Darstellung der Uhrzeit",
    time_format_12h: "12-Stunden (12h AM/PM)",
    time_format_24h: "24-Stunden (24H)",
    date_format_label: "Darstellung des Datums",
    match_info_section: "Event-Informationen",
    show_day_of_week: "Wochentag statt verbleibender Zeit anzeigen",
    next_only: "Nur das nächste/aktuelle Event anzeigen",
    hide_finished: "Beendete Events ausblenden",
    hide_finished_help: "Versteckt Event vom Vortag automatisch um Mitternacht.",
    hide_offseason: "Ungeplante Veranstaltungen ausblenden",
    hide_offseason_help: "Versteckt aktuell nicht angesetzte Events.",
    show_sun: "Statistiken (S-U-N) anzeigen",
    live_details_section: "Live-Details & Benachrichtigungen",
    enable_score_alerts: "Visuelle Benachrichtigung bei Tor/Punkten",
    score_alerts_help: "Lässt das Ergebnis bei einer Spielstandsänderung auffällig blinken.",
    show_last_play: "Letzte Aktion anzeigen",
    last_play_help: "Zeigt bei Live-Events eine Textzusammenfassung der letzten Aktionen an.",
    last_play_marquee: "Lauftext für letzten Spielzug nutzen",
    no_entities: "Bitte füge in der Konfiguration Entitäten hinzu, um die Vorschau zu sehen.",
    bg_color: "Hintergrundfarbe:",
    reset: "Zurücksetzen",
    scheduled: "Geplant",
    finished: "Beendet",
    live: "LIVE",
    no_upcoming_games: 'Keine anstehenden Events',
    bye_week: "Frei",
    tomorrow: 'morgen',
    in_less_than_hour: '< 1 Std.',
    in_hour: 'in 1 Stunde',
    in_hours: 'in {hours} Stunden',
    in_day: 'in 1 Tag',
    in_days: 'in {days} Tagen',
    clock_suffix: ' Uhr',
    pos: "Pos."
  },
  en: {
    manage_teams: "Manage Team Tracker entities",
    add_team: "Add new ...",
    blur_result: "Spoiler protection (Hide score)",
    priority_label: "Priority / Favorite",
    prio_picker: "Select main sensor",
    prio_help: "This entity is preferred for simultaneous events, and its custom color always takes precedence.",
    layout_section: "Appearance",
    ultra_layout: "Ultra-compact layout",
    slider_layout: "Display as slider",
    slider_control: "Change slides with",
    slider_swipe: "Swipe gesture",
    slider_arrows: "Arrow buttons",
    future_days: "Upcoming events window (days)",
    no_events_in_window: "No events are scheduled in the next {days} days.",
    remember_slide: "Remember active slide",
    show_league: "Show card header",
    show_event_name: "Show event name",
    logo_shadow: "Highlight logo/profile picture",
    show_location: "Show event location",
    show_tv_network: "Show TV broadcast",
    home_position_label: "Home position",
    home_left: "Left (European standard)",
    home_right: "Right (US / Away @ Home)",
    delimiter_label: "Delimiter",
    delimiter_colon: "Colon ( : )",
    delimiter_dash: "Dash ( - )",
    delimiter_none: "None (   )",
    time_format_label: "Time Format",
    time_format_12h: "12-Hour (12h AM/PM)",
    time_format_24h: "24-Hour (24H)",
    date_format_label: "Date Format",
    match_info_section: "Event Information",
    show_day_of_week: "Show day of week instead of relative time",
    next_only: "Show only next/current event",
    hide_finished: "Hide finished events",
    hide_finished_help: "Automatically hides events from previous days at midnight.",
    hide_offseason: "Hide unscheduled events",
    hide_offseason_help: "Hides currently unscheduled events.",
    show_sun: "Show statistics (W-D-L)",
    live_details_section: "Live Details & Alerts",
    enable_score_alerts: "Visual Score Alert",
    score_alerts_help: "Flashes the score dynamics whenever a point change occurs.",
    show_last_play: "Show last action",
    last_play_help: "Displays a text summary of the most recent actions during live events.",
    last_play_marquee: "Use marquee for last play",
    no_entities: "Please add entities in the configuration to see the preview.",
    bg_color: "Background color:",
    reset: "Reset",
    scheduled: "Scheduled",
    finished: "Finished",
    live: "LIVE",
    no_upcoming_games: 'No Upcoming Events',
    bye_week: 'Bye Week',
    tomorrow: 'tomorrow',
    in_less_than_hour: '< 1 hr',
    in_hour: 'in 1 hour',
    in_hours: 'in {hours} hours',
    in_day: 'in 1 day',
    in_days: 'in {days} days',
    clock_suffix: '',
    pos: "Pos."
  },
  fr: {
    manage_teams: "Gérer les entités Team Tracker",
    add_team: "Ajouter une nouvelle ...",
    blur_result: "Protection anti-spoilers (masquer le résultat)",
    priority_label: "Priorité / Favori",
    prio_picker: "Sélectionner le capteur principal",
    prio_help: "Cette entité est privilégiée en cas d'événements simultanés, et sa couleur personnalisée est toujours prioritaire.",
    layout_section: "Apparence",
    ultra_layout: "Disposition ultra-compacte",
    slider_layout: "Afficher en diaporama",
    slider_control: "Changer les diapositives avec",
    slider_swipe: "Geste de balayage",
    slider_arrows: "Boutons fléchés",
    future_days: "Période des événements à venir (jours)",
    no_events_in_window: "Aucun événement n'est prévu dans les {days} prochains jours.",
    remember_slide: "Mémoriser la diapositive active",
    show_league: "Afficher l'en-tête de la carte",
    show_event_name: "Afficher le nom de l'événement",
    logo_shadow: "Mettre en valeur le logo/la photo de profil",
    show_location: "Afficher le lieu de l'événement",
    show_tv_network: "Afficher la chaîne TV",
    home_position_label: "Position de l'équipe à domicile",
    home_left: "Gauche (standard européen)",
    home_right: "Droite (US / Extérieur @ Domicile)",
    delimiter_label: "Séparateur",
    delimiter_colon: "Deux-points ( : )",
    delimiter_dash: "Tiret ( - )",
    delimiter_none: "Aucun (   )",
    time_format_label: "Format de l'heure",
    time_format_12h: "12 heures (12h AM/PM)",
    time_format_24h: "24 heures (24H)",
    date_format_label: "Format de la date",
    match_info_section: "Informations sur l'événement",
    show_day_of_week: "Afficher le jour de la semaine au lieu du temps restant",
    next_only: "Afficher uniquement le prochain événement / l'événement en cours",
    hide_finished: "Masquer les événements terminés",
    hide_finished_help: "Masque automatiquement les événements de la veille à minuit.",
    hide_offseason: "Masquer les événements non planifiés",
    hide_offseason_help: "Masque les événements actuellement non planifiés.",
    show_sun: "Afficher les statistiques (V-N-D)",
    live_details_section: "Détails en direct et alertes",
    enable_score_alerts: "Alerte visuelle de score",
    score_alerts_help: "Fait clignoter le score de façon visible lors d'un changement de score.",
    show_last_play: "Afficher la dernière action",
    last_play_help: "Affiche un résumé textuel des dernières actions pendant les événements en direct.",
    last_play_marquee: "Utiliser un texte défilant pour la dernière action",
    no_entities: "Veuillez ajouter des entités dans la configuration pour voir l'aperçu.",
    bg_color: "Couleur de fond :",
    reset: "Réinitialiser",
    scheduled: "Prévu",
    finished: "Terminé",
    live: "EN DIRECT",
    no_upcoming_games: 'Aucun événement à venir',
    bye_week: 'Repos',
    tomorrow: 'demain',
    in_less_than_hour: '< 1 h',
    in_hour: 'dans 1 heure',
    in_hours: 'dans {hours} heures',
    in_day: 'dans 1 jour',
    in_days: 'dans {days} jours',
    clock_suffix: '',
    pos: "Pos."
  },
  az: {
    manage_teams: "Team Tracker obyektlərini idarə edin",
    add_team: "Yenisini əlavə edin ...",
    blur_result: "Spoylerdən qorunma (hesabı gizlət)",
    priority_label: "Üstünlük / Sevimli",
    prio_picker: "Əsas sensoru seçin",
    prio_help: "Eyni vaxtda keçirilən oyunlarda bu obyektə üstünlük verilir və onun seçilmiş rəngi istifadə olunur.",
    layout_section: "Görünüş",
    ultra_layout: "Çox yığcam düzülüş",
    slider_layout: "Slayd kimi göstər",
    slider_control: "Slaydları dəyişmə üsulu",
    slider_swipe: "Sürüşdürmə jesti",
    slider_arrows: "Ox düymələri",
    future_days: "Qarşıdakı oyunlar üçün müddət (gün)",
    no_events_in_window: "Növbəti {days} gün ərzində tədbir planlaşdırılmayıb.",
    remember_slide: "Aktiv slaydı xatırla",
    show_league: "Kartın başlığını göstər",
    show_event_name: "Oyunun adını göstər",
    logo_shadow: "Loqonu/profil şəklini vurğula",
    show_location: "Oyunun keçirildiyi yeri göstər",
    show_tv_network: "TV yayımını göstər",
    home_position_label: "Ev sahibi komandanın mövqeyi",
    home_left: "Sol (Avropa qaydası)",
    home_right: "Sağ (ABŞ / Qonaq @ Ev sahibi)",
    delimiter_label: "Ayırıcı",
    delimiter_colon: "İki nöqtə ( : )",
    delimiter_dash: "Defis ( - )",
    delimiter_none: "Yoxdur (   )",
    time_format_label: "Saat formatı",
    time_format_12h: "12 saatlıq (12h AM/PM)",
    time_format_24h: "24 saatlıq (24H)",
    date_format_label: "Tarix formatı",
    match_info_section: "Oyun məlumatları",
    show_day_of_week: "Qalan vaxt əvəzinə həftənin gününü göstər",
    next_only: "Yalnız növbəti/cari oyunu göstər",
    hide_finished: "Bitmiş oyunları gizlət",
    hide_finished_help: "Əvvəlki günlərin oyunlarını gecəyarısı avtomatik gizlədir.",
    hide_offseason: "Planlaşdırılmamış oyunları gizlət",
    hide_offseason_help: "Hazırda planlaşdırılmamış oyunları gizlədir.",
    show_sun: "Statistikanı göstər (Q-H-M)",
    live_details_section: "Canlı məlumatlar və bildirişlər",
    enable_score_alerts: "Hesab dəyişəndə vizual bildiriş",
    score_alerts_help: "Hesab dəyişəndə nəticəni yanıb-söndürür.",
    show_last_play: "Son epizodu göstər",
    last_play_help: "Canlı oyunlarda son epizodun mətn xülasəsini göstərir.",
    last_play_marquee: "Son epizodun mətnini sürüşdür",
    no_entities: "Önizləməyə baxmaq üçün konfiqurasiyaya obyekt əlavə edin.",
    bg_color: "Fon rəngi:",
    reset: "Sıfırla",
    scheduled: "Planlaşdırılıb",
    finished: "Bitib",
    live: "CANLI",
    no_upcoming_games: 'Qarşıdan gələn oyun yoxdur',
    bye_week: 'İstirahət həftəsi',
    tomorrow: 'sabah',
    in_less_than_hour: '< 1 saat',
    in_hour: '1 saatdan sonra',
    in_hours: '{hours} saatdan sonra',
    in_day: '1 gündən sonra',
    in_days: '{days} gündən sonra',
    clock_suffix: '',
    pos: "Mövqe"
  }
};

// --- EDITOR ---
class CompactTeamTrackerEditor extends LitElement {
  static get properties() { return { hass: {}, _config: {}, _pickerReady: {} }; }

  constructor() {
    super();
    this._pickerReady = !!customElements.get("ha-entity-picker");
  }

  async connectedCallback() {
    super.connectedCallback();
    if (!this._pickerReady) {
      await preloadHAComponents();
      this._pickerReady = true;
      this.requestUpdate();
    }
  }

  setConfig(config) {
    this._config = JSON.parse(JSON.stringify(config));
    if (!this._config.entities) this._config.entities = this._config.entity ? [this._config.entity] : [];
    if (!this._config.team_colors) this._config.team_colors = {};
    if (!this._config.blurred_entities) this._config.blurred_entities = {};
  }

  get _lang() {
    const rawLang = this.hass?.locale?.language || this.hass?.language || 'en';
    const langCode = rawLang.split('-')[0].toLowerCase();
    const activeDict = LANG[langCode] || LANG['en'];
    const fallbackDict = LANG['en'];

    return new Proxy(activeDict, {
      get(target, prop) {
        if (prop in target && target[prop] !== undefined) {
          return target[prop];
        }
        return fallbackDict[prop] !== undefined ? fallbackDict[prop] : prop;
      }
    });
  }

  _filterEntity(stateObj) {
    if (!stateObj) return false;

    const attrs = stateObj.attributes;
    const attrText = (attrs?.attribution || "").toLowerCase();
  
    // 1. Primäre Prüfung (ESPN in Attribution oder team_tracker in Entity-ID)
    const isClassicMatch = attrText.includes("espn") || stateObj.entity_id.includes("team_tracker");
  
    // 2. Sekundäre Prüfung (Fallback auf spezifische Attribute)
    const hasSpecificAttributes = (
      attrs?.sport !== undefined ||
      attrs?.sport_path !== undefined ||
      attrs?.api_url !== undefined
    );
  
    // Ergibt true, wenn Bedingung 1 ODER Bedingung 2 erfüllt ist
    return isClassicMatch || hasSpecificAttributes;
  }

  render() {
    if (!this.hass || !this._config) return html``;
    const t = this._lang;

    if (!this._pickerReady && !customElements.get("ha-entity-picker")) {
      return html`
      <div style="padding: 16px; text-align: center; color: var(--secondary-text-color); font-style: italic;">
      Registriere Editor-Komponenten im Dashboard...
      </div>
      `;
    }

    const isUltra = this._config.layout === 'ultra';
    const isSlider = this._config.slider === true;
    const isShowLastPlayDisabled = isUltra;
    const isMarqueeDisabled = isUltra || this._config.show_last_play === false;
    const colors = this._config.team_colors || {};
    const blurred = this._config.blurred_entities || {};
    const homePos = this._config.home_team_position || 'left';
    const delimiter = this._config.score_delimiter || ':';
    const timeFormat = this._config.time_format || '24h';
    const dateFormat = this._config.date_format || 'DD.MM.YYYY';

    return html`
    <div class="card-config">
    <div class="section-title">${t.manage_teams}</div>
    <div class="config-box">
    ${this._config.entities.map((ent, idx) => html`
      <div class="team-item-card" key="${ent || idx}">
      <div class="team-item-header">
      <span class="team-number-label">Team / Sensor ${idx + 1}</span>
      <ha-icon
      icon="mdi:trash-can-outline"
      class="delete-icon"
      title="Entfernen"
      @click="${() => this._removeEntity(idx)}">
      </ha-icon>
      </div>

      <ha-entity-picker
      .hass="${this.hass}"
      .value="${ent}"
      .includeDomains="${["sensor"]}"
      .entityFilter="${(s) => this._filterEntity(s)}"
      @value-changed="${(ev) => this._entityChanged(idx, ev)}"
      allow-custom-entity>
      </ha-entity-picker>

      <div class="team-color-subrow">
      <span class="color-label">${t.bg_color}</span>
      <div class="color-controls">
      <input
      type="color"
      class="color-circle"
      .value="${colors[ent] || '#1c1c1e'}"
      @input="${(ev) => this._colorChanged(ent, ev.target.value)}">
      <input
      type="text"
      class="color-text-input"
      placeholder="#HEX"
      .value="${colors[ent] || ''}"
      @change="${(ev) => this._colorChanged(ent, ev.target.value)}">
      ${colors[ent] ? html`
        <button class="reset-color-btn" @click="${() => this._resetColor(ent)}">
        ${t.reset}
        </button>
        ` : ''}
        </div>
        </div>

        <div class="team-blur-subrow">
        <span class="blur-label">${t.blur_result}</span>
        <ha-switch
        .checked="${blurred[ent] === true}"
        @change="${(ev) => this._blurChanged(ent, ev.target.checked)}">
        </ha-switch>
        </div>
        </div>
        `)}

        <ha-entity-picker
        .label="${t.add_team}"
        .hass="${this.hass}"
        .includeDomains="${["sensor"]}"
        .entityFilter="${(s) => this._filterEntity(s)}"
        @value-changed="${this._addEntity}">
        </ha-entity-picker>
        </div>

        <div class="section-title">${t.priority_label}</div>
        <div class="config-box">
        <ha-entity-picker
        .label="${t.prio_picker}"
        .hass="${this.hass}"
        .value="${this._config.priority_entity || ''}"
        .includeDomains="${["sensor"]}"
        .entityFilter="${(s) => this._filterEntity(s)}"
        @value-changed="${this._prioChanged}"
        allow-custom-entity>
        </ha-entity-picker>
        <p class="help-text">${t.prio_help}</p>
        </div>

        <div class="section-title">${t.layout_section}</div>
        <div class="config-box">
        <div class="switch-row">
        <ha-switch
        .checked="${isUltra}"
        .configValue="${"layout"}"
        @change="${this._toggleLayout}">
        </ha-switch>
        <span>${t.ultra_layout}</span>
        </div>
        <div class="switch-row">
        <ha-switch
        .checked="${isSlider}"
        .configValue="${"slider"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.slider_layout}</span>
        </div>
        <div class="select-row ${!isSlider ? 'disabled' : ''}">
        <label class="select-label">${t.slider_control}</label>
        <select class="custom-select" .disabled="${!isSlider}" .value="${this._config.slider_control || 'swipe'}" @change="${(e) => this._selectOption('slider_control', e.target.value)}">
        <option value="swipe">${t.slider_swipe}</option>
        <option value="arrows">${t.slider_arrows}</option>
        </select>
        </div>
        <div class="switch-row ${!isSlider ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.remember_slide === true}"
        .disabled="${!isSlider}"
        .configValue="${"remember_slide"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.remember_slide}</span>
        </div>
        <div class="switch-row ${isUltra ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.show_league !== false}"
        .disabled="${isUltra}"
        .configValue="${"show_league"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_league}</span>
        </div>
        <div class="switch-row">
        <ha-switch
        .checked="${this._config.show_event_name !== false}"
        .configValue="${"show_event_name"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_event_name}</span>
        </div>
        <div class="switch-row">
        <ha-switch
        .checked="${this._config.logo_shadow === true}"
        .configValue="${"logo_shadow"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.logo_shadow}</span>
        </div>
        <div class="switch-row ${isUltra ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.show_location !== false}"
        .disabled="${isUltra}"
        .configValue="${"show_location"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_location}</span>
        </div>
        <div class="switch-row ${isUltra ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.show_tv_network !== false}"
        .disabled="${isUltra}"
        .configValue="${"show_tv_network"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_tv_network}</span>
        </div>
        <div class="switch-row">
        <ha-switch
        .checked="${this._config.show_day_of_week === true}"
        .configValue="${"show_day_of_week"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_day_of_week}</span>
        </div>

        <div class="select-row">
        <label class="select-label">${t.home_position_label}</label>
        <select class="custom-select" .value="${homePos}" @change="${(e) => this._selectOption('home_team_position', e.target.value)}">
        <option value="left" ?selected="${homePos === 'left'}">${t.home_left}</option>
        <option value="right" ?selected="${homePos === 'right'}">${t.home_right}</option>
        </select>
        </div>

        <div class="select-row">
        <label class="select-label">${t.delimiter_label}</label>
        <select class="custom-select" .value="${delimiter}" @change="${(e) => this._selectOption('score_delimiter', e.target.value)}">
        <option value=":" ?selected="${delimiter === ':'}">${t.delimiter_colon}</option>
        <option value="-" ?selected="${delimiter === '-'}">${t.delimiter_dash}</option>
        <option value="none" ?selected="${delimiter === 'none'}">${t.delimiter_none}</option>
        </select>
        </div>

        <div class="select-row">
        <label class="select-label">${t.time_format_label}</label>
        <select class="custom-select" .value="${timeFormat}" @change="${(e) => this._selectOption('time_format', e.target.value)}">
        <option value="24h" ?selected="${timeFormat === '24h'}">${t.time_format_24h}</option>
        <option value="12h" ?selected="${timeFormat === '12h'}">${t.time_format_12h}</option>
        </select>
        </div>

        <div class="select-row">
        <label class="select-label">${t.date_format_label}</label>
        <select class="custom-select" .value="${dateFormat}" @change="${(e) => this._selectOption('date_format', e.target.value)}">
        <option value="DD.MM.YYYY" ?selected="${dateFormat === 'DD.MM.YYYY'}">DD.MM.YYYY</option>
        <option value="DD/MM/YYYY" ?selected="${dateFormat === 'DD/MM/YYYY'}">DD/MM/YYYY</option>
        <option value="MM/DD/YYYY" ?selected="${dateFormat === 'MM/DD/YYYY'}">MM/DD/YYYY</option>
        </select>
        </div>
        </div>

        <div class="section-title">${t.match_info_section}</div>
        <div class="config-box">
        <div class="switch-row ${isSlider ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.show_next_only === true}"
        .disabled="${isSlider}"
        .configValue="${"show_next_only"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.next_only}</span>
        </div>

        <div class="switch-row">
        <ha-switch
        .checked="${this._config.only_today === true}"
        .configValue="${"only_today"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.hide_finished}</span>
        </div>
        <p class="help-text">${t.hide_finished_help}</p>

        <div class="switch-row">
        <ha-switch
        .checked="${this._config.hide_offseason === true}"
        .configValue="${"hide_offseason"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.hide_offseason}</span>
        </div>
        <p class="help-text">${t.hide_offseason_help}</p>

        <div class="select-row">
        <label class="select-label">${t.future_days}</label>
        <input class="custom-select" type="number" min="1" max="365" .value="${this._config.future_days ?? 90}" @change="${(e) => this._selectOption('future_days', Math.max(1, Math.min(365, Number(e.target.value) || 90)))}">
        </div>

        <div class="switch-row ${isUltra ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.show_record === true}"
        .disabled="${isUltra}"
        .configValue="${"show_record"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_sun}</span>
        </div>
        </div>

        <div class="section-title">${t.live_details_section}</div>
        <div class="config-box">
        <div class="switch-row">
        <ha-switch
        .checked="${this._config.enable_score_alerts === true}"
        .configValue="${"enable_score_alerts"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.enable_score_alerts}</span>
        </div>
        <p class="help-text">${t.score_alerts_help}</p>

        <div class="switch-row ${isShowLastPlayDisabled ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.show_last_play !== false}"
        .disabled="${isShowLastPlayDisabled}"
        .configValue="${"show_last_play"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.show_last_play}</span>
        </div>
        <p class="help-text ${isShowLastPlayDisabled ? 'disabled' : ''}">${t.last_play_help}</p>
        <div class="switch-row ${isMarqueeDisabled ? 'disabled' : ''}">
        <ha-switch
        .checked="${this._config.last_play_marquee === true}"
        .disabled="${isMarqueeDisabled}"
        .configValue="${"last_play_marquee"}"
        @change="${this._toggleOption}">
        </ha-switch>
        <span>${t.last_play_marquee}</span>
        </div>
        </div>
        </div>
        `;
  }

  _toggleLayout(ev) { triggerHaptic(this); this._updateConfig({ ...this._config, layout: ev.target.checked ? 'ultra' : 'standard' }); }
  _toggleOption(ev) { triggerHaptic(this); this._updateConfig({ ...this._config, [ev.target.configValue]: ev.target.checked }); }
  _selectOption(key, val) { triggerHaptic(this); this._updateConfig({ ...this._config, [key]: val }); }

  _entityChanged(idx, ev) {
    triggerHaptic(this);
    const oldEnt = this._config.entities[idx];
    const newEntities = [...this._config.entities];
    newEntities[idx] = ev.detail.value;

    const teamColors = { ...(this._config.team_colors || {}) };
    if (oldEnt && teamColors[oldEnt] && oldEnt !== ev.detail.value) {
      teamColors[ev.detail.value] = teamColors[oldEnt];
      delete teamColors[oldEnt];
    }

    const blurred = { ...(this._config.blurred_entities || {}) };
    if (oldEnt && blurred[oldEnt] !== undefined && oldEnt !== ev.detail.value) {
      blurred[ev.detail.value] = blurred[oldEnt];
      delete blurred[oldEnt];
    }

    this._updateConfig({ ...this._config, entities: newEntities, team_colors: teamColors, blurred_entities: blurred });
  }

  _colorChanged(entityId, colorHex) {
    if (!entityId) return;
    const formatted = colorHex ? (colorHex.startsWith('#') ? colorHex : `#${colorHex}`) : '';
    const teamColors = { ...(this._config.team_colors || {}) };
    if (formatted) {
      teamColors[entityId] = formatted;
    } else {
      delete teamColors[entityId];
    }
    this._updateConfig({ ...this._config, team_colors: teamColors });
  }

  _blurChanged(entityId, isBlurred) {
    triggerHaptic(this);
    if (!entityId) return;
    const blurred = { ...(this._config.blurred_entities || {}) };
    if (isBlurred) {
      blurred[entityId] = true;
    } else {
      delete blurred[entityId];
    }
    this._updateConfig({ ...this._config, blurred_entities: blurred });
  }

  _resetColor(entityId) {
    triggerHaptic(this);
    if (!entityId) return;
    const teamColors = { ...(this._config.team_colors || {}) };
    delete teamColors[entityId];
    this._updateConfig({ ...this._config, team_colors: teamColors });
  }

  _addEntity(ev) {
    if (!ev.detail.value) return;
    triggerHaptic(this);
    const newEnts = this._config.entities ? [...this._config.entities, ev.detail.value] : [ev.detail.value];
    this._updateConfig({ ...this._config, entities: newEnts });
    ev.target.value = "";
  }

  _removeEntity(idx) {
    triggerHaptic(this);
    const entToRemove = this._config.entities[idx];
    const newEntities = this._config.entities.filter((_, i) => i !== idx);
    const teamColors = { ...(this._config.team_colors || {}) };
    if (entToRemove) delete teamColors[entToRemove];
    const blurred = { ...(this._config.blurred_entities || {}) };
    if (entToRemove) delete blurred[entToRemove];
    this._updateConfig({ ...this._config, entities: newEntities, team_colors: teamColors, blurred_entities: blurred });
  }

  _prioChanged(ev) { triggerHaptic(this); this._updateConfig({ ...this._config, priority_entity: ev.detail.value }); }

  _updateConfig(newConfig) {
    this._config = JSON.parse(JSON.stringify(newConfig));
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
    this.requestUpdate();
  }

  static get styles() { return css`
    .card-config { padding: 4px; }
    .section-title { font-weight: bold; font-size: 14px; margin: 16px 0 8px 0; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: 1px; }
    .config-box { background: rgba(128, 128, 128, 0.05); padding: 12px; border-radius: 8px; border: 1px solid rgba(128, 128, 128, 0.1); }

    .team-item-card {
      background: var(--card-background-color, rgba(255, 255, 255, 0.03));
      border: 1px solid var(--divider-color, rgba(128, 128, 128, 0.2));
      border-radius: 8px;
      padding: 10px 12px;
      margin-bottom: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .team-item-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .team-number-label {
      font-size: 12px;
      font-weight: bold;
      color: var(--secondary-text-color);
    }
    .delete-icon {
      cursor: pointer;
      color: var(--error-color, #e74c3c);
      opacity: 0.8;
      transition: opacity 0.2s ease;
      --mdc-icon-size: 18px;
    }
    .delete-icon:hover { opacity: 1; }

    .team-color-subrow, .team-blur-subrow {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding-top: 4px;
      border-top: 1px dashed rgba(128, 128, 128, 0.15);
      font-size: 12px;
    }
    .color-label, .blur-label {
      color: var(--secondary-text-color);
    }
    .color-controls {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .color-circle {
      -webkit-appearance: none;
      -moz-appearance: none;
      appearance: none;
      border: 1px solid var(--divider-color);
      width: 24px;
      height: 24px;
      border-radius: 50%;
      cursor: pointer;
      background: none;
      padding: 0;
    }
    .color-circle::-webkit-color-swatch-wrapper { padding: 0; }
    .color-circle::-webkit-color-swatch { border: none; border-radius: 50%; }
    .color-text-input {
      width: 62px;
      border: 1px solid var(--divider-color);
      background: var(--card-background-color, #1e1e1e);
      color: var(--primary-text-color);
      font-size: 11px;
      padding: 3px 6px;
      border-radius: 4px;
      text-transform: uppercase;
    }
    .reset-color-btn {
      background: none;
      border: 1px solid var(--divider-color);
      color: var(--secondary-text-color);
      border-radius: 4px;
      padding: 2px 6px;
      font-size: 10px;
      cursor: pointer;
      transition: all 0.2s ease;
    }
    .reset-color-btn:hover {
      color: var(--primary-text-color);
      background: rgba(128, 128, 128, 0.1);
    }

    .switch-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 8px; font-size: 14px; transition: opacity 0.2s ease; }
    .switch-row:last-child { margin-bottom: 0; }
    .switch-row.disabled, .help-text.disabled { opacity: 0.4; pointer-events: none; }

    .select-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 10px; font-size: 14px; }
    .select-label { color: var(--primary-text-color); }
    .custom-select { background: var(--card-background-color, #1e1e1e); color: var(--primary-text-color); border: 1px solid var(--divider-color); padding: 6px 10px; border-radius: 4px; font-size: 13px; cursor: pointer; outline: none; }

    .help-text { font-size: 12px; opacity: 0.6; margin: 4px 0 8px 0; line-height: 1.2; font-style: italic; transition: opacity 0.2s ease; }
    `; }
}
customElements.define("compact-team-tracker-editor", CompactTeamTrackerEditor);

// --- KARTE ---
class CompactTeamTracker extends LitElement {
  static get properties() {
    return {
      hass: {},
      config: {},
      _currentSlide: { type: Number },
      _now: { type: Object },
      _activeAlerts: { type: Object },
      _isPaused: { type: Boolean }
    };
  }

  constructor() {
    super();
    this._currentSlide = 0;
    this._touchStartX = 0;
    this._touchEndX = 0;
    this._now = new Date();
    this._timer = null;
    this._scoresCache = {};
    this._activeAlerts = {};
    this._alertTimeouts = {};
    this._isPaused = false;
  }

  connectedCallback() {
    super.connectedCallback();
    this._timer = setInterval(() => {
      this._now = new Date();
      this.requestUpdate();
    }, 1000);
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    if (this._timer) {
      clearInterval(this._timer);
      this._timer = null;
    }
    Object.values(this._alertTimeouts).forEach(t => clearTimeout(t));
    this._alertTimeouts = {};
  }

  updated(changedProps) {
    super.updated(changedProps);
    if (changedProps.has("hass") && this.config?.enable_score_alerts) {
      this._checkScoreAlerts();
    }
  }

  _checkScoreAlerts() {
    if (!this.hass || !this.config?.entities) return;

    this.config.entities.forEach(entId => {
      const stateObj = this.hass.states[entId];
      if (!stateObj || stateObj.state !== "IN") return;

      const a = stateObj.attributes || {};
      const scoreStr = `${a.team_score ?? 0}-${a.opponent_score ?? 0}`;
      const prevScore = this._scoresCache[entId];

      if (prevScore !== undefined && prevScore !== scoreStr) {
        triggerHaptic(this, "warning");
        this._activeAlerts = { ...this._activeAlerts, [entId]: true };

        if (this._alertTimeouts[entId]) clearTimeout(this._alertTimeouts[entId]);

        this._alertTimeouts[entId] = setTimeout(() => {
          const newAlerts = { ...this._activeAlerts };
          delete newAlerts[entId];
          this._activeAlerts = newAlerts;
          delete this._alertTimeouts[entId];
          this.requestUpdate();
        }, 5000);
      }
      this._scoresCache[entId] = scoreStr;
    });
  }

  setConfig(config) {
    this.config = config;
  }

  static getConfigElement() { return document.createElement("compact-team-tracker-editor"); }
  static getStubConfig() { return { entities: [], layout: "standard", show_league: true, show_event_name: true, show_day_of_week: false, remember_slide: false, only_today: false, hide_offseason: false, slider: false, slider_control: "swipe", future_days: 90, team_colors: {}, blurred_entities: {}, home_team_position: "left", score_delimiter: ":", time_format: "24h", date_format: "DD.MM.YYYY", logo_shadow: false, show_location: true, show_tv_network: true, enable_score_alerts: false }; }

  get _lang() {
    const rawLang = this.hass?.locale?.language || this.hass?.language || 'en';
    const langCode = rawLang.split('-')[0].toLowerCase();
    const activeDict = LANG[langCode] || LANG['en'];
    const fallbackDict = LANG['en'];

    return new Proxy(activeDict, {
      get(target, prop) {
        if (prop in target && target[prop] !== undefined) {
          return target[prop];
        }
        return fallbackDict[prop] !== undefined ? fallbackDict[prop] : prop;
      }
    });
  }

  _getMatchKey(stateObj) {
    if (!stateObj) return '';
    const a = stateObj.attributes || {};
    const tAbbr = a.team_abbr || a.team_name || '';
    const oAbbr = a.opponent_abbr || a.opponent_name || '';
    const dateStr = a.date ? a.date.split('T')[0] : '';
    const leagueStr = a.league || a.league_name || a.sport || '';
    if (oAbbr && dateStr) {
      return `${leagueStr}-${tAbbr}-${oAbbr}-${dateStr}`;
    }
    return stateObj.entity_id;
  }

  _saveActiveSlideKey(matchKey) {
    if (!this.config?.remember_slide) return;
    try {
      const storageKey = `ctt_slide_${this.config.entities?.join('_') || 'default'}`;
      localStorage.setItem(storageKey, matchKey);
    } catch (e) {
      console.warn("Team Tracker: Fehler beim Speichern des aktiven Slides", e);
    }
  }

  _getSavedActiveSlideKey() {
    if (!this.config?.remember_slide) return null;
    try {
      const storageKey = `ctt_slide_${this.config.entities?.join('_') || 'default'}`;
      return localStorage.getItem(storageKey);
    } catch (e) {
      return null;
    }
  }

  _formatKickoffIn(dateStr, t) {
    if (!dateStr) return { str: '', isLiveTimer: false };
    const kDate = new Date(dateStr);
    if (isNaN(kDate.getTime())) return { str: '', isLiveTimer: false };

    const diffMs = kDate.getTime() - this._now.getTime();

    // Option: Wochentag statt verbleibender Zeit anzeigen
    if (this.config?.show_day_of_week && diffMs > 0) {
      const rawLang = this.hass?.locale?.language || this.hass?.language || 'de';
      const dayName = kDate.toLocaleDateString(rawLang, { weekday: 'long' });
      const formattedDay = dayName.charAt(0).toUpperCase() + dayName.slice(1);
      return { str: formattedDay, isLiveTimer: false };
    }

    if (diffMs > 0 && diffMs <= 60 * 60 * 1000) {
      const totalSec = Math.floor(diffMs / 1000);
      const m = String(Math.floor(totalSec / 60)).padStart(2, '0');
      const s = String(totalSec % 60).padStart(2, '0');
      return { str: `${m}:${s}`, isLiveTimer: true };
    }

    const diffHours = Math.round(diffMs / (1000 * 60 * 60));
    const diffDays = Math.ceil(diffMs / (1000 * 60 * 60 * 24));

    if (diffHours < 1 && diffHours >= 0) {
      return { str: t.in_less_than_hour || '< 1h', isLiveTimer: false };
    } else if (diffHours < 24 && diffHours >= 1) {
      const val = diffHours === 1
      ? (t.in_hour || 'in 1 hour')
      : (t.in_hours || 'in {hours} hours').replace('{hours}', diffHours);
      return { str: val, isLiveTimer: false };
    } else if (diffDays === 1) {
      return { str: t.in_day || 'in 1 day', isLiveTimer: false };
    } else if (diffDays > 1) {
      return { str: (t.in_days || 'in {days} days').replace('{days}', diffDays), isLiveTimer: false };
    }
    return { str: '', isLiveTimer: false };
  }

  _formatDateTime(dateStr, t) {
    if (!dateStr) return { timeStr: '--:--', fullDateStr: '', shortDateStr: '', formattedDateTime: '' };

    const kDate = new Date(dateStr);
    if (isNaN(kDate.getTime())) return { timeStr: '--:--', fullDateStr: '', shortDateStr: '', formattedDateTime: '' };

    const is12h = this.config.time_format === '12h';
    const dateFormat = this.config.date_format || 'DD.MM.YYYY';

    const day = String(kDate.getDate()).padStart(2, '0');
    const month = String(kDate.getMonth() + 1).padStart(2, '0');
    const year = kDate.getFullYear();

    let fullDateStr = `${day}.${month}.${year}`;
    let shortDateStr = `${day}.${month}`;

    if (dateFormat === 'DD/MM/YYYY') {
      fullDateStr = `${day}/${month}/${year}`;
      shortDateStr = `${day}/${month}`;
    } else if (dateFormat === 'MM/DD/YYYY') {
      fullDateStr = `${month}/${day}/${year}`;
      shortDateStr = `${month}/${day}`;
    }

    let timeStr = '';
    if (is12h) {
      let hours = kDate.getHours();
      const minutes = String(kDate.getMinutes()).padStart(2, '0');
      const ampm = hours >= 12 ? 'PM' : 'AM';
      hours = hours % 12;
      hours = hours ? hours : 12;
      timeStr = `${hours}:${minutes}${ampm}`;
    } else {
      const hours = String(kDate.getHours()).padStart(2, '0');
      const minutes = String(kDate.getMinutes()).padStart(2, '0');
      timeStr = `${hours}:${minutes}`;
    }

    const clockSuffix = (!is12h && t.clock_suffix !== undefined) ? t.clock_suffix : '';
    const formattedDateTime = `${fullDateStr} • ${timeStr}${clockSuffix}`;

    return { timeStr, fullDateStr, shortDateStr, formattedDateTime };
  }

  _prevSlide(max, displayList) {
    triggerHaptic(this);
    const newIdx = (this._currentSlide > 0) ? this._currentSlide - 1 : max - 1;
    this._currentSlide = newIdx;
    if (displayList && displayList[newIdx]) {
      this._saveActiveSlideKey(this._getMatchKey(displayList[newIdx]));
    }
  }

  _nextSlide(max, displayList) {
    triggerHaptic(this);
    const newIdx = (this._currentSlide < max - 1) ? this._currentSlide + 1 : 0;
    this._currentSlide = newIdx;
    if (displayList && displayList[newIdx]) {
      this._saveActiveSlideKey(this._getMatchKey(displayList[newIdx]));
    }
  }

  _setSlide(idx, displayList) {
    triggerHaptic(this);
    this._currentSlide = idx;
    if (displayList && displayList[idx]) {
      this._saveActiveSlideKey(this._getMatchKey(displayList[idx]));
    }
  }

  _handleTouchStart(e) {
    this._touchStartX = e.clientX ?? e.changedTouches?.[0]?.screenX ?? 0;
  }

  _handleTouchEnd(e, max, displayList) {
    this._touchEndX = e.clientX ?? e.changedTouches?.[0]?.screenX ?? this._touchStartX;
    const diff = this._touchStartX - this._touchEndX;
    if (Math.abs(diff) > 40) {
      if (diff > 0) {
        this._nextSlide(max, displayList);
      } else {
        this._prevSlide(max, displayList);
      }
    }
  }

  _togglePause(e) {
    if (e) e.stopPropagation();
    this._isPaused = !this._isPaused;
    this.requestUpdate();
  }

  _resolveBackgroundColor(stateObj) {
    const colors = this.config.team_colors || {};
    const prioId = this.config.priority_entity;

    if (prioId && colors[prioId]) {
      const prioState = this.hass.states[prioId];
      if (prioState && prioState.attributes) {
        const pAttr = prioState.attributes;
        const sAttr = stateObj.attributes;
        if (
          stateObj.entity_id === prioId ||
          (pAttr.team_abbr && (pAttr.team_abbr === sAttr.team_abbr || pAttr.team_abbr === sAttr.opponent_abbr))
        ) {
          return colors[prioId];
        }
      }
    }

    if (colors[stateObj.entity_id]) {
      return colors[stateObj.entity_id];
    }

    const entities = this.config.entities || [];
    for (const entId of entities) {
      if (colors[entId]) {
        const entState = this.hass.states[entId];
        if (entState && entState.attributes && entState.attributes.team_abbr) {
          const abbr = entState.attributes.team_abbr;
          if (abbr === stateObj.attributes.team_abbr || abbr === stateObj.attributes.opponent_abbr) {
            return colors[entId];
          }
        }
      }
    }

    return null;
  }

  _cleanName(abbr, name, friendlyName = '') {
    if (name && name.trim() !== "" && name.trim() !== "*") return name;
    if (abbr && abbr.trim() !== "" && abbr.trim() !== "*") return abbr;

    if (friendlyName) {
      const cleaned = friendlyName
      .replace(/(teamtracker|tracker)/gi, '')
      .split('-').pop()
      .trim();
      if (cleaned) return cleaned;
    }

    return "TBD";
  }

  _resolveAthleteData(a, isOpponent = false) {
    if (!a) return { mainLogo: null, name: "-", score: "-", isHeadshot: false };

    const prefix = isOpponent ? "opponent_" : "team_";
    let headshot = a[`${prefix}athlete_headshot`] || a[`${prefix}headshot`] || a[`${prefix}player_headshot`] || null;

    const rawLogo = a[`${prefix}logo`] || a[`${prefix}team_logo`] || a.logo || a.entity_picture || a.icon || null;
    const id = a[`${prefix}id`] || a[`${prefix}athlete_id`] || a[`${prefix}player_id`] || a.athlete_id || a.player_id || null;
    const sport = (a.sport || a.league || "").toLowerCase();

    const isIndividualSport = sport.includes("mma") || sport.includes("ufc") || sport.includes("tennis") ||
    sport.includes("golf") || sport.includes("racing") || sport.includes("f1") ||
    sport.includes("rpm") || sport.includes("nascar") || sport.includes("indycar");

    if (!headshot && id && isIndividualSport) {
      let sportKey = "rpm";
      if (sport.includes("mma") || sport.includes("ufc")) sportKey = "mma";
      else if (sport.includes("tennis")) sportKey = "tennis";
      else if (sport.includes("golf")) sportKey = "golf";

      headshot = `https://a.espncdn.com/i/headshots/${sportKey}/players/full/${id}.png`;
    }

    const flag = a[`${prefix}flag`] || a[`${prefix}country_flag`] || (headshot && rawLogo ? rawLogo : null);
    let mainLogo = (isIndividualSport && headshot) ? headshot : (rawLogo || headshot);

    if (!mainLogo) {
      mainLogo = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='40' height='40' viewBox='0 0 24 24'><path fill='%23888888' opacity='0.3' d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8 8z'/></svg>";
    }

    let rawName = a[`${prefix}name`] || a.name || a.friendly_name || "";
    let rawAbbr = a[`${prefix}abbr`] || a.abbr || "";

    if (rawName.toUpperCase() === "TBD" || rawName.toUpperCase() === "TBA") {
      rawName = "Noch offen (TBD)";
      rawAbbr = "TBD";
    }

    const name = this._cleanName(rawAbbr, rawName);
    const isHeadshot = isIndividualSport && !!headshot;

    return {
      mainLogo: mainLogo,
      flag: (mainLogo && flag && mainLogo !== flag) ? flag : null,
      name: name,
      score: a[`${prefix}score`] ?? "-",
      rec: a[`${prefix}record`] || null,
      isHeadshot: isHeadshot
    };
  }

  _resolveBestTeamLogo(stateObj) {
    const a = stateObj.attributes || {};
    const d = this._resolveAthleteData(a, false);
    if (d.mainLogo) return d.mainLogo;

    if (a.team_logo) return a.team_logo;
    if (a.entity_picture) return a.entity_picture;

    const myAbbr = a.team_abbr;
    const myId = a.team_id;
    const entities = this.config.entities || [];

    for (const entId of entities) {
      if (entId === stateObj.entity_id) continue;
      const otherState = this.hass.states[entId];
      if (otherState && otherState.attributes) {
        const oAttr = otherState.attributes;
        const isMatch = (myAbbr && myAbbr !== "*" && (oAttr.team_abbr === myAbbr || oAttr.opponent_abbr === myAbbr)) ||
        (myId && (oAttr.team_id === myId || oAttr.opponent_id === myId));

        if (isMatch) {
          if (oAttr.team_abbr === myAbbr && oAttr.team_logo) return oAttr.team_logo;
          if (oAttr.opponent_abbr === myAbbr && oAttr.opponent_logo) return oAttr.opponent_logo;
        }
      }
    }

    if (a.sport && a.team_id) {
      return `https://a.espncdn.com/i/teamlogos/${a.sport.toLowerCase()}/500/${a.team_id}.png`;
    }

    return null;
  }

  _getMatchSides(a) {
    const sport = (a.sport || a.league || "").toLowerCase();
    const isRacingOrEvent = !a.opponent_name && !a.opponent_abbr && (a.position !== undefined || a.event_name);
    const isIndividual = isRacingOrEvent || ((sport.includes("mma") || sport.includes("ufc") || sport.includes("tennis") || sport.includes("golf") || sport.includes("boxing") || sport.includes("racing") || sport.includes("f1")) && (!!a.athlete_id || !!a.player_id || !!a.team_athlete_headshot));

    if (isRacingOrEvent) {
      const athlete = this._resolveAthleteData(a, false);
      return {
        isRacing: true,
        isIndividual: true,
        team: {
          mainLogo: athlete.mainLogo || a.league_logo,
          flag: athlete.flag,
          name: athlete.name,
          pos: a.position !== undefined ? a.position : null,
          rec: a.team_record || null,
          isHeadshot: athlete.isHeadshot
        }
      };
    }

    let isHome = true;
    if (a.team_homeaway === 'away') {
      isHome = false;
    }

    const teamData = this._resolveAthleteData(a, false);
    const oppData = this._resolveAthleteData(a, true);

    const homeSide = isHome ? teamData : oppData;
    const awaySide = isHome ? oppData : teamData;

    const isHomeLeft = (this.config.home_team_position || 'left') === 'left';
    return {
      isRacing: false,
      isIndividual: isIndividual || teamData.isHeadshot || oppData.isHeadshot,
      left: isHomeLeft ? homeSide : awaySide,
      right: isHomeLeft ? awaySide : homeSide
    };
  }

  render() {
    if (!this.hass) return html``;
    const t = this._lang;
    const entities = this.config.entities || [];

    if (entities.length === 0) {
      return html`
      <ha-card style="padding: 16px; text-align: center; color: var(--secondary-text-color); font-style: italic;">
      ${t.no_entities}
      </ha-card>
      `;
    }

    const states = entities
    .map(id => this.hass.states[id])
    .filter(s => s && s.attributes && (s.attributes.team_abbr || s.attributes.team_name || s.attributes.league || s.attributes.sport));

    if (states.length === 0) {
      return html`<ha-card style="padding: 16px; text-align: center; opacity: 0.5;">(Warte auf Sensordaten...)</ha-card>`;
    }

    const prioId = this.config.priority_entity;
    const sortedStates = [...states].sort((a, b) => {
      const timeA = a.attributes.date ? new Date(a.attributes.date).getTime() : 9999999999999;
      const timeB = b.attributes.date ? new Date(b.attributes.date).getTime() : 9999999999999;
      if (timeA !== timeB) return timeA - timeB;
      if (a.entity_id === prioId && b.entity_id !== prioId) return -1;
      if (b.entity_id === prioId && a.entity_id !== prioId) return 1;
      return 0;
    });

    const seenMatches = new Set();
    const uniqueStates = [];

    for (const s of sortedStates) {
      const a = s.attributes;
      const hasOpponent = !!(a.opponent_abbr || a.opponent_name);
      const hasDate = !!a.date;
      const tAbbr = a.team_abbr || a.team_name || '';
      const oAbbr = a.opponent_abbr || a.opponent_name || '';

      if (hasOpponent && hasDate) {
        const dateStr = a.date.split('T')[0];
        const leagueStr = a.league || a.league_name || a.sport || '';
        const matchId = `${leagueStr}-${tAbbr}-${oAbbr}-${dateStr}`;
        const matchIdReverse = `${leagueStr}-${oAbbr}-${tAbbr}-${dateStr}`;

        if (!seenMatches.has(matchId) && !seenMatches.has(matchIdReverse)) {
          seenMatches.add(matchId);
          uniqueStates.push(s);
        }
      } else {
        const fallbackKey = s.entity_id;
        if (!seenMatches.has(fallbackKey)) {
          seenMatches.add(fallbackKey);
          uniqueStates.push(s);
        }
      }
    }

    const todayStr = new Date().toISOString().split('T')[0];
    let filteredList = uniqueStates.filter(s => {
      const a = s.attributes;
      const isRacing = !a.opponent_name && !a.opponent_abbr && (a.position !== undefined || a.event_name);
      const isOffSeason = s.state === 'NOT_FOUND' || s.state === 'BYE' || (!isRacing && !a.opponent_abbr && !a.opponent_name && !a.date);

      if (this.config.hide_offseason === true && isOffSeason) {
        return false;
      }

      const eventTime = a.date ? new Date(a.date).getTime() : NaN;
      const nowTime = Date.now();
      const futureDays = Math.max(1, Number(this.config.future_days ?? 90) || 90);
      if (Number.isFinite(eventTime) && eventTime > nowTime && s.state !== 'IN' && s.state !== 'POST') {
        return eventTime <= nowTime + futureDays * 86400000;
      }

      if (this.config.only_today === true && s.state === 'POST') {
        return a.date?.split('T')[0] === todayStr;
      }

      return true;
    });

    let displayList = filteredList;
    if (this.config.show_next_only && !this.config.slider && filteredList.length > 0) {
      displayList = [filteredList[0]];
    }

    if (displayList.length === 0) {
      const days = Math.max(1, Number(this.config.future_days ?? 90) || 90);
      const emptyMessage = t.no_events_in_window.replace('{days}', days);
      return html`
      <ha-card class="empty-events-card">
      <div class="empty-events-icon"><ha-icon icon="mdi:calendar-search"></ha-icon></div>
      <div class="empty-events-title">${t.no_upcoming_games}</div>
      <div class="empty-events-message">${emptyMessage}</div>
      </ha-card>
      `;
    }

    if (this.config.slider && displayList.length > 1) {
      if (this.config.remember_slide) {
        const savedMatchKey = this._getSavedActiveSlideKey();
        if (savedMatchKey) {
          const savedIndex = displayList.findIndex(s => this._getMatchKey(s) === savedMatchKey);
          if (savedIndex !== -1) {
            this._currentSlide = savedIndex;
          } else if (this._currentSlide >= displayList.length) {
            this._currentSlide = 0;
          }
        } else if (this._currentSlide >= displayList.length) {
          this._currentSlide = 0;
        }
      } else if (this._currentSlide >= displayList.length) {
        this._currentSlide = 0;
      }

      return html`
      <ha-card
      class="slider-card"
      @click="${this._togglePause}"
      @pointerdown="${(e) => this.config.slider_control !== 'arrows' && e.pointerType === 'touch' && this._handleTouchStart(e)}"
      @pointerup="${(e) => this.config.slider_control !== 'arrows' && e.pointerType === 'touch' && this._handleTouchEnd(e, displayList.length, displayList)}">

      <div class="slider-track ${this._isPaused ? 'paused' : ''}" style="transform: translateX(-${this._currentSlide * 100}%);">
      ${displayList.map(stateObj => {
        const slideBg = this._resolveBackgroundColor(stateObj);
        const slideStyle = slideBg ? `background-color: ${slideBg};` : '';
        return html`
        <div class="slider-slide" style="${slideStyle}">
        <div class="${this.config.layout === 'ultra' ? 'ultra-mode' : ''}">
        ${this.renderCardContent(stateObj, t, true)}
        </div>
        </div>
        `;
      })}
      </div>

      <div class="slider-nav ${this.config.slider_control === 'arrows' ? 'arrows-nav' : 'swipe-nav'}" @click="${(e) => e.stopPropagation()}">
      ${this.config.slider_control === 'arrows' ? html`
      <button class="nav-arrow left" @click="${() => this._prevSlide(displayList.length, displayList)}">&#10094;</button>
      ` : html``}
      <div class="slider-dots">
      ${displayList.map((_, idx) => html`
        <span
        class="dot-indicator ${idx === this._currentSlide ? 'active' : ''}"
        @click="${() => this._setSlide(idx, displayList)}">
        </span>
        `)}
        </div>
        ${this.config.slider_control === 'arrows' ? html`
        <button class="nav-arrow right" @click="${() => this._nextSlide(displayList.length, displayList)}">&#10095;</button>
        ` : html``}
        </div>
        </ha-card>
        `;
    }

    return html`
    <ha-card>
    <div class="${this.config.layout === 'ultra' ? 'ultra-mode' : ''}">
    ${displayList.map((stateObj, index) => html`
      ${this.renderCardContent(stateObj, t, false)}${index < displayList.length - 1 ? html`<div class="spacer"></div>` : ''}
      `)}
      </div>
      </ha-card>
      `;
  }

  renderCardContent(stateObj, t, isInsideSlider) {
    const a = stateObj.attributes;
    const isRacing = !a.opponent_name && !a.opponent_abbr && (a.position !== undefined || a.event_name);
    const isOffSeason = stateObj.state === 'NOT_FOUND' || stateObj.state === 'BYE' || (!isRacing && !a.opponent_abbr && !a.opponent_name && !a.date);

    if (isOffSeason) {
      return this.config.layout === 'ultra'
      ? this.renderUltraNoMatch(stateObj, t, isInsideSlider)
      : this.renderNoMatch(stateObj, t, isInsideSlider);
    }
    return this.config.layout === 'ultra'
    ? this.renderUltraMatch(stateObj, t, isInsideSlider)
    : this.renderMatch(stateObj, t, isInsideSlider);
  }

  renderNoMatch(entityObj, t, isInsideSlider = false) {
    const a = entityObj.attributes || {};
    const s = entityObj.state;
    const customBg = isInsideSlider ? null : this._resolveBackgroundColor(entityObj);
    const customStyle = customBg ? `background-color: ${customBg};` : '';
    const showLeague = this.config.show_league !== false;
    const showEventName = this.config.show_event_name !== false;

    const logoUrl = a.team_logo
    || a.entity_picture
    || a.team_athlete_headshot
    || a.athlete_headshot
    || this._resolveBestTeamLogo(entityObj);

    const shadowClass = this.config.logo_shadow ? 'custom-logo-shadow' : '';

    const teamName = this._cleanName(a.team_abbr, a.team_name, a.friendly_name);

    const { formattedDateTime } = this._formatDateTime(a.date, t);
    const kickoffInfo = this._formatKickoffIn(a.date, t);

    return html`
    <div class="card-wrapper off-season-card" style="${customStyle}">
    ${showLeague ? html`
      <div class="header-bg">
      <div class="header">
      <div class="league-box">
      ${a.league_logo ? html`<img src="${a.league_logo}" class="league-logo" @error="${e => e.target.style.display='none'}">` : ''}
      <span>${a.league_name || a.league || ''}</span>
      </div>
      </div>
      </div>
      ` : ''}

      ${showEventName && a.event_name && a.event_name !== (a.league_name || a.league) ? html`
        <div class="event-name-banner">${a.event_name}</div>
        ` : ''}

        <div class="content no-match-content ${!showLeague && (!showEventName || !a.event_name) ? 'extra-padding' : ''}">
        <div class="no-match-logo-wrap">
        ${logoUrl ? html`
          <img src="${logoUrl}" class="team-logo off-season-logo ${shadowClass}" @error="${e => e.target.style.display='none'}">` : html`
          <ha-icon icon="mdi:shield-outline" class="off-season-icon-fallback"></ha-icon>`}
          </div>
          <div class="no-match-message">
          <div class="no-match-team-name">${teamName}</div>
          <div class="no-match-title">
          ${s === 'BYE' ? t.bye_week : t.no_upcoming_games}
          ${kickoffInfo.str ? html` <span style="font-weight: 400; opacity: 0.85;">(${kickoffInfo.str})</span>` : ''}
          </div>
          ${formattedDateTime ? html`
            <div class="no-match-date" style="font-size: 11px; opacity: 0.75; margin-top: 3px; font-weight: 600;">
            ${formattedDateTime}
            </div>
            ` : ''}
            </div>
            </div>
            </div>
            `;
  }

  renderUltraNoMatch(entityObj, t, isInsideSlider = false) {
    const a = entityObj.attributes || {};
    const s = entityObj.state;
    const customBg = isInsideSlider ? null : this._resolveBackgroundColor(entityObj);
    const customStyle = customBg ? `background-color: ${customBg};` : '';

    const logoUrl = a.team_logo
    || a.entity_picture
    || a.team_athlete_headshot
    || a.athlete_headshot
    || this._resolveBestTeamLogo(entityObj);

    const shadowClass = this.config.logo_shadow ? 'custom-logo-shadow' : '';

    const teamName = this._cleanName(a.team_abbr, a.team_name, a.friendly_name);

    return html`
    <div class="ultra-wrapper ultra-off-season" style="${customStyle}">
    <div class="ultra-team left">
    ${logoUrl ? html`<img src="${logoUrl}" class="ultra-logo ${shadowClass}" @error="${e => e.target.style.display='none'}">` : html`<ha-icon icon="mdi:shield-outline" style="--mdc-icon-size: 20px; opacity: 0.6;"></ha-icon>`}
    <span class="ultra-abbr">${teamName}</span>
    </div>
    <div class="ultra-info">
    <span class="ultra-subtext" style="opacity: 0.95; font-size: 11px; font-weight: bold;">
    ${s === 'BYE' ? t.bye_week : t.no_upcoming_games}
    </span>
    </div>
    <div class="ultra-team right">
    ${a.league_logo ? html`<img src="${a.league_logo}" class="ultra-logo" style="opacity: 0.7;" @error="${e => e.target.style.display='none'}">` : ''}
    </div>
    </div>
    `;
  }

  _renderLogoBox(side, shadowClass, isUltra = false) {
    const isTBD = !side.mainLogo || side.name === "TBD";
    const logoClass = isUltra
    ? `ultra-logo ${side.isHeadshot ? 'individual-headshot' : ''} ${shadowClass}`
    : `team-logo ${side.isHeadshot ? 'individual-headshot' : ''} ${shadowClass}`;
    const flagClass = isUltra ? "flag-circle-badge-ultra" : "flag-circle-badge";
    const fallbackClass = isUltra ? "tbd-placeholder-ultra" : "tbd-placeholder";

    return html`
    <div class="${isUltra ? 'ultra-logo-wrap' : 'logo-badge-container'}">
    ${!isTBD ? html`
      <img src="${side.mainLogo}" class="${logoClass}" @error="${(e) => { e.target.style.display = 'none'; e.target.nextElementSibling?.classList.remove('has-img'); }}">
      ${side.flag ? html`<img src="${side.flag}" class="${flagClass}" @error="${e => e.target.style.display='none'}">` : ''}
      ` : html`
      <div class="${fallbackClass}">
      <ha-icon icon="mdi:help" style="${isUltra ? '--mdc-icon-size: 16px;' : '--mdc-icon-size: 24px;'} opacity: 0.6;"></ha-icon>
      </div>
      `}
      </div>
      `;
  }

  renderMatch(entityObj, t, isInsideSlider = false) {
    const a = entityObj.attributes;
    const s = entityObj.state;
    const sides = this._getMatchSides(a);

    const rawDelim = this.config.score_delimiter || ':';
    const delim = rawDelim === 'none' ? '\u00A0\u00A0\u00A0\u00A0' : ` ${rawDelim} `;

    const { timeStr, fullDateStr } = this._formatDateTime(a.date, t);
    const kickoffInfo = this._formatKickoffIn(a.date, t);

    const showLeague = this.config.show_league !== false;
    const showEventName = this.config.show_event_name !== false;
    const showLastPlay = this.config.show_last_play !== false;
    const showLocation = this.config.show_location !== false;
    const showTv = this.config.show_tv_network !== false;
    const marqueeEnabled = this.config.last_play_marquee === true;
    const shadowClass = this.config.logo_shadow ? 'custom-logo-shadow' : '';
    const hasScoreAlert = this._activeAlerts[entityObj.entity_id] === true;

    const isBlurred = !!(this.config.blurred_entities && this.config.blurred_entities[entityObj.entity_id]);
    const leftScore = isBlurred ? 0 : (sides.left.score !== undefined ? sides.left.score : 0);
    const rightScore = isBlurred ? 0 : (sides.right.score !== undefined ? sides.right.score : 0);
    const racingPos = isBlurred ? "0" : (sides.team?.pos || '-');

    const customBg = isInsideSlider ? null : this._resolveBackgroundColor(entityObj);
    const customStyle = customBg ? `background-color: ${customBg};` : '';

    const hasLocation = showLocation && (a.venue || a.location);
    const hasTv = showTv && (a.tv_network || a.broadcast);
    const hasLastPlay = showLastPlay && s === 'IN' && a.last_play;
    const hasFooterContent = hasLocation || hasTv || hasLastPlay;

    return html`
    <div class="card-wrapper ${this._isPaused ? 'paused' : ''}" style="${customStyle}"
    @click="${this._togglePause}">
    ${showLeague || s === 'IN' ? html`
      <div class="header-bg">
      <div class="header ${!showLeague ? 'no-league' : ''}">
      ${showLeague ? html`
        <div class="league-box">${a.league_logo ? html`<img src="${a.league_logo}" class="league-logo" @error="${e => e.target.style.display='none'}">` : ''}<span>${a.league_name || a.league || ''}</span></div>
        ` : ''}
        ${s === 'IN' ? html`<div class="live-status"><span class="dot"></span> ${t.live} / ${a.clock || 'LIVE'}</div>` : (s === 'POST' ? html`<div class="status-post">${t.finished}</div>` : '')}
        </div>
        </div>
        ` : ''}

        ${showEventName && a.event_name && a.event_name !== (a.league_name || a.league) ? html`
          <div class="event-name-banner">${a.event_name}</div>
          ` : ''}

          <div class="content ${!showLeague && s !== 'IN' && (!showEventName || !a.event_name) ? 'extra-padding' : ''}">
          ${sides.isRacing ? html`
            <div class="team-box single-side">
            ${this._renderLogoBox(sides.team, shadowClass, false)}
            <div class="name">${sides.team.name}</div>${sides.team.rec ? html`<div class="record">${sides.team.rec}</div>` : ''}
            </div>
            <div class="score-area">
            ${s === 'PRE'
              ? html`<div class="kickoff-wrapper"><div class="kickoff-time">${timeStr}</div><div class="kickoff-date ${kickoffInfo.isLiveTimer ? 'live-timer' : ''}">${kickoffInfo.str}</div>${fullDateStr ? html`<div class="kickoff-exact">(${fullDateStr})</div>` : ''}</div>`
              : html`<div class="racing-pos-box"><span class="racing-pos-label">${t.pos}</span><span class="score-nums ${s === 'IN' ? 'live-score' : ''} ${hasScoreAlert ? 'score-alert-active' : ''} ${isBlurred ? 'spoiler-blur' : ''}">${racingPos}</span></div>`
            }
            </div>
            ` : html`
            <div class="team-box">
            ${this._renderLogoBox(sides.left, shadowClass, false)}
            <div class="name">${sides.left.name}</div>${this.config.show_record && sides.left.rec ? html`<div class="record">${sides.left.rec}</div>` : ''}
            </div>
            <div class="score-area">
            ${s === 'PRE'
              ? html`<div class="kickoff-wrapper"><div class="kickoff-time">${timeStr}</div><div class="kickoff-date ${kickoffInfo.isLiveTimer ? 'live-timer' : ''}">${kickoffInfo.str}</div>${fullDateStr ? html`<div class="kickoff-exact">(${fullDateStr})</div>` : ''}</div>`
              : html`<div class="score-nums ${s === 'IN' ? 'live-score' : ''} ${hasScoreAlert ? 'score-alert-active' : ''} ${isBlurred ? 'spoiler-blur' : ''}">${leftScore}${delim}${rightScore}</div>`
            }
            </div>
            <div class="team-box">
            ${this._renderLogoBox(sides.right, shadowClass, false)}
            <div class="name">${sides.right.name}</div>${this.config.show_record && sides.right.rec ? html`<div class="record">${sides.right.rec}</div>` : ''}
            </div>
            `}
            </div>

            ${hasFooterContent ? html`
              <div class="info-footer">
              ${hasLocation ? html`
                <div class="venue">${a.venue || ''}${a.location ? (a.venue ? `, ${a.location}` : a.location) : ''}</div>
                ` : ''}
                ${hasTv ? html`
                  <div class="tv-network"><ha-icon icon="mdi:television" class="tv-icon"></ha-icon>${a.tv_network || a.broadcast}</div>
                  ` : ''}
                  ${hasLastPlay ? html`
                    <div class="play-container ${marqueeEnabled ? 'marquee' : 'multiline'}">
                    <div class="play">${a.last_play}</div>
                    </div>
                    ` : ''}
                    </div>
                    ` : ''}
                    </div>
                    `;
  }

  renderUltraMatch(entityObj, t, isInsideSlider = false) {
    const a = entityObj.attributes;
    const s = entityObj.state;
    const sides = this._getMatchSides(a);

    const rawDelim = this.config.score_delimiter || ':';
    const delim = rawDelim === 'none' ? '\u00A0\u00A0\u00A0\u00A0' : rawDelim;

    const shadowClass = this.config.logo_shadow ? 'custom-logo-shadow' : '';

    const { timeStr, shortDateStr } = this._formatDateTime(a.date, t);
    const kickoffInfo = this._formatKickoffIn(a.date, t);

    const isBlurred = !!(this.config.blurred_entities && this.config.blurred_entities[entityObj.entity_id]);
    const leftScore = isBlurred ? 0 : (sides.left.score !== undefined ? sides.left.score : 0);
    const rightScore = isBlurred ? 0 : (sides.right.score !== undefined ? sides.right.score : 0);
    const racingPos = isBlurred ? "0" : (sides.team?.pos || '-');

    const customBg = isInsideSlider ? null : this._resolveBackgroundColor(entityObj);
    const customStyle = customBg ? `background-color: ${customBg};` : '';
    const hasScoreAlert = this._activeAlerts[entityObj.entity_id] === true;

    return html`
    <div class="ultra-wrapper ${s === 'IN' ? 'live-border' : ''}" style="${customStyle}">
    ${sides.isRacing ? html`
      <div class="ultra-team left">
      ${this._renderLogoBox(sides.team, shadowClass, true)}
      <span class="ultra-abbr">${sides.team.name}</span>
      </div>
      <div class="ultra-info">
      ${s === 'PRE'
        ? html`<span class="ultra-main-text">${shortDateStr}</span><span class="ultra-subtext ${kickoffInfo.isLiveTimer ? 'live-timer' : ''}">${kickoffInfo.isLiveTimer ? kickoffInfo.str : (kickoffInfo.str || timeStr)}</span>`
        : html`<span class="ultra-score ${s === 'IN' ? 'live-score' : ''} ${hasScoreAlert ? 'score-alert-active' : ''} ${isBlurred ? 'spoiler-blur' : ''}">${t.pos} ${racingPos}</span><div class="ultra-subtext"><span>${s === 'IN' ? (a.clock || 'LIVE') : t.finished}</span></div>`
      }
      </div>
      <div class="ultra-team right">${a.league_logo ? html`<img src="${a.league_logo}" class="ultra-logo" @error="${e => e.target.style.display='none'}">` : ''}</div>
      ` : html`
      <div class="ultra-team left">
      ${this._renderLogoBox(sides.left, shadowClass, true)}
      <span class="ultra-abbr">${sides.left.name}</span>
      </div>
      <div class="ultra-info">
      ${s === 'PRE'
        ? html`<span class="ultra-main-text">${shortDateStr}</span><span class="ultra-subtext ${kickoffInfo.isLiveTimer ? 'live-timer' : ''}">${kickoffInfo.isLiveTimer ? kickoffInfo.str : (kickoffInfo.str || timeStr)}</span>`
        : html`<span class="ultra-score ${s === 'IN' ? 'live-score' : ''} ${hasScoreAlert ? 'score-alert-active' : ''} ${isBlurred ? 'spoiler-blur' : ''}">${leftScore}${delim}${rightScore}</span><div class="ultra-subtext"><span>${s === 'IN' ? (a.clock || 'LIVE') : t.finished}</span></div>`
      }
      </div>
      <div class="ultra-team right">
      <span class="ultra-abbr">${sides.right.name}</span>${this._renderLogoBox(sides.right, shadowClass, true)}
      </div>
      `}
      </div>
      `;
  }

  static get styles() {
    return css`
    ha-card { overflow: hidden; position: relative; }
    .card-wrapper { width: 100%; max-width: 100%; box-sizing: border-box; overflow: hidden; border-radius: inherit; transition: background-color 0.3s ease; }
    .spacer { height: 1px; background: var(--divider-color); opacity: 0.15; margin: 4px 16px; }
    .header-bg { background: rgba(255, 255, 255, 0.05); padding: 8px 12px; border-bottom: 1px solid rgba(255, 255, 255, 0.05); transition: background-color 0.4s ease; }
    .header { display: flex; justify-content: space-between; align-items: center; font-size: 10px; font-weight: bold; min-height: 20px; }
    .header.no-league { justify-content: center; }
    .league-box { display: flex; align-items: center; }
    .league-logo { width: 18px; height: 18px; object-fit: contain; margin-right: 6px; filter: drop-shadow(0px 0px 0px rgba(255, 255, 255, 1)); }
    .live-status { color: #e74c3c; display: flex; align-items: center; }
    .status-post { opacity: 0.7; }
    .dot { height: 6px; width: 6px; background-color: #e74c3c; border-radius: 50%; display: inline-block; margin-right: 4px; animation: blink 1.5s infinite; }

    /* SPOILER BLUR FILTER */
    .spoiler-blur {
      filter: blur(5px);
      user-select: none;
      pointer-events: none;
    }

    /* VISUAL SCORE ALERT ANIMATIONS */
    .score-alert-active {
      animation: scoreTextFlash 0.5s infinite alternate !important;
      display: inline-block;
    }

    @keyframes scoreTextFlash {
      0% {
        color: var(--primary-text-color);
        transform: scale(1);
        text-shadow: none;
      }
      100% {
        color: #e74c3c;
        transform: scale(1.18);
        text-shadow: 0 0 12px rgba(231, 76, 60, 0.9);
      }
    }

    /* DYNAMIC COUNTDOWN LIVE TIMER */
    .live-timer {
      color: #e74c3c !important;
      font-weight: 900 !important;
      font-family: monospace, sans-serif;
      letter-spacing: 0.5px;
      animation: pulseTimer 2s infinite ease-in-out;
    }
    @keyframes pulseTimer {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.65; }
    }

    /* EVENT NAME BANNER */
    .event-name-banner {
      text-align: center;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.4px;
      color: var(--primary-text-color);
      opacity: 0.9;
      padding: 6px 12px 0;
      line-height: 1.2;
    }

    .content { display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; width: 100%; box-sizing: border-box; }
    .extra-padding { padding-top: 12px; }
    .team-box { flex: 1; display: flex; flex-direction: column; align-items: center; text-align: center; }
    .team-box.single-side { flex: 1.5; }

    .logo-badge-container { position: relative; display: inline-flex; align-items: center; justify-content: center; margin-bottom: 4px; }
    .team-logo { width: 48px; height: 48px; object-fit: contain; }
    .team-logo.individual-headshot { width: 56px; height: 56px; border-radius: 50%; object-fit: cover; }

    /* TBD PLATZHALTER */
    .tbd-placeholder {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      border: 1.5px dashed var(--divider-color, rgba(255,255,255,0.2));
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(128, 128, 128, 0.05);
    }
    .tbd-placeholder-ultra {
      width: 28px;
      height: 28px;
      border-radius: 50%;
      border: 1px dashed var(--divider-color, rgba(255,255,255,0.2));
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(128, 128, 128, 0.05);
    }

    /* KREISRUNDE FLAGGE OBEN RECHTS */
    .flag-circle-badge {
      position: absolute;
      top: -2px;
      right: -6px;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      object-fit: cover;
      border: 1.5px solid var(--card-background-color, #1c1c1e);
      box-shadow: 0 1px 4px rgba(0,0,0,0.4);
      z-index: 2;
    }

    .ultra-logo-wrap { position: relative; display: inline-flex; align-items: center; justify-content: center; }
    .ultra-logo { width: 28px; height: 28px; object-fit: contain; }
    .ultra-logo.individual-headshot { width: 34px; height: 34px; border-radius: 50%; object-fit: cover; }

    .flag-circle-badge-ultra {
      position: absolute;
      top: -3px;
      right: -4px;
      width: 13px;
      height: 13px;
      border-radius: 50%;
      object-fit: cover;
      border: 1px solid var(--card-background-color, #1c1c1e);
      z-index: 2;
    }

    .custom-logo-shadow { filter: drop-shadow(0 0 6px #d3d3d3) !important; }

    .name {
      font-size: 13px;
      font-weight: 800;
      margin-top: 4px;
      max-width: 130px;
      white-space: normal;
      line-height: 1.15;
      word-break: normal;
      text-align: center;
    }
    .record { font-size: 10px; opacity: 0.6; }
    .score-area { flex: 1.5; display: flex; justify-content: center; align-items: center; }
    .kickoff-wrapper { text-align: center; }
    .score-nums { font-size: 30px; font-weight: 900; color: var(--primary-text-color); transition: transform 0.2s ease; }
    .kickoff-time { font-size: 24px; font-weight: 800; line-height: 1; }
    .kickoff-date { font-size: 12px; font-weight: bold; margin-top: 2px; }
    .kickoff-exact { font-size: 10px; opacity: 0.6; }
    .racing-pos-box { display: flex; flex-direction: column; align-items: center; }
    .racing-pos-label { font-size: 11px; font-weight: bold; opacity: 0.7; text-transform: uppercase; }

    /* Off-Season Layout */
    .no-match-content {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 20px;
      padding: 16px 20px;
      min-height: 80px;
    }
    .no-match-logo-wrap {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 56px;
      height: 56px;
      border-radius: 50%;
      flex-shrink: 0;
    }
    .off-season-logo {
      width: 44px;
      height: 44px;
      object-fit: contain;
    }
    .off-season-icon-fallback {
      --mdc-icon-size: 32px;
      color: var(--secondary-text-color);
      opacity: 0.8;
    }
    .no-match-message {
      display: flex;
      flex-direction: column;
      justify-content: center;
      text-align: left;
    }
    .no-match-team-name {
      font-size: 17px;
      font-weight: 800;
      letter-spacing: 0.5px;
      color: var(--primary-text-color);
      line-height: 1.2;
      margin-bottom: 2px;
    }
    .no-match-title {
      font-size: 14px;
      font-weight: 500;
      opacity: 0.85;
      color: var(--primary-text-color);
    }
    .ultra-off-season {
      padding: 12px 16px;
    }

    .info-footer { padding: 4px 12px; border-top: 1px solid var(--divider-color); text-align: center; font-size: 10px; opacity: 0.7; width: 100%; max-width: 100%; box-sizing: border-box; overflow: hidden; word-break: break-word; overflow-wrap: anywhere; }
    .venue { font-weight: bold; margin-bottom: 2px; }
    .tv-network { font-size: 10px; opacity: 0.85; display: inline-flex; align-items: center; justify-content: center; gap: 4px; margin-bottom: 2px; }
    .tv-icon { --mdc-icon-size: 12px; }
    .play-container { width: 100%; max-width: 100%; position: relative; margin-top: 4px; box-sizing: border-box; overflow: hidden; }
    .play-container.marquee { overflow: hidden; white-space: nowrap; }
    .play-container.multiline { white-space: normal; word-break: break-word; overflow-wrap: anywhere; }
    .play { display: inline-block; color: var(--primary-text-color); font-style: normal; max-width: 100%; }

    /* PAUSE STATE FOR SLIDER CONTINUITY & CARDS */
    @media (hover: hover) {
      .card-wrapper:hover .play {
        animation-play-state: paused;
      }
    }
    .card-wrapper.paused .play,
    .slider-track.paused .play { animation-play-state: paused !important; }
    .marquee .play { max-width: none; padding-left: 100%; animation: marquee 15s linear infinite; }

    @keyframes marquee { 0% { transform: translate(0, 0); } 100% { transform: translate(-100%, 0); } }
    .ultra-wrapper { display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; width: 100%; box-sizing: border-box; border-radius: inherit; transition: background-color 0.3s ease; position: relative; }
    .ultra-team { display: flex; align-items: center; gap: 8px; flex: 1; }
    .ultra-team.right { justify-content: flex-end; }

    .ultra-abbr {
      font-size: 13px;
      font-weight: 800;
      max-width: 110px;
      white-space: normal;
      line-height: 1.1;
      word-break: normal;
    }
    .ultra-team.right .ultra-abbr { text-align: right; }

    .ultra-info { flex: 1.2; text-align: center; display: flex; flex-direction: column; line-height: 1.2; }
    .ultra-score, .ultra-main-text { font-size: 18px; font-weight: 900; color: var(--primary-text-color); transition: transform 0.2s ease; }

    .live-score { color: #e74c3c !important; font-weight: 900; }

    .ultra-subtext { font-size: 10px; opacity: 0.7; font-weight: bold; display: flex; flex-direction: column; }

    .live-border::before {
      content: '';
      position: absolute;
      left: 0;
      top: 50%;
      transform: translateY(-50%);
      width: 3.5px;
      height: 34%;
      background-color: #e74c3c;
      border-radius: 0 4px 4px 0;
    }

    @keyframes blink { 0% { opacity: 1; } 50% { opacity: 0.4; } 100% { opacity: 1; } }

    /* SLIDER STYLES */
    .slider-card { overflow: hidden; width: 100%; box-sizing: border-box; padding-bottom: 6px; touch-action: pan-y; }
    .empty-events-card { min-height: 150px; padding: 24px 18px; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; background: linear-gradient(145deg, var(--ha-card-background, var(--card-background-color)), rgba(var(--rgb-primary-color, 3, 169, 244), 0.06)); }
    .empty-events-icon { width: 48px; height: 48px; border-radius: 50%; display: grid; place-items: center; margin-bottom: 12px; color: var(--primary-color); background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.12); }
    .empty-events-icon ha-icon { --mdc-icon-size: 26px; }
    .empty-events-title { font-weight: 600; color: var(--primary-text-color); margin-bottom: 5px; }
    .empty-events-message { font-size: 0.9em; color: var(--secondary-text-color); }
    .slider-track { display: flex; transition: transform 0.3s cubic-bezier(0.25, 1, 0.5, 1); width: 100%; }
    .slider-slide { min-width: 100%; max-width: 100%; width: 100%; flex-shrink: 0; box-sizing: border-box; overflow: hidden; transition: background-color 0.3s ease; }
    .slider-nav { display: flex; align-items: center; justify-content: space-between; padding: 4px 12px 0; border-top: 1px solid rgba(128, 128, 128, 0.1); }
    .slider-nav.swipe-nav { justify-content: center; }
    .nav-arrow { background: none; border: none; font-size: 14px; cursor: pointer; color: var(--primary-text-color); opacity: 0.6; padding: 4px 8px; transition: opacity 0.2s ease; }
    .nav-arrow:hover { opacity: 1; }
    .slider-dots { display: flex; gap: 6px; align-items: center; }
    .dot-indicator { width: 6px; height: 6px; border-radius: 50%; background: var(--primary-text-color); opacity: 0.2; cursor: pointer; transition: all 0.2s ease; }
    .dot-indicator.active { opacity: 0.9; transform: scale(1.3); background: var(--primary-color); }
    `;
  }
}

customElements.define("compact-team-tracker", CompactTeamTracker);
window.customCards = window.customCards || [];
window.customCards.push({ type: "compact-team-tracker", name: "Compact Team Tracker", preview: true });
