// Health Coach sidebar page. Reads the overview and report sensors, and the
// long-term statistics of your mapped sensors for the graphs.
// All sensor text is inserted with textContent, never as HTML.
const COLOURS = {
  good: "var(--green-color, #4caf50)",
  watch: "var(--amber-color, #ffc107)",
  check: "var(--red-color, #f44336)",
  none: "var(--blue-grey-color, #607d8b)",
};
const WORDS = { good: "Good", watch: "Watch", check: "Check", none: "" };
const TABS = [
  ["metrics", "Metrics", "mdi:heart-pulse"],
  ["trends", "Trends", "mdi:chart-line"],
  ["reports", "Reports", "mdi:robot-happy-outline"],
];
const GROUPS = {
  Sleep: ["mdi:sleep", "Sleep"],
  Heart: ["mdi:heart", "Heart & recovery"],
  Body: ["mdi:scale-bathroom", "Body"],
  Activity: ["mdi:walk", "Activity"],
};
const ICONS = {
  sleep_duration: "mdi:sleep",
  deep_sleep: "mdi:power-sleep",
  rem_sleep: "mdi:brain",
  resting_heart_rate: "mdi:heart-pulse",
  heart_rate_variability: "mdi:heart-flash",
  blood_oxygen: "mdi:water-percent",
  blood_pressure: "mdi:gauge",
  weight: "mdi:scale-bathroom",
  body_fat: "mdi:percent",
  lean_body_mass: "mdi:arm-flex",
  steps: "mdi:walk",
  exercise_minutes: "mdi:timer-outline",
  distance: "mdi:map-marker-distance",
  flights_climbed: "mdi:stairs-up",
  active_energy: "mdi:fire",
  awake: "mdi:eye",
  core_sleep: "mdi:sleep",
  respiratory_rate: "mdi:lungs",
  heart_rate: "mdi:heart",
  walking_heart_rate: "mdi:walk",
  vo2_max: "mdi:lungs",
  scale_weight: "mdi:weight",
};
// Tiles that carry a small graph, and how many days it covers.
const SPARKS = {
  resting_heart_rate: 7,
  heart_rate_variability: 7,
  heart_rate: 7,
  blood_oxygen: 7,
  blood_pressure: 30,
  weight: 30,
  body_fat: 30,
};
const REPORTS = [
  ["sleep", "Sleep report", "mdi:sleep"],
  ["day", "Day report", "mdi:weather-sunset"],
  ["weekly", "Weekly report", "mdi:calendar-week"],
];
const SVG_NS = "http://www.w3.org/2000/svg";
const WIDTH = 300;
const HEIGHT = 90;
const DAY_MS = 86400000;
const REFRESH_MS = 15 * 60000;
const STYLE = `
  :host { display:block; min-height:100vh; color:var(--primary-text-color);
    background:var(--lovelace-background, var(--primary-background-color)); }
  header { position:sticky; top:0; z-index:2; display:flex; align-items:center; gap:4px;
    padding:0 8px; background:var(--app-header-background-color, var(--card-background-color));
    color:var(--app-header-text-color, var(--primary-text-color));
    border-bottom:1px solid var(--divider-color); }
  header button { background:none; border:0; color:inherit; cursor:pointer; height:52px;
    display:flex; align-items:center; gap:6px; padding:0 14px; font:inherit; opacity:.7;
    border-bottom:3px solid transparent; }
  header button.on { opacity:1; border-bottom-color:currentColor; }
  main { max-width:1600px; margin:0 auto; padding:16px; }
  h1 { font-size:28px; font-weight:500; margin:8px 0 4px; }
  h2 { display:flex; align-items:center; gap:8px; font-size:16px; font-weight:500;
    margin:8px 4px; }
  .columns { display:grid; gap:8px 32px; align-items:start;
    grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr)); max-width:1600px; }
  .tiles { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
  .graphs { display:grid; gap:8px;
    grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr)); }
  .card { background:var(--ha-card-background, var(--card-background-color)); padding:12px;
    border-radius:var(--ha-card-border-radius, 12px); border:1px solid var(--divider-color); }
  .tile { cursor:pointer; min-width:0; }
  .top { display:flex; align-items:center; gap:12px; }
  .icon { flex:none; width:36px; height:36px; border-radius:50%; display:flex;
    align-items:center; justify-content:center; position:relative; }
  .icon::before { content:""; position:absolute; inset:0; border-radius:50%;
    background:currentColor; opacity:.2; }
  .info { min-width:0; }
  .name { font-weight:500; font-size:14px; }
  .line, .note { font-size:12px; color:var(--secondary-text-color); }
  .big { font-size:24px; margin-bottom:6px; }
  .value { font-size:22px; margin:2px 0; }
  .wide { margin-bottom:8px; }
  .text { white-space:pre-wrap; line-height:1.6; }
  svg { width:100%; height:90px; display:block; margin:6px 0 2px; }
  .spark svg { height:42px; margin-bottom:0; }
  .row { display:flex; justify-content:space-between; align-items:center; gap:8px; }
  .write { border:0; border-radius:16px; padding:6px 14px; cursor:pointer;
    background:var(--primary-color); color:var(--text-primary-color); }
  .write[disabled] { opacity:.5; }
`;

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function icon(name) {
  const node = document.createElement("ha-icon");
  node.setAttribute("icon", name);
  return node;
}

function heading(iconName, text) {
  const node = el("h2");
  node.append(icon(iconName), el("span", "", text));
  return node;
}

function shape(tag, attributes) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  return node;
}

function format(value) {
  return value >= 100 ? Math.round(value).toLocaleString() : String(Math.round(value * 10) / 10);
}

function ago(iso) {
  const minutes = Math.round((Date.now() - new Date(iso)) / 60000);
  if (Number.isNaN(minutes)) return "";
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  if (minutes < 48 * 60) return `${Math.round(minutes / 60)} h ago`;
  return `${Math.round(minutes / 1440)} days ago`;
}

// One slot per day, so days without data stay as gaps.
function points(trend, rows, now) {
  const today = new Date(now);
  today.setHours(0, 0, 0, 0);
  const found = [];
  for (const row of rows) {
    const value = row[trend.stat];
    if (value === null || value === undefined) continue;
    const day = new Date(row.start);
    day.setHours(0, 0, 0, 0);
    const slot = trend.days - 1 - Math.round((today - day) / DAY_MS);
    if (slot >= 0 && slot < trend.days) found.push([slot, value / trend.divide]);
  }
  return found;
}

// data: [slot, value] pairs; slots: how many positions the x axis has.
function graph(chart, data, slots, colour) {
  const svg = shape("svg", { viewBox: `0 0 ${WIDTH} ${HEIGHT}`, preserveAspectRatio: "none" });
  const values = data.map((d) => d[1]);
  const high = Math.max(...values);
  const low = chart === "bar" ? 0 : Math.min(...values);
  const span = high - low || 1;
  const step = WIDTH / slots;
  const x = (slot) => (slot + 0.5) * step;
  const y = (value) => HEIGHT - 6 - ((value - low) / span) * (HEIGHT - 12);
  if (chart === "bar") {
    for (const [slot, value] of data) {
      svg.append(shape("rect", { x: slot * step + step * 0.15, width: step * 0.7, y: y(value),
        height: Math.max(HEIGHT - 6 - y(value), 0), fill: colour }));
    }
    return svg;
  }
  if (data.length > 1) {
    const line = data.map(([s, v]) => `${x(s)},${y(v)}`).join(" ");
    svg.append(
      shape("polygon", { points: `${x(data[0][0])},${HEIGHT} ${line} ` +
        `${x(data[data.length - 1][0])},${HEIGHT}`, fill: colour, opacity: 0.15 }),
      shape("polyline", { points: line, fill: "none", stroke: colour, "stroke-width": 2,
        "vector-effect": "non-scaling-stroke" }));
  } else {
    svg.append(shape("circle", { cx: x(data[0][0]), cy: y(data[0][1]), r: 3, fill: colour }));
  }
  return svg;
}

class HealthCoachPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "metrics";
    this._seen = "";
    this._busy = new Set();
    this._history = new Map();
    this._version = 0;
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  set narrow(narrow) {
    this._narrow = narrow;
    this._seen = "";
    this._render();
  }

  _render() {
    if (!this._hass) return;
    const overviews = Object.values(this._hass.states)
      .filter((s) => s.attributes.health_coach_overview);
    const watched = [];
    for (const o of overviews) {
      watched.push(o,
        ...Object.values(o.attributes.reports || {}).map((id) => this._hass.states[id]));
    }
    // Only redraw when something shown here changed (or a minute passed).
    const seen = watched.map((s) => (s ? s.entity_id + s.last_updated : "")).join("|") +
      [...this._busy].join() + this._version + this._tab + Math.floor(Date.now() / 60000);
    if (seen === this._seen) return;
    this._seen = seen;

    const header = el("header");
    if (this._narrow) {
      const menu = el("button");
      menu.append(icon("mdi:menu"));
      menu.addEventListener("click", () => this._fire("hass-toggle-menu"));
      header.append(menu);
    }
    for (const [key, label, iconName] of TABS) {
      const tab = el("button", key === this._tab ? "on" : "");
      tab.append(icon(iconName), el("span", "", label));
      tab.addEventListener("click", () => {
        this._tab = key;
        this._render();
      });
      header.append(tab);
    }
    const main = el("main");
    main.append(el("h1", "", "Health"));
    if (!overviews.length) main.append(el("p", "", "No data yet."));
    for (const overview of overviews) {
      if (this._tab === "metrics") this._metrics(main, overview.attributes);
      else if (this._tab === "trends") this._trends(main, overview.attributes.trends || []);
      else this._reports(main, overview.attributes);
    }
    main.append(el("p", "note",
      "Colours are general guidance, not medical limits. This is not medical advice."));
    this.shadowRoot.replaceChildren(el("style", "", STYLE), header, main);
  }

  _fire(type, detail) {
    const event = new Event(type, { bubbles: true, composed: true });
    event.detail = detail;
    this.dispatchEvent(event);
  }

  _metrics(main, attributes) {
    const items = attributes.items || [];
    const newest = items.map((i) => i.updated).filter(Boolean).sort().pop();
    if (newest) main.append(el("div", "line", `Last new reading ${ago(newest)}`));
    main.append(el("p", "line", "🟢 good · 🟡 watch · 🔴 check · grey = not rated"));
    const columns = el("div", "columns");
    for (const [group, [iconName, title]] of Object.entries(GROUPS)) {
      const mine = items.filter((i) => i.group === group);
      if (!mine.length) continue;
      const column = el("section");
      column.append(heading(iconName, title));
      if (group === "Sleep") column.append(this._sleepCard(mine));
      const tiles = el("div", "tiles");
      for (const item of mine) {
        if (item.key !== "sleep_duration") tiles.append(this._tile(item));
      }
      column.append(tiles);
      columns.append(column);
    }
    main.append(columns);
  }

  _sleepCard(items) {
    const total = items.find((i) => i.key === "sleep_duration");
    const card = el("div", "card wide tile");
    if (!total) return card;
    const value = el("div", "big", total.value);
    value.style.color = COLOURS[total.rating];
    const stages = items.filter((i) => i !== total).map((i) => `${i.name} ${i.value}`).join(" · ");
    card.append(value, el("div", "", stages), el("div", "note", `Updated ${ago(total.updated)}`));
    card.addEventListener("click", () => this._more(total.entity_id));
    return card;
  }

  _tile(item) {
    const colour = COLOURS[item.rating] || COLOURS.none;
    const card = el("div", "card tile");
    const badge = el("div", "icon");
    badge.style.color = colour;
    badge.append(icon(ICONS[item.key] || "mdi:chart-line"));
    const info = el("div", "info");
    info.append(el("div", "name", item.name),
      el("div", "line", `${item.value} · ${ago(item.updated)}`));
    const detail = [WORDS[item.rating], item.note].filter(Boolean).join(" · ");
    if (detail) info.append(el("div", "note", detail));
    const top = el("div", "top");
    top.append(badge, info);
    card.append(top);
    const days = SPARKS[item.key];
    if (days && item.entity_id) {
      const trend = { entity_id: item.entity_id, stat: "mean", days, divide: 1, units: item.units };
      const rows = this._rows(trend, "hour");
      if (rows && rows.length > 1) {
        const spark = el("div", "spark");
        spark.append(graph("line", rows.filter((r) => r.mean !== null).map((r, i) => [i, r.mean]),
          rows.length, colour));
        card.append(spark);
      }
    }
    card.addEventListener("click", () => this._more(item.entity_id));
    return card;
  }

  _more(entityId) {
    if (entityId) this._fire("hass-more-info", { entityId });
  }

  _trends(main, trends) {
    if (!trends.length) main.append(el("p", "", "No graphs for the chosen sensors."));
    const grid = el("div", "graphs");
    for (const trend of trends) {
      const card = el("div", "card");
      const rows = this._rows(trend, "day");
      const data = rows ? points(trend, rows, Date.now()) : [];
      card.append(el("div", "name", `${trend.title}, last ${trend.days} days`));
      if (data.length) {
        const values = data.map((d) => d[1]);
        const unit = trend.unit ? " " + trend.unit : "";
        card.append(el("div", "value", format(values[values.length - 1]) + unit),
          graph(trend.chart, data, trend.days, "var(--primary-color, #03a9f4)"),
          el("div", "note",
            `lowest ${format(Math.min(...values))}, highest ${format(Math.max(...values))}${unit}`));
      } else {
        card.append(el("div", "note", rows ? "No history yet." : "Loading…"));
      }
      grid.append(card);
    }
    main.append(grid);
  }

  _reports(main, attributes) {
    const columns = el("div", "columns");
    for (const [kind, title, iconName] of REPORTS) {
      const entityId = (attributes.reports || {})[kind];
      const state = entityId && this._hass.states[entityId];
      if (!state) continue;
      const key = attributes.entry_id + kind;
      const button = el("button", "write", this._busy.has(key) ? "Writing…" : "Write now");
      button.disabled = this._busy.has(key);
      button.addEventListener("click", () => this._write(attributes.entry_id, kind, key));
      const row = el("div", "row");
      row.append(heading(iconName, title), button);
      const card = el("div", "card");
      card.append(el("div", "text", state.attributes.text || "No report yet."));
      if (!Number.isNaN(new Date(state.state).getTime())) {
        const how = state.attributes.ai_used ? "by the AI" : "by fixed rules";
        card.append(el("p", "note", `Written ${ago(state.state)}, ${how}.`));
      }
      const column = el("section");
      column.append(row, card);
      columns.append(column);
    }
    main.append(columns);
  }

  // Cached statistics rows for one graph; fetches in the background when stale.
  _rows(trend, period) {
    const key = [trend.entity_id, trend.stat, trend.days, period].join();
    const cached = this._history.get(key);
    if (cached && Date.now() - cached.at < REFRESH_MS) return cached.rows;
    this._history.set(key, { at: Date.now(), rows: cached ? cached.rows : null });
    this._fetch(trend, period, key);
    return cached ? cached.rows : null;
  }

  async _fetch(trend, period, key) {
    let rows = [];
    try {
      const message = {
        type: "recorder/statistics_during_period",
        start_time: new Date(Date.now() - trend.days * DAY_MS).toISOString(),
        statistic_ids: [trend.entity_id],
        period,
        types: [trend.stat],
      };
      if (trend.units && Object.keys(trend.units).length) message.units = trend.units;
      const result = await this._hass.callWS(message);
      rows = result[trend.entity_id] || [];
    } catch (error) {
      console.warn("Health Coach could not read history", error);
    }
    this._history.set(key, { at: Date.now(), rows });
    this._version += 1;
    this._render();
  }

  async _write(entryId, kind, key) {
    this._busy.add(key);
    this._render();
    try {
      await this._hass.callService("health_coach", "generate_review",
        { config_entry_id: entryId, kind, notify: false });
    } finally {
      this._busy.delete(key);
      this._render();
    }
  }
}

customElements.define("health-coach-panel", HealthCoachPanel);
