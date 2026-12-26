/*
 * Blood Pressure Monitor Card for Home Assistant
 * https://github.com/artech-lab/blood-pressure-monitor-card
 *
 * A dashboard card for blood pressure monitors: the last reading on the bands
 * of the ESH 2023, ESC 2024 or ACC/AHA 2025 guideline, its category, the pulse
 * and a history of the readings by day and by month. Two layouts: "wave" (a
 * waveform that beats with the pulse) and "classic" (the card of version 2).
 *
 * Works out of the box: the card finds the systolic, diastolic and pulse
 * sensors of the monitor by itself (Withings, Omron, Health Connect, ESPHome,
 * any integration). The history comes from the recorder: exact readings while
 * they are kept, long-term statistics for older days. Optional helpers, created
 * from the visual editor, keep an exact and permanent daily history.
 *
 * Copyright (C) 2026 The blood-pressure-monitor-card contributors
 *
 * This program is free software: you can redistribute it and/or modify it
 * under the terms of the GNU General Public License as published by the Free
 * Software Foundation, either version 3 of the License, or (at your option)
 * any later version. This program is distributed in the hope that it will be
 * useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
 * Public License for more details: <https://www.gnu.org/licenses/>.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * The source is UTF-8: only invisible characters are written as \u escapes.
 */

const BPC_VERSION = "3.1.0";
const BPC_TAG = "blood-pressure-monitor-card";
const BPC_EDITOR_TAG = BPC_TAG + "-editor";
const BPC_REPO_URL = "https://github.com/artech-lab/blood-pressure-monitor-card";
const BPC_DOT = "·";
const BPC_DAY = 86400000;
const BPC_HOUR = 3600000;
/* Monitors and cloud integrations update systolic and diastolic separately:
   changes closer than this belong to the same reading. */
const BPC_PAIR_MS = 120000;
/* A daily statistic is a day with readings only if its value moved by more
   than this: a flat day is the previous reading carried over. */
const BPC_FLAT = 0.001;

/* Optional helpers, created by the "Create helpers" button of the editor. Names are
   fixed English strings in every language, so entity ids are predictable and match
   examples/packages/blood_pressure.yaml. The "today" sensors have a value only on
   days with readings: their daily long-term statistics are exact and permanent. */
const BPC_HELPERS = {
  last: { key: "last_entity", name: "Blood pressure last measurement", domain: "input_datetime",
    icon: "mdi:calendar-heart", data: { has_date: true, has_time: true } },
  automation: { name: "Blood pressure record measurement" },
  today: [
    { key: "systolic_today_entity", name: "Blood pressure systolic today", source: "systolic_entity" },
    { key: "diastolic_today_entity", name: "Blood pressure diastolic today", source: "diastolic_entity" }
  ]
};
const BPC_HELPER_KEYS = ["last_entity", "systolic_today_entity", "diastolic_today_entity"];
/* A new input_datetime starts at today 00:00, which would read as "measured today":
   this value means "never measured". Earlier times of the helper are ignored. */
const BPC_NEVER = "2000-01-01 00:00:00";
const BPC_NEVER_MS = Date.UTC(2001, 0, 1);

/* history_days, show_average and show_reference apply to the classic layout only;
   default_period and animate to the wave layout only. */
const BPC_DEFAULTS = {
  layout: "wave",
  default_period: 30,
  animate: true,
  history_days: 60,
  show_history: true,
  show_average: false,
  show_reference: true
};

/* Periods of the wave layout, in days; 365 stands for the last 12 calendar months. */
const BPC_PERIODS = [7, 30, 365];
/* History of the wave layout in px: height, top and bottom of the scale, room for the
   labels on the right, largest width of a drop by period. */
const BPC_CHART = { height: 190, top: 10, bottom: 160, axis: 30, drop: { 7: 22, 30: 9, 365: 18 } };

/* Office blood pressure classifications. "systolic" and "diastolic" hold the
   lower bound (mmHg) of every category after the first. A reading takes the
   higher category reached by either value ("and/or" in all three guidelines).
   A repeated bound means the category in between cannot be reached by that
   value alone: in the ACC/AHA table "elevated" needs a diastolic below 80.
   "scales" (optional) fixes the drawing of the bands: range and segment bounds of
   each value. Without it the bands follow the categories.
   "limits": the two reference lines of the history in the wave layout. */
const BPC_GUIDELINES = {
  // 2023 ESH Guidelines for the management of arterial hypertension.
  esh_2023: {
    categories: ["optimal", "normal", "high_normal", "grade_1_hypertension", "grade_2_hypertension", "grade_3_hypertension"],
    systolic: [120, 130, 140, 160, 180],
    diastolic: [80, 85, 90, 100, 110],
    limits: [140, 90],
    /* Five segments as in the original card: grade 3 has no segment of its own, a
       value >= 180 / 110 sits at the end of the red segment. */
    scales: {
      sys: { min: 90, max: 190, cuts: [120, 130, 140, 160] },
      dia: { min: 50, max: 120, cuts: [80, 85, 90, 100] }
    }
  },
  // 2024 ESC Guidelines for the management of elevated blood pressure and hypertension.
  esc_2024: {
    categories: ["non_elevated", "elevated", "hypertension"],
    systolic: [120, 140],
    diastolic: [70, 90],
    limits: [140, 90]
  },
  // 2025 AHA/ACC guideline for high blood pressure in adults (same categories as 2017).
  acc_aha_2025: {
    categories: ["normal", "elevated", "stage_1_hypertension", "stage_2_hypertension"],
    systolic: [120, 130, 140],
    diastolic: [80, 80, 90],
    limits: [130, 80]
  }
};
const BPC_DEFAULT_GUIDELINE = "esh_2023";
/* Countries whose users most likely follow the ACC/AHA guideline. */
const BPC_ACC_AHA_COUNTRIES = ["US"];

/* Colours by number of categories, from the lowest to the highest. */
const BPC_SEVERE = "var(--blood-pressure-severe-color, #b71c1c)";
const BPC_PALETTES = {
  3: ["var(--green-color, #4caf50)", "var(--amber-color, #ffc107)", "var(--red-color, #f44336)"],
  4: ["var(--green-color, #4caf50)", "var(--amber-color, #ffc107)", "var(--orange-color, #ff9800)",
    "var(--red-color, #f44336)"],
  6: ["var(--green-color, #4caf50)", "var(--light-green-color, #8bc34a)", "var(--amber-color, #ffc107)",
    "var(--orange-color, #ff9800)", "var(--red-color, #f44336)", BPC_SEVERE]
};

/* Words that identify the sensors of a monitor, whatever the integration and language. */
const BPC_WORDS = {
  systolic: ["systol", "sistol"],
  diastolic: ["diastol"],
  pulse: ["pulse", "puls", "battito"],
  heart: ["heart", "frequenza", "cardi"],
  derived: ["average", "media", "mean", "resting", "riposo", "min", "max"]
};

const BPC_I18N = {
  en: {
    card_name: "Blood Pressure Monitor Card",
    card_description: "Blood pressure on the bands of the ESH, ESC or ACC/AHA guideline, with category, pulse and history by day and by month.",
    default_title: "Blood pressure",
    systolic: "Systolic",
    diastolic: "Diastolic",
    measured: "measured {when}",
    measured_on: "measured on {date}",
    now: "just now",
    no_sensors: "No blood pressure sensors found",
    no_sensors_hint: "Pick the systolic and diastolic sensors (mmHg) of your monitor in the card editor.",
    rel_min: "{n} min ago",
    rel_hour: "{n} h ago",
    rel_day: "{n} d ago",
    reference: "{label}: below {sys}/{dia} mmHg ({source})",
    average: "7-day average",
    history: "{n}-day history",
    loading: "Loading...",
    no_history: "No readings in this period",
    history_error: "History not available",
    min: "min",
    mean: "avg",
    max: "max",
    wave_sys: "systolic",
    wave_dia: "diastolic",
    wave_sys_label: "Systolic",
    wave_dia_label: "Diastolic",
    period: "Period",
    period_7: "Last 7 days",
    period_30: "Last 30 days",
    period_365: "Last 12 months",
    period_short_7: "7 d",
    period_short_30: "30 d",
    period_short_365: "Year",
    period_average: "Average {sys}/{dia} mmHg",
    reading_one: "{n} reading",
    reading_many: "{n} readings",
    choose_day: "Choose a day",
    choose_month: "Choose a month",
    day_value: "{date}: {sys} over {dia}, {category}",
    g_esh_2023: "ESC/ESH guidelines",
    g_esc_2024: "ESC 2024 guideline",
    g_acc_aha_2025: "ACC/AHA 2025 guideline",
    s_esh_2023: "ESC",
    s_esc_2024: "ESC 2024",
    s_acc_aha_2025: "ACC/AHA 2025",
    c_optimal: "Optimal",
    c_normal: "Normal",
    c_high_normal: "High-normal",
    c_grade_1_hypertension: "Hypertension 1",
    c_grade_2_hypertension: "Hypertension 2",
    c_grade_3_hypertension: "Hypertension 3",
    c_non_elevated: "Non-elevated",
    c_elevated: "Elevated",
    c_hypertension: "Hypertension",
    c_stage_1_hypertension: "Stage 1",
    c_stage_2_hypertension: "Stage 2",
    ed_systolic_entity: "Systolic pressure sensor (optional, found automatically)",
    ed_diastolic_entity: "Diastolic pressure sensor (optional, found automatically)",
    ed_pulse_entity: "Pulse sensor (optional, found automatically)",
    ed_guideline: "Classification guideline",
    ed_esh_2023: "ESH 2023 (Europe): optimal ... hypertension grade 3",
    ed_esc_2024: "ESC 2024 (Europe): non-elevated, elevated, hypertension",
    ed_acc_aha_2025: "ACC/AHA 2025 (United States): normal ... hypertension stage 2",
    ed_layout: "Layout",
    ed_layout_wave: "Wave: waveform at the rhythm of the pulse, history by day and month",
    ed_layout_classic: "Classic: the card of version 2",
    ed_default_period: "Period shown at the start (wave layout only)",
    ed_animate: "Animate waveform and heart (wave layout only)",
    ed_classic: "Options of the classic layout only",
    ed_title: "Title",
    ed_icon: "Icon",
    ed_history_days: "History days",
    ed_show_history: "Show history",
    ed_show_average: "Show 7-day average",
    ed_show_reference: "Show guideline reference",
    ed_helpers: "Helpers for history and automations",
    ed_last_entity: "Date and time of the last measurement (input_datetime)",
    ed_systolic_today_entity: "Systolic today (sensor with daily statistics)",
    ed_diastolic_today_entity: "Diastolic today (sensor with daily statistics)",
    ed_hp_title: "Helpers for history and automations",
    ed_hp_desc: "Optional. Creates in one click a date and time helper, an automation that sets it at every new measurement and two \"today\" sensors, and links them to the card. The sensors have a value only on days with readings, so their long-term statistics keep an exact and permanent daily history; the date and time is also available to automations.",
    ed_hp_button: "Create helpers",
    ed_hp_busy: "Creating helpers...",
    ed_hp_done: "Done: {created} created, {reused} already present. Save the card to keep the links.",
    ed_hp_fail: "Could not create every helper: {error}",
    ed_hp_admin: "Only an administrator can create helpers.",
    ed_hp_linked: "{n} of {total} helpers linked",
    ed_hp_no_sensors: "Pick the systolic and diastolic sensors first: the helpers are built on them."
  },
  it: {
    card_name: "Blood Pressure Monitor Card",
    card_description: "Pressione arteriosa sulle fasce della linea guida ESH, ESC o ACC/AHA, con categoria, battito e storico per giorno e per mese.",
    default_title: "Pressione arteriosa",
    systolic: "Sistolica",
    diastolic: "Diastolica",
    measured: "misura {when}",
    measured_on: "misurata il {date}",
    now: "adesso",
    no_sensors: "Nessun sensore di pressione trovato",
    no_sensors_hint: "Scegli i sensori di pressione sistolica e diastolica (mmHg) del misuratore nell'editor della card.",
    rel_min: "{n} min fa",
    rel_hour: "{n} h fa",
    rel_day: "{n} g fa",
    reference: "{label}: sotto {sys}/{dia} mmHg ({source})",
    average: "Media 7 giorni",
    history: "Storico {n} giorni",
    loading: "Caricamento...",
    no_history: "Nessuna misura nel periodo",
    history_error: "Storico non disponibile",
    min: "min",
    mean: "media",
    max: "max",
    wave_sys: "massima",
    wave_dia: "minima",
    wave_sys_label: "Massima",
    wave_dia_label: "Minima",
    period: "Periodo",
    period_7: "Ultimi 7 giorni",
    period_30: "Ultimi 30 giorni",
    period_365: "Ultimi 12 mesi",
    period_short_7: "7 g",
    period_short_30: "30 g",
    period_short_365: "Anno",
    period_average: "Media {sys}/{dia} mmHg",
    reading_one: "{n} misura",
    reading_many: "{n} misure",
    choose_day: "Scegli un giorno",
    choose_month: "Scegli un mese",
    day_value: "{date}: {sys} su {dia}, {category}",
    g_esh_2023: "linee guida ESC/ESH",
    g_esc_2024: "linee guida ESC 2024",
    g_acc_aha_2025: "linee guida ACC/AHA 2025",
    s_esh_2023: "ESC",
    s_esc_2024: "ESC 2024",
    s_acc_aha_2025: "ACC/AHA 2025",
    c_optimal: "Ottimale",
    c_normal: "Normale",
    c_high_normal: "Normale-alta",
    c_grade_1_hypertension: "Ipertensione 1",
    c_grade_2_hypertension: "Ipertensione 2",
    c_grade_3_hypertension: "Ipertensione 3",
    c_non_elevated: "Non elevata",
    c_elevated: "Elevata",
    c_hypertension: "Ipertensione",
    c_stage_1_hypertension: "Stadio 1",
    c_stage_2_hypertension: "Stadio 2",
    ed_systolic_entity: "Sensore pressione sistolica (opzionale, trovato automaticamente)",
    ed_diastolic_entity: "Sensore pressione diastolica (opzionale, trovato automaticamente)",
    ed_pulse_entity: "Sensore battito (opzionale, trovato automaticamente)",
    ed_guideline: "Linea guida di classificazione",
    ed_esh_2023: "ESH 2023 (Europa): ottimale ... ipertensione grado 3",
    ed_esc_2024: "ESC 2024 (Europa): non elevata, elevata, ipertensione",
    ed_acc_aha_2025: "ACC/AHA 2025 (Stati Uniti): normale ... ipertensione stadio 2",
    ed_layout: "Layout",
    ed_layout_wave: "Wave: onda a ritmo con il battito, storico per giorno e per mese",
    ed_layout_classic: "Classic: la card della versione 2",
    ed_default_period: "Periodo mostrato all'apertura (solo layout wave)",
    ed_animate: "Anima onda e cuore (solo layout wave)",
    ed_classic: "Opzioni valide solo per il layout classic",
    ed_title: "Titolo",
    ed_icon: "Icona",
    ed_history_days: "Giorni di storico",
    ed_show_history: "Mostra storico",
    ed_show_average: "Mostra media 7 giorni",
    ed_show_reference: "Mostra riferimento della linea guida",
    ed_helpers: "Helper per storico e automazioni",
    ed_last_entity: "Data e ora dell'ultima misurazione (input_datetime)",
    ed_systolic_today_entity: "Sistolica di oggi (sensore con statistiche giornaliere)",
    ed_diastolic_today_entity: "Diastolica di oggi (sensore con statistiche giornaliere)",
    ed_hp_title: "Helper per storico e automazioni",
    ed_hp_desc: "Facoltativi. Crea con un clic un helper data e ora, un'automazione che lo aggiorna a ogni nuova misurazione e due sensori \"di oggi\", e li collega alla card. I sensori hanno un valore solo nei giorni con misurazioni, quindi le loro statistiche a lungo termine conservano uno storico giornaliero esatto e permanente; data e ora sono disponibili anche alle automazioni.",
    ed_hp_button: "Crea helper",
    ed_hp_busy: "Creazione degli helper...",
    ed_hp_done: "Fatto: {created} creati, {reused} già presenti. Salva la card per mantenere i collegamenti.",
    ed_hp_fail: "Non è stato possibile creare tutti gli helper: {error}",
    ed_hp_admin: "Solo un amministratore può creare gli helper.",
    ed_hp_linked: "{n} di {total} helper collegati",
    ed_hp_no_sensors: "Scegli prima i sensori di pressione sistolica e diastolica: gli helper si basano su di essi."
  },
  de: {
    card_name: "Blood Pressure Monitor Card",
    card_description: "Blutdruck auf den Bereichen der ESH-, ESC- oder ACC/AHA-Leitlinie, mit Kategorie, Puls und Verlauf nach Tag und Monat.",
    default_title: "Blutdruck",
    systolic: "Systolisch",
    diastolic: "Diastolisch",
    measured: "gemessen {when}",
    measured_on: "gemessen am {date}",
    now: "gerade eben",
    no_sensors: "Keine Blutdrucksensoren gefunden",
    no_sensors_hint: "Wähle im Karteneditor die Sensoren für den systolischen und den diastolischen Blutdruck (mmHg) deines Messgeräts aus.",
    rel_min: "vor {n} Min.",
    rel_hour: "vor {n} Std.",
    rel_day: "vor {n} T.",
    reference: "{label}: unter {sys}/{dia} mmHg ({source})",
    average: "7-Tage-Mittel",
    history: "{n}-Tage-Verlauf",
    loading: "Wird geladen...",
    no_history: "Keine Messungen in diesem Zeitraum",
    history_error: "Verlauf nicht verfügbar",
    min: "min",
    mean: "Mittel",
    max: "max",
    wave_sys: "systolisch",
    wave_dia: "diastolisch",
    wave_sys_label: "Systolisch",
    wave_dia_label: "Diastolisch",
    period: "Zeitraum",
    period_7: "Letzte 7 Tage",
    period_30: "Letzte 30 Tage",
    period_365: "Letzte 12 Monate",
    period_short_7: "7 T",
    period_short_30: "30 T",
    period_short_365: "Jahr",
    period_average: "Mittel {sys}/{dia} mmHg",
    reading_one: "{n} Messung",
    reading_many: "{n} Messungen",
    choose_day: "Tag auswählen",
    choose_month: "Monat auswählen",
    day_value: "{date}: {sys} zu {dia}, {category}",
    g_esh_2023: "ESC/ESH-Leitlinien",
    g_esc_2024: "ESC-Leitlinie 2024",
    g_acc_aha_2025: "ACC/AHA-Leitlinie 2025",
    s_esh_2023: "ESC",
    s_esc_2024: "ESC 2024",
    s_acc_aha_2025: "ACC/AHA 2025",
    c_optimal: "Optimal",
    c_normal: "Normal",
    c_high_normal: "Hochnormal",
    c_grade_1_hypertension: "Hypertonie 1",
    c_grade_2_hypertension: "Hypertonie 2",
    c_grade_3_hypertension: "Hypertonie 3",
    c_non_elevated: "Nicht erhöht",
    c_elevated: "Erhöht",
    c_hypertension: "Hypertonie",
    c_stage_1_hypertension: "Stadium 1",
    c_stage_2_hypertension: "Stadium 2",
    ed_systolic_entity: "Sensor für den systolischen Blutdruck (optional, wird automatisch gefunden)",
    ed_diastolic_entity: "Sensor für den diastolischen Blutdruck (optional, wird automatisch gefunden)",
    ed_pulse_entity: "Pulssensor (optional, wird automatisch gefunden)",
    ed_guideline: "Leitlinie für die Einstufung",
    ed_esh_2023: "ESH 2023 (Europa): optimal ... Hypertonie Grad 3",
    ed_esc_2024: "ESC 2024 (Europa): nicht erhöht, erhöht, Hypertonie",
    ed_acc_aha_2025: "ACC/AHA 2025 (USA): normal ... Hypertonie Stadium 2",
    ed_layout: "Layout",
    ed_layout_wave: "Wave: Welle im Rhythmus des Pulses, Verlauf nach Tag und Monat",
    ed_layout_classic: "Classic: die Karte der Version 2",
    ed_default_period: "Beim Öffnen angezeigter Zeitraum (nur Layout Wave)",
    ed_animate: "Welle und Herz animieren (nur Layout Wave)",
    ed_classic: "Optionen nur für das Layout Classic",
    ed_title: "Titel",
    ed_icon: "Symbol",
    ed_history_days: "Tage im Verlauf",
    ed_show_history: "Verlauf anzeigen",
    ed_show_average: "7-Tage-Mittel anzeigen",
    ed_show_reference: "Referenz der Leitlinie anzeigen",
    ed_helpers: "Helfer für Verlauf und Automatisierungen",
    ed_last_entity: "Datum und Uhrzeit der letzten Messung (input_datetime)",
    ed_systolic_today_entity: "Systolisch heute (Sensor mit Tagesstatistik)",
    ed_diastolic_today_entity: "Diastolisch heute (Sensor mit Tagesstatistik)",
    ed_hp_title: "Helfer für Verlauf und Automatisierungen",
    ed_hp_desc: "Optional. Erstellt mit einem Klick einen Helfer für Datum und Uhrzeit, eine Automatisierung, die ihn bei jeder neuen Messung setzt, und zwei Sensoren für den heutigen Tag und verknüpft sie mit der Karte. Die Sensoren haben nur an Tagen mit Messungen einen Wert, daher bewahrt ihre Langzeitstatistik einen genauen und dauerhaften Tagesverlauf; Datum und Uhrzeit stehen auch Automatisierungen zur Verfügung.",
    ed_hp_button: "Helfer erstellen",
    ed_hp_busy: "Helfer werden erstellt...",
    ed_hp_done: "Fertig: {created} erstellt, {reused} bereits vorhanden. Speichere die Karte, um die Verknüpfungen zu behalten.",
    ed_hp_fail: "Es konnten nicht alle Helfer erstellt werden: {error}",
    ed_hp_admin: "Nur ein Administrator kann Helfer erstellen.",
    ed_hp_linked: "{n} von {total} Helfern verknüpft",
    ed_hp_no_sensors: "Wähle zuerst die Sensoren für den systolischen und den diastolischen Blutdruck aus: Die Helfer bauen darauf auf."
  }
};

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */

function bpcLang(hass) {
  const l = (hass && ((hass.locale && hass.locale.language) || hass.language)) ||
    (typeof navigator !== "undefined" ? navigator.language : "en");
  const code = String(l || "en").toLowerCase().split(/[-_]/)[0];
  return BPC_I18N[code] ? code : "en";
}

function bpcLocale(hass) {
  const l = (hass && ((hass.locale && hass.locale.language) || hass.language)) ||
    (typeof navigator !== "undefined" && navigator.language) || "en";
  return String(l).replace("_", "-");
}

function bpcT(lang, key, vars) {
  const table = BPC_I18N[lang] || BPC_I18N.en;
  let s = table[key] != null ? table[key] : (BPC_I18N.en[key] != null ? BPC_I18N.en[key] : key);
  if (vars) for (const k of Object.keys(vars)) s = s.split("{" + k + "}").join(String(vars[k]));
  return s;
}

function bpcEsc(v) {
  return String(v == null ? "" : v).replace(/[<>&"']/g, (c) =>
    ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;", "'": "&#39;" })[c]);
}

function bpcNumber(value) {
  if (value === null || value === undefined || value === "" || value === "unknown" || value === "unavailable") return null;
  const n = Number(value);
  return isFinite(n) ? n : null;
}

function bpcNum(hass, id) {
  const st = id && hass && hass.states ? hass.states[id] : null;
  return st ? bpcNumber(st.state) : null;
}

function bpcLevel(value, bounds) {
  let n = 0;
  for (const b of bounds) if (value >= b) n++;
  return n;
}

/* Index in guideline.categories of a reading. */
function bpcClassify(guideline, systolic, diastolic) {
  let level = 0;
  if (systolic !== null && systolic !== undefined) level = Math.max(level, bpcLevel(systolic, guideline.systolic));
  if (diastolic !== null && diastolic !== undefined) level = Math.max(level, bpcLevel(diastolic, guideline.diastolic));
  return level;
}

function bpcColor(index, count) {
  const p = BPC_PALETTES[count] || BPC_PALETTES[6];
  return p[Math.max(0, Math.min(p.length - 1, index))];
}

function bpcDefaultGuideline(hass) {
  const country = hass && hass.config && hass.config.country;
  return BPC_ACC_AHA_COUNTRIES.indexOf(country) >= 0 ? "acc_aha_2025" : BPC_DEFAULT_GUIDELINE;
}

function bpcDayKey(ms) {
  const d = new Date(ms);
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
}

function bpcDayStart(key) {
  const p = String(key).split("-").map(Number);
  return new Date(p[0], p[1] - 1, p[2]).getTime();
}

function bpcNiceStep(raw) {
  const p = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10));
  for (const m of [1, 2, 2.5, 5, 10]) if (m * p >= raw) return m * p;
  return 10 * p;
}

/* "just now", "N min ago", "N h ago", "N d ago", as in the original inline card. */
function bpcRelative(hass, ms, now) {
  const lang = bpcLang(hass);
  const s = Math.max(0, ((now || Date.now()) - ms) / 1000);
  if (s < 90) return bpcT(lang, "now");
  if (s < 3600) return bpcT(lang, "rel_min", { n: Math.round(s / 60) });
  if (s < 86400) return bpcT(lang, "rel_hour", { n: Math.round(s / 3600) });
  return bpcT(lang, "rel_day", { n: Math.round(s / 86400) });
}

/* ------------------------------------------------------------------ */
/* Discovery                                                           */
/* ------------------------------------------------------------------ */

function bpcText(hass, id) {
  const st = hass.states[id];
  const reg = (hass.entities && hass.entities[id]) || {};
  return [id, st && st.attributes && st.attributes.friendly_name, reg.translation_key, reg.name]
    .filter(Boolean).join(" ").toLowerCase();
}

function bpcHas(text, kind) {
  return BPC_WORDS[kind].some((w) => text.indexOf(w) >= 0);
}

/* The sensors of a blood pressure monitor: pressure sensors in mmHg whose name
   says systolic / diastolic (preferably on the same device), and a bpm sensor
   on that device for the pulse. Hidden and diagnostic entities are skipped. */
function bpcDiscover(hass) {
  const out = { systolic: null, diastolic: null, pulse: null };
  if (!hass || !hass.states) return out;
  const pressure = [], rates = [];
  for (const id of Object.keys(hass.states).sort()) {
    if (id.indexOf("sensor.") !== 0) continue;
    const reg = (hass.entities && hass.entities[id]) || {};
    if (reg.hidden || reg.entity_category) continue;
    const unit = String((hass.states[id].attributes || {}).unit_of_measurement || "").toLowerCase();
    if (unit === "mmhg") pressure.push({ id, text: bpcText(hass, id), device: reg.device_id || null });
    else if (unit === "bpm" || unit === "beats/min") rates.push({ id, text: bpcText(hass, id), device: reg.device_id || null });
  }
  const sys = pressure.filter((p) => bpcHas(p.text, "systolic"));
  const dia = pressure.filter((p) => bpcHas(p.text, "diastolic"));
  if (!sys.length || !dia.length) return out;
  let pick = null;
  for (const s of sys) {
    const mate = dia.find((d) => s.device && d.device === s.device);
    if (mate) { pick = [s, mate]; break; }
  }
  if (!pick) pick = [sys[0], dia[0]];
  out.systolic = pick[0].id;
  out.diastolic = pick[1].id;
  const device = pick[0].device;
  /* the pulse of the reading: "pulse" before "heart rate", averages last */
  const score = (r) => 2 * bpcHas(r.text, "pulse") + bpcHas(r.text, "heart") - 3 * bpcHas(r.text, "derived");
  const pulses = rates.filter((r) => device && r.device === device);
  pulses.sort((a, b) => score(b) - score(a));
  if (pulses.length) out.pulse = pulses[0].id;
  return out;
}

/* The effective configuration: options of earlier versions are accepted
   (sys_entity, dia_entity), missing sensors are discovered. */
function bpcResolve(config, hass) {
  const c = Object.assign({}, BPC_DEFAULTS, config || {});
  if (!c.systolic_entity && c.sys_entity) c.systolic_entity = c.sys_entity;
  if (!c.diastolic_entity && c.dia_entity) c.diastolic_entity = c.dia_entity;
  if (!BPC_GUIDELINES[c.guideline]) c.guideline = bpcDefaultGuideline(hass);
  if (!c.systolic_entity || !c.diastolic_entity) {
    const found = bpcDiscover(hass);
    if (!c.systolic_entity && !c.diastolic_entity) {
      c.systolic_entity = found.systolic;
      c.diastolic_entity = found.diastolic;
      if (!("pulse_entity" in (config || {}))) c.pulse_entity = found.pulse;
    }
  }
  c.layout = c.layout === "classic" ? "classic" : BPC_DEFAULTS.layout;
  c.default_period = BPC_PERIODS.indexOf(Number(c.default_period)) >= 0 ? Number(c.default_period) : BPC_DEFAULTS.default_period;
  c.animate = c.animate !== false;
  c.history_days = Math.min(365, Math.max(7, Math.round(Number(c.history_days) || BPC_DEFAULTS.history_days)));
  return c;
}

/* ------------------------------------------------------------------ */
/* History                                                             */
/* ------------------------------------------------------------------ */

/* Value changes of one sensor from recorder states ({s, lu} or {state,
   last_updated}): a numeric value different from the previous numeric value.
   Values restored after a restart (same value again, possibly after
   unavailable) are not changes; the first value is only the baseline. */
function bpcChanges(rows) {
  const out = [];
  let prev = null;
  for (const r of rows || []) {
    const v = bpcNumber(r.s !== undefined ? r.s : r.state);
    if (v === null) continue;
    const raw = r.lu !== undefined ? r.lu : (r.lc !== undefined ? r.lc : r.last_updated);
    const t = typeof raw === "number" ? (raw < 1e11 ? raw * 1000 : raw) : Date.parse(raw);
    if (prev !== null && Math.abs(v - prev) > BPC_FLAT && isFinite(t)) out.push({ t, v });
    prev = v;
  }
  return out;
}

/* Readings from the recorder history of the two sensors: changes of either
   value within BPC_PAIR_MS form one reading with the latest value of each. */
function bpcReadings(sysRows, diaRows) {
  const events = bpcChanges(sysRows).map((e) => ({ t: e.t, k: "s", v: e.v }))
    .concat(bpcChanges(diaRows).map((e) => ({ t: e.t, k: "d", v: e.v })))
    .sort((a, b) => a.t - b.t);
  const last = { s: null, d: null };
  for (const rows of [[sysRows, "s"], [diaRows, "d"]]) {
    const first = (rows[0] || []).find((r) => bpcNumber(r.s !== undefined ? r.s : r.state) !== null);
    if (first) last[rows[1]] = bpcNumber(first.s !== undefined ? first.s : first.state);
  }
  const readings = [];
  let cur = null;
  for (const e of events) {
    if (cur && e.t - cur.start <= BPC_PAIR_MS) {
      last[e.k] = e.v;
    } else {
      if (cur) readings.push({ t: cur.start, systolic: last.s, diastolic: last.d });
      cur = { start: e.t };
      last[e.k] = e.v;
    }
  }
  if (cur) readings.push({ t: cur.start, systolic: last.s, diastolic: last.d });
  return readings.filter((r) => r.systolic !== null || r.diastolic !== null);
}

function bpcSummary(values) {
  if (!values.length) return null;
  let sum = 0;
  for (const v of values) sum += v;
  return { min: Math.min.apply(null, values), max: Math.max.apply(null, values), mean: sum / values.length };
}

/* Daily min / mean / max of the readings, by local day. */
function bpcDaysFromReadings(readings) {
  const days = {};
  for (const r of readings) {
    const key = bpcDayKey(r.t);
    (days[key] = days[key] || []).push(r);
  }
  const out = {};
  for (const key of Object.keys(days)) {
    const list = days[key];
    out[key] = {
      date: key,
      source: "readings",
      count: list.length,
      systolic: bpcSummary(list.map((r) => r.systolic).filter((v) => v !== null)),
      diastolic: bpcSummary(list.map((r) => r.diastolic).filter((v) => v !== null))
    };
  }
  return out;
}

/* Days with readings from daily long-term statistics: flat days (minimum
   equal to maximum) are the previous reading carried over and are left out. */
function bpcDaysFromStatistics(sysRows, diaRows) {
  const axis = (rows) => {
    const out = {};
    for (const r of rows || []) {
      if (r.min == null || r.max == null || r.mean == null) continue;
      const t = typeof r.start === "number" ? (r.start < 1e11 ? r.start * 1000 : r.start) : Date.parse(r.start);
      out[bpcDayKey(t)] = { min: r.min, max: r.max, mean: r.mean };
    }
    return out;
  };
  const s = axis(sysRows), d = axis(diaRows);
  const out = {};
  for (const key of Object.keys(Object.assign({}, s, d))) {
    const moved = [s[key], d[key]].some((a) => a && a.max - a.min > BPC_FLAT);
    if (moved) out[key] = { date: key, source: "statistics", count: null, systolic: s[key] || null, diastolic: d[key] || null };
  }
  return out;
}

/* Days with readings from the daily statistics of the "today" helper sensors: they
   have a value only on days with readings, so every row with a value is a real day.
   No flat-day filter: a day with a single reading is flat but real. */
function bpcDaysFromHelpers(sysRows, diaRows) {
  const axis = (rows) => {
    const out = {};
    for (const r of rows || []) {
      if (r.min == null || r.max == null || r.mean == null) continue;
      const t = typeof r.start === "number" ? (r.start < 1e11 ? r.start * 1000 : r.start) : Date.parse(r.start);
      if (isFinite(t)) out[bpcDayKey(t)] = { min: r.min, max: r.max, mean: r.mean };
    }
    return out;
  };
  const s = axis(sysRows), d = axis(diaRows);
  const out = {};
  for (const key of Object.keys(Object.assign({}, s, d))) {
    out[key] = { date: key, source: "helpers", count: null, systolic: s[key] || null, diastolic: d[key] || null };
  }
  return out;
}

/* One entry per day, best source first. After the first day of the recorder
   history (rawFrom): exact readings, then helpers. On that day, whose history can
   be partial: helpers, readings, statistics. Before it: helpers and, only for the
   days before the first helper day, the statistics of the source sensors. */
function bpcMergeDays(readingDays, helperDays, statisticDays, rawFrom) {
  readingDays = readingDays || {};
  helperDays = helperDays || {};
  statisticDays = statisticDays || {};
  const from = rawFrom ? bpcDayKey(rawFrom) : null;
  const firstHelper = Object.keys(helperDays).sort()[0] || null;
  const out = {};
  for (const key of Object.keys(Object.assign({}, readingDays, helperDays, statisticDays))) {
    let day;
    if (from && key > from) day = readingDays[key] || helperDays[key];
    else if (from && key === from) day = helperDays[key] || readingDays[key] || statisticDays[key];
    else day = helperDays[key] || readingDays[key] || (!firstHelper || key < firstHelper ? statisticDays[key] : null);
    if (day) out[key] = day;
  }
  return Object.keys(out).sort().map((k) => out[k]);
}

/* Time (ms) of the last measurement recorded in the input_datetime helper, or null. */
function bpcHelperTime(hass, id) {
  const st = id && hass && hass.states ? hass.states[id] : null;
  const ts = st && st.attributes ? Number(st.attributes.timestamp) : NaN;
  return isFinite(ts) && ts * 1000 >= BPC_NEVER_MS ? ts * 1000 : null;
}

/* Mean of the daily means of the last 7 local days (today included). */
function bpcAverage(days, now) {
  const from = bpcDayKey((now || Date.now()) - 6 * BPC_DAY);
  const recent = days.filter((d) => d.date >= from);
  const mean = (axis) => {
    const v = recent.map((d) => d[axis] && d[axis].mean).filter((x) => typeof x === "number");
    return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null;
  };
  const sys = mean("systolic"), dia = mean("diastolic");
  return sys === null || dia === null ? null : { systolic: sys, diastolic: dia, days: recent.length };
}

/* ------------------------------------------------------------------ */
/* Wave layout: periods, days and shapes                                */
/* ------------------------------------------------------------------ */

function bpcHasValue(d) {
  return !!(d && (d.systolic || d.diastolic));
}

/* Mean of the daily means of the given days (each value on its own days). */
function bpcPeriodAverage(days) {
  const mean = (axis) => {
    const v = (days || []).map((d) => d[axis] && d[axis].mean).filter((x) => typeof x === "number");
    return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null;
  };
  const systolic = mean("systolic"), diastolic = mean("diastolic");
  return systolic === null || diastolic === null ? null : { systolic, diastolic };
}

/* Adds to every day the mean pulse at its readings: the state of the pulse sensor when
   each reading was taken. Days not built from exact readings use the daily statistics. */
function bpcDaysWithPulse(days, readings, pulseRows, pulseStats) {
  const rows = (pulseRows || []).map((r) => {
    const raw = r.lu !== undefined ? r.lu : (r.lc !== undefined ? r.lc : r.last_updated);
    return { t: typeof raw === "number" ? (raw < 1e11 ? raw * 1000 : raw) : Date.parse(raw),
      v: bpcNumber(r.s !== undefined ? r.s : r.state) };
  });
  const exact = {}, stats = {};
  for (const r of readings || []) {
    let v = null;
    for (const p of rows) if (p.t <= r.t + BPC_PAIR_MS) v = p.v;
    if (v !== null && v > 0) (exact[bpcDayKey(r.t)] = exact[bpcDayKey(r.t)] || []).push(v);
  }
  for (const r of pulseStats || []) {
    if (r.mean == null) continue;
    stats[bpcDayKey(typeof r.start === "number" ? (r.start < 1e11 ? r.start * 1000 : r.start) : Date.parse(r.start))] = r.mean;
  }
  return days.map((d) => {
    const own = bpcSummary(exact[d.date] || []);
    const pulse = own ? own.mean : (d.source !== "readings" && stats[d.date] > 0 ? stats[d.date] : null);
    return Object.assign({}, d, { pulse });
  });
}

/* First local day (ms) of a period that ends today: 7 or 30 calendar days, or the
   last 12 calendar months. */
function bpcPeriodStart(period, now) {
  const d = new Date(now);
  return (period === 365 ? new Date(d.getFullYear(), d.getMonth() - 11, 1)
    : new Date(d.getFullYear(), d.getMonth(), d.getDate() - period + 1)).getTime();
}

/* The last 12 calendar months, the current one last. The range of a month goes from the
   lowest to the highest daily mean, so that one odd reading does not distort the chart;
   its value is the mean of the daily means. A month without readings has null values. */
function bpcMonths(days, now) {
  const d = new Date(now), out = [];
  for (let i = 11; i >= 0; i--) {
    const m = new Date(d.getFullYear(), d.getMonth() - i, 1);
    const date = bpcDayKey(m.getTime()).slice(0, 7);
    const list = (days || []).filter((x) => x.date.slice(0, 7) === date && bpcHasValue(x));
    const axis = (k) => bpcSummary(list.map((x) => x[k] && x[k].mean).filter((v) => typeof v === "number"));
    const pulse = bpcSummary(list.map((x) => x.pulse).filter((v) => typeof v === "number"));
    const exact = list.length > 0 && list.every((x) => x.count > 0);
    out.push({ date, days: list.length, systolic: axis("systolic"), diastolic: axis("diastolic"),
      pulse: pulse ? pulse.mean : null, count: exact ? list.reduce((a, x) => a + x.count, 0) : null });
  }
  return out;
}

/* One place per calendar day (per month for the year), empty when nothing was measured. */
function bpcSlots(days, period, now) {
  if (period === 365) return bpcMonths(days, now);
  const byDate = {}, out = [], first = new Date(bpcPeriodStart(period, now));
  for (const d of days || []) byDate[d.date] = d;
  for (let i = 0; i < period; i++) {
    const date = bpcDayKey(new Date(first.getFullYear(), first.getMonth(), first.getDate() + i).getTime());
    out.push(byDate[date] || { date, systolic: null, diastolic: null, pulse: null, count: null });
  }
  return out;
}

/* The place to select for index i: itself when it has readings, otherwise the previous
   one with readings, then the next one. With dir > 0 (keyboard, moving forward) the next
   one comes first, or an arrow key could never cross an empty day. -1: no readings. */
function bpcPickSlot(slots, i, dir) {
  const seek = (step) => {
    for (let k = i; k >= 0 && k < slots.length; k += step) if (bpcHasValue(slots[k])) return k;
    return -1;
  };
  const first = seek(dir > 0 ? 1 : -1);
  return first >= 0 ? first : seek(dir > 0 ? -1 : 1);
}

/* The waveform is an illustration, not a measured trace: its crest is at the height of
   the systolic value and its foot at the height of the diastolic one. Reference area:
   398 x 142 px; wider cards get more beats on the left. */
const BPC_WAVE = { width: 398, height: 142, start: 36, beat: 110, beats: 5, top: 10, span: 48 };

/* One beat: x = start, w = width, a = y of the crest, b = y of the foot. */
function bpcBeatPath(x, w, a, b) {
  const h = b - a;
  const q = (u, v) => (x + u * w).toFixed(1) + " " + v.toFixed(1);
  return " C" + q(.06, b) + " " + q(.09, a) + " " + q(.17, a) +
    " C" + q(.27, a) + " " + q(.31, a + .52 * h) + " " + q(.41, a + .55 * h) +
    " C" + q(.46, a + .56 * h) + " " + q(.47, a + .45 * h) + " " + q(.54, a + .48 * h) +
    " C" + q(.68, a + .54 * h) + " " + q(.8, b) + " " + q(1, b);
}

function bpcWave(systolic, diastolic, width) {
  const W = BPC_WAVE;
  const hi = Math.max(systolic, 130), lo = Math.min(diastolic, 80);
  const y = (v) => W.top + (hi - v) / (hi - lo) * W.span;
  const crest = y(Math.max(systolic, diastolic)), foot = y(Math.min(systolic, diastolic));
  const extra = Math.max(0, Math.ceil(((width || W.width) - W.width) / W.beat));
  const x0 = W.start - extra * W.beat;
  let path = "M" + x0 + " " + foot.toFixed(1);
  for (let i = 0; i < W.beats + extra; i++) path += bpcBeatPath(x0 + i * W.beat, W.beat, crest, foot);
  return { path, crest, foot };
}

/* The drop of a day: upper lobe = range of the systolic value (y1 top, y2 bottom), lower
   lobe = range of the diastolic one (y3, y4), joined by a thin thread. Two capsules when
   the lobes meet, one when the day has a single value (the other pair is null). */
function bpcDropPath(x, y1, y2, y3, y4, W) {
  const f = (q) => +q.toFixed(1), r = W / 2, R = W * 0.4;
  const has = (p, q) => typeof p === "number" && typeof q === "number" && isFinite(p) && isFinite(q);
  const top = has(y1, y2), low = has(y3, y4);
  const capsule = (c, h, q) => `M${f(x - q)} ${f(c - h / 2 + q)}A${f(q)} ${f(q)} 0 0 1 ${f(x + q)} ${f(c - h / 2 + q)}` +
    `L${f(x + q)} ${f(c + h / 2 - q)}A${f(q)} ${f(q)} 0 0 1 ${f(x - q)} ${f(c + h / 2 - q)}Z`;
  const hS = top ? Math.max(W, y2 - y1) : 0, hD = low ? Math.max(W * 0.8, y4 - y3) : 0;
  if (!top || !low) return top ? capsule((y1 + y2) / 2, hS, r) : low ? capsule((y3 + y4) / 2, hD, R) : "";
  const a = (y1 + y2) / 2 - hS / 2, b = (y3 + y4) / 2 - hD / 2;
  const A1 = a + r, A2 = a + hS - r, B1 = b + R, B2 = b + hD - R;
  if (B1 <= A2) return capsule((y1 + y2) / 2, hS, r) + capsule((y3 + y4) / 2, hD, R);
  const m = (A2 + B1) / 2, w = Math.max(0.8, W * 0.09), k = (B1 - A2) * 0.2;
  return `M${f(x - r)} ${f(A1)}A${f(r)} ${f(r)} 0 0 1 ${f(x + r)} ${f(A1)}L${f(x + r)} ${f(A2)}` +
    `C${f(x + r)} ${f(A2 + k * 1.3)} ${f(x + w)} ${f(m - k * 1.5)} ${f(x + w)} ${f(m)}` +
    `C${f(x + w)} ${f(m + k * 1.5)} ${f(x + R)} ${f(B1 - k * 1.3)} ${f(x + R)} ${f(B1)}L${f(x + R)} ${f(B2)}` +
    `A${f(R)} ${f(R)} 0 0 1 ${f(x - R)} ${f(B2)}L${f(x - R)} ${f(B1)}` +
    `C${f(x - R)} ${f(B1 - k * 1.3)} ${f(x - w)} ${f(m + k * 1.5)} ${f(x - w)} ${f(m)}` +
    `C${f(x - w)} ${f(m - k * 1.5)} ${f(x - r)} ${f(A2 + k * 1.3)} ${f(x - r)} ${f(A2)}Z`;
}

/* ------------------------------------------------------------------ */
/* Editor schema                                                       */
/* ------------------------------------------------------------------ */

function bpcEditorSchema(lang) {
  const sensor = { entity: { domain: "sensor" } };
  return [
    { name: "systolic_entity", selector: sensor },
    { name: "diastolic_entity", selector: sensor },
    { name: "pulse_entity", selector: sensor },
    {
      name: "guideline",
      selector: {
        select: {
          mode: "dropdown",
          options: Object.keys(BPC_GUIDELINES).map((k) => ({ value: k, label: bpcT(lang, "ed_" + k) }))
        }
      }
    },
    {
      name: "layout",
      selector: { select: { mode: "dropdown", options: ["wave", "classic"].map((k) => ({ value: k, label: bpcT(lang, "ed_layout_" + k) })) } }
    },
    {
      type: "grid", name: "", schema: [
        { name: "title", selector: { text: {} } },
        { name: "icon", selector: { icon: {} } },
        { name: "default_period", selector: { select: { mode: "dropdown",
          options: BPC_PERIODS.map((p) => ({ value: String(p), label: bpcT(lang, "period_" + p) })) } } },
        { name: "animate", selector: { boolean: {} } },
        { name: "show_history", selector: { boolean: {} } }
      ]
    },
    {
      type: "expandable", name: "classic", flatten: true, title: bpcT(lang, "ed_classic"), icon: "mdi:view-agenda-outline",
      schema: [
        { name: "history_days", selector: { number: { min: 7, max: 365, mode: "box" } } },
        { name: "show_average", selector: { boolean: {} } },
        { name: "show_reference", selector: { boolean: {} } }
      ]
    },
    {
      type: "expandable", name: "helpers", flatten: true, title: bpcT(lang, "ed_helpers"), icon: "mdi:link-variant",
      schema: [
        { name: "last_entity", selector: { entity: { domain: "input_datetime" } } },
        { name: "systolic_today_entity", selector: sensor },
        { name: "diastolic_today_entity", selector: sensor }
      ]
    }
  ];
}

/* ------------------------------------------------------------------ */
/* Card                                                                */
/* ------------------------------------------------------------------ */

/* The look of the original inline card (v2.0.2); .empty, .seg.first / .seg.last
   (zero-width segments), .fitem (pulse and average) and [hidden] are additions. */
const BPC_STYLE = `
ha-card{padding:12px 16px 14px}
.head{display:flex;align-items:center;gap:10px;padding:2px 0 10px}
.hic{width:38px;height:38px;min-width:38px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--red-color,#f44336);background:color-mix(in srgb, var(--red-color,#f44336) 20%, transparent)}
.hic ha-icon{--mdc-icon-size:21px}
.ht{flex:1;min-width:0}
.htitle{font-size:16px;font-weight:600;color:var(--primary-text-color);line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hsub{font-size:11.5px;color:var(--secondary-text-color);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.big{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-bottom:12px;cursor:pointer}
.bigval{font-size:30px;font-weight:700;line-height:1;color:var(--primary-text-color)}
.slash{color:var(--secondary-text-color)}
.bigunit{font-size:13px;color:var(--secondary-text-color)}
.chip{margin-left:auto;font-size:12px;font-weight:700;border-radius:12px;padding:4px 12px;color:#fff;white-space:nowrap}
.row{margin-bottom:12px;cursor:pointer}
.rowhead{display:flex;align-items:baseline;gap:6px;margin-bottom:6px}
.rlab{font-size:12px;font-weight:600;text-transform:uppercase;color:var(--secondary-text-color)}
.rval{font-size:15px;font-weight:700}
.rzone{font-size:11.5px;font-weight:600;margin-left:auto}
.bandwrap{position:relative;padding-bottom:14px}
.band{position:relative;display:flex;height:10px;border-radius:5px}
.seg{height:100%}
.seg.first{border-radius:5px 0 0 5px}.seg.last{border-radius:0 5px 5px 0}.seg.first.last{border-radius:5px}
.marker{position:absolute;top:-3px;width:16px;height:16px;border-radius:50%;box-sizing:border-box;border:2.5px solid var(--card-background-color,#1c1c1c);transform:translateX(-8px)}
.ticks{position:absolute;left:0;right:0;top:12px;height:12px}
.tick{position:absolute;transform:translateX(-50%);font-size:9.5px;color:var(--secondary-text-color)}
.foot{display:flex;align-items:center;gap:10px;margin-top:2px;padding-top:10px;border-top:1px solid var(--divider-color)}
.fitem{display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--primary-text-color);font-weight:600}
.fitem ha-icon{--mdc-icon-size:16px}
.pulse{cursor:pointer}
.pulse ha-icon{color:var(--red-color,#f44336)}
.avg ha-icon{color:var(--secondary-text-color)}
.flab{font-weight:400;color:var(--secondary-text-color)}
.ref{margin-left:auto;font-size:11px;color:var(--secondary-text-color);white-space:nowrap}
.hist{margin-top:12px;padding-top:10px;border-top:1px solid var(--divider-color)}
.histhead{font-size:10px;font-weight:700;letter-spacing:.8px;text-transform:uppercase;color:var(--secondary-text-color);margin-bottom:6px}
.plot{width:100%;position:relative}
.plot svg{display:block;width:100%;height:auto;cursor:crosshair}
.grid-line{stroke:color-mix(in srgb, var(--primary-text-color) 12%, transparent)}
.day-line{stroke:color-mix(in srgb, var(--primary-text-color) 7%, transparent)}
.ylab{font:400 10px sans-serif;fill:var(--secondary-text-color)}
.xlab{font:500 10px sans-serif;fill:var(--secondary-text-color);text-anchor:middle}
.msg{font-size:12px;color:var(--secondary-text-color);padding:10px 0;text-align:center}
.tip{position:absolute;top:2px;left:0;pointer-events:none;z-index:2;background:var(--card-background-color,#1c1c1c);border:1px solid var(--divider-color);border-radius:10px;padding:7px 10px;font-size:11.5px;color:var(--primary-text-color);white-space:nowrap}
.tiph{font-weight:700;margin-bottom:3px}
.tiprow{display:flex;align-items:center;gap:5px;color:var(--secondary-text-color);line-height:1.5}
.tipv{color:var(--primary-text-color);font-weight:600}
.empty{padding:16px;text-align:center}
.empty .t{font-size:14px;font-weight:600;color:var(--primary-text-color);margin-bottom:4px}
.empty .h{font-size:12px;color:var(--secondary-text-color)}
[hidden]{display:none !important}
`;

/* Wave layout. Text always uses the text colours of the theme (contrast); the colour of
   the category is on the icon, the dots, the waveform, the bands and the drops. The three
   animations share one duration, start together (class "run") and only move transforms. */
const BPC_STYLE_WAVE = `
:host{display:block}
ha-card{padding:14px 16px 16px;color:var(--primary-text-color)}
button{font:inherit;color:inherit;background:none;border:0;margin:0;padding:0;cursor:pointer;text-align:left;-webkit-tap-highlight-color:transparent}
button:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
.head{display:flex;align-items:center;flex-wrap:wrap;gap:8px 12px}
.hic{width:40px;height:40px;flex:none;border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--bpc-c);background:color-mix(in srgb, var(--bpc-c) 20%, transparent)}
.hic ha-icon{--mdc-icon-size:22px}
.ht{flex:1 1 130px;min-width:0}
.htitle{font-size:16px;font-weight:600;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hsub{font-size:13px;line-height:1.35;min-height:1.35em;color:var(--secondary-text-color)}
.chip{display:inline-flex;align-items:center;gap:7px;border-radius:14px;padding:5px 12px 5px 10px;font-size:13px;font-weight:600;line-height:1.35;white-space:nowrap;background:color-mix(in srgb, var(--bpc-c) 20%, transparent)}
.chip i{width:9px;height:9px;border-radius:50%;background:var(--bpc-c)}
.stage{position:relative;height:142px;margin-top:12px}
.nums{position:absolute;left:0;top:0;height:100%;display:flex;flex-direction:column;gap:12px}
.num{display:block;border-radius:8px}
.num .v{display:block;font-family:var(--ha-font-family-body, Roboto, sans-serif);font-size:42px;font-weight:400;line-height:48px;letter-spacing:-1px;font-variant-numeric:tabular-nums}
.num .l{display:block;font-size:12px;line-height:1.4;color:var(--secondary-text-color);white-space:nowrap}
.clip{position:absolute;left:112px;right:33px;top:0;bottom:0;overflow:hidden;-webkit-mask-image:linear-gradient(to right,transparent,#000 72px);mask-image:linear-gradient(to right,transparent,#000 72px)}
.line{position:absolute;right:-33px;top:0;width:398px;height:142px;overflow:visible}
.line path{fill:none;stroke:var(--bpc-c);stroke-width:3;stroke-linejoin:round;stroke-linecap:round}
.dotbox{position:absolute;right:32px;width:0}
.dotmv{position:absolute;left:0;top:0;width:0;height:100%}
.dotmv i{position:absolute;left:-7px;bottom:-7px;width:14px;height:14px;border-radius:50%;box-sizing:border-box;background:var(--bpc-c);border:2px solid var(--ha-card-background,var(--card-background-color,#1c1c1c))}
.bpm{position:absolute;right:0;top:71px;height:44px;padding:0 14px 0 12px;display:flex;align-items:center;gap:8px;border-radius:22px;font-size:15px;font-weight:600;white-space:nowrap;background:color-mix(in srgb, var(--primary-text-color) 8%, transparent)}
.heart{display:flex;color:var(--red-color,#f44336)}
.heart ha-icon{--mdc-icon-size:20px}
.run .line{animation:bpc-wave var(--bpc-t) linear infinite}
.run .dotmv{animation:bpc-dot var(--bpc-t) linear infinite}
.run .heart{animation:bpc-heart var(--bpc-t) linear infinite}
.paused .line,.paused .dotmv,.paused .heart{animation-play-state:paused}
@media (prefers-reduced-motion:reduce){.run .line,.run .dotmv,.run .heart{animation:none}}
@keyframes bpc-wave{from{transform:translateX(0)}to{transform:translateX(-110px)}}
@keyframes bpc-heart{0%{transform:scale(1)}17%{transform:scale(1.2)}45%{transform:scale(1)}100%{transform:scale(1)}}
@keyframes bpc-dot{0%{transform:translateY(0%)}3%{transform:translateY(-8.6%)}5%{transform:translateY(-23.5%)}7%{transform:translateY(-42.5%)}9%{transform:translateY(-61.9%)}11%{transform:translateY(-79.0%)}13%{transform:translateY(-91.0%)}15%{transform:translateY(-97.7%)}17%{transform:translateY(-100.0%)}20%{transform:translateY(-98.4%)}23%{transform:translateY(-93.3%)}26%{transform:translateY(-84.5%)}29%{transform:translateY(-73.6%)}32%{transform:translateY(-62.6%)}35%{transform:translateY(-53.3%)}38%{transform:translateY(-47.4%)}41%{transform:translateY(-45.0%)}44%{transform:translateY(-45.9%)}47%{transform:translateY(-49.6%)}50%{transform:translateY(-52.2%)}54%{transform:translateY(-52.0%)}60%{transform:translateY(-47.1%)}66%{transform:translateY(-38.8%)}72%{transform:translateY(-28.5%)}78%{transform:translateY(-18.3%)}84%{transform:translateY(-10.1%)}90%{transform:translateY(-4.0%)}95%{transform:translateY(-0.9%)}100%{transform:translateY(0%)}}
.row{margin-top:14px;cursor:pointer}
.rowhead{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:8px;font-size:13px;line-height:1.35}
.rlab{color:var(--secondary-text-color)}
.rzone{font-size:11.5px;font-weight:700}
.bandwrap{position:relative;padding-bottom:20px}
.band{position:relative;display:flex;height:10px}
.seg{height:100%}
.seg.first{border-radius:5px 0 0 5px}.seg.last{border-radius:0 5px 5px 0}.seg.first.last{border-radius:5px}
.marker{position:absolute;top:-3px;width:16px;height:16px;border-radius:50%;box-sizing:border-box;border:2.5px solid var(--ha-card-background,var(--card-background-color,#1c1c1c));transform:translateX(-8px)}
.tick{position:absolute;top:0;transform:translateX(-50%);font-size:12px;line-height:14px;color:var(--secondary-text-color)}
.ticks{position:absolute;left:0;right:0;top:16px}
.hist{margin-top:16px;padding-top:14px;border-top:1px solid var(--divider-color)}
.histhead{display:flex;align-items:center;flex-wrap:wrap;gap:8px 12px;margin-bottom:8px}
.hh{flex:1 1 150px;min-width:0;min-height:40px}
.pt{font-size:15px;font-weight:600;line-height:1.35}
.pt::first-letter{text-transform:uppercase}
.ps{font-size:13px;line-height:1.35;color:var(--secondary-text-color)}
.periods{display:flex;border-radius:12px;background:color-mix(in srgb, var(--primary-text-color) 8%, transparent)}
.periods button{height:40px;min-width:46px;padding:0 10px;border-radius:12px;font-size:13px;text-align:center}
.periods button[aria-pressed=true]{font-weight:700;background:color-mix(in srgb, var(--primary-color) 28%, transparent)}
.plot{position:relative;height:190px;touch-action:pan-y;user-select:none;-webkit-user-select:none;cursor:pointer}
.plot svg{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
.plot input{position:absolute;left:0;top:0;width:100%;height:100%;margin:0;opacity:0;pointer-events:none}
.ring{position:absolute;inset:-4px;border-radius:8px;pointer-events:none}
.plot:not(.mouse) input:focus-visible ~ .ring{outline:2px solid var(--primary-color)}
.limit{stroke:color-mix(in srgb, var(--primary-text-color) 40%, transparent);stroke-dasharray:3 4}
.plot text{font-size:12px;fill:var(--secondary-text-color)}
.xlab{text-anchor:middle}
.dim{opacity:.5}
.msg{display:flex;height:100%;align-items:center;justify-content:center;font-size:13px;color:var(--secondary-text-color)}
[hidden]{display:none !important}
`;

/* Number of the card in the page: ids of SVG gradients must not repeat. */
let bpcInstances = 0;

class BloodPressureCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }

  static async getConfigElement() {
    return document.createElement(BPC_EDITOR_TAG);
  }

  setConfig(config) {
    this._config = Object.assign({}, config || {});
    this._built = false;
    this._sig = null;
    this._histSig = null;
    this._hist = null;
    this._uid = this._uid || ++bpcInstances;
    this._cache = {};
    this._busy = false;
    this._epoch = 0;
    this._sel = this._prev = this._seen = null;
    this._period = bpcResolve(this._config, null).default_period;
    if (this._hass) this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    const c = bpcResolve(this._config, null), history = c.show_history !== false;
    return c.layout === "wave" ? (history ? 13 : 8) : (history ? 7 : 4);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  connectedCallback() {
    if (!this._timer) this._timer = setInterval(() => this._maybeFetch(true), BPC_HOUR);
    this._observe();
  }

  disconnectedCallback() {
    if (this._timer) clearInterval(this._timer);
    this._timer = null;
    this._unobserve();
  }

  _root() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    return this.shadowRoot;
  }

  _empty(lang) {
    this._built = false;
    this._layout = null;
    this._root().innerHTML = `<style>${BPC_STYLE}</style><ha-card><div class="empty"><div class="t">${bpcEsc(bpcT(lang, "no_sensors"))}</div><div class="h">${bpcEsc(bpcT(lang, "no_sensors_hint"))}</div></div></ha-card>`;
  }

  _scales(g) {
    if (g.scales) return g.scales;
    const s = g.systolic, d = g.diastolic;
    return {
      sys: { min: 90, max: Math.max(190, s[s.length - 1] + 20), cuts: s },
      dia: { min: 50, max: Math.max(120, d[d.length - 1] + 10), cuts: d }
    };
  }

  _band(g, scale, id) {
    const span = scale.max - scale.min;
    const n = g.categories.length;
    const widths = [];
    let prev = scale.min;
    for (let i = 0; i <= scale.cuts.length; i++) {
      const to = i < scale.cuts.length ? scale.cuts[i] : scale.max;
      widths.push([i, Math.max(0, to - prev)]);
      prev = Math.max(prev, to);
    }
    const shown = widths.filter((w) => w[1] > 0);
    let segs = "", ticks = "";
    shown.forEach((w, k) => {
      const cls = "seg" + (k === 0 ? " first" : "") + (k === shown.length - 1 ? " last" : "");
      segs += `<div class="${cls}" style="width:${(w[1] / span * 100).toFixed(2)}%;background:${bpcColor(w[0], n)}"></div>`;
    });
    const seen = {};
    for (const cut of scale.cuts) {
      if (seen[cut]) continue;
      seen[cut] = 1;
      ticks += `<span class="tick" style="left:${((cut - scale.min) / span * 100).toFixed(2)}%">${cut}</span>`;
    }
    return `<div class="bandwrap"><div class="band">${segs}<div class="marker" id="${id}_mk" hidden></div></div><div class="ticks">${ticks}</div></div>`;
  }

  _build(c, lang) {
    const g = BPC_GUIDELINES[c.guideline];
    const sc = this._scales(g);
    const title = c.title || c.name || bpcT(lang, "default_title");
    this._root().innerHTML = `<style>${BPC_STYLE}</style>
<ha-card>
  <div class="head"><div class="hic"><ha-icon icon="${bpcEsc(c.icon || "mdi:heart-pulse")}"></ha-icon></div>
    <div class="ht"><div class="htitle">${bpcEsc(title)}</div><div class="hsub" id="hsub"></div></div></div>
  <div class="big" id="big" data-entity="sys" role="button" tabindex="0"><span class="bigval"><span id="v_sys">--</span><span class="slash">/</span><span id="v_dia">--</span></span>
    <span class="bigunit">mmHg</span><span class="chip" id="chip" hidden></span></div>
  <div class="row" id="row_sys" data-entity="sys" role="button" tabindex="0"><div class="rowhead"><span class="rlab">${bpcEsc(bpcT(lang, "systolic"))}</span>
    <span class="rval" id="rv_sys">--</span><span class="rzone" id="rz_sys"></span></div>${this._band(g, sc.sys, "sys")}</div>
  <div class="row" id="row_dia" data-entity="dia" role="button" tabindex="0"><div class="rowhead"><span class="rlab">${bpcEsc(bpcT(lang, "diastolic"))}</span>
    <span class="rval" id="rv_dia">--</span><span class="rzone" id="rz_dia"></span></div>${this._band(g, sc.dia, "dia")}</div>
  <div class="hist" id="hist" hidden><div class="histhead">${bpcEsc(bpcT(lang, "history", { n: c.history_days }))}</div>
    <div class="plot" id="plot"><div class="msg">${bpcEsc(bpcT(lang, "loading"))}</div></div></div>
  <div class="foot" id="foot" hidden>
    <div class="fitem pulse" id="pulse" data-entity="pulse" role="button" tabindex="0" hidden><ha-icon icon="mdi:heart"></ha-icon><span id="pv"></span></div>
    <div class="fitem avg" id="avg" hidden><ha-icon icon="mdi:chart-line"></ha-icon><span class="flab">${bpcEsc(bpcT(lang, "average"))}</span><span id="av"></span></div>
    <div class="ref" id="ref" hidden></div>
  </div>
</ha-card>`;
    const root = this.shadowRoot;
    const open = (ev) => this._moreInfo(ev);
    root.querySelector("ha-card").addEventListener("click", open);
    root.querySelector("ha-card").addEventListener("keydown", open);
    this._built = true;
  }

  _moreInfo(ev) {
    const el = ev.target.closest && ev.target.closest("[data-entity]");
    if (!el) return;
    if (ev.type === "keydown" && ev.key !== "Enter" && ev.key !== " ") return;
    const which = el.dataset.entity;
    const id = which === "sys" ? this._c.systolic_entity : which === "dia" ? this._c.diastolic_entity : this._c.pulse_entity;
    if (!id) return;
    if (ev.type === "keydown") ev.preventDefault();
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true }));
  }

  _setRow(key, v, scale, bounds, g, lang) {
    const $ = (id) => this.shadowRoot.getElementById(id);
    const mk = $(key + "_mk"), rv = $("rv_" + key), rz = $("rz_" + key), big = $("v_" + key);
    if (v === null) {
      mk.hidden = true;
      rv.textContent = "--";
      rv.style.color = "var(--secondary-text-color)";
      rz.textContent = "";
      big.textContent = "--";
      big.style.color = "";
      return;
    }
    const zi = bpcLevel(v, bounds);
    const color = bpcColor(zi, g.categories.length);
    mk.hidden = false;
    mk.style.left = Math.max(0, Math.min(100, (v - scale.min) / (scale.max - scale.min) * 100)) + "%";
    mk.style.background = color;
    rv.textContent = Math.round(v);
    rv.style.color = color;
    rz.textContent = bpcT(lang, "c_" + g.categories[zi]);
    rz.style.color = color;
    big.textContent = Math.round(v);
    big.style.color = color;
  }

  _render() {
    const h = this._hass;
    if (!h || !this._config) return;
    const lang = bpcLang(h);
    const c = bpcResolve(this._config, h);
    this._c = c;
    if (!c.systolic_entity || !c.diastolic_entity) return this._empty(lang);
    if (c.layout === "wave") return this._renderWave(h, c, lang);
    const layout = JSON.stringify([c.guideline, c.title, c.name, c.icon, c.history_days, lang]);
    if (!this._built || layout !== this._layout) {
      this._build(c, lang);
      this._layout = layout;
      this._sig = null;
      if (this._hist) this._renderHist();
    }
    const g = BPC_GUIDELINES[c.guideline];
    const sc = this._scales(g);
    const sys = bpcNum(h, c.systolic_entity), dia = bpcNum(h, c.diastolic_entity);
    const pulse = bpcNum(h, c.pulse_entity);
    this._maybeFetch(false);
    let last = this._hist && this._hist.last;
    const helperTime = bpcHelperTime(h, c.last_entity);
    if (helperTime !== null && (!last || helperTime > last.t)) last = { t: helperTime, exact: true };
    const when = last ? (last.exact ? bpcT(lang, "measured", { when: bpcRelative(h, last.t) })
      : bpcT(lang, "measured_on", { date: new Date(last.t).toLocaleDateString(bpcLocale(h), { day: "numeric", month: "short" }) })) : "";
    const avg = this._hist && this._hist.average;
    const sig = [sys, dia, pulse, when, avg && avg.systolic, avg && avg.diastolic, c.show_average, c.show_reference, c.show_history].join("|");
    if (sig === this._sig) return;
    this._sig = sig;

    const $ = (id) => this.shadowRoot.getElementById(id);
    $("hsub").textContent = [bpcT(lang, "g_" + c.guideline), when].filter(Boolean).join(" " + BPC_DOT + " ");
    this._setRow("sys", sys, sc.sys, g.systolic, g, lang);
    this._setRow("dia", dia, sc.dia, g.diastolic, g, lang);
    const chip = $("chip");
    chip.hidden = sys === null && dia === null;
    if (!chip.hidden) {
      const ci = bpcClassify(g, sys, dia);
      chip.textContent = bpcT(lang, "c_" + g.categories[ci]);
      chip.style.background = bpcColor(ci, g.categories.length);
    }
    const showPulse = pulse !== null;
    const showAvg = !!c.show_average && !!avg;
    const showRef = c.show_reference !== false;
    $("pulse").hidden = !showPulse;
    if (showPulse) $("pv").textContent = Math.round(pulse) + " bpm";
    $("avg").hidden = !showAvg;
    if (showAvg) $("av").textContent = Math.round(avg.systolic) + "/" + Math.round(avg.diastolic);
    $("ref").hidden = !showRef;
    if (showRef) {
      $("ref").textContent = bpcT(lang, "reference", { label: bpcT(lang, "c_" + g.categories[0]), sys: g.systolic[0],
        dia: g.diastolic[0], source: bpcT(lang, "s_" + c.guideline) });
    }
    $("foot").hidden = !(showPulse || showAvg || showRef);
    $("hist").hidden = c.show_history === false;
  }

  /* The "today" helper sensors that are linked and exist. */
  _todayIds(c) {
    const h = this._hass;
    const ok = (id) => (id && h.states[id] ? id : null);
    return { sys: ok(c.systolic_today_entity), dia: ok(c.diastolic_today_entity) };
  }

  /* History: on first render, when a value or the last measurement changes, and every hour. */
  _maybeFetch(force) {
    const c = this._c, h = this._hass;
    if (c && c.layout === "wave") {
      if (force) this._epoch += 1;
      return this._loadWave();
    }
    if (!h || !c || !this._built || this._loading) return;
    if (c.show_history === false && !c.show_average) return;
    const st = (id) => (id && h.states[id] ? h.states[id].state : "");
    const today = this._todayIds(c);
    const sig = [c.systolic_entity, c.diastolic_entity, c.history_days, st(c.systolic_entity), st(c.diastolic_entity),
      c.last_entity, st(c.last_entity), today.sys, today.dia].join("|");
    if (!force && sig === this._histSig) return;
    this._histSig = sig;
    this._fetch(c);
  }

  async _fetch(c) {
    const h = this._hass;
    this._loading = true;
    const end = new Date();
    end.setHours(24, 0, 0, 0);
    const start = new Date(end);
    start.setDate(start.getDate() - c.history_days);
    try {
      const { days, last } = await this._read(c, start.getTime(), false);
      this._hist = { days, last, average: bpcAverage(days), start: start.getTime(), end: end.getTime(), n: c.history_days };
      this._sig = null;
      if (this._c.layout === "classic") this._renderHist();
      this._render();
    } catch (e) {
      const plot = this.shadowRoot && this.shadowRoot.getElementById("plot");
      if (plot) plot.innerHTML = `<div class="msg">${bpcEsc(bpcT(bpcLang(h), "history_error"))}</div>`;
    }
    this._loading = false;
  }

  /* Days with readings and last measurement from `start` (ms) to now: recorder history
     and daily statistics of the sensors and of the helpers; with the pulse on request. */
  async _read(c, start, withPulse) {
    const h = this._hass;
    const ids = [c.systolic_entity, c.diastolic_entity];
    const today = this._todayIds(c);
    const pulse = withPulse && c.pulse_entity && h.states[c.pulse_entity] ? c.pulse_entity : null;
    const unique = (list) => list.filter((id, i) => id && list.indexOf(id) === i);
    const range = { start_time: new Date(start).toISOString(), end_time: new Date().toISOString() };
    let errors = 0;
    const none = () => { errors += 1; return {}; };
    const [raw, stats] = await Promise.all([
      h.callWS(Object.assign({
        type: "history/history_during_period", entity_ids: unique(ids.concat([pulse])), minimal_response: true,
        no_attributes: true, significant_changes_only: false
      }, range)).catch(none),
      h.callWS(Object.assign({
        type: "recorder/statistics_during_period", statistic_ids: unique(ids.concat([today.sys, today.dia, pulse])), period: "day",
        types: ["min", "max", "mean"]
      }, range)).catch(none)
    ]);
    const sysRaw = (raw && raw[ids[0]]) || [], diaRaw = (raw && raw[ids[1]]) || [];
    const firsts = [sysRaw[0], diaRaw[0]].filter(Boolean).map((r) => {
      const v = r.lu !== undefined ? r.lu : r.last_updated;
      return typeof v === "number" ? (v < 1e11 ? v * 1000 : v) : Date.parse(v);
    }).filter((t) => isFinite(t));
    const rawFrom = firsts.length ? Math.max.apply(null, firsts) : null;
    const readings = bpcReadings(sysRaw, diaRaw);
    const stat = (id) => (id && stats ? stats[id] : null);
    let days = bpcMergeDays(bpcDaysFromReadings(readings),
      bpcDaysFromHelpers(stat(today.sys), stat(today.dia)),
      bpcDaysFromStatistics(stat(ids[0]), stat(ids[1])), rawFrom)
      .filter((d) => d.date >= bpcDayKey(start));
    if (withPulse) {
      days = bpcDaysWithPulse(days, readings, pulse && raw ? raw[pulse] : null, stat(pulse));
      /* the first day of the recorder history can miss readings: their number is not known */
      for (const d of days) if (rawFrom && d.date === bpcDayKey(rawFrom) && rawFrom > bpcDayStart(d.date) + 1000) d.count = null;
    }
    let last = null;
    if (readings.length) last = { t: readings[readings.length - 1].t, exact: true };
    else if (days.length) last = { t: bpcDayStart(days[days.length - 1].date) + BPC_DAY / 2, exact: false };
    return { days, last, failed: errors === 2 };
  }

  _dayLevel(d, g) {
    return bpcClassify(g, d.systolic ? d.systolic.mean : null, d.diastolic ? d.diastolic.mean : null);
  }

  _renderHist() {
    const d = this._hist, c = this._c, h = this._hass;
    const plot = this.shadowRoot && this.shadowRoot.getElementById("plot");
    if (!plot || !d || !c) return;
    const lang = bpcLang(h);
    const g = BPC_GUIDELINES[c.guideline];
    const days = d.days.filter((x) => x.systolic || x.diastolic);
    if (!days.length) {
      plot.innerHTML = `<div class="msg">${bpcEsc(bpcT(lang, "no_history"))}</div>`;
      return;
    }
    let lo = Infinity, hi = -Infinity;
    for (const x of days) {
      for (const b of [x.systolic, x.diastolic]) {
        if (!b) continue;
        lo = Math.min(lo, b.min);
        hi = Math.max(hi, b.max);
      }
    }
    const pad = (hi - lo) * 0.08 + 2;
    lo -= pad;
    hi += pad;
    const step = bpcNiceStep((hi - lo) / 4.5);
    const W = 480, H = 210, L = 6, R = 442, T = 8, B = 178;
    this._geom = { W, L, R };
    const yOf = (v) => B - (v - lo) / (hi - lo) * (B - T);
    const xOf = (ms) => L + (ms - d.start) / (d.end - d.start) * (R - L);
    let svg = "";
    for (let v = Math.ceil(lo / step) * step; v <= hi + 0.001; v += step) {
      const y = yOf(v);
      svg += `<line class="grid-line" x1="${L}" y1="${y.toFixed(1)}" x2="${R}" y2="${y.toFixed(1)}"/><text class="ylab" x="${R + 6}" y="${(y + 3.5).toFixed(1)}">${Math.round(v)}</text>`;
    }
    /* Mondays as day/month up to 90 days, as in the original card; months beyond. */
    const weekly = d.n <= 90;
    for (const dt = new Date(d.start); dt.getTime() < d.end; dt.setDate(dt.getDate() + 1)) {
      if (weekly ? dt.getDay() !== 1 : dt.getDate() !== 1) continue;
      const x = xOf(dt.getTime()).toFixed(1);
      const label = weekly ? dt.getDate() + "/" + (dt.getMonth() + 1) : dt.toLocaleDateString(bpcLocale(h), { month: "short" });
      svg += `<line class="day-line" x1="${x}" y1="${T}" x2="${x}" y2="${B}"/><text class="xlab" x="${x}" y="${B + 14}">${bpcEsc(label)}</text>`;
    }
    const slot = (R - L) / d.n;
    svg += `<rect id="hband" x="0" y="${T}" width="${Math.max(1, slot).toFixed(1)}" height="${B - T}" rx="3" fill="color-mix(in srgb,var(--primary-text-color) 9%,transparent)" visibility="hidden" pointer-events="none"/>`;
    const bw = Math.max(2.2, Math.min(6, slot * 0.42));
    this._points = [];
    for (const x of days) {
      const ms = bpcDayStart(x.date);
      const cx = xOf(ms + BPC_DAY / 2);
      const color = bpcColor(this._dayLevel(x, g), g.categories.length);
      if (x.systolic && x.diastolic) {
        svg += `<line x1="${cx.toFixed(1)}" y1="${yOf(x.systolic.max).toFixed(1)}" x2="${cx.toFixed(1)}" y2="${yOf(x.diastolic.min).toFixed(1)}" stroke="${color}" stroke-width="1.2" opacity="0.45"/>`;
      }
      for (const b of [x.systolic, x.diastolic]) {
        if (!b) continue;
        let yA = yOf(b.max), yB = yOf(b.min);
        if (yB - yA < bw) {
          const mid = (yA + yB) / 2;
          yA = mid - bw / 2;
          yB = mid + bw / 2;
        }
        svg += `<line x1="${cx.toFixed(1)}" y1="${yA.toFixed(1)}" x2="${cx.toFixed(1)}" y2="${yB.toFixed(1)}" stroke="${color}" stroke-width="${bw.toFixed(1)}" stroke-linecap="round"/>`;
      }
      this._points.push({ ms, cx, x });
    }
    plot.innerHTML = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">${svg}</svg><div class="tip" id="tip" hidden></div>`;
    this._bindHover(plot, xOf, g, lang);
  }

  _bindHover(plot, xOf, g, lang) {
    const svg = plot.querySelector("svg"), tip = plot.querySelector("#tip"), band = plot.querySelector("#hband");
    const h = this._hass;
    const hide = () => {
      tip.hidden = true;
      band.setAttribute("visibility", "hidden");
    };
    const move = (ev) => {
      const r = svg.getBoundingClientRect();
      const px = (ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left;
      const vx = px * this._geom.W / r.width;
      if (vx < this._geom.L || vx > this._geom.R) return hide();
      let best = null;
      for (const p of this._points) if (!best || Math.abs(p.cx - vx) < Math.abs(best.cx - vx)) best = p;
      if (!best || Math.abs(best.cx - vx) > (this._geom.R - this._geom.L) / this._hist.n * 3.5) return hide();
      band.setAttribute("x", xOf(best.ms).toFixed(1));
      band.setAttribute("visibility", "visible");
      const x = best.x, zi = this._dayLevel(x, g);
      const row = (name, b) => !b ? "" :
        `<div class="tiprow">${name} ${bpcEsc(bpcT(lang, "min"))} <span class="tipv">${Math.round(b.min)}</span> ${BPC_DOT} ${bpcEsc(bpcT(lang, "mean"))} <span class="tipv">${Math.round(b.mean)}</span> ${BPC_DOT} ${bpcEsc(bpcT(lang, "max"))} <span class="tipv">${Math.round(b.max)}</span></div>`;
      /* "Mon 17/11": weekday in the language of the profile, day/month as in the original card */
      const dt = new Date(best.ms);
      const day = dt.toLocaleDateString(bpcLocale(h), { weekday: "short" }).replace(/\.$/, "") + " " + dt.getDate() + "/" + (dt.getMonth() + 1);
      tip.innerHTML = `<div class="tiph">${bpcEsc(day)} <span style="color:${bpcColor(zi, g.categories.length)}">${bpcEsc(bpcT(lang, "c_" + g.categories[zi]))}</span></div>` +
        row("SYS", x.systolic) + row("DIA", x.diastolic);
      tip.hidden = false;
      const tw = tip.offsetWidth;
      tip.style.left = Math.max(4, Math.min(r.width - tw - 4, px - tw / 2)) + "px";
    };
    svg.addEventListener("mousemove", move);
    svg.addEventListener("mouseleave", hide);
    svg.addEventListener("touchstart", move, { passive: true });
    svg.addEventListener("touchend", hide);
  }

  /* ---------------- wave layout ---------------- */

  _buildWave(c, lang) {
    const g = BPC_GUIDELINES[c.guideline];
    const sc = this._scales(g);
    const t = (k) => bpcEsc(bpcT(lang, k));
    const num = (k, unit) => `<button type="button" class="num" data-entity="${k}"><span class="v" id="v_${k}">--</span><span class="l">${t("wave_" + k)}${unit}</span></button>`;
    const row = (k) => `<div class="row" id="row_${k}" data-entity="${k}"><div class="rowhead"><span class="rlab">${t("wave_" + k + "_label")}</span><span class="rzone" id="rz_${k}"></span></div>${this._band(g, sc[k], k)}</div>`;
    this._root().innerHTML = `<style>${BPC_STYLE_WAVE}</style>
<ha-card>
  <div class="head"><div class="hic"><ha-icon icon="${bpcEsc(c.icon || "mdi:heart-pulse")}"></ha-icon></div>
    <div class="ht"><div class="htitle">${bpcEsc(c.title || c.name || bpcT(lang, "default_title"))}</div><div class="hsub" id="hsub"></div></div>
    <div class="chip" id="chip" hidden><i></i><span id="chipt"></span></div></div>
  <div class="stage" id="stage">
    <div class="clip" id="clip" aria-hidden="true"><svg class="line" viewBox="0 0 ${BPC_WAVE.width} ${BPC_WAVE.height}"><path id="wave"/></svg></div>
    <div class="dotbox" id="dotbox" aria-hidden="true"><div class="dotmv"><i></i></div></div>
    <div class="nums">${num("sys", "")}${num("dia", " " + BPC_DOT + " mmHg")}</div>
    <button type="button" class="bpm" id="pulse" data-entity="pulse" hidden><span class="heart"><ha-icon icon="mdi:heart"></ha-icon></span><span id="pv"></span></button>
  </div>
  ${row("sys")}${row("dia")}
  <div class="hist" id="hist"${c.show_history === false ? " hidden" : ""}>
    <div class="histhead"><div class="hh"><div class="pt" id="pt"></div><div class="ps" id="ps"></div></div>
      <div class="periods" role="group" aria-label="${t("period")}">${BPC_PERIODS.map((p) =>
    `<button type="button" data-period="${p}" aria-label="${t("period_" + p)}">${t("period_short_" + p)}</button>`).join("")}</div></div>
    <div class="plot" id="plotw"><input type="range" id="range" min="0" max="0" step="1" hidden><div class="ring"></div><div id="chart" style="height:100%"></div></div>
  </div>
</ha-card>`;
    const root = this.shadowRoot;
    root.querySelector("ha-card").addEventListener("click", (ev) => this._moreInfo(ev));
    root.querySelector(".periods").addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-period]");
      if (!b) return;
      this._period = Number(b.dataset.period);
      this._sel = null;
      this._render();
    });
    this._bindRange(root.getElementById("plotw"), root.getElementById("range"));
    this._built = true;
    this._observe();
  }

  /* The range input serves the keyboard and screen readers. Mouse and touch are handled on
     its container: iOS does not move a range input when its track is tapped, and a vertical
     scroll that starts on the chart must not choose a day. */
  _bindRange(plot, range) {
    range.addEventListener("input", () => {
      const v = Number(range.value);
      this._select(bpcPickSlot(this._slots, v, v - this._index));
    });
    /* a range input is always "focus-visible": no focus ring after a click */
    range.addEventListener("keydown", () => plot.classList.remove("mouse"));
    range.addEventListener("blur", () => plot.classList.remove("mouse"));
    let down = null;
    const pick = (ev) => {
      const r = plot.getBoundingClientRect(), n = this._slots.length;
      const i = Math.floor((ev.clientX - r.left) / Math.max(1, r.width - BPC_CHART.axis) * n);
      this._select(bpcPickSlot(this._slots, Math.max(0, Math.min(n - 1, i)), 0));
    };
    plot.addEventListener("pointerdown", (ev) => {
      if (range.hidden || !ev.isPrimary || ev.button !== 0) return;
      down = { x: ev.clientX, drag: ev.pointerType === "mouse" };
      if (!down.drag) return;
      ev.preventDefault();
      plot.setPointerCapture(ev.pointerId);
      plot.classList.add("mouse");
      range.focus({ preventScroll: true });
      pick(ev);
    });
    plot.addEventListener("pointermove", (ev) => {
      if (!down || !ev.isPrimary) return;
      if (Math.abs(ev.clientX - down.x) > 6) down.drag = true;
      if (down.drag) pick(ev);
    });
    plot.addEventListener("pointerup", (ev) => {
      if (down && !down.drag) pick(ev);
      down = null;
    });
    plot.addEventListener("pointercancel", () => { down = null; });
  }

  _select(i) {
    if (i < 0) return;
    this._sel = this._slots[i].date;
    this._render();
  }

  /* Redraw when the width changes, stop the movement when the card cannot be seen. */
  _observe() {
    if (!this.isConnected || this._ro || !this._c || this._c.layout !== "wave") return;
    this._ro = new ResizeObserver(() => {
      if (this._c && this._c.layout === "wave" && this.clientWidth !== this._width) this._render();
    });
    this._ro.observe(this);
    this._io = new IntersectionObserver((list) => {
      this._offscreen = !list[list.length - 1].isIntersecting;
      this._setPaused();
    });
    this._io.observe(this);
    this._onVisibility = () => this._setPaused();
    document.addEventListener("visibilitychange", this._onVisibility);
  }

  _unobserve() {
    clearTimeout(this._late);
    if (!this._ro) return;
    this._ro.disconnect();
    this._io.disconnect();
    document.removeEventListener("visibilitychange", this._onVisibility);
    this._ro = this._io = null;
  }

  _setPaused() {
    const stage = this.shadowRoot && this.shadowRoot.getElementById("stage");
    if (stage) stage.classList.toggle("paused", !!this._offscreen || document.hidden);
  }

  /* 30 days are read at the start, the year only when it is shown. Each result is kept in
     memory until a value, the last measurement or the day changes, and for one hour. */
  async _loadWave() {
    const c = this._c, h = this._hass;
    if (!h || !c || !this._built || this._busy) return;
    const cache = this._cache;
    const key = this._period === 365 ? 365 : 30;
    const st = (id) => (id && h.states[id] ? h.states[id].state : "");
    const today = this._todayIds(c);
    const sig = [this._epoch, c.systolic_entity, c.diastolic_entity, c.pulse_entity, st(c.systolic_entity),
      st(c.diastolic_entity), c.last_entity, st(c.last_entity), today.sys, today.dia, bpcDayKey(Date.now())].join("|");
    if (cache[key] && cache[key].sig === sig) return;
    this._busy = true;
    let data;
    try {
      data = await this._read(c, bpcPeriodStart(key, Date.now()), true);
    } catch (e) {
      data = { days: [], last: null, failed: true };
    }
    if (cache !== this._cache) return; // the configuration changed in the meantime
    cache[key] = Object.assign(data, { sig });
    this._busy = false;
    this._render(); // also reads again if something changed during the request
  }

  _renderWave(h, c, lang) {
    const layout = JSON.stringify(["wave", c.guideline, c.title, c.name, c.icon, lang, bpcLocale(h)]);
    if (!this._built || layout !== this._layout) {
      this._buildWave(c, lang);
      this._layout = layout;
      this._sig = this._runSig = this._chartSig = null;
    }
    const now = Date.now();
    const sysNow = bpcNum(h, c.systolic_entity), diaNow = bpcNum(h, c.diastolic_entity);
    const helperTime = bpcHelperTime(h, c.last_entity);
    /* a new measurement goes back to the last reading; the history is read again a little
       later too, because the recorder writes new states every few seconds */
    const prev = this._prev || {};
    const moved = (a, b) => a !== null && a !== undefined && b !== null && a !== b;
    if (moved(prev.sys, sysNow) || moved(prev.dia, diaNow)) this._seen = now;
    if (this._seen === now || moved(prev.helper, helperTime)) {
      this._sel = null;
      clearTimeout(this._late);
      this._late = setTimeout(() => { this._epoch += 1; this._loadWave(); }, 10000);
    }
    this._prev = { sys: sysNow === null ? prev.sys : sysNow, dia: diaNow === null ? prev.dia : diaNow,
      helper: helperTime === null ? prev.helper : helperTime };
    this._loadWave();

    const period = this._period;
    const data = this._cache[period === 365 ? 365 : 30] || null;
    const slots = this._slots = data ? bpcSlots(data.days, period, now) : [];
    const lastIndex = bpcPickSlot(slots, slots.length - 1, 0);
    let index = this._sel ? slots.findIndex((s) => s.date === this._sel && bpcHasValue(s)) : -1;
    if (index < 0 || index === lastIndex) {
      if (data) this._sel = null;
      index = lastIndex;
    }
    this._index = index;
    const day = this._sel && index >= 0 ? slots[index] : null;

    const round = (v) => (typeof v === "number" ? Math.round(v) : null);
    const mean = (k) => round(day[k] && day[k].mean);
    const sys = day ? mean("systolic") : round(sysNow), dia = day ? mean("diastolic") : round(diaNow);
    const pulse = round(day ? day.pulse : bpcNum(h, c.pulse_entity));
    const dateText = (s) => (s.date.length === 7
      ? new Date(bpcDayStart(s.date + "-01")).toLocaleDateString(bpcLocale(h), { month: "long", year: "numeric" })
      : new Date(bpcDayStart(s.date)).toLocaleDateString(bpcLocale(h), { day: "numeric", month: "long" }));
    let when = "";
    if (day) when = dateText(day);
    else {
      const any = data || this._cache[30] || this._cache[365];
      let last = any ? any.last : null;
      for (const t of [helperTime, this._seen]) if (t && (!last || t > last.t)) last = { t, exact: true };
      if (last) when = last.exact ? bpcRelative(h, last.t, now)
        : new Date(last.t).toLocaleDateString(bpcLocale(h), { day: "numeric", month: "long" });
    }
    this._width = this.clientWidth;
    const from = bpcDayKey(bpcPeriodStart(period, now));
    const sig = JSON.stringify([sys, dia, pulse, when, period, this._sel, index, data && data.sig, this._width, c.animate, from]);
    if (sig === this._sig) return;
    this._sig = sig;

    const $ = (id) => this.shadowRoot.getElementById(id);
    const g = BPC_GUIDELINES[c.guideline], sc = this._scales(g), n = g.categories.length;
    const known = sys !== null || dia !== null;
    const level = bpcClassify(g, sys, dia);
    const category = known ? bpcT(lang, "c_" + g.categories[level]) : "";
    this.shadowRoot.querySelector("ha-card").style.setProperty("--bpc-c", known ? bpcColor(level, n) : "var(--secondary-text-color)");
    $("hsub").textContent = when;
    $("chip").hidden = !known;
    $("chipt").textContent = category;
    for (const [k, v, bounds] of [["sys", sys, g.systolic], ["dia", dia, g.diastolic]]) {
      const mk = $(k + "_mk"), zone = v === null ? 0 : bpcLevel(v, bounds);
      $("v_" + k).textContent = v === null ? "--" : v;
      $("rz_" + k).textContent = v === null ? "" : bpcT(lang, "c_" + g.categories[zone]);
      $("rz_" + k).style.color = v === null ? "" : bpcColor(zone, n);
      mk.hidden = v === null;
      if (v === null) continue;
      mk.style.left = Math.max(0, Math.min(100, (v - sc[k].min) / (sc[k].max - sc[k].min) * 100)) + "%";
      mk.style.background = bpcColor(zone, n);
    }
    this._spaceTicks();
    this._renderStage($, sys, dia, pulse, c);

    if (c.show_history === false) return;
    for (const b of this.shadowRoot.querySelectorAll("[data-period]")) {
      b.setAttribute("aria-pressed", String(Number(b.dataset.period) === period));
    }
    const avg = data ? bpcPeriodAverage(data.days.filter((d) => d.date >= from)) : null;
    const span = (b) => (!b ? "--" : Math.round(b.min) === Math.round(b.max) ? Math.round(b.min)
      : Math.round(b.min) + "–" + Math.round(b.max));
    $("pt").textContent = day ? dateText(day) : bpcT(lang, "period_" + period);
    $("ps").textContent = day
      ? span(day.systolic) + " / " + span(day.diastolic) + " mmHg" +
        (day.count ? " " + BPC_DOT + " " + bpcT(lang, day.count === 1 ? "reading_one" : "reading_many", { n: day.count }) : "")
      : avg ? bpcT(lang, "period_average", { sys: Math.round(avg.systolic), dia: Math.round(avg.diastolic) }) : "";
    this._renderChart($, slots, data, g, lang, h);
    const range = $("range");
    range.hidden = index < 0;
    if (index < 0) return;
    range.max = String(slots.length - 1);
    range.value = String(index);
    range.setAttribute("aria-label", bpcT(lang, period === 365 ? "choose_month" : "choose_day"));
    range.setAttribute("aria-valuetext", bpcT(lang, "day_value", { date: dateText(slots[index]),
      sys: sys === null ? "--" : sys, dia: dia === null ? "--" : dia, category }));
    this.shadowRoot.querySelectorAll(".drop").forEach((el) => {
      el.classList.toggle("dim", !!day && Number(el.dataset.i) !== index);
    });
  }

  /* On narrow cards leaves out the thresholds that would touch the previous one. */
  _spaceTicks() {
    for (const box of this.shadowRoot.querySelectorAll(".ticks")) {
      let end = -Infinity;
      for (const tick of box.children) {
        tick.style.visibility = "";
        const r = tick.getBoundingClientRect();
        if (r.left < end + 3) tick.style.visibility = "hidden";
        else end = r.right;
      }
    }
  }

  /* Waveform, dot and pulse. The class "run" is removed and added again when the values
     change, so that the three animations restart together. */
  _renderStage($, sys, dia, pulse, c) {
    const stage = $("stage"), drawn = sys !== null && dia !== null;
    $("clip").toggleAttribute("hidden", !drawn);
    $("dotbox").hidden = !drawn;
    if (drawn) {
      const w = bpcWave(sys, dia, stage.clientWidth);
      $("wave").setAttribute("d", w.path);
      $("dotbox").style.top = w.crest.toFixed(1) + "px";
      $("dotbox").style.height = (w.foot - w.crest).toFixed(1) + "px";
    }
    const beats = pulse !== null && pulse > 0;
    $("pulse").hidden = !beats;
    if (beats) $("pv").textContent = pulse + " bpm";
    const run = [sys, dia, pulse, c.animate].join("|");
    if (run === this._runSig) return;
    this._runSig = run;
    stage.classList.remove("run");
    if (!beats || !c.animate) return;
    stage.style.setProperty("--bpc-t", (60 / pulse).toFixed(4) + "s");
    void stage.offsetWidth; // the removal must be seen before the class comes back
    this._setPaused();
    stage.classList.add("run");
  }

  /* History as drops: still by design, no animations and no transitions. */
  _renderChart($, slots, data, g, lang, h) {
    const box = $("chart"), K = BPC_CHART, period = this._period;
    const width = $("plotw").clientWidth || 366;
    const sig = [period, width, data ? data.sig : "", slots.length ? slots[0].date : ""].join("|");
    if (sig === this._chartSig) return;
    this._chartSig = sig;
    const full = slots.filter(bpcHasValue);
    if (!full.length) {
      box.innerHTML = `<div class="msg">${bpcEsc(bpcT(lang, !data ? "loading" : data.failed ? "history_error" : "no_history"))}</div>`;
      return;
    }
    let lo = 75, hi = 145;
    for (const s of full) for (const b of [s.systolic, s.diastolic]) if (b) { lo = Math.min(lo, b.min); hi = Math.max(hi, b.max); }
    lo -= 3;
    hi += 3;
    const y = (v) => K.top + (hi - v) / (hi - lo) * (K.bottom - K.top);
    const right = width - K.axis, step = right / slots.length;
    const W = Math.min(K.drop[period], step * 0.86);
    const n = g.categories.length;
    let svg = "", defs = "";
    for (const v of g.limits) {
      svg += `<line class="limit" x1="0" y1="${y(v).toFixed(1)}" x2="${right}" y2="${y(v).toFixed(1)}"/><text x="${width}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end">${v}</text>`;
    }
    const grads = {};
    slots.forEach((s, i) => {
      const x = (i + 0.5) * step;
      if (period !== 30 || (slots.length - 1 - i) % 7 === 0) {
        const d = new Date(bpcDayStart(period === 365 ? s.date + "-01" : s.date));
        const label = period === 30 ? d.getDate()
          : d.toLocaleDateString(bpcLocale(h), period === 7 ? { weekday: "narrow" } : { month: "narrow" });
        svg += `<text class="xlab" x="${x.toFixed(1)}" y="${K.height - 4}">${bpcEsc(label)}</text>`;
      }
      if (!bpcHasValue(s)) return;
      const color = (b, bounds) => (b ? bpcColor(bpcLevel(Math.round(b.mean), bounds), n) : null);
      const cs = color(s.systolic, g.systolic), cd = color(s.diastolic, g.diastolic);
      let fill = cs || cd;
      if (cs && cd && cs !== cd) {
        const pair = cs + cd;
        if (!grads[pair]) {
          grads[pair] = "bpc-" + this._uid + "-" + Object.keys(grads).length;
          defs += `<linearGradient id="${grads[pair]}" x1="0" y1="0" x2="0" y2="1"><stop offset="25%" style="stop-color:${cs}"/><stop offset="85%" style="stop-color:${cd}"/></linearGradient>`;
        }
        fill = "url(#" + grads[pair] + ")";
      }
      const p = (b) => (b ? [y(b.max), y(b.min)] : [null, null]);
      const a = p(s.systolic), b = p(s.diastolic);
      let drop = `<path d="${bpcDropPath(x, a[0], a[1], b[0], b[1], W)}" style="fill:${fill}"/>`;
      if (W > 12) {
        const t = s.systolic ? a : b, w = s.systolic ? W : W * 0.8;
        const top = (t[0] + t[1]) / 2 - Math.max(w, t[1] - t[0]) / 2;
        drop += `<ellipse cx="${(x - w * 0.17).toFixed(1)}" cy="${(top + w * 0.34).toFixed(1)}" rx="${(w * 0.1).toFixed(1)}" ry="${(w * 0.14).toFixed(1)}" fill="#fff" fill-opacity="0.55"/>`;
      }
      svg += `<g class="drop" data-i="${i}">${drop}</g>`;
    });
    box.innerHTML = `<svg viewBox="0 0 ${width} ${K.height}" aria-hidden="true"><defs>${defs}</defs>${svg}</svg>`;
  }
}

/* ------------------------------------------------------------------ */
/* One-click helpers (visual editor, administrators only)              */
/* ------------------------------------------------------------------ */

/* Object id that Home Assistant derives from an (ASCII) helper name. */
function bpcSlug(s) {
  return String(s).toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
}

function bpcErrText(err) {
  if (!err) return "unknown error";
  if (typeof err === "string") return err;
  if (err.body && err.body.message) return String(err.body.message);
  if (err.message) return String(err.message);
  if (err.error) return String(err.error);
  if (typeof err.body === "string" && err.body) return err.body;
  try { return JSON.stringify(err); } catch (e) { return String(err); }
}

function bpcDelay(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

/* State template of a "today" sensor: the value of the source sensor on the day
   of the last measurement, none on other days (now() makes it unknown at midnight). */
function bpcTodayTemplate(source, last) {
  return "{% set v = states('" + source + "') %}{{ v | float if is_number(v) and states('" + last +
    "')[:10] == now().strftime('%Y-%m-%d') else none }}";
}

/* Automation that sets the input_datetime at every new measurement. Values restored
   after a restart (from unknown / unavailable) and attribute-only changes are skipped;
   systolic and diastolic arrive together, hence mode single and max_exceeded silent.
   The keys work on every supported Home Assistant version. */
function bpcAutomationConfig(systolic, diastolic, last) {
  return {
    alias: BPC_HELPERS.automation.name,
    description: "Created by the Blood Pressure Monitor Card. Records the date and time of every new blood pressure " +
      "measurement in " + last + ", which the daily sensors of the card use. Delete it together with the helpers " +
      "if you stop using them.",
    mode: "single",
    max_exceeded: "silent",
    trigger: [{ platform: "state", entity_id: [systolic, diastolic], not_to: ["unknown", "unavailable"] }],
    condition: [{
      condition: "template",
      value_template: "{{ trigger.from_state is not none and trigger.from_state.state not in ['unknown','unavailable',''] " +
        "and trigger.from_state.state != trigger.to_state.state }}"
    }],
    action: [{
      action: "input_datetime.set_datetime",
      target: { entity_id: last },
      data: { timestamp: "{{ now().timestamp() }}" }
    }]
  };
}

/* Initial value of a new input_datetime: the time of the last reading in the
   recorder history of the last 30 days, or BPC_NEVER. */
async function bpcInitialMeasurement(hass, sys, dia) {
  try {
    const now = Date.now();
    const raw = await hass.callWS({
      type: "history/history_during_period", entity_ids: [sys, dia], minimal_response: true,
      no_attributes: true, significant_changes_only: false,
      start_time: new Date(now - 30 * BPC_DAY).toISOString(), end_time: new Date(now).toISOString()
    });
    const readings = bpcReadings((raw && raw[sys]) || [], (raw && raw[dia]) || []);
    if (readings.length) return { timestamp: Math.round(readings[readings.length - 1].t / 1000) };
  } catch (e) {
    /* no history: never measured */
  }
  return { datetime: BPC_NEVER };
}

/* Creates the missing helpers, reuses the existing ones and returns the updated card
   config. The input_datetime uses the storage-collection WebSocket command, the
   automation the automation config API and the sensors the config flow of the
   Template integration, like the Helpers page of Home Assistant. */
async function bpcCreateHelpers(hass, config, waitMs) {
  const cfg = Object.assign({}, config);
  const out = { config: cfg, created: 0, reused: 0, error: null, noSensors: false };
  const wait = waitMs === undefined ? 300 : waitMs;
  const states = (hass && hass.states) || {};
  const exists = (id) => !!(id && states[id]);
  const byName = (domain, name) => (exists(domain + "." + bpcSlug(name)) ? domain + "." + bpcSlug(name) : null);
  const resolve = async (match) => {
    for (let i = 0; i < 3; i++) {
      await bpcDelay(i === 0 ? wait : wait * 3);
      const reg = await hass.callWS({ type: "config/entity_registry/list" });
      const e = (reg || []).find(match);
      if (e) return e.entity_id;
    }
    return null;
  };
  const src = bpcResolve(config, hass);
  if (!src.systolic_entity || !src.diastolic_entity) {
    out.noSensors = true;
    return out;
  }
  try {
    /* 1. date and time of the last measurement */
    const spec = BPC_HELPERS.last;
    if (exists(cfg[spec.key])) out.reused += 1;
    else if (byName(spec.domain, spec.name)) {
      cfg[spec.key] = byName(spec.domain, spec.name);
      out.reused += 1;
    } else {
      const item = await hass.callWS(Object.assign({ type: spec.domain + "/create", name: spec.name, icon: spec.icon }, spec.data));
      out.created += 1;
      const id = (await resolve((e) => e.platform === spec.domain && e.unique_id === item.id)) || spec.domain + "." + item.id;
      cfg[spec.key] = id;
      const value = await bpcInitialMeasurement(hass, src.systolic_entity, src.diastolic_entity);
      await hass.callService("input_datetime", "set_datetime", Object.assign({ entity_id: id }, value));
    }
    const last = cfg[spec.key];

    /* 2. automation that records every measurement (not linked in the config) */
    const alias = BPC_HELPERS.automation.name;
    const automation = byName("automation", alias) || Object.keys(states).find((id) =>
      id.indexOf("automation.") === 0 && states[id].attributes && states[id].attributes.friendly_name === alias);
    if (automation) out.reused += 1;
    else {
      if (!hass.callApi) throw new Error("callApi not available");
      await hass.callApi("POST", "config/automation/config/" + Date.now(),
        bpcAutomationConfig(src.systolic_entity, src.diastolic_entity, last));
      out.created += 1;
    }

    /* 3. "today" sensors with daily statistics */
    for (const t of BPC_HELPERS.today) {
      if (exists(cfg[t.key])) { out.reused += 1; continue; }
      const found = byName("sensor", t.name);
      if (found) { cfg[t.key] = found; out.reused += 1; continue; }
      if (!hass.callApi) throw new Error("callApi not available");
      let step = await hass.callApi("POST", "config/config_entries/flow", { handler: "template", show_advanced_options: false });
      if (step.type === "menu") step = await hass.callApi("POST", "config/config_entries/flow/" + step.flow_id, { next_step_id: "sensor" });
      if (step.type !== "form") throw new Error("template: unexpected step " + step.type);
      const res = await hass.callApi("POST", "config/config_entries/flow/" + step.flow_id, {
        name: t.name, state: bpcTodayTemplate(src[t.source], last),
        unit_of_measurement: "mmHg", state_class: "measurement"
      });
      if (res.type !== "create_entry") throw new Error("template: " + (res.errors ? JSON.stringify(res.errors) : res.type));
      out.created += 1;
      const entryId = res.result && typeof res.result === "object" ? res.result.entry_id : res.result;
      cfg[t.key] = (entryId && (await resolve((e) => e.config_entry_id === entryId && e.entity_id.indexOf("sensor.") === 0))) ||
        "sensor." + bpcSlug(t.name);
    }
  } catch (err) {
    out.error = bpcErrText(err);
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* Editor                                                              */
/* ------------------------------------------------------------------ */

async function bpcEnsureHaForm() {
  if (customElements.get("ha-form")) return;
  try {
    const helpers = await window.loadCardHelpers();
    const card = await helpers.createCardElement({ type: "entities", entities: [] });
    if (card && card.constructor && card.constructor.getConfigElement) await card.constructor.getConfigElement();
  } catch (e) {
    /* ha-form is defined by the dashboard editor anyway */
  }
  await Promise.race([customElements.whenDefined("ha-form"), new Promise((r) => setTimeout(r, 2000))]);
}

/* A clean configuration: no empty values, no defaults, options of earlier
   versions renamed. */
function bpcCleanConfig(config) {
  const out = Object.assign({}, config);
  if (out.sys_entity && !out.systolic_entity) out.systolic_entity = out.sys_entity;
  if (out.dia_entity && !out.diastolic_entity) out.diastolic_entity = out.dia_entity;
  delete out.sys_entity;
  delete out.dia_entity;
  /* the select of the editor returns a string */
  if (out.default_period) out.default_period = Number(out.default_period);
  for (const k of Object.keys(out)) {
    if (out[k] === "" || out[k] === undefined || out[k] === null) delete out[k];
    else if (k in BPC_DEFAULTS && out[k] === BPC_DEFAULTS[k]) delete out[k];
  }
  out.type = "custom:" + BPC_TAG;
  return out;
}

class BloodPressureCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({}, config);
    this._update();
  }

  set hass(hass) {
    this._hass = hass;
    this._update();
  }

  async _update() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      await bpcEnsureHaForm();
      if (this._form) return;
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => (s.name ? bpcT(bpcLang(this._hass), "ed_" + s.name) : "");
      this._form.addEventListener("value-changed", (ev) => {
        this._config = bpcCleanConfig(Object.assign({}, this._config, ev.detail.value || {}));
        this.dispatchEvent(new CustomEvent("config-changed", {
          detail: { config: JSON.parse(JSON.stringify(this._config)) }, bubbles: true, composed: true
        }));
      });
      this.appendChild(this._form);
    }
    const lang = bpcLang(this._hass);
    const shown = bpcResolve(this._config, this._hass);
    this._form.hass = this._hass;
    this._form.schema = bpcEditorSchema(lang);
    this._form.data = {
      systolic_entity: shown.systolic_entity || undefined,
      diastolic_entity: shown.diastolic_entity || undefined,
      pulse_entity: shown.pulse_entity || undefined,
      guideline: shown.guideline,
      layout: shown.layout,
      default_period: String(shown.default_period),
      animate: shown.animate,
      title: this._config.title,
      icon: this._config.icon,
      history_days: shown.history_days,
      show_history: shown.show_history !== false,
      show_average: !!shown.show_average,
      show_reference: shown.show_reference !== false,
      last_entity: this._config.last_entity || undefined,
      systolic_today_entity: this._config.systolic_today_entity || undefined,
      diastolic_today_entity: this._config.diastolic_today_entity || undefined
    };
    this._renderHelpersPanel();
  }

  /* Panel with the one-click "Create helpers" button, below the form. */
  _renderHelpersPanel() {
    if (!this._form) return;
    if (!this._hp) {
      const box = document.createElement("div");
      box.className = "bpc-hp";
      box.innerHTML = "<style>" +
        ".bpc-hp{margin-top:16px;padding:12px 14px;border:1px solid var(--divider-color);border-radius:12px}" +
        ".bpc-hp-t{font-weight:500;margin-bottom:4px;color:var(--primary-text-color)}" +
        ".bpc-hp-d{font-size:13px;line-height:1.45;color:var(--secondary-text-color);margin-bottom:10px}" +
        ".bpc-hp-row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}" +
        ".bpc-hp button{border:none;border-radius:18px;padding:8px 16px;font:inherit;font-weight:500;cursor:pointer;" +
        "color:var(--text-primary-color,#fff);background:var(--primary-color)}" +
        ".bpc-hp button[hidden]{display:none}" +
        ".bpc-hp button[disabled]{opacity:.55;cursor:default}" +
        ".bpc-hp-s{font-size:13px;color:var(--secondary-text-color)}" +
        ".bpc-hp-s.err{color:var(--error-color,#db4437)}" +
        "</style>" +
        '<div class="bpc-hp-t"></div><div class="bpc-hp-d"></div>' +
        '<div class="bpc-hp-row"><button type="button"></button><span class="bpc-hp-s"></span></div>';
      box.querySelector("button").addEventListener("click", () => this._createHelpers());
      this._hp = box;
      this.appendChild(box);
    }
    const h = this._hass, c = this._config || {};
    const lang = bpcLang(h);
    const admin = !!(h && h.user && h.user.is_admin);
    this._hp.querySelector(".bpc-hp-t").textContent = bpcT(lang, "ed_hp_title");
    this._hp.querySelector(".bpc-hp-d").textContent = bpcT(lang, "ed_hp_desc");
    const btn = this._hp.querySelector("button"), st = this._hp.querySelector(".bpc-hp-s");
    btn.textContent = bpcT(lang, this._hpBusy ? "ed_hp_busy" : "ed_hp_button");
    btn.hidden = !admin;
    btn.disabled = !!this._hpBusy;
    if (this._hpMsg) {
      st.textContent = this._hpMsg.text;
      st.className = "bpc-hp-s" + (this._hpMsg.err ? " err" : "");
    } else {
      let n = 0;
      for (const k of BPC_HELPER_KEYS) if (c[k] && h && h.states && h.states[c[k]]) n += 1;
      st.textContent = admin ? bpcT(lang, "ed_hp_linked", { n, total: BPC_HELPER_KEYS.length }) : bpcT(lang, "ed_hp_admin");
      st.className = "bpc-hp-s";
    }
  }

  async _createHelpers() {
    if (this._hpBusy || !this._hass || !this._config) return;
    const lang = bpcLang(this._hass);
    this._hpBusy = true;
    this._hpMsg = null;
    this._renderHelpersPanel();
    const r = await bpcCreateHelpers(this._hass, this._config, this._hpWait);
    this._hpBusy = false;
    if (r.noSensors) {
      this._hpMsg = { text: bpcT(lang, "ed_hp_no_sensors"), err: true };
    } else {
      this._config = bpcCleanConfig(r.config);
      this.dispatchEvent(new CustomEvent("config-changed", {
        detail: { config: JSON.parse(JSON.stringify(this._config)) }, bubbles: true, composed: true
      }));
      this._hpMsg = r.error
        ? { text: bpcT(lang, "ed_hp_fail", { error: r.error }), err: true }
        : { text: bpcT(lang, "ed_hp_done", { created: r.created, reused: r.reused }), err: false };
    }
    this._update();
  }
}

/* ------------------------------------------------------------------ */
/* Registration                                                        */
/* ------------------------------------------------------------------ */

if (customElements.get(BPC_TAG)) {
  console.warn("BLOOD-PRESSURE-MONITOR-CARD: another copy of the card is already loaded; remove the duplicate resource.");
} else {
  customElements.define(BPC_TAG, BloodPressureCard);
  customElements.define(BPC_EDITOR_TAG, BloodPressureCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: BPC_TAG,
    name: "Blood Pressure Monitor Card",
    description: "Blood pressure on the bands of the ESH, ESC or ACC/AHA guideline, with category, pulse and history by day and by month.",
    preview: true,
    documentationURL: BPC_REPO_URL
  });
  console.info("%c BLOOD-PRESSURE-MONITOR-CARD %c v" + BPC_VERSION + " ",
    "background:#e53935;color:#fff;border-radius:4px 0 0 4px;padding:2px 6px",
    "background:#444;color:#fff;border-radius:0 4px 4px 0;padding:2px 6px");
}
