/*
 * Australian Fire Watch for Home Assistant
 *
 * Dependency-free frontend bundle. It registers:
 *   - <australian-fire-watch-panel> for the integration-owned sidebar panel
 *   - <australian-fire-watch-card> for Lovelace dashboards
 *   - custom:australian-fire-watch as a Home Assistant 2026.5+ Community dashboard
 *
 * Safety rule: absent, unknown, or stale data is never described as safe.
 */

const DOMAIN = "australian_fire_watch";
const DEFAULT_RFS_URL =
  "https://www.rfs.nsw.gov.au/fire-information/fires-near-me";
const DEFAULT_RATINGS_URL =
  "https://www.rfs.nsw.gov.au/plan-and-prepare/fire-danger-ratings";
const DEFAULT_BOM_URL = "https://www.bom.gov.au/nsw/warnings/";
const BOM_ATTRIBUTION_URL =
  "http://www.bom.gov.au/data-access/3rd-party-attribution.shtml";
// Official, unmodified Bureau website-footer colour attribution image (558 x 22).
// The data URI keeps attribution available through local HA and Nabu Casa alike.
const BOM_ATTRIBUTION_IMAGE =
  "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAi4AAAAWCAYAAADn/Bc2AAAACXBIWXMAAAsTAAALEwEAmpwYAAAAGXRFWHRTb2Z0d2FyZQBBZG9iZSBJbWFnZVJlYWR5ccllPAAADjBJREFUeNrsnW2MVdUVhvcwQIePDlQxkFYcC1GBIUL8lloxoUXUHxUTS2JisQnYTmOUxmnqH6cW/9iICTSmtGJTqYkJNrH0hzrSkkBrUYIlgxkETKDg0ARSaIEiUAXpefbc93bP4XzdO/fCDK43OZl7z9lnr7XX/ljvXmtfaLiqbc1ZZzAYDAZDBWhtaTYjGKpCy5AeN3voO25a467o8/74423RtSG6ljc9sm9v0vsNRlwMBoPBYMTFUG9c1nDYtX3hJTe18cOir6yOriURgTkS3hxipjQYDAaDwVBP3NDY5Z4Z8XQlpAUsjK69p55vmWnExWAwGAwGw3kjLY83rXQjG05W8/qY6NoQkhcjLgaDwWAwGOoCpYf6CZGXsUZcDAaDwWAw1A2QliojLUnkZbkRF4PBYDAYDHUBvx4qcqalcer9btjXf1KkyoWnnm+5shBxmX7Fl9xrT3zTffiLb/uLz7OmjB8wxnn6gRv8NZgwGHW+2LDgtklu/dJ7Ep9NHDfKP2O889nGyOAB65XWqhWLbu3zLFzHxowcPqDbga5blt17cey672x1v//xvPLFd+G+Wya5pxbcWLiuGVde6uvIw9yZE90vv3f7eW0n7UA3ZNfafqHNag10xq61xt3D1hcqd/af2z15GXrTD4sUX1KIuPzm0dlu+0f/dlf/4FV/8ZkFYaBP/DheitpxoRwBRK+oE3x47hSva63aTH2qN81RF63j8wL6q3nkMD/eew59PGjHJ/0mRx1ecYc+2HDXdRPLbeFzVj+GZBRSUwkgDhAIQ/X40bdmeqfYvnqTm/+zTv938oQx/n6S44fIDEaMHzuy3M51XT0XRAfsV4TgFCV//cW0gr8g+uzQB+6T1xdFxGWJJzA5mDk0rwSTHYLy5tb/d8Syte+Xnx396BObmTXGC+t2+qsWeOjnGwdEHYMREPSLaUxp3kJacPad1+3vM6+TQFRq4rjR3hZLH7jerarh2OwPFpeI9I3ta93RE+lrEGsXbVjz9p5MglNvoAc6Y0f0aY0IFLpf7MBBzpoywT21ZovbfeCYv8ff1zbv8cRl8ua+/xYM5SoFRGf8mBHu5Y0fuuOnPr3gbVY7BzK27T3sSWS9Ma7hcOGyn/3jXffp+nY3bM4y//3Mjt+lFZ2dS1zYbXK133ut64wWORYtFoonX3mvD7lZsWhWeTezaedB99iL7/hy7PB7Dh0v73xYKJnE+s6CorrYHSJHcrlPXUmLKeWoBxmUlZOhXnatimzwPo6X3axk8ox7oTwRsqRFOa197MhpH9+T2hPu+hRBobyIwLzrLvdtAbTju9H97qgd6MU7lEM/RTsog9y4TbADzkg6UMdjL27ydkGuyqut7FKJJMRtldZ+1cGz/uqTN1ZeWLfD2zCUy5jhGfohX/bVGEhzzHHZyFwatVeyu1OISTgusNWcjtfPkY9eRccEuvFZZXlfbQxtHB+fWWMkbkdshPxKQH1KA+t97EmUARn3PfNHrxO2pKxsHe9f2kqbsHH8Wdhe9Qv1Ur/GEnKTCFR8PdDYQF+1G11VXxzcoxy68B5/tV6EkZf4eiJyRt3cG3PFcD8ORDTS2p6lM/3FM9lRZAvZD8+dmjsH88piV+TyjHYjg7H4jY43vL34HOof9kM9QWQFR46jDLFp5wE3f2dnidyM6xMxeH/fYffau3uid5td253T/V8522V/6DqHtMy/+aue8CSRllFNw/pEFla+tb0cDYE4QapENp4t1U16CRL04OyrfXnkepJV0gPdn43pAUFTugt56KP3Qhkr3+r2f5Gxbtt+rzv1IScEqSbkj470p10Hj5yM3jtajuwk6YP83nTPpb4MOmAf6hFoF7aVvnHykmTzashkFhon3ekaxk1LJzB71nny0jD6y+70lhWJZQqlihjgEIN5pfAsEzpMHbz06B3uWDQRcYZMjubS4iXwnfssxkwYJjRlmfBMRu2KFtw22TsJnjHhk9JRTEycLYsL5Vj0wvQLk5dFkGdaeEUCWGRYRPhMvZTlfcrKKSWH8LPbp/Ygj3bEw9EiT4D2hY6ed3iXe4tj6RgtdrxLGXRP0hHnph0c5XoXucmJO27pSt04S/pAui8uEaas6Ft/9cmzZRYYf7yDrcIxgO7oxdjiPn0bpjWVfsHRSzb9kBWdEDmR/qF82l10TGBzdFvz9u6yzeJ9o6hWOD7j8y8+RpDfWRrnyCcqkpXOC1NG2Im6kjYFaZAtsA2p4+aSjSUb22r+ab4pzZY2r7IgAqDxyZymH+MOF/lpzpcNE/LRhzHBmIxH0TRm6CfkrCqR87tKfQ3B6C6lyfmc1fYsneP9ybusEzyXbVmLeD/JXlllaRvRsKOl8UhbtCZyT5tF6YE9qKf7PEQUiYRUGwXBOfMuzvXBFevdhLEjvKNPIi1pUQ4cP6SAOkRGAOkUSA33uSAFYYpl1jUTvExIzk8XRHbfdaCsB6Qgns7CwX//V3/2nynHd+qDAHBfMiAL6OTJyYzLve5x0kL9/kzQ5r/79yBr46O2C2n6iCyhM5+RQ3shNfH2p2HujIllm6M3+ot4DSQMLVIoHmHRDkU7PSYJu1qVZfKHiziLNve1UGp3pe/sBqZfcUn5QGQIFptwgdWuSTsNLfYiOB2l3U/eWQHtQESE0s6ecL9I+8IdfHPBsz/h4sGCGicNtIMy2Jrn3R/9K2pfT2I9lEUn/nbEIj5JkKz4WZrpMXvXUp8itswC9fAOxCgcA3IscpzIwEFn9SN6yUkVheQXaQfEOxwTirBgs0oOtieNEcmPO7ljgU2yUkVysIqiFsGqUr2MDxHz0MYTXW9KmXYrwipdFaWpBPNKUR7ZjTmmSOSbW4ufH+A92oljV8o7JI6MJRA/CM26E5eT1/Ysnde8ffyc/pxXIhKSw9/2Q72kSX0V2iOt7PZShGXV1p195h9rHKCP0YO2ci+e+q8ncIIzAqcbEgqc6LptyXrgjLkU2aAeEQMdIpUTPn7qdKZ8RVggDiIN1EH9aec8iIzwrvRAVuj0eUbkIi9NRlTl4JET5WgHkRRFM3iWRLh4L6xfZATdK9EHYtZLbEZ4IsR7uetNRIjaI8IoEtcW2Xx8Qv/1B2f2vOUcV1I0Zur9bshNS3zKKCNVlE9cGPDs8gg5KrypfDG7jawFqZLFiglVJNydVyepACYyEx99FWZPAiFUFhdImRbaSuR9ccTwsuOqBsdO5O9EtPtGN4WK2bGFMlmkuKf+wgY4jyxbKlxdaZ69P/qsyjgbkWTnOAGUjKw+YRwlhdsrPZSZRuCLjolaIWmMSH61oX4RU/qws0oHlpQS7Z1/1/u1AfuviqXILgTUVqW7OrfuT4x4EYEregg7re0XCiIoaWCMhKnLkFzVG7sPHvPRAJxxmC66NvqOE8eZJ0dK8vfUHIIlrYGTTUtnfJwS7cGpK20SJ0whGZIeyKr07MqopmGZ99MiUaOb0vuzUn2WLbzVEySiOvRB3i+H6CPIjoih3q/23M6hs5cWPucy5Cu3+BRRHmmJsDE3VSRmHqZtmADsSNg9MinCcLAOoTFRKnHolGdx0eTCKSb9CkdhT4XFWRRFTrQjogyys0LnyGLCawKnlc1q339O1vdgsn7WqdAujgB7tMYcgX4txDMcBs4o7yBikh1JAWYRvf7qkzdWes9cXFIeY2kOL0t3OSaNG3bR6JImuxpcyDGRJh8SXvQXSeH5DM1R2V0RiCzZ3UHkR7L1yxtFRCGPzK9w/oqESX5W5Kmz1McajyIblaS3QlspYhVfkxgvYf1KqYXzR+teXtsr1VmkUbJ6N4OjEqMhWWVpQ28ksu+zpDnjD2Vv3X8eieMB7/SUNgH8/Q7Rlq6eVOfNO0QqHpx9TdmZL1s4q086R2dGZpRIUKV6kaoRUaHepJ9OF9GjqAyIAO19f2+2I/9r9B5ylI7CXmpfJfp8bcoET5IUcZp/c/6vtUjP6awOxA5517ZU/zPpD85cXYy0jJvmht/zojv9l6V5pAV0FTqcy4FAds36NwUUGpfTJ2TOc4VPdWCt0h0cERylLpSeiu+CdGhXoW4dtgt3FqpDIVMWdJ0tUSqBOpjoapPaQtm47rVonxbN8HBukUUXBxCmcyAC8YVQhz+VZoun9sL62ktpFJ0xCtMNLwR9Wi99smypuln46bf0swsfp+reOXK/J9mSrcO5SbL7k+OvxZhIIu8an3ljJEl+PL0QJ5MhOceRqbzOd1FXkQ0HskUIk/rw6ZJeIg0cboXEkEaC5CJLRC+NnCpiphSOxlA1KQ6li5Le9anutaO8Pjo8SxtUljElMkN0MqvtWTontRP78JyopfoxTOlVUjbsQ9k9jMToPBrkRaltpeaTDovXEkRDenfvs8r3cKbxsx1xkCYioqJ0DtEAnKkIkBy5zm6QCioaGeCd8WNnlslKeDi3qB5FZIxuau0jg/MqeWd+ICbYRukgHc4tog8Hm3kHskQdnNV5+bE5ZZtzcBeSQ0ooCb+N6oG8qG6RQ0A7kJXXbyHe+HSOu31o/o8GGi5r9YTl9LZfF6l2ecNVbWvOOoPBYDAMSkBG/rT0bh/RYoOm7/qlG1GW1lJkOkzj9hetLc1mfEMuOpqeq/R/hM7C6qZH9j1k/+S/wWAwDGIQ2el45W/+s371CWnRPUiLom0dA+hsjuHzgZX/fcidOFuTA778HnwJHyziYjAYDIaKYREXQ1Hc0NjlHm9a2V/SckfTI/t8Ps8iLgaDwWAwGOqG987MdM+daqs28tKHtBhxMRgMBoPBcF7IyxMnn3Q7Cv7SqITV0XVlSFqApYoMBoPBUDEsVWSoFi1Detzsoe+4aY27os/n/Dx/W3RtiK7lEWHZm/T+/wQYAJD8oulFxB3kAAAAAElFTkSuQmCC";
const DEFAULT_GEO_SOURCE = DOMAIN;
const MAP_DEFAULT_ZOOM = 11;
const FIRE_WATCH_CARD_TAG = "australian-fire-watch-card";
const FIRE_WATCH_CARD_TYPE = `custom:${FIRE_WATCH_CARD_TAG}`;
const FIRE_WATCH_RECOVERY_DELAYS = Object.freeze([
  0,
  50,
  250,
  750,
  2100,
  2600,
  4000,
]);
const FIRE_WATCH_RECOVERY_INTERVAL_MS = 15_000;
const FIRE_WATCH_RECOVERY_FLAG = Symbol.for(
  "australian-fire-watch-card.recovery-scheduled.v3",
);
// A dispatched event is only a request, not proof HA rebuilt the card.
const fireWatchRecoveryAttempts = new WeakMap();

const WARNING_WEIGHT = Object.freeze({
  emergency_warning: 4,
  watch_and_act: 3,
  advice: 2,
  not_applicable: 0,
  none: 0,
  unknown: -1,
});

const CONTROL_WEIGHT = Object.freeze({
  out_of_control: 3,
  not_yet_controlled: 3,
  being_controlled: 2,
  under_control: 1,
  unknown: 0,
});

const escapeHtml = (value) =>
  String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&#039;");

const slug = (value) =>
  String(value ?? "unknown")
    .trim()
    .toLowerCase()
    .replace(/&/g, "and")
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "") || "unknown";

const titleCase = (value) =>
  String(value ?? "")
    .replace(/[_-]+/g, " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

const isPresent = (value) =>
  value !== undefined && value !== null && value !== "";

const isUnavailable = (value) =>
  ["unknown", "unavailable", "none", "null", ""].includes(
    String(value ?? "").trim().toLowerCase(),
  );

const firstPresent = (...values) => values.find(isPresent);

const asArray = (value) => {
  if (Array.isArray(value)) return value;
  if (!isPresent(value)) return [];
  if (typeof value === "string") {
    try {
      const parsed = JSON.parse(value);
      return Array.isArray(parsed) ? parsed : [];
    } catch (_error) {
      return [];
    }
  }
  return [];
};

const asBoolean = (value) => {
  if (typeof value === "boolean") return value;
  if (typeof value === "number") return value !== 0;
  const normalized = String(value ?? "").trim().toLowerCase();
  if (["true", "yes", "on", "1", "active"].includes(normalized)) return true;
  if (["false", "no", "off", "0", "inactive"].includes(normalized)) return false;
  return null;
};

const asNumber = (value) => {
  if (
    value === null ||
    value === undefined ||
    (typeof value === "string" && value.trim() === "")
  ) {
    return null;
  }
  const result = Number(value);
  return Number.isFinite(result) ? result : null;
};

const validCoordinates = (latitude, longitude) =>
  latitude !== null &&
  longitude !== null &&
  latitude >= -90 &&
  latitude <= 90 &&
  longitude >= -180 &&
  longitude <= 180;

const safeUrl = (value, fallback = null) => {
  if (!isPresent(value)) return fallback;
  try {
    const url = new URL(String(value), window.location.origin);
    return ["http:", "https:"].includes(url.protocol) ? url.href : fallback;
  } catch (_error) {
    return fallback;
  }
};

const parseDate = (value) => {
  if (!isPresent(value)) return null;
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
};

const formatAbsolute = (value) => {
  const date = parseDate(value);
  if (!date) return "Time not supplied";
  return new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
  }).format(date);
};

const formatRelative = (value) => {
  const date = parseDate(value);
  if (!date) return "update time unavailable";
  const seconds = Math.round((date.getTime() - Date.now()) / 1000);
  const absolute = Math.abs(seconds);
  const formatter = new Intl.RelativeTimeFormat(undefined, { numeric: "auto" });
  if (absolute < 60) return formatter.format(seconds, "second");
  if (absolute < 3600) return formatter.format(Math.round(seconds / 60), "minute");
  if (absolute < 86400) return formatter.format(Math.round(seconds / 3600), "hour");
  return formatter.format(Math.round(seconds / 86400), "day");
};

const formatDistance = (value) => {
  const distance = asNumber(value);
  if (distance === null) return "Distance not supplied";
  const digits = distance < 10 ? 1 : 0;
  return `${distance.toFixed(digits)} km away`;
};

const warningKey = (value) => {
  const key = slug(value);
  if (key.includes("emergency")) return "emergency_warning";
  if (key.includes("watch") && key.includes("act")) return "watch_and_act";
  if (key === "advice" || key.includes("advice")) return "advice";
  if (["not_applicable", "n_a", "na"].includes(key)) return "not_applicable";
  if (["none", "no_current_warning", "no_warning"].includes(key)) return "none";
  return "unknown";
};

const warningLabel = (value) => {
  const key = warningKey(value);
  return {
    emergency_warning: "Emergency Warning",
    watch_and_act: "Watch and Act",
    advice: "Advice",
    not_applicable: "No official warning level",
    none: "No current warning",
    unknown: "Warning level not supplied",
  }[key];
};

const ratingKey = (value) => {
  const key = slug(value);
  if (key.includes("catastrophic")) return "catastrophic";
  if (key.includes("extreme")) return "extreme";
  if (key === "high" || key.includes("high_fire")) return "high";
  if (key.includes("moderate")) return "moderate";
  if (key.includes("no_rating") || key === "none") return "no_rating";
  return "unknown";
};

const ratingLabel = (value) => {
  const key = ratingKey(value);
  return {
    catastrophic: "Catastrophic",
    extreme: "Extreme",
    high: "High",
    moderate: "Moderate",
    no_rating: "No Rating",
    unknown: "Not available",
  }[key];
};

const controlKey = (value) => {
  const key = slug(value);
  if (key.includes("not_yet") || key.includes("out_of_control")) {
    return key.includes("not_yet") ? "not_yet_controlled" : "out_of_control";
  }
  if (key.includes("being_controlled")) return "being_controlled";
  if (key.includes("under_control")) return "under_control";
  return "unknown";
};

const controlLabel = (value) => {
  if (!isPresent(value) || isUnavailable(value)) return "Control status not supplied";
  return titleCase(value);
};

const actionFor = (warning, rating) => {
  const warningActions = {
    emergency_warning: "Take action immediately",
    watch_and_act: "Start taking action now",
    advice: "Stay up to date",
  };
  const ratingActions = {
    catastrophic: "Leave bush fire risk areas",
    extreme: "Take action now",
    high: "Be ready to act",
    moderate: "Plan and prepare",
    no_rating: "Review conditions before acting",
    unknown: "Check official sources before acting",
  };
  return warningActions[warningKey(warning)] || ratingActions[ratingKey(rating)];
};

const severityClass = (warning, rating = null) => {
  const warningLevel = warningKey(warning);
  if (warningLevel === "emergency_warning") return "severity-emergency";
  if (warningLevel === "watch_and_act") return "severity-watch";
  if (warningLevel === "advice") return "severity-advice";
  const ratingLevel = ratingKey(rating);
  if (ratingLevel === "catastrophic") return "severity-emergency";
  if (ratingLevel === "extreme") return "severity-watch";
  if (ratingLevel === "high") return "severity-advice";
  if (ratingLevel === "moderate") return "severity-moderate";
  return "severity-unknown";
};

const isPlannedIncident = (incident) => {
  if (asBoolean(incident?.is_planned) === true) return true;
  const type = slug(firstPresent(incident?.type, incident?.incident_type));
  return [
    "burn_off",
    "cultural_burn",
    "hazard_reduction",
    "permitted_burn",
    "planned_burn",
    "planned_event",
    "prescribed_burn",
  ].some((term) => type.includes(term));
};

const mapMarkerColor = (incident) => {
  const warning = warningKey(incident?.warning);
  if (warning === "emergency_warning") return "#dc2626";
  if (warning === "watch_and_act") return "#ea580c";
  if (warning === "advice") return "#eab308";
  // Green means explicitly classified planned work, never a generic safe state.
  if (incident?.isPlanned) return "#16a34a";
  return "#64748b";
};

const CENTRAL_WATCH_URL = "https://centralwatch.watchtowers.io/au";
const resolveCameraSites = (matches, catalogue = {}) => asArray(matches).flatMap((match) => {
  const site = catalogue[match?.site_id];
  const distanceKm = asNumber(match?.distance_km);
  if (!site || !site.name || distanceKm === null || distanceKm < 0) return [];
  const views = asArray(site.views).filter((view) => ["Guard", "Sentry"].includes(view));
  if (!views.length) return [];
  return [{
    name: site.name, region: site.region, distanceKm,
    views: views.map((view) => ({
      name: view,
      url: `${CENTRAL_WATCH_URL}?camera=${encodeURIComponent(encodeURIComponent(`${site.name} - ${view}`))}`,
    })),
  }];
});

const normalizeIncident = (raw, index = 0, cameraCatalogue = {}) => {
  const incident = raw && typeof raw === "object" ? raw : {};
  const id = String(
    firstPresent(
      incident.id,
      incident.incident_id,
      incident.external_id,
      incident.entity_id,
      `incident-${index + 1}`,
    ),
  );
  return {
    id,
    entityId: firstPresent(incident.entity_id, incident.source_entity_id),
    title: firstPresent(
      incident.title,
      incident.name,
      incident.location,
      "Location not supplied",
    ),
    type: firstPresent(incident.type, incident.incident_type, "Incident type not supplied"),
    warning: firstPresent(
      incident.warning_level,
      incident.official_warning_level,
      incident.category,
      "unknown",
    ),
    control: firstPresent(incident.control_status, incident.status, "unknown"),
    distanceKm: firstPresent(incident.distance_km, incident.distance),
    withinWarningArea: incident.within_warning_area,
    areaDistanceKm: asNumber(incident.distance_to_warning_area_km),
    direction: firstPresent(incident.direction, incident.bearing),
    council: firstPresent(incident.council, incident.council_area),
    updatedAt: firstPresent(
      incident.updated_at,
      incident.last_updated,
      incident.publication_date,
      incident.published_at,
    ),
    publishedAt: firstPresent(incident.published_at, incident.publication_date),
    sizeHa: firstPresent(incident.size_ha, incident.size),
    latitude: asNumber(incident.latitude),
    longitude: asNumber(incident.longitude),
    officialUrl: safeUrl(
      firstPresent(incident.official_url, incident.url, incident.link),
      DEFAULT_RFS_URL,
    ),
    isPlanned: isPlannedIncident(incident),
    acknowledged: asBoolean(incident.acknowledged) === true,
    snoozedUntil: firstPresent(incident.snoozed_until, incident.snooze_until),
    raw: incident,
    cameras: resolveCameraSites(incident.nearby_cameras, cameraCatalogue),
  };
};

const sortIncidents = (incidents) =>
  [...incidents].sort((left, right) => {
    const leftDistance = asNumber(left.distanceKm) ?? Number.POSITIVE_INFINITY;
    const rightDistance = asNumber(right.distanceKm) ?? Number.POSITIVE_INFINITY;
    if (leftDistance !== rightDistance) return leftDistance - rightDistance;

    const warningDifference =
      (WARNING_WEIGHT[warningKey(right.warning)] ?? -1) -
      (WARNING_WEIGHT[warningKey(left.warning)] ?? -1);
    if (warningDifference !== 0) return warningDifference;

    const controlDifference =
      (CONTROL_WEIGHT[controlKey(right.control)] ?? 0) -
      (CONTROL_WEIGHT[controlKey(left.control)] ?? 0);
    if (controlDifference !== 0) return controlDifference;

    const leftUpdated = parseDate(left.updatedAt)?.getTime() ?? 0;
    const rightUpdated = parseDate(right.updatedAt)?.getTime() ?? 0;
    return rightUpdated - leftUpdated;
  });

const sortIncidentsByPriority = (incidents) =>
  [...incidents].sort((left, right) => {
    const warningDifference =
      (WARNING_WEIGHT[warningKey(right.warning)] ?? -1) -
      (WARNING_WEIGHT[warningKey(left.warning)] ?? -1);
    if (warningDifference !== 0) return warningDifference;
    const controlDifference =
      (CONTROL_WEIGHT[controlKey(right.control)] ?? 0) -
      (CONTROL_WEIGHT[controlKey(left.control)] ?? 0);
    if (controlDifference !== 0) return controlDifference;
    const leftDistance = asNumber(left.distanceKm) ?? Number.POSITIVE_INFINITY;
    const rightDistance = asNumber(right.distanceKm) ?? Number.POSITIVE_INFINITY;
    return leftDistance - rightDistance;
  });

const normalizeDangerDay = (raw = {}, fallback = {}) => {
  const source = raw && typeof raw === "object" ? raw : {};
  const units = source.units && typeof source.units === "object" ? source.units : {};
  return {
    rating: firstPresent(
      source.rating,
      source.danger_rating,
      source.fire_danger_rating,
      fallback.rating,
      "unknown",
    ),
    fbi: firstPresent(
      source.fbi,
      source.fire_behaviour_index,
      source.fire_behavior_index,
      fallback.fbi,
    ),
    totalFireBan: asBoolean(
      firstPresent(
        source.total_fire_ban,
        source.fire_ban,
        source.toban,
        fallback.totalFireBan,
      ),
    ),
    issuedAt: firstPresent(source.issued_at, source.updated_at, fallback.issuedAt),
    temperatureC: firstPresent(source.temperature_c, source.temperature),
    humidityPercent: firstPresent(source.humidity_percent, source.humidity),
    windSpeedKmh: firstPresent(source.wind_speed_kmh, source.wind_speed),
    windGustKmh: firstPresent(
      source.wind_gust_kmh,
      source.wind_gust_speed,
      source.wind_gust,
    ),
    rainMm: firstPresent(source.rain_mm, source.precipitation_mm),
    condition: firstPresent(source.condition, source.weather_condition),
    weatherAvailable: asBoolean(source.available),
    weatherNote: firstPresent(source.note, source.context_note),
    temperatureUnit: firstPresent(
      units.temperature,
      source.temperature_unit,
      fallback.temperatureUnit,
    ),
    humidityUnit: firstPresent(
      units.humidity,
      source.humidity_unit,
      fallback.humidityUnit,
      "%",
    ),
    windSpeedUnit: firstPresent(
      units.wind_speed,
      source.wind_speed_unit,
      fallback.windSpeedUnit,
    ),
    rainUnit: firstPresent(
      units.rain,
      units.precipitation,
      source.rain_unit,
      fallback.rainUnit,
    ),
    sourceUrl: safeUrl(firstPresent(source.source_url, fallback.sourceUrl)),
  };
};

const discoverSummaryEntity = (hass, configuredEntity) => {
  if (!hass?.states) return null;
  if (configuredEntity) return hass.states[configuredEntity] || null;

  const candidates = Object.entries(hass.states)
    .filter(([entityId, state]) => {
      if (!entityId.startsWith("sensor.")) return false;
      const attributes = state.attributes || {};
      return (
        attributes.integration === DOMAIN ||
        attributes.fire_watch === true ||
        (isPresent(attributes.entry_id) &&
          (Array.isArray(attributes.incidents) ||
            Array.isArray(attributes.active_incidents))) ||
        entityId.includes("australian_fire_watch")
      );
    })
    .sort(([leftId, left], [rightId, right]) => {
      const leftScore =
        (left.attributes?.integration === DOMAIN ? 4 : 0) +
        (Array.isArray(left.attributes?.incidents) ? 2 : 0) +
        (leftId.includes("status") ? 1 : 0);
      const rightScore =
        (right.attributes?.integration === DOMAIN ? 4 : 0) +
        (Array.isArray(right.attributes?.incidents) ? 2 : 0) +
        (rightId.includes("status") ? 1 : 0);
      return rightScore - leftScore;
    });

  return candidates[0]?.[1] || null;
};

const entityIdForState = (hass, stateObject) => {
  if (!stateObject || !hass?.states) return null;
  return (
    Object.entries(hass.states).find(([, state]) => state === stateObject)?.[0] ||
    stateObject.entity_id ||
    null
  );
};

const normalizeReadiness = (hass, attributes, config) => {
  const structured = asArray(
    firstPresent(attributes.readiness_items, attributes.readiness),
  ).map((item, index) => {
    const source = item && typeof item === "object" ? item : { label: item };
    const entityId = source.entity_id;
    const stateObject = entityId ? hass?.states?.[entityId] : null;
    const state = firstPresent(source.state, stateObject?.state);
    return {
      id: String(firstPresent(source.id, entityId, `readiness-${index + 1}`)),
      label: firstPresent(
        source.label,
        source.name,
        stateObject?.attributes?.friendly_name,
        "Readiness item",
      ),
      entityId,
      complete:
        asBoolean(firstPresent(source.complete, source.completed)) ??
        (state === "on" ? true : state === "off" ? false : null),
      state,
    };
  });

  const knownIds = new Set(structured.map((item) => item.entityId).filter(Boolean));
  const configuredIds = [
    ...asArray(config?.readiness_entities),
    ...asArray(attributes.readiness_entities),
  ];
  for (const entityId of configuredIds) {
    if (!entityId || knownIds.has(entityId)) continue;
    const stateObject = hass?.states?.[entityId];
    const state = stateObject?.state;
    structured.push({
      id: entityId,
      label: stateObject?.attributes?.friendly_name || titleCase(entityId.split(".")[1]),
      entityId,
      complete: state === "on" ? true : state === "off" ? false : null,
      state,
    });
  }
  return structured;
};

// The summary intentionally caps its lists to protect Recorder. Use the
// selected entry's geolocation entities for remaining map markers.
const extraMapMarkers = (states, entryId) => {
  if (!entryId) return [];
  const markers = [];
  for (const [entityId, state] of Object.entries(states || {})) {
    if (!entityId.startsWith("geo_location.") || isUnavailable(state.state)) continue;
    const attrs = state.attributes || {};
    if (attrs.source !== DOMAIN || attrs.entry_id !== entryId) continue;
    markers.push({
      entityId,
      warning: attrs.category,
      isPlanned: attrs.planned_activity === true,
    });
  }
  return markers;
};

const normalizeModel = (hass, config = {}) => {
  const summary = discoverSummaryEntity(
    hass,
    firstPresent(config.entity, config.status_entity),
  );
  if (!summary) {
    return {
      connected: Boolean(hass),
      configured: false,
      config,
      incidents: [],
      plannedBurns: [],
      readiness: [],
    };
  }

  const attributes = summary.attributes || {};
  const monitoredLocation =
    attributes.monitored_location &&
    typeof attributes.monitored_location === "object"
      ? attributes.monitored_location
      : {};
  const danger =
    attributes.danger && typeof attributes.danger === "object"
      ? attributes.danger
      : {};
  const weatherContext =
    attributes.weather_context && typeof attributes.weather_context === "object"
      ? attributes.weather_context
      : attributes.weather && typeof attributes.weather === "object"
        ? attributes.weather
        : {};
  const todayWeather =
    (weatherContext.today && typeof weatherContext.today === "object"
      ? weatherContext.today
      : weatherContext.current && typeof weatherContext.current === "object"
        ? weatherContext.current
        : weatherContext) || {};
  const tomorrowWeather =
    weatherContext.tomorrow && typeof weatherContext.tomorrow === "object"
      ? weatherContext.tomorrow
      : {};
  const todaySource = {
    ...todayWeather,
    ...(attributes.today && typeof attributes.today === "object" ? attributes.today : {}),
    ...(danger.today && typeof danger.today === "object" ? danger.today : {}),
  };
  const tomorrowSource = {
    ...tomorrowWeather,
    ...(attributes.tomorrow && typeof attributes.tomorrow === "object"
      ? attributes.tomorrow
      : {}),
    ...(danger.tomorrow && typeof danger.tomorrow === "object" ? danger.tomorrow : {}),
  };
  const today = normalizeDangerDay(todaySource, {
    rating: firstPresent(attributes.danger_rating_today, attributes.rating_today),
    fbi: firstPresent(attributes.fire_behaviour_index_today, attributes.fbi_today),
    totalFireBan: firstPresent(
      attributes.total_fire_ban_today,
      attributes.fire_ban_today,
    ),
    issuedAt: attributes.danger_issued_at,
    temperatureUnit: attributes.temperature_unit,
    windSpeedUnit: attributes.wind_speed_unit,
    rainUnit: attributes.precipitation_unit,
  });
  const tomorrow = normalizeDangerDay(tomorrowSource, {
    rating: firstPresent(attributes.danger_rating_tomorrow, attributes.rating_tomorrow),
    fbi: firstPresent(attributes.fire_behaviour_index_tomorrow, attributes.fbi_tomorrow),
    totalFireBan: firstPresent(
      attributes.total_fire_ban_tomorrow,
      attributes.fire_ban_tomorrow,
    ),
    temperatureUnit: attributes.temperature_unit,
    windSpeedUnit: attributes.wind_speed_unit,
    rainUnit: attributes.precipitation_unit,
  });

  const allIncidents = [
    ...asArray(firstPresent(attributes.incidents, attributes.active_incidents)),
    ...asArray(attributes.planned_burns).map((item) => ({
      ...(item && typeof item === "object" ? item : {}),
      is_planned: true,
    })),
  ].map((item, index) => normalizeIncident(item, index,
    attributes.camera_network?.enabled === true ? attributes.camera_network.sites : {}));

  const deduplicated = [...new Map(allIncidents.map((item) => [item.id, item])).values()];
  const incidents = sortIncidents(deduplicated.filter((item) => !item.isPlanned));
  const plannedBurns = sortIncidents(deduplicated.filter((item) => item.isPlanned));
  const explicitPriority = attributes.highest_priority_incident
    ? normalizeIncident(attributes.highest_priority_incident, 0,
        attributes.camera_network?.enabled === true ? attributes.camera_network.sites : {})
    : null;
  const priorityIncident = explicitPriority || sortIncidentsByPriority(incidents)[0] || null;

  const feedAttributes =
    attributes.feed && typeof attributes.feed === "object" ? attributes.feed : {};
  const lastSuccessfulUpdate = firstPresent(
    feedAttributes.last_successful_update,
    attributes.last_successful_update,
    attributes.feed_last_successful_update,
  );
  const calculatedAge = parseDate(lastSuccessfulUpdate)
    ? Math.max(0, Math.round((Date.now() - parseDate(lastSuccessfulUpdate).getTime()) / 1000))
    : null;
  const reportedAge =
    asNumber(
      firstPresent(
        feedAttributes.age_seconds,
        attributes.data_age_seconds,
        attributes.feed_age_seconds,
      ),
    );
  const ageSeconds = calculatedAge === null ? null : Math.max(calculatedAge, reportedAge ?? 0);
  const staleAfterSeconds =
    asNumber(
      firstPresent(
        feedAttributes.stale_after_seconds,
        attributes.stale_after_seconds,
      ),
    ) ?? 2700;
  const statedFeedStatus = slug(
    firstPresent(feedAttributes.status, attributes.feed_status, "unknown"),
  );
  const stateStatus = slug(summary.state);
  const incidentCount = Math.max(
    incidents.length,
    asNumber(attributes.incident_count) ?? incidents.length,
  );
  const plannedBurnCount = Math.max(
    plannedBurns.length,
    asNumber(attributes.planned_burn_count) ?? plannedBurns.length,
  );
  const stale =
    ["stale", "unavailable", "error", "failed", "offline", "unknown"].includes(
      statedFeedStatus,
    ) ||
    ["stale", "unavailable", "unknown"].includes(stateStatus) ||
    feedAttributes.assessment_complete === false ||
    (statedFeedStatus === "degraded" && feedAttributes.assessment_complete !== true) ||
    ageSeconds === null || ageSeconds > staleAfterSeconds;
  const partial = statedFeedStatus === "degraded";
  const sourceIssues = Object.entries(feedAttributes.sources || {})
    .filter(([, value]) => value && (value.error || value.assessment_current === false ||
      !["ok", "not_modified"].includes(value.status)))
    .map(([name, value]) => name + " (" +
      (value.assessment_current === false && !value.error ? "not current" : value.error ? "unavailable" : value.status) + ")");

  let officialWarning = firstPresent(
    attributes.official_warning_level,
    attributes.warning_level,
    priorityIncident?.warning,
    "none",
  );
  if (
    priorityIncident &&
    (WARNING_WEIGHT[warningKey(priorityIncident.warning)] ?? -1) >
      (WARNING_WEIGHT[warningKey(officialWarning)] ?? -1)
  ) {
    officialWarning = priorityIncident.warning;
  }

  return {
    connected: true,
    configured: true,
    config,
    summary,
    entityId: entityIdForState(hass, summary),
    entryId: firstPresent(attributes.entry_id, attributes.config_entry_id),
    cameraNetwork: attributes.camera_network?.enabled === true ? {
      nearbySites: resolveCameraSites(attributes.camera_network.nearby_sites, attributes.camera_network.sites),
    } : null,
    locationName: firstPresent(
      attributes.location_name,
      attributes.zone_name,
      attributes.friendly_name,
      config.title,
      "Australian Fire Watch",
    ),
    state: stateStatus,
    dangerDistrict: danger.district,
    qldForecast: Object.hasOwn(danger.today || {}, "total_fire_ban_available"),
    qldCouncil: danger.today?.fire_ban_lga,
    saForecast: Boolean(danger.today?.rating_source === "SA CFS" || danger.tomorrow?.rating_source === "SA CFS"),
    integrationName: firstPresent(
      attributes.integration_name,
      "Australian Fire Watch",
    ),
    jurisdiction: firstPresent(attributes.jurisdiction, "NSW"),
    jurisdictionName: firstPresent(attributes.jurisdiction_name, "New South Wales"),
    jurisdictions: (() => {
      const selected = asArray(attributes.jurisdictions).map((item) => String(item));
      return selected.length
        ? selected
        : [String(firstPresent(attributes.jurisdiction, "NSW"))];
    })(),
    officialWarning,
    summaryText: firstPresent(attributes.summary, attributes.status_summary),
    recommendedAction: firstPresent(
      attributes.recommended_action,
      attributes.action,
      actionFor(officialWarning, today.rating),
    ),
    today,
    tomorrow,
    incidents,
    incidentCount,
    plannedBurns,
    plannedBurnCount,
    priorityIncident,
    areaIds: Object.entries(hass.states || {}).filter(([id, state]) =>
      id.startsWith("geo_location.") && !isUnavailable(state.state) &&
      state.attributes?.entry_id === attributes.entry_id && state.attributes.source === DOMAIN &&
      state.attributes.has_warning_area === true
    ).map(([id]) => id),
    extraMarkers: incidentCount > incidents.length || plannedBurnCount > plannedBurns.length
      ? extraMapMarkers(hass.states, attributes.entry_id) : [],
    readiness: normalizeReadiness(hass, attributes, config),
    fireWeatherWarnings: asArray(attributes.fire_weather_warnings).map(
      (warning, index) => ({
        id: String(firstPresent(warning?.id, warning?.link, `weather-warning-${index + 1}`)),
        title: firstPresent(warning?.title, "Fire weather warning"),
        publishedAt: firstPresent(warning?.published_at, warning?.updated_at),
        link: safeUrl(warning?.link, DEFAULT_BOM_URL),
      }),
    ),
    delivery: attributes.notification_delivery || {},
    alertAssignment: (() => {
      const targets = asArray(
        firstPresent(
          attributes.alert_targets,
          attributes.notification_targets,
          attributes.notify_services,
        ),
      );
      const explicit = asBoolean(
        firstPresent(attributes.alerts_assigned, attributes.notifications_enabled),
      );
      return {
        count: targets.length,
        configured: explicit ?? (targets.length ? true : null),
      };
    })(),
    zoneEntityId: firstPresent(
      config.zone_entity,
      attributes.zone_entity_id,
      attributes.zone_entity,
      "zone.home",
    ),
    monitoredLatitude: asNumber(
      firstPresent(monitoredLocation.latitude, attributes.monitored_latitude),
    ),
    monitoredLongitude: asNumber(
      firstPresent(monitoredLocation.longitude, attributes.monitored_longitude),
    ),
    feed: {
      status: stale ? "stale" : statedFeedStatus,
      partial,
      sourceIssues,
      stale,
      lastSuccessfulUpdate,
      ageSeconds,
      staleAfterSeconds,
      sourceName: firstPresent(
        feedAttributes.source_name,
        attributes.source_name,
        firstPresent(attributes.official_source_name, "Official emergency service"),
      ),
      officialUrl: safeUrl(
        firstPresent(
          feedAttributes.official_url,
          attributes.official_url,
          attributes.source_url,
        ),
        DEFAULT_RFS_URL,
      ),
      attribution: firstPresent(
        feedAttributes.attribution,
        attributes.attribution,
        attributes.official_source_name,
        "Official emergency service",
      ),
      officialSources: asArray(
        firstPresent(feedAttributes.official_sources, attributes.official_sources),
      ).map((source) => ({
        jurisdiction: firstPresent(source?.jurisdiction, ""),
        sourceName: firstPresent(source?.source_name, "Official emergency service"),
        officialUrl: safeUrl(source?.official_url, DEFAULT_RFS_URL),
        attribution: firstPresent(source?.attribution, source?.source_name),
        status: firstPresent(source?.status, "unknown"),
      })),
      geoLocationSource: firstPresent(
        config.geo_location_source,
        feedAttributes.geo_location_source,
        attributes.geo_location_source,
        DEFAULT_GEO_SOURCE,
      ),
      message: firstPresent(feedAttributes.message, attributes.feed_message),
    },
  };
};

const icon = (name) => {
  const paths = {
    bell: '<path d="M12 2a2 2 0 0 0-2 2v.3A7 7 0 0 0 5 11v3l-2 3v1h18v-1l-2-3v-3a7 7 0 0 0-5-6.7V4a2 2 0 0 0-2-2Zm-2.8 18a3 3 0 0 0 5.6 0Z"/>',
    sun: '<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></g>',
    ban: '<g fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="m6 6 12 12"/></g>',
    calendar: '<path d="M5 5h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM7 2v6m10-6v6M3 11h18" fill="none" stroke="currentColor" stroke-width="2"/>',
    pin: '<g fill="none" stroke="currentColor" stroke-width="2"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></g>',
    fire: '<path d="M12.7 2.2c.4 3-1.5 4.2-2.8 5.8-1.2 1.4-2.2 3-1.4 5.1.3.8.9 1.5 1.7 2-.2-1.5.6-3 1.8-3.9-.1 1.8 1.6 2.8 2.2 4.2.8-.6 1.4-1.4 1.7-2.4.7-2.2-.4-4.3-3.2-6.5.2 1.6-.3 2.7-1.1 3.5.1-2.4-1-4.7 1.1-7.8ZM12 22a7 7 0 0 1-7-7c0-3.2 1.8-5.6 4-8 0 2 .4 3.3 1.1 4.1.1-2.6 1.4-4.7 3.9-6.7-.1 2.4 1.4 3.8 2.7 5.4 1.2 1.5 2.3 3.1 2.3 5.2a7 7 0 0 1-7 7Z"/>',
    warning:
      '<path d="M12 2 1 21h22L12 2Zm0 6.2c.6 0 1 .4 1 1v5.1a1 1 0 0 1-2 0V9.2c0-.6.4-1 1-1Zm0 9.7a1.2 1.2 0 1 1 0-2.4 1.2 1.2 0 0 1 0 2.4Z"/>',
    clock:
      '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm1 5v4.6l3.2 1.9-1 1.7-4.2-2.5V7h2Z"/>',
    shield:
      '<path d="m12 2 8 3.6V11c0 5-3.4 9.7-8 11-4.6-1.3-8-6-8-11V5.6L12 2Zm-1 13.2 5.5-5.5-1.4-1.4-4.1 4.1-2.1-2.1-1.4 1.4 3.5 3.5Z"/>',
    map: '<path d="m15 4.5-6-2-7 2.4V21l7-2.4 6 2 7-2.4V2.1l-7 2.4Zm-1 13.7-4-1.3V4.8l4 1.3v12.1Zm-10-12 4-1.4v12.1l-4 1.4V6.2Zm16 10.5-4 1.4V6l4-1.4v12.1Z"/>',
    home: '<path d="m12 3 9 8h-3v9h-5v-6h-2v6H6v-9H3l9-8Z"/>',
    chevron:
      '<path d="m8.6 9.2 3.4 3.4 3.4-3.4 1.4 1.4-4.8 4.8-4.8-4.8 1.4-1.4Z"/>',
    external:
      '<path d="M14 3h7v7h-2V6.4l-8.8 8.8-1.4-1.4L17.6 5H14V3ZM5 5h6v2H5v12h12v-6h2v8H3V5h2Z"/>',
    check:
      '<path d="m9.2 16.6-4.3-4.3 1.4-1.4 2.9 2.9 8.5-8.5 1.4 1.4-9.9 9.9Z"/>',
    radio:
      '<path d="M12 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm-4.2-2.2a6 6 0 0 0 0 8.4l1.4-1.4a4 4 0 0 1 0-5.6L7.8 7.8Zm8.4 0-1.4 1.4a4 4 0 0 1 0 5.6l1.4 1.4a6 6 0 0 0 0-8.4ZM5 5a10 10 0 0 0 0 14l1.4-1.4a8 8 0 0 1 0-11.2L5 5Zm14 0-1.4 1.4a8 8 0 0 1 0 11.2L19 19a10 10 0 0 0 0-14Z"/>',
  };
  return `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${paths[name] || paths.fire}</svg>`;
};

// Decorative vector panorama. No network requests or location data. The
// deterministic tree line is built once, not on Home Assistant state updates.
const rangesArtwork = (() => {
  let seed = 33;
  const random = () => ((seed = seed * 16807 % 2147483647) / 2147483647);
  const ridge = (colour, heights, texture) => {
    let path = "M0 260";
    for (let x = 0; x < 1200; x += 2) {
      const pos = x / 1200 * (heights.length - 1);
      const i = Math.floor(pos);
      const height = heights[i] + (heights[i + 1] - heights[i]) * (pos - i);
      path += "L" + x + " " + Math.round(height + Math.sin(x / 7) * 1.35 + random() * texture);
    }
    return '<path fill="' + colour + '" d="' + path + 'L1200 260Z"/>';
  };
  // The spreading canopy is made of small groups of tapered leaves.
  let leaves = "";
  for (let i = 0; i < 96; i++) {
    const a = i * 2.4, r = Math.sqrt(random());
    const x = Math.round(Math.cos(a) * r * 26), y = Math.round(Math.sin(a) * r * 11);
    leaves += "M" + x + " " + y + "q-4 -4 -7 -1l4 1 -4 3 5 -2 -1 6 4 -5 3 4 -1 -5 5 1 -4 -3z";
  }
  const crown = [[-61,-87,.72],[-33,-83,.62],[-42,-124,.74],[-23,-140,.6],[-2,-100,.43],
    [13,-146,.84],[47,-135,.75],[49,-99,.7],[70,-107,.64],[25,-70,.48],[-69,-61,.42]]
    .map(([x,y,s]) => '<use href="#leaves" transform="translate(' + x + ' ' + y + ') rotate(' + Math.round(random()*30-15) + ') scale(' + s + ')"/>').join("");
  const gum = (x, y, size, mirror = false) => '<use href="#gum" transform="translate(' + x + ' ' + y + ') scale(' + (mirror ? -size : size) + ' ' + size + ')"/>';
  const trees = (x, y, count, size, slope) => Array.from({length:count}, (_, i) =>
    gum(Math.round(x + i * size * 39), Math.round(y + slope * i), (size * (.35 + random() * .7)).toFixed(2), random() > .5)
  ).join("");
  return "url(\"data:image/svg+xml," + encodeURIComponent(`
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 260" preserveAspectRatio="none">
      <defs>
        <linearGradient id="sky" x2="0" y2="1">
          <stop stop-color="#485a72"/><stop offset=".48" stop-color="#e49a65"/><stop offset=".76" stop-color="#ffcd83"/>
        </linearGradient>
        <radialGradient id="glow">
          <stop stop-color="#fff0a4"/><stop offset=".42" stop-color="#ffb657" stop-opacity=".85"/><stop offset="1" stop-color="#ef9357" stop-opacity="0"/>
        </radialGradient>
        <path id="leaves" d="${leaves}"/>
        <g id="gum">
          <path d="M-6 1Q-3 -22 -9 -46L-11 -63 -24 -74 -48 -76 -64 -84 -48 -78 -35 -79 -44 -84 -31 -79 -23 -77 -13 -70 -19 -88 -32 -102 -44 -121 -31 -106 -33 -119 -28 -103 -17 -92 -17 -113 -26 -132 -15 -115 -13 -101 -6 -120 9 -144 0 -124 10 -130 24 -136 43 -136 26 -134 14 -130 17 -143 11 -127 0 -120 -13 -89 -4 -63 4 -74 3 -96 7 -74 18 -83 27 -97 45 -108 29 -94 48 -96 68 -109 51 -94 29 -92 20 -81 29 -76 36 -76 29 -73 18 -78 7 -68 -3 -55 -2 -32 5 0Z"/>
          <path fill="none" stroke="currentColor" stroke-width="1.3" d="M-9 -51Q-38 -48 -49 -59L-70 -62M-41 -55L-48 -72M-6 -75L-4 -100M5 -127L30 -139M-33 -103L-47 -106M-7 -111L-28 -123M-20 -74L-37 -90M32 -94L53 -100"/>
          ${crown}
        </g>
      </defs>
      <path fill="url(#sky)" d="M0 0H1200V260H0Z"/>
      <ellipse cx="874" cy="109" rx="340" ry="205" fill="url(#glow)"/>
      <circle cx="874" cy="108" r="43" fill="#fff2b5"/>
      <path fill="#ffdfa2" opacity=".42" d="M540 64l115 4 31 -4 108 10 -104 -3 -25 3zM690 93l94 -3 52 6 32 4 -66 -4 -45 1zM859 52l64 -8 41 2 85 -15 -29 14 -72 6zM750 114l67 -4 63 7 -71 -2z"/>
      ${ridge("#cb8758",[100,100,100,100,100,100,100,106,99,128,126,101,125,134,120,128,108,105,77,95,92],3)}
      ${ridge("#a6684f",[114,119,123,109,110,120,120,123,120,137,128,140,152,146,139,137,126,120,114,117,108],4)}
      ${ridge("#815447",[154,120,118,130,127,126,135,112,129,115,138,150,166,169,154,154,145,137,135,122,115],5)}
      ${ridge("#62404a",[151,123,116,157,135,126,136,148,143,164,152,163,175,184,179,164,158,155,135,145,134],5)}
      <g color="#433849" fill="currentColor">${trees(740,199,48,.26,-1.55)}</g>
      ${ridge("#433849",[170,180,155,169,155,159,165,174,156,177,165,173,191,194,186,177,169,158,149,140,127],6)}
      <g color="#25283a" fill="currentColor">${trees(460,171,22,.41,2.9)}${trees(890,215,21,.42,-2.8)}</g>
      ${ridge("#25283a",[174,168,170,171,170,154,160,156,167,178,191,205,216,224,221,210,202,188,173,165,160],8)}
      <g color="#111a26" fill="currentColor">
        ${trees(785,271,23,.55,-2.8)}
        ${gum(981,231,.64,true)}${gum(1098,223,1.47)}${gum(1183,202,1.05,true)}
        ${gum(564,238,.81,true)}${trees(380,219,15,.53,3)}
      </g>
      ${ridge("#111a26",[190,180,185,179,172,165,186,199,217,223,226,248,256,261,247,235,217,210,206,202,167],6)}
      <path d="M737 78q7 0 10 4 2 -5 9 -6 -7 3 -9 9 -4 -5 -10 -7M772 64q4 0 6 3 2 -4 6 -4 -5 2 -6 6zM761 87q5 1 6 3 1 -3 6 -5 -4 3 -6 7z" fill="#543b32"/>
    </svg>`) + "\")";
})();

const STYLES = `
  :host {
    display: block;
    box-sizing: border-box;
    min-height: 100%;
    color: var(--primary-text-color, #ecf2f8);
    background: var(--primary-background-color, #0b1117);
    font-family: var(--paper-font-body1_-_font-family, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif);
    font-size: 16px;
    line-height: 1.45;
    --fw-surface: var(--card-background-color, #17212b);
    --fw-surface-strong: color-mix(in srgb, var(--card-background-color, #17212b) 88%, white 12%);
    --fw-border: color-mix(in srgb, var(--primary-text-color, #ecf2f8) 18%, transparent);
    --fw-muted: var(--secondary-text-color, #aab7c4);
    --fw-link: var(--primary-color, #5cc8ff);
    --fw-focus: #67d4ff;
    --fw-red: #b91c1c;
    --fw-red-dark: #7f1d1d;
    --fw-orange: #9a3412;
    --fw-yellow: #facc15;
    --fw-green: #166534;
    --fw-blue: #1d4ed8;
    --fw-neutral: #475569;
  }

  *, *::before, *::after { box-sizing: border-box; }

  a { color: inherit; }

  button, select, input { font: inherit; }

  button, .button-link, select, .touch-target {
    min-height: 44px;
    min-width: 44px;
  }

  button:focus-visible, a:focus-visible, select:focus-visible, input:focus-visible,
  summary:focus-visible, [role="button"]:focus-visible {
    outline: 3px solid var(--fw-focus);
    outline-offset: 3px;
  }

  .icon { width: 1.25rem; height: 1.25rem; fill: currentColor; flex: 0 0 auto; }

  .app-shell {
    width: min(100%, 1180px);
    margin: 0 auto;
    padding: 0 12px 40px;
  }

  .command-nav {
    position: sticky;
    top: 0;
    z-index: 20;
    display: grid;
    grid-template-columns: auto minmax(0, 1fr) auto;
    gap: 10px;
    align-items: center;
    min-height: 58px;
    margin: 0 -12px 10px;
    padding: max(7px, env(safe-area-inset-top)) 12px 7px;
    border-bottom: 1px solid var(--fw-border);
    background: color-mix(in srgb, var(--primary-background-color, #0b1117) 92%, transparent);
    box-shadow: 0 6px 18px rgba(0, 0, 0, .16);
    backdrop-filter: blur(16px) saturate(1.15);
  }

  .home-exit {
    display: inline-flex;
    gap: 7px;
    align-items: center;
    justify-content: center;
    min-width: 82px;
    min-height: 44px;
    padding: 8px 12px;
    border: 1px solid var(--fw-border);
    border-radius: 12px;
    background: var(--fw-surface);
    color: var(--primary-text-color, #fff);
    font-weight: 900;
    text-decoration: none;
  }

  .home-exit:hover { filter: brightness(1.08); }
  .command-nav-context { min-width: 0; }
  .command-nav-context span,
  .command-nav-context strong {
    display: block;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .command-nav-context span { color: var(--fw-muted); font-size: .7rem; font-weight: 800; letter-spacing: .07em; text-transform: uppercase; }
  .command-nav-context strong { font-size: .96rem; }
  .nav-feed-status {
    display: inline-flex;
    gap: 6px;
    align-items: center;
    min-height: 44px;
    color: var(--fw-muted);
    font-size: .77rem;
    font-weight: 900;
  }
  .nav-feed-status::before {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #22c55e;
    box-shadow: 0 0 0 3px rgba(34, 197, 94, .16);
    content: "";
  }
  .nav-feed-status.delayed::before { background: #facc15; box-shadow: 0 0 0 3px rgba(250, 204, 21, .16); }

  .app-header {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    justify-content: space-between;
    margin: 4px 2px 14px;
  }

  .eyebrow {
    display: block;
    margin: 0 0 3px;
    color: var(--fw-muted);
    font-size: .78rem;
    font-weight: 800;
    letter-spacing: .08em;
    text-transform: uppercase;
  }

  h1, h2, h3, p { margin-top: 0; }

  h1 { margin-bottom: 2px; font-size: clamp(1.55rem, 5vw, 2.15rem); line-height: 1.15; }
  h2 { margin-bottom: 12px; font-size: 1.22rem; line-height: 1.25; }
  h3 { margin-bottom: 5px; font-size: 1.05rem; line-height: 1.25; }
  p { margin-bottom: 10px; }

  .subtle { color: var(--fw-muted); }
  .small { font-size: .88rem; }
  .nowrap { white-space: nowrap; }
  .visually-hidden {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    clip-path: inset(50%) !important;
    white-space: nowrap !important;
  }

  .supplementary-chip, .data-chip, .badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border: 1px solid var(--fw-border);
    border-radius: 999px;
    font-weight: 800;
    line-height: 1.2;
  }

  .supplementary-chip {
    flex: 0 0 auto;
    padding: 8px 10px;
    background: var(--fw-surface);
    color: var(--fw-muted);
    font-size: .75rem;
    text-transform: uppercase;
  }

  .surface {
    margin-bottom: 12px;
    padding: 16px;
    border: 1px solid var(--fw-border);
    border-radius: 18px;
    background: var(--fw-surface);
    box-shadow: 0 8px 24px rgba(0, 0, 0, .12);
  }

  .brief-status { position:relative; overflow:hidden; background:var(--wash); }
  .brief-freshness { display:inline-flex; align-items:center; gap:6px; }
  .brief-freshness .icon { width:15px; height:15px; }
  .brief-facts { display:grid; }
  .brief-fact { min-width:0; }
  .brief-fact span,.brief-fact small { display:block; color:var(--fw-muted); }
  .brief-fact strong { display:block; line-height:1.2; overflow-wrap:anywhere; }

  .brief-warning-line {
    display: flex;
    gap: 9px;
    align-items: flex-start;
    padding: 10px 12px;
    border-bottom: 1px solid var(--fw-border);
    background: rgba(250, 204, 21, .09);
    font-size: .83rem;
    font-weight: 800;
  }
  .brief-warning-line .icon { color: #facc15; }

  .brief-priority { padding: 12px; border-bottom: 1px solid var(--fw-border); }
  .brief-priority-header { display: flex; gap: 10px; align-items: center; justify-content: space-between; margin-bottom: 6px; }
  .brief-priority-header .eyebrow { margin: 0; }
  .brief-distance { color: var(--primary-text-color, #fff); font-size: .9rem; font-weight: 900; white-space: nowrap; }
  .brief-priority .badges { margin-bottom: 6px; }
  .brief-priority h3 { margin: 0 0 3px; overflow-wrap: anywhere; font-size: 1.02rem; }
  .brief-priority p { margin: 0; color: var(--fw-muted); font-size: .84rem; }
  .brief-priority-meta { display: flex; flex-wrap: wrap; gap: 5px 10px; margin-top: 6px; color: var(--fw-muted); font-size: .78rem; }
  .brief-empty { color: var(--fw-muted); }

  .brief-controls { margin: 0; padding: 10px 12px; }
  .brief-controls > .button,
  .brief-controls > .button-link { flex: 1 1 140px; }
  .brief-alert-options { width: 100%; margin: 0; padding-top: 0; border-top: 0; }
  .brief-alert-options summary { color: var(--fw-muted); font-size: .85rem; }
  .brief-alert-options[open] summary { margin-bottom: 8px; }
  .snooze-controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: end; }
  .snooze-controls label { flex: 1 1 145px; }
  .snooze-controls select { width: 100%; margin-top: 3px; }

  .operations-grid { display: grid; grid-template-columns: minmax(0, 1fr); gap: 12px; }
  .operations-grid > .surface { margin-bottom: 0; }
  .detail-hub { margin-top: 12px; padding: 0 14px; }
  .info-drawer { margin: 0; padding: 0; border-top: 1px solid var(--fw-border); }
  .info-drawer:first-child { border-top: 0; }
  .info-drawer > summary { justify-content: space-between; min-height: 58px; padding: 8px 0; list-style: none; }
  .info-drawer > summary::-webkit-details-marker { display: none; }
  .info-drawer > summary { gap:12px; min-height:68px; }
  .info-drawer > summary > .icon { width:21px; height:21px; color:var(--fw-muted); }
  .drawer-title { display: grid; min-width: 0; flex:1 1 auto; }
  .drawer-title strong { font-size: .98rem; font-weight:630; }
  .drawer-title small { overflow: hidden; color: var(--fw-muted); font-size: .76rem; font-weight: 600; text-overflow: ellipsis; white-space: nowrap; }
  .drawer-chevron { transition: transform 150ms ease; }
  .info-drawer[open] > summary .drawer-chevron { transform: rotate(180deg); }
  .drawer-content { padding: 2px 0 14px; }

  .hero {
    position: relative;
    overflow: hidden;
    padding: 18px;
    border: 2px solid transparent;
    border-radius: 20px;
    color: white;
  }

  .hero::after {
    content: "";
    position: absolute;
    right: -60px;
    bottom: -95px;
    width: 210px;
    height: 210px;
    border-radius: 50%;
    background: rgba(255,255,255,.075);
    pointer-events: none;
  }

  .hero.severity-emergency { background: linear-gradient(135deg, var(--fw-red-dark), var(--fw-red)); }
  .hero.severity-watch { background: linear-gradient(135deg, #7c2d12, var(--fw-orange)); }
  .hero.severity-advice { background: #715b08; color: #fff; }
  .hero.severity-moderate { background: #1e3a4b; }
  .hero.severity-unknown { background: linear-gradient(135deg, #334155, #1e293b); }

  .hero-status {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    position: relative;
    z-index: 1;
  }

  .hero-icon {
    display: grid;
    place-items: center;
    flex: 0 0 auto;
    width: 48px;
    height: 48px;
    border: 1px solid rgba(255,255,255,.38);
    border-radius: 50%;
    background: rgba(0,0,0,.16);
  }

  .hero-icon .icon { width: 26px; height: 26px; }
  .hero h2 { margin: 0 0 5px; font-size: clamp(1.45rem, 6vw, 2.35rem); }
  .hero-action { margin: 0; font-size: 1.06rem; font-weight: 800; }
  .hero-summary { margin: 10px 0 0; max-width: 760px; color: rgba(255,255,255,.9); }
  .hero-meta { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0 0; }
  .hero .data-chip { padding: 7px 9px; background: rgba(0,0,0,.16); font-size: .82rem; }

  .hero-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: stretch;
    position: relative;
    z-index: 1;
    margin-top: 16px;
  }

  .button, .button-link, select {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    border: 1px solid var(--fw-border);
    border-radius: 12px;
    padding: 9px 13px;
    background: var(--fw-surface-strong);
    color: var(--primary-text-color, #fff);
    font-weight: 800;
    text-decoration: none;
    cursor: pointer;
  }

  .hero .button, .hero .button-link, .hero select {
    border-color: rgba(255,255,255,.4);
    background: rgba(0,0,0,.22);
    color: white;
  }

  .button.primary, .button-link.primary { background: var(--fw-blue); color: white; border-color: transparent; }
  .button.critical, .button-link.critical { background: white; color: #7f1d1d; border-color: white; }
  .button:disabled { opacity: .58; cursor: wait; }
  .button:hover, .button-link:hover { filter: brightness(1.08); }

  .layout-grid { display: grid; grid-template-columns: 1fr; gap: 12px; }
  .layout-grid > .surface { margin-bottom: 0; }
  .section-heading { display: flex; gap: 10px; align-items: center; justify-content: space-between; }
  .section-heading h2 { margin-bottom: 0; }

  .forecast-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .forecast-card { overflow: hidden; border: 1px solid var(--fw-border); border-radius: 15px; background: rgba(0,0,0,.08); }
  .forecast-rating { display:flex; align-items:center; gap:12px; padding:16px; background:color-mix(in srgb,var(--dot, #8fa1b5) 10%,transparent); }
  .forecast-rating .rating-dial { width:62px; margin-left:auto; }
  .forecast-rating.rating-catastrophic { background:var(--fw-red-dark); color:white; }
  .day-label { display:block; margin-bottom:2px; font-size:.82rem; font-weight:600; }
  .rating-label { display:block; font-size:1.55rem; letter-spacing:-.025em; font-weight:670; overflow-wrap:anywhere; }
  .forecast-details { padding:10px 16px 14px; font-size:.92rem; }
  .forecast-details p { margin:8px 0 0; }
  @container (max-width:720px) { .forecast-grid { grid-template-columns:1fr; } }
  .metric-row { display: flex; justify-content: space-between; gap: 10px; padding: 5px 0; border-bottom: 1px solid var(--fw-border); }
  .metric-row:last-child { border-bottom: 0; }
  .metric-row strong { text-align: right; }
  .ban-yes { color:inherit; border-bottom:2px solid #ed993a; }
  .weather-facts { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,max(115px,30%)),1fr)); gap:6px; margin-top:8px; }
  .weather-fact { padding:9px 10px; border-radius:10px; background:rgba(127,127,127,.12); color:var(--fw-muted); font-size:.79rem; overflow-wrap:anywhere; }
  .weather-fact strong { display:block; font-weight:600; margin-top:2px; color:var(--primary-text-color,#ecf2f8); font-size:.89rem; }
  .weather-context { margin-top:12px; }
  .weather-context .eyebrow { font-size:.69rem; font-weight:650; }
  .weather-warning-list { display: grid; gap: 8px; margin-top: 12px; }
  .weather-warning {
    padding: 12px;
    border: 1px solid #facc15;
    border-radius: 12px;
    background: rgba(250,204,21,.09);
  }
  .weather-warning p { margin-bottom: 8px; }
  .weather-warning .button-link { font-weight:600; font-size:.9rem; }
  .bom-attribution-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 66px;
    margin-top: 12px;
    padding: 33px;
    border-top: 1px solid var(--fw-border);
  }
  .bom-attribution { display: block; max-width: 100%; min-height: 44px; padding: 11px 0; }
  .bom-attribution img { display: block; width: 558px; max-width: 100%; height: auto; }

  .priority-card { margin-top: 12px; padding: 14px; border: 2px solid var(--fw-border); border-radius: 15px; background: rgba(0,0,0,.1); }
  .priority-card.severity-emergency { border-color: #ef4444; }
  .priority-card.severity-watch { border-color: #f97316; }
  .priority-card.severity-advice { border-color: #facc15; }
  .badges { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
  .badge { padding: 5px 8px; font-size: .75rem; }
  .badge.warning-emergency { border-color: #ef4444; background: var(--fw-red); color: white; }
  .badge.warning-watch { border-color: #f97316; background: var(--fw-orange); color: white; }
  .badge.warning-advice { border-color: #facc15; background: var(--fw-yellow); color: #231f00; }
  .badge.warning-none, .badge.control, .badge.meta { background: rgba(127,127,127,.14); color: var(--primary-text-color, #fff); }
  .badge.acknowledged { background: #14532d; color: white; border-color: #22c55e; }
  .incident-meta { display: flex; flex-wrap: wrap; gap: 5px 12px; margin: 7px 0; color: var(--fw-muted); font-size: .88rem; }
  .incident-meta span { display: inline-flex; align-items: center; gap: 4px; }
  .incident-actions { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }

  .readiness-list, .incident-list { display: grid; gap: 8px; margin: 12px 0 0; padding: 0; list-style: none; }
  .readiness-item { display: flex; gap: 10px; align-items: center; min-height: 48px; padding: 9px 10px; border: 1px solid var(--fw-border); border-radius: 12px; background: rgba(0,0,0,.08); }
  .readiness-state { display: grid; place-items: center; width: 30px; height: 30px; flex: 0 0 auto; border: 2px solid var(--fw-border); border-radius: 50%; color: var(--fw-muted); }
  .readiness-state.complete { border-color: #22c55e; background: #14532d; color: white; }
  .readiness-toggle { width: 100%; justify-content: flex-start; text-align: left; background: transparent; border: 0; padding: 0; color: inherit; cursor: pointer; }

  .incident-item { padding: 13px; border: 1px solid var(--fw-border); border-left: 5px solid var(--fw-neutral); border-radius: 12px; background: rgba(0,0,0,.08); }
  .incident-item.severity-emergency { border-left-color: #ef4444; }
  .incident-item.severity-watch { border-left-color: #f97316; }
  .incident-item.severity-advice { border-left-color: #facc15; }
  .incident-item h3 { overflow-wrap: anywhere; }
  .incident-item .badges { margin-bottom: 6px; }
  .incident-item > h3 { margin-bottom: 5px; font-size: .98rem; }
  .incident-scanline { display: flex; flex-wrap: wrap; gap: 4px 10px; margin: 0; color: var(--fw-muted); font-size: .8rem; }
  .incident-scanline > strong { color: var(--primary-text-color, #fff); }
  .incident-scanline .icon { width: 14px; height: 14px; }
  .incident-detail-drawer { margin-top: 7px; padding-top: 0; border-top: 0; }
  .incident-detail-drawer summary { min-height: 44px; color: var(--fw-link); font-size: .82rem; }
  .camera-site { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px 16px; padding: 12px 0; border-bottom: 1px solid var(--fw-border); }
  .camera-site:last-child { border-bottom: 0; padding-bottom: 0; }
  .camera-site-copy { flex: 1 1 180px; display: grid; gap: 4px; min-width: 0; }
  .camera-site small { font-weight: 400; }
  .camera-site-copy > span, .camera-note { font-size: .8rem; color: var(--fw-muted); }
  .camera-note { margin: 10px 0 0; line-height: 1.4; }
  .camera-matches { margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--fw-border); }
  .camera-matches h4 { margin: 0; font-size: .85rem; }
  .camera-brand { display: block; width: 280px; max-width: 100%; height: auto; background: #fff; padding: 8px; border-radius: 6px; }
  .camera-view-button { display: block; width: 280px; max-width: 100%; min-height: 44px; overflow: hidden; border-radius: 8px; }
  .camera-view-button:hover { filter: brightness(.94); }
  .camera-view-art { display: block; width: 100%; aspect-ratio: 5.2; min-height: 44px; object-fit: cover; object-position: center; }
  .camera-network-brand { width: 160px; padding: 5px; }
  .camera-network { padding: 14px 0; border-top: 1px solid var(--fw-border); }
  .camera-network-heading { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
  .camera-network-heading h3 { margin: 0; font-size: 1rem; }
  .camera-network-heading > span { color: var(--fw-muted); font-size: .8rem; white-space: nowrap; }
  .camera-network-intro { margin: 4px 0 0; font-size: .8rem; color: var(--fw-muted); }
  .camera-provider-credit { display: flex; align-items: center; flex-wrap: wrap; gap: 6px 12px; margin-top: 14px; color: var(--fw-muted); font-size: .75rem; }
  .compact-card .camera-network { padding: 14px; }
  .incident-detail-drawer .incident-actions { margin-top: 7px; }

  .empty-state { padding: 18px; border: 1px dashed var(--fw-border); border-radius: 13px; color: var(--fw-muted); text-align: center; }
  .empty-state .icon { width: 30px; height: 30px; margin-bottom: 5px; }

  details { border-top: 1px solid var(--fw-border); margin-top: 12px; padding-top: 10px; }
  summary { min-height: 44px; display: flex; align-items: center; gap: 8px; font-weight: 900; cursor: pointer; }

  .area-switch { display:flex; align-items:center; flex-wrap:wrap; gap:8px; }
  .area-switch button { min-height:44px; color:var(--primary-text-color); }
  .area-switch small { font-size:.78rem; }
  .map-host .area-canvas { height:clamp(290px,42vh,540px); isolation:isolate; color:#222; }
  .map-host > .area-list { display:grid; gap:6px; padding:10px; overflow-wrap:anywhere; }
  .area-list button { display:flex; align-items:center; text-align:left; gap:9px; padding:9px; min-height:44px; background:transparent; border:1px solid var(--fw-border); border-radius:10px; color:inherit; cursor:pointer; font:inherit; }
  .area-list button::before { content:""; width:10px; height:10px; flex:none; border:2px solid var(--level); background:color-mix(in srgb,var(--level) 28%,transparent); }
  .area-list button[aria-pressed="true"] { border-color:var(--level); }
  .area-list small { font-size:.8rem; }
  .map-host { position: relative; min-height: 0; overflow: hidden; border: 1px solid var(--fw-border); border-radius: 14px; background: rgba(0,0,0,.1); }
  .map-host > * { display: block; min-height: 0; }
  .map-host > * { width: 100%; }
  .map-fallback { min-height: 330px; display: grid; place-items: center; padding: 24px; text-align: center; }
  .map-fallback p { margin-bottom: 10px; }
  .map-fallback .button-link { margin: 4px; }
  .map-provider-credit { margin: 8px 2px 0; color: var(--fw-muted); font-size: .66rem; line-height: 1.35; text-align: right; }
  .map-provider-credit a { color: inherit; }
  .map-key { display: flex; flex-wrap: wrap; gap: 7px 12px; align-items: center; margin: 9px 0; color: var(--fw-muted); font-size: .72rem; }
  .map-key span { display: inline-flex; gap: 4px; align-items: center; }
  .map-key strong { color: var(--primary-text-color, #ecf2f8); }
  .map-key ha-icon { width: 18px; height: 18px; color: var(--primary-text-color, #ecf2f8); --mdc-icon-size: 18px; }
  .map-key-dot { width: 10px; height: 10px; border: 2px solid currentColor; border-radius: 50%; background: var(--fw-surface); }
  .map-key-dot.emergency { color: #dc2626; }
  .map-key-dot.watch { color: #ea580c; }
  .map-key-dot.advice { color: #eab308; }
  .map-key-dot.planned { color: #16a34a; }
  .map-key-dot.unclassified { color: #64748b; }
  .map-marker {
    display: grid;
    place-items: center;
    width: 28px;
    height: 28px;
    border: 3px solid white;
    border-radius: 50%;
    background: #64748b;
    box-shadow: 0 2px 8px rgba(0,0,0,.45);
    color: white;
    cursor: pointer;
  }
  .map-marker::after { width: 8px; height: 8px; border-radius: 50%; background: currentColor; content: ""; }
  .map-marker.warning-emergency { width: 34px; height: 34px; background: #b91c1c; }
  .map-marker.warning-watch { width: 32px; height: 32px; background: #ea580c; }
  .map-marker.warning-advice { background: #ca8a04; }
  .map-marker.planned { width: 24px; height: 24px; background: #16804a; }
  .map-marker.home { width: 28px; height: 28px; border-radius: 8px; background: #1565c0; transform: rotate(45deg); cursor: default; }
  .map-marker.home::after { transform: rotate(-45deg); background: white; }
  .map-popup-title { margin: 0 0 5px; font-size: .94rem; line-height: 1.25; }
  .map-popup-meta { margin: 2px 0; color: #475569; font-size: .78rem; }
  .map-popup-link { display: inline-block; min-height: 36px; margin-top: 7px; color: #0b57a4; font-size: .8rem; font-weight: 800; }

  .health-grid { display: grid; grid-template-columns: 1fr; gap: 9px; }
  .health-item { padding: 11px; border: 1px solid var(--fw-border); border-radius: 12px; background: rgba(0,0,0,.08); }
  .health-item span { display: block; color: var(--fw-muted); font-size: .78rem; font-weight: 800; text-transform: uppercase; }
  .health-item strong { display: block; margin-top: 3px; overflow-wrap: anywhere; }
  .status-fresh { color: #72e59a; }
  .status-stale { color: #ffd166; }

  .official-links { display: grid; gap: 8px; margin-top: 12px; }
  .official-links .button-link { justify-content: space-between; text-align: left; }
  .source-attribution { margin: 10px 0 0; color: var(--fw-muted); font-size: .72rem; line-height: 1.35; }
  .source-attribution a { color: inherit; }
  .disclaimer { margin: 13px 0 0; padding: 11px; border-left: 4px solid #facc15; background: rgba(250,204,21,.09); font-size: .88rem; }
  .support-link { margin: 12px 0 0; color: var(--fw-muted); font-size: .76rem; text-align: center; }
  .support-link a { color: inherit; font-weight: 700; }

  .notice { margin: 0 0 12px; padding: 11px 13px; border: 1px solid var(--fw-border); border-radius: 12px; background: #1e3a5f; color: white; }
  .notice.error { background: #7f1d1d; }

  .compact-shell {
    width: 100%;
    margin: 0;
    padding: 0;
  }

  .compact-card {
    overflow: hidden;
    border: 1px solid var(--fw-border);
    border-radius: var(--ha-card-border-radius, 16px);
    background: var(--fw-surface);
    box-shadow: var(--ha-card-box-shadow, 0 4px 16px rgba(0, 0, 0, .16));
  }

  .compact-status {
    padding: 14px 16px 15px;
    color: white;
    background: linear-gradient(135deg, #334155, #1e293b);
  }

  .compact-status.severity-emergency { background: linear-gradient(135deg, var(--fw-red-dark), var(--fw-red)); }
  .compact-status.severity-watch { background: linear-gradient(135deg, #7c2d12, var(--fw-orange)); }
  .compact-status.severity-advice { background: #715b08; }
  .compact-status.severity-moderate { background: #1e3a4b; }
  .compact-status.severity-unknown { background: linear-gradient(135deg, #334155, #1e293b); }

  .compact-kicker-row,
  .compact-title-row,
  .compact-actions {
    display: flex;
    align-items: center;
  }

  .compact-kicker-row { justify-content: space-between; gap: 10px; }
  .compact-kicker-row .eyebrow { margin: 0; color: rgba(255,255,255,.78); }
  .compact-freshness {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    flex: 0 0 auto;
    color: rgba(255,255,255,.9);
    font-size: .75rem;
    font-weight: 800;
  }
  .compact-freshness .icon { width: 15px; height: 15px; }
  .compact-title-row { align-items: flex-start; gap: 10px; margin-top: 8px; }
  .compact-title-row .hero-icon { width: 40px; height: 40px; }
  .compact-title-row .hero-icon .icon { width: 22px; height: 22px; }
  .compact-title-row h2 { margin: 0; font-size: 1.35rem; line-height: 1.18; }
  .compact-title-row p { margin: 3px 0 0; font-size: .93rem; font-weight: 800; }

  .compact-card .brief-facts { gap:0; margin:0; border-bottom:1px solid var(--fw-border); }
  .compact-card .brief-facts .brief-fact { padding:11px 14px; border-radius:0; border:none; border-right:1px solid var(--fw-border); }
  .compact-card .brief-facts .brief-fact:last-child { border-right:0; }
  .compact-card .brief-fact strong { font-size:1.1rem; margin:3px 0; }
  .compact-card .brief-fact span, .compact-card .brief-fact small { font-size:.76rem; }
  @container (max-width:849px) {
    .compact-card .brief-facts .brief-fact:nth-child(2n) { border-right:0; }
    .compact-card .brief-facts .brief-fact:nth-child(-n+2) { border-bottom:1px solid var(--fw-border); }
  }

  .compact-priority { padding: 12px 14px; border-bottom: 1px solid var(--fw-border); }
  .compact-priority .badges { margin-bottom: 7px; }
  .compact-priority h3 { margin: 0 0 3px; overflow-wrap: anywhere; font-size: 1rem; }
  .compact-priority p { margin: 0; color: var(--fw-muted); font-size: .86rem; }
  .compact-priority-meta { display: flex; flex-wrap: wrap; gap: 5px 10px; margin-top: 6px; color: var(--fw-muted); font-size: .8rem; }
  .compact-priority-empty { color: var(--fw-muted); }

  .compact-map { padding: 0 12px 12px; border-bottom: 1px solid var(--fw-border); }
  .compact-map-heading { display: flex; align-items: center; justify-content: space-between; min-height: 44px; }
  .compact-map-heading strong { font-size: .9rem; }
  .compact-map-heading span { color: var(--fw-muted); font-size: .72rem; }
  .compact-map-host { min-height: 0; border-radius: 12px; }
  .compact-map-host > * { min-height: 0; }
  .compact-map .map-fallback { min-height: 240px; padding: 18px; }
  .compact-map .map-provider-credit { text-align: left; }

  .compact-feed-message { margin: 0; padding: 10px 14px; border-bottom: 1px solid var(--fw-border); background: rgba(250,204,21,.09); color: var(--primary-text-color, #fff); font-size: .82rem; }
  .compact-bom-attribution {
    display: inline-flex;
    align-items: center;
    min-height: 44px;
    gap: 6px;
    font-size: .75rem;
  }
  .compact-actions { align-items: stretch; gap: 8px; padding: 11px 12px; }
  .compact-actions .button-link { flex: 1 1 0; padding-inline: 10px; }
  .compact-actions .primary { flex-grow: 1.35; }
  .compact-disclaimer { margin: 0; padding: 0 14px 12px; color: var(--fw-muted); font-size: .75rem; }
  .compact-source-footer { padding: 0 14px 12px; color: var(--fw-muted); }
  .compact-attribution { margin: 0; font-size: .72rem; line-height: 1.5; }
  .compact-attribution a { color: inherit; }

  .compact-setup { padding: 16px; }
  .compact-setup h1 { margin-bottom: 8px; font-size: 1.25rem; }
  .compact-setup p { color: var(--fw-muted); font-size: .88rem; }

  .setup { max-width: 720px; margin: 42px auto; }
  .setup-code { display: block; overflow-wrap: anywhere; margin: 10px 0; padding: 10px; border-radius: 9px; background: rgba(0,0,0,.22); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }

  .test-controls { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 7px; }

  @media (min-width: 720px) {
    .app-shell { padding: 0 20px 50px; }
    .command-nav { margin-inline: -20px; padding-inline: 20px; }
    .hero { padding: 24px; }
    .layout-grid { grid-template-columns: minmax(0, 1.08fr) minmax(320px, .92fr); }
    .health-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .official-links { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }

  @media (min-width: 1000px) {
    .wide-grid { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(340px, .75fr); gap: 12px; }
    .wide-grid > .surface { margin-bottom: 0; }
    .operations-grid { grid-template-columns: minmax(0, 1.15fr) minmax(360px, .85fr); align-items: start; }
  }

  @media (max-width: 430px) {
    .command-nav-context span { font-size: .64rem; }
    .command-nav-context strong { font-size: .86rem; }
    .nav-feed-status { font-size: .7rem; }
    .hero-controls > * { flex: 1 1 auto; }
    .forecast-grid { grid-template-columns: 1fr; }
    .surface { padding: 13px; border-radius: 16px; }
    .detail-hub { padding: 0 12px; }
    .drawer-content .bom-attribution-wrap { padding: 16px; }
    .official-links .button-link,
    .test-controls > *,
    .incident-actions > * { width: 100%; }
  }

  @media (max-width: 350px) {
    .compact-actions { align-items: stretch; flex-direction: column; }
  }

  /* Respond to the card width, including narrow Lovelace columns. */
  .app-shell, .compact-shell { container-type: inline-size; }
  .watch-mark { display:grid; place-items:center; width:36px; }
  .watch-mark svg { width:100%; height:40px; filter:drop-shadow(0 3px 10px #f9ab4326); }
  .command-nav { gap:12px; min-height:76px; margin-bottom:16px; box-shadow:none; }
  .command-nav-context strong { font-size:1.17rem; font-weight:700; letter-spacing:-.035em; }
  .command-nav-context span { font-size:.82rem; letter-spacing:0; text-transform:none; font-weight:500; }
  .command-nav-context .icon { vertical-align:-.15em; width:1em; height:1em; }
  .watch-tools { display:flex; gap:9px; align-items:center; }
  .watch-tools .home-exit, .watch-alerts { display:flex; align-items:center; justify-content:center; gap:7px; background:var(--fw-surface); color:inherit; border:1px solid var(--fw-border); border-radius:14px; padding:0 12px; font-size:.85rem; font-weight:600; cursor:pointer; min-width:44px; }
  .watch-tools .home-exit { padding:0; }
  .watch-alerts .icon { width:17px; }
  .watch-alerts.attention { border-color:#ed993a; }
  .watch-tools .nav-feed-status { margin-right:10px; font-weight:600; font-size:.82rem; gap:9px; }
  .forecast-card,.weather-warning-list, #district-forecast, #incident-list, #delivery-settings { scroll-margin-top:calc(92px + env(safe-area-inset-top)); }
  .command-brief { overflow:visible; background:none; border:none; box-shadow:none; margin-bottom:14px; }
  .brief-top { overflow:hidden; border-radius:21px; background:var(--fw-surface); box-shadow:0 6px 18px #0001; }
  .brief-status, .compact-status { --accent:#a6def7; --wash:#0e2135; --art:${rangesArtwork}; color:white; isolation:isolate; }
  .severity-advice { --accent:#ffda61; --wash:#111d2b; }
  .severity-watch { --accent:#ffba79; --wash:#452415; }
  .severity-emergency { --accent:white; --wash:#8e141c; --art:none; }
  .severity-unknown { --accent:#e0edf7; --wash:#162739; }
  .brief-status { display:flex; flex-direction:column; justify-content:center; min-height:clamp(232px,22cqi,273px); padding:26px 32px; }
  .brief-status::before,.compact-status::before {
    content:""; position:absolute; inset:0; z-index:-2; background-image:var(--art);
    background-size:max(100%,950px) 100%; background-position:80% center; background-repeat:no-repeat;
  }
  .brief-status::after,.compact-status::after {
    content:""; position:absolute; inset:0; z-index:-1; width:auto; height:auto; border:0; border-radius:0; box-shadow:none;
    background:linear-gradient(90deg,var(--wash) 0%, color-mix(in srgb,var(--wash) 91%,transparent) 32%,transparent 69%);
  }
  .severity-unknown::before { filter:grayscale(1); opacity:.5; }
  .brief-status:is(.severity-watch,.severity-unknown)::before { opacity:.65; }
  .brief-heading .eyebrow { display:flex; align-items:center; gap:7px; font-size:.72rem; font-weight:690; letter-spacing:.14em; color:var(--accent); margin:0; }
  .brief-heading .icon { width:19px; height:19px; }
  .brief-heading h2 { color:white; letter-spacing:-.043em; font-size:clamp(2.15rem,4.7cqi,3.6rem); line-height:1.03; font-weight:700; overflow-wrap:anywhere; margin:10px 0 6px; }
  .brief-action { color:var(--accent); font-size:1.15rem; font-weight:600; margin:0; }
  .brief-heading,.brief-summary { max-width:52%; text-wrap:pretty; text-shadow:0 2px 8px #0a121e66; }
  .brief-summary { margin:10px 0 0; font-size:.93rem; line-height:1.4; max-width:min(48%,485px); }
  .brief-freshness { font-size:.78rem; font-weight:500; margin-top:16px; color:#e3edf7; }
  .brief-response { padding:18px 24px; border:1px solid var(--fw-border); border-top:none; border-radius:0 0 21px 21px; display:flex; align-items:center; gap:16px; }
  .brief-priority { padding:0; border:0; min-width:0; flex:1 1 auto; }
  .brief-priority-header { flex-wrap:wrap; justify-content:flex-start; }
  .brief-priority-header .eyebrow { display:inline-flex; align-items:center; gap:5px; font-size:.68rem; font-weight:650; letter-spacing:.1em; }
  .brief-priority-header .icon { width:15px; height:15px; }
  .brief-distance { font-size:.84rem; font-variant-numeric:tabular-nums; }
  .brief-priority h3 { font-size:1.23rem; letter-spacing:-.02em; line-height:1.25; margin:5px 0; }
  .brief-priority-meta { align-items:center; font-size:.83rem; }
  .brief-priority .badges { margin:0; }
  .brief-response .brief-controls { padding:0; margin:0; gap:8px; align-items:center; flex:0 1 auto; justify-content:flex-end; }
  .brief-response .brief-controls > :is(.button,.button-link) { padding:9px 14px; font-size:.85rem; font-weight:650; flex:0 0 auto; gap:6px; border-radius:12px; }
  .brief-controls > .button-link:not(.critical) { background:#ffce66; color:#231d12; border-color:transparent; }
  .brief-controls .icon { width:17px; }
  .brief-alert-options { flex:0 0 auto; width:auto; border:0; }
  .brief-alert-options[open] { flex-basis:100%; }
  .brief-alert-options > summary, .map-legend > summary { display:flex; gap:6px; justify-content:flex-start; font-weight:600; font-size:.8rem; min-height:40px; list-style:none; }
  .brief-alert-options .icon, .map-legend .icon { width:16px; height:16px; }
  .brief-alert-options[open] summary .icon:last-child, .map-legend[open] summary .icon, .delivery[open] .drawer-chevron { transform:rotate(180deg); }
  .brief-facts { grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin-top:14px; border:0; }
  .brief-facts .brief-fact { display:grid; grid-template-columns:minmax(0,1fr); grid-template-rows:auto 1fr auto; position:relative; text-align:left; border:1px solid var(--fw-border); background:var(--fw-surface); color:inherit; padding:17px 18px; border-radius:18px; font-weight:500; line-height:1.32; white-space:normal; }
  button.brief-fact { cursor:pointer; }
  .brief-facts button.brief-fact:hover, .watch-alerts:hover { background:var(--fw-surface-strong); border-color:var(--fw-muted); }
  .brief-facts button span::after { content:"›"; font-size:1rem; line-height:1; }
  .brief-fact span { display:flex; gap:5px; text-transform:none; font-size:.88rem; font-weight:550; letter-spacing:0; }
  .brief-fact strong { font-size:clamp(1.32rem,2.15cqi,1.68rem); margin:5px 0; font-weight:680; letter-spacing:-.035em; }
  .brief-fact small { font-size:.8rem; }
  .rating-dial { width:clamp(47px,6.3cqi,74px); max-height:40px; }
  .rating-moderate { --dot:#66bdd7; }
  .rating-high { --dot:#ffca46; }
  .rating-extreme { --dot:#ff9034; }
  .rating-catastrophic { --dot:#ed3942; }
  .brief-facts .brief-fact strong { color:var(--primary-text-color,#ecf2f8); }
  .brief-fact .ban-declared { color:inherit; border-bottom:3px solid #ed993a; }
  .brief-fact strong { display:flex; align-items:center; justify-content:space-between; gap:4px; }
  .brief-fact .rating-dial, .brief-fact strong > .icon { flex-shrink:1; min-width:0; }
  .brief-fact strong > .icon { width:30px; height:30px; color:var(--fw-muted); }
  .brief-fact:has(.ban-declared) .icon { color:#e4901a; }
  .brief-warning-line { font-weight:580; border:1px solid #d9a23659; border-radius:13px; padding:12px 16px; margin-top:12px; align-items:center; }
  .brief-warning-line { width:100%; text-align:left; color:inherit; }
  button.brief-warning-line { cursor:pointer; }
  .brief-warning-line .icon { color:currentColor; }
  .brief-warning-line .icon:last-child { margin-left:auto; }
  .brief-warning-line:hover { background:rgba(240,177,57,.15); }
  .operations-grid:has(> :only-child) { grid-template-columns: minmax(0,1fr); }
  .surface .section-heading h2 { font-size:1.14rem; letter-spacing:-.025em; }
  .incident-list .incident-item { border:0; border-top:1px solid var(--fw-border); border-radius:0; padding:15px 0 2px; background:none; }
  .incident-item h3 { letter-spacing:-.015em; }
  .incident-detail-drawer summary { color:inherit; font-size:.84rem; font-weight:580; }
  .incident-detail-drawer summary::after { content:"+"; font-size:1.1rem; color:var(--fw-muted); }
  .incident-detail-drawer[open] summary::after { content:"−"; }
  .app-shell .badge { font-weight:600; }
  .compact-status:not(.severity-emergency) { background:var(--wash); }
  .compact-status::before { background-size:max(100%,520px) 100%; background-position:86% center; }
  .compact-status::after { background:linear-gradient(90deg,var(--wash) 8%,transparent 84%),linear-gradient(0deg,#121e30aa,transparent 60%); }
  .compact-kicker-row { flex-wrap:wrap; }
  .compact-title-row { text-shadow:0 1px 4px #000a; }
  .compact-status:not(.severity-emergency,.severity-advice)::before { opacity:.55; }
  .compact-status.severity-advice .compact-title-row { max-width:65%; }
  .compact-status.severity-emergency { --wash:#901820; }
  .compact-title-row .hero-icon { color:var(--accent); width:24px; height:27px; border:0; background:none; }
  .compact-title-row .hero-icon .icon { width:22px; }
  .compact-kicker-row .eyebrow { font-size:.73rem; font-weight:680; }
  .compact-freshness { font-weight:500; margin-top:8px; text-shadow:0 1px 5px #000; }
  .compact-priority .eyebrow,.compact-priority .badge { font-weight:630; }
  .delivery { background:var(--fw-surface); border:1px solid var(--fw-border); border-radius:15px; margin:0 0 12px; overflow:hidden; }
  .delivery > summary { display:grid; grid-template-columns:auto 1fr auto auto; gap:12px; list-style:none; align-items:center; padding:12px 16px; min-height:56px; }
  .delivery-icon { display:grid; place-items:center; background:color-mix(in srgb,#50acf6 14%,transparent); width:34px; height:34px; border-radius:11px; }
  .delivery-icon .icon { width:18px; }
  .delivery[data-problem] { border-color:#ed993a; }
  .delivery[data-problem] .delivery-icon { background: #f7bb5c; color:#311e09; }
  .delivery-summary { color:var(--fw-muted); font-size:.86rem; font-weight:550; }
  .delivery-title { font-size:.98rem; font-weight:680; }
  .delivery-body { border-top:1px solid var(--fw-border); padding:16px; font-size:.9rem; }
  .delivery-body p { margin-bottom:8px; overflow-wrap:anywhere; }
  .delivery-body strong { white-space:nowrap; }
  .delivery-body [role=alert] { font-weight:650; }
  .delivery dl { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(145px,100%),1fr)); gap:12px; }
  .delivery dt { font-size:.78rem; color:var(--fw-muted); }
  .delivery dd { margin:2px 0; font-size:.88rem; font-weight:650; }
  .compact-card .delivery { margin:10px; }
  .compact-status { position:relative; overflow:hidden; }
  .compact-title-row h2 { color:var(--accent); letter-spacing:-.02em; overflow-wrap:anywhere; }
  .compact-title-row p { font-weight:600; }
  @container (max-width: 1000px) {
    .brief-fact strong > .icon { width:24px; height:24px; }
    .brief-fact span { font-size:.8rem; }
    .brief-facts { gap:9px; }
    .brief-facts .brief-fact { padding:14px; }
    .brief-response { flex-wrap:wrap; }
    .brief-response .brief-controls { flex-grow:1; justify-content:flex-start; }
    .brief-heading,.brief-summary { max-width:60%; }
  }
  @container (max-width: 849px) {
    .operations-grid { grid-template-columns:minmax(0,1fr); }
    .brief-facts { grid-template-columns:repeat(2,minmax(0,1fr)); }
    .brief-status { padding:22px; }
    .brief-status::before { background-size:max(100%,840px) 100%; background-position:73% center; }
    .brief-status::after { background:linear-gradient(90deg,var(--wash) 0%, color-mix(in srgb,var(--wash) 82%,transparent) 36%,transparent 85%); }
    .brief-response { padding:16px; gap:13px; }
    .brief-priority { flex-basis:100%; }
    .brief-response .brief-controls>:is(.button,.button-link) { flex:1; }
    .brief-alert-options > summary { min-height:44px; }
    .brief-fact:is(.rating-catastrophic,.rating-extreme) .rating-dial { width:35px; }
  }
  @container (max-width: 590px) {
    .command-nav { gap:8px; min-height:62px; margin-bottom:10px; }
    .watch-mark { width:25px; }
    .command-nav-context strong { font-size:.95rem; }
    .command-nav-context span { font-size:.75rem; }
    .watch-tools { gap:4px; }
    .watch-tools .nav-feed-status { font-size:.72rem; margin-right:5px; }
    .watch-alerts,.watch-tools .home-exit { background:transparent; border:0; padding:0; min-width:44px; }
    .watch-alerts span { display:none; }
    .watch-alerts.attention { background:#ed993a; color:#21180c; }
    .brief-status { padding:18px; min-height:212px; }
    .brief-status::before { background-size:max(100%,560px) 170px; background-position:86% top; }
    .brief-status::after { background:linear-gradient(0deg,var(--wash) calc(100% - 163px),transparent calc(100% - 85px)),linear-gradient(90deg,var(--wash),color-mix(in srgb,var(--wash) 66%,transparent) 36%,transparent 72%); }
    .brief-heading { max-width:100%; }
    .brief-heading h2, .brief-heading .brief-action { text-shadow:0 1px 4px #000a; }
    .brief-status:not(.severity-advice)::before { opacity:.53; }
    .brief-status.severity-advice .brief-action { max-width:55%; }
    .brief-heading h2 { font-size:2rem; max-width:88%; }
    .brief-status:not(.severity-emergency) .brief-heading h2 { max-width:62%; text-wrap:balance; }
    .brief-status:not(.severity-emergency) .brief-action { max-width:75%; }
    .brief-heading .eyebrow { font-size:.64rem; letter-spacing:.09em; }
    .brief-action { font-size:.99rem; }
    .brief-summary { font-size:.86rem; max-width:none; margin-top:22px; }
    .brief-freshness { margin-top:10px; }
    .brief-response { padding:14px; gap:10px; }
    .brief-priority h3 { font-size:1.1rem; }
    .brief-priority-header { justify-content:space-between; }
    .brief-priority-meta { font-size:.76rem; }
    .brief-alert-options { flex-basis:100%; }
    .brief-response .brief-controls { gap:4px; }
    .brief-response .brief-controls>:is(.button,.button-link) { padding-inline:5px; font-size:.82rem; }
    .brief-facts { margin-top:10px; gap:9px; }
    .brief-facts .brief-fact { padding:12px; border-radius:15px; }
    .brief-fact span,.brief-fact small { font-size:.76rem; }
    .brief-fact strong { font-size:1.16rem; }
    .brief-fact strong > .icon { width:20px; height:20px; }
    .brief-fact .rating-dial { width:43px; }
    .brief-fact:is(.rating-catastrophic,.rating-extreme) .rating-dial { width:30px; }
    .brief-warning-line { font-size:.8rem; margin-top:10px; padding:9px 11px; }
    .delivery > summary { grid-template-columns:auto 1fr auto; gap:1px 10px; padding:10px 12px; }
    .delivery-icon { grid-row:span 2; }
    .delivery-summary { grid-column:2; font-size:.79rem; }
    .delivery .drawer-chevron { grid-column:3; grid-row:1 / 3; }
    .compact-kicker-row { flex-wrap:wrap; }
  }
  @container (max-width: 365px) {
    .watch-mark { display:none; }
    .command-nav { grid-template-columns:minmax(0,1fr) auto; }
    .command-nav-context strong { font-size:.84rem; }
    .watch-tools .nav-feed-status { display:none; }
    .brief-fact strong > .icon { display:none; }
    .brief-fact span { font-size:.72rem; }
    .brief-fact .rating-dial { width:34px; }
    .brief-fact.rating-moderate .rating-dial,.brief-fact.rating-extreme .rating-dial,.brief-fact.rating-catastrophic .rating-dial { display:none; }
    .brief-response .brief-controls > :is(.button,.button-link) { font-size:.76rem; padding-inline:3px; gap:3px; }
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { scroll-behavior: auto !important; transition: none !important; animation: none !important; }
  }

  @media print {
    :host { background: white; color: black; }
    .button, .button-link, select, .test-controls, .map-host { display: none !important; }
    .surface { box-shadow: none; break-inside: avoid; }
  }
`;

const metricWithUnit = (value, unit) => {
  if (!isPresent(value) || isUnavailable(value)) return null;
  const rendered = String(value).trim();
  if (!unit || /[°%]|km\/h|kph|mm|m\/s/i.test(rendered)) return rendered;
  return `${rendered} ${unit}`;
};

const renderWeatherContext = (day) => {
  if (day.weatherAvailable === false) return "";
  const facts = [
    ["Conditions", isPresent(day.condition) ? String(day.condition).replaceAll("_", " ") : null],
    ["Temperature", metricWithUnit(day.temperatureC, day.temperatureUnit)],
    ["Humidity", metricWithUnit(day.humidityPercent, day.humidityUnit)],
    ["Wind", metricWithUnit(day.windSpeedKmh, day.windSpeedUnit)],
    ["Gusts", metricWithUnit(day.windGustKmh, day.windSpeedUnit)],
    ["Rain", metricWithUnit(day.rainMm, day.rainUnit)],
  ].filter(([, value]) => value !== null);
  if (!facts.length) return "";
  return `
    <div class="weather-context" aria-label="Weather context">
      <span class="eyebrow">Weather context</span>
      <div class="weather-facts">
        ${facts
          .map(
            ([label, value]) =>
              `<span class="weather-fact">${escapeHtml(label)}<strong>${escapeHtml(value)}</strong></span>`,
          )
          .join("")}
      </div>
      ${day.weatherNote ? `<p class="small subtle">${escapeHtml(day.weatherNote)}</p>` : ""}
    </div>
  `;
};

const hasWeatherContext = (day) =>
  day.weatherAvailable !== false &&
  [
    day.condition,
    day.temperatureC,
    day.humidityPercent,
    day.windSpeedKmh,
    day.windGustKmh,
    day.rainMm,
  ].some(isPresent);

const renderBomAttribution = () => `
  <div class="bom-attribution-wrap">
    <a class="bom-attribution" href="${BOM_ATTRIBUTION_URL}" target="_blank" rel="noopener noreferrer" aria-label="Bureau weather-data attribution information">
      <img src="${BOM_ATTRIBUTION_IMAGE}" width="558" height="22" alt="Weather data sourced from the Bureau of Meteorology" />
    </a>
  </div>
`;

const renderCompactBomAttribution = () => `
  <a class="compact-bom-attribution" href="${BOM_ATTRIBUTION_URL}" target="_blank" rel="noopener noreferrer" aria-label="Bureau weather-data attribution information">
    Weather data: Bureau of Meteorology ${icon("external")}
  </a>
`;

const renderFireWeatherWarnings = (warnings) => {
  if (!warnings.length) return "";
  return `
    <div class="weather-warning-list" tabindex="-1" aria-label="Fire weather warnings">
      ${warnings
        .map(
          (warning) => `
            <article class="weather-warning">
              <span class="eyebrow">Fire weather warning</span>
              <h3>${escapeHtml(warning.title)}</h3>
              ${
                warning.publishedAt
                  ? `<p class="small subtle" title="${escapeHtml(
                      formatAbsolute(warning.publishedAt),
                    )}">Published ${escapeHtml(formatRelative(warning.publishedAt))}</p>`
                  : ""
              }
              <a class="button-link" href="${escapeHtml(
                warning.link,
              )}" target="_blank" rel="noopener noreferrer">Open the official warning article ${icon(
                "external",
              )}</a>
            </article>
          `,
        )
        .join("")}
    </div>
  `;
};

const renderForecastDay = (label, day, model = {}) => {
  const rating = ratingLabel(day.rating);
  const fbi = !isPresent(day.fbi) || isUnavailable(day.fbi) ? "Not supplied" : day.fbi;
  const fireBan =
    day.totalFireBan === true
      ? '<strong class="ban-yes">Declared</strong>'
      : day.totalFireBan === false
        ? "Not declared"
        : "Status unavailable";
  const issued = day.issuedAt
    ? `<p class="small subtle" title="${escapeHtml(formatAbsolute(day.issuedAt))}">Issued ${escapeHtml(formatRelative(day.issuedAt))}</p>`
    : "";
  return `
    <article class="forecast-card" tabindex="-1" aria-label="${escapeHtml(label)} fire danger">
      <div class="forecast-rating rating-${ratingKey(day.rating)}">
        <div><span class="day-label">${escapeHtml(label)}</span>
          <span class="rating-label">${escapeHtml(rating)}</span></div>
        ${ratingDial(day.rating)}
      </div>
      <div class="forecast-details">
        <div class="metric-row"><span>Fire Behaviour Index</span><strong>${escapeHtml(fbi)}</strong></div>
        ${model.qldForecast && label === "Tomorrow" ? "" : '<div class="metric-row"><span>' + (model.qldForecast ? "Local fire ban" : "Total Fire Ban") + '</span>' + fireBan + '</div>'}
        ${model.qldForecast && label === "Today" ? '<p class="small subtle">' + escapeHtml(model.qldCouncil || "Queensland") + ' · <a href="https://www.fire.qld.gov.au/safety-education/using-fire-outdoors/fire-bans-and-restrictions" target="_blank" rel="noopener noreferrer">Check QFD restrictions</a></p>' : ""}
        ${renderWeatherContext(day)}
        ${issued}
      </div>
    </article>
  `;
};

const renderBadges = (incident, hideWarning = false) => {
  const warning = warningKey(incident.warning);
  const warningClass = {
    emergency_warning: "warning-emergency",
    watch_and_act: "warning-watch",
    advice: "warning-advice",
  }[warning] || "warning-none";
  const badges = [
    `<span class="badge ${warningClass}">${escapeHtml(warningLabel(incident.warning))}</span>`,
    `<span class="badge control">${escapeHtml(controlLabel(incident.control))}</span>`,
  ];
  if (hideWarning) badges.shift();
  if (incident.withinWarningArea === true) {
    badges.push('<span class="badge meta">Monitored point inside warning area</span>');
  } else if (incident.withinWarningArea === false && incident.areaDistanceKm !== null) {
    badges.push('<span class="badge meta">Warning boundary ' +
      escapeHtml(formatDistance(incident.areaDistanceKm)) + '</span>');
  }
  if (incident.acknowledged) {
    badges.push(`<span class="badge acknowledged">${icon("check")} Acknowledged</span>`);
  }
  if (incident.snoozedUntil && parseDate(incident.snoozedUntil)?.getTime() > Date.now()) {
    badges.push(
      `<span class="badge meta">Snoozed until ${escapeHtml(
        new Intl.DateTimeFormat(undefined, { hour: "numeric", minute: "2-digit" }).format(
          parseDate(incident.snoozedUntil),
        ),
      )}</span>`,
    );
  }
  return `<div class="badges">${badges.join("")}</div>`;
};

const renderIncidentMeta = (incident) => {
  const metadata = [
    formatDistance(incident.distanceKm),
    incident.direction ? `${incident.direction} of your monitored location` : null,
    incident.council ? `${incident.council} area` : null,
    incident.sizeHa ? `${incident.sizeHa} ha reported` : null,
  ].filter(Boolean);
  return `
    <div class="incident-meta">
      ${metadata.map((item) => `<span>${escapeHtml(item)}</span>`).join("")}
    </div>
  `;
};

const renderCameraButton = (url, label) => `
  <a class="camera-view-button" href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" aria-label="${escapeHtml(label)}" title="${escapeHtml(label)}">
    <img class="camera-view-art" src="/api/australian_fire_watch/frontend/central-watch-view.png" alt="Watchtowers Central Watch — View" loading="lazy">
  </a>
`;

const renderCameraSites = (sites, reference) => asArray(sites).map((site) => `
  <div class="camera-site">
    <div class="camera-site-copy">
      <strong>${escapeHtml(site.name)} <small>${escapeHtml(site.region)}</small></strong>
      <span>${escapeHtml(site.distanceKm.toFixed(1))} km from ${escapeHtml(reference)}</span>
    </div>
    ${renderCameraButton(site.views[0].url, `View ${site.name} ${site.views[0].name} on Central Watch`)}
  </div>
`).join("");

const renderIncidentCameras = (incident) => !incident.cameras?.length ? "" : `
  <section class="camera-matches" aria-label="Cameras near this incident">
    <h4>Nearby fire cameras</h4>
    ${renderCameraSites(incident.cameras, "reported fire location")}
    <p class="camera-note">Central Watch · Visibility and camera direction may vary.</p>
  </section>
`;

const renderCameraNetwork = (model) => !model.cameraNetwork ? "" : `
  <section class="camera-network" aria-label="Watchtowers cameras">
    <header class="camera-network-heading"><h3>Watchtowers cameras</h3><span>${model.cameraNetwork.nearbySites.length} ${model.cameraNetwork.nearbySites.length === 1 ? "site" : "sites"}</span></header>
    <p class="camera-network-intro">Central Watch views within your monitoring radius</p>
    ${model.cameraNetwork.nearbySites.length
      ? renderCameraSites(model.cameraNetwork.nearbySites, "monitored location")
      : `<p>No listed camera sites within this monitoring radius. The supplied network currently covers parts of NSW and ACT.</p>${renderCameraButton(CENTRAL_WATCH_URL, "View Central Watch camera network")}`}
    <p class="camera-note">Proximity only · Visibility and availability may vary.</p>
    <div class="camera-provider-credit"><img class="camera-brand camera-network-brand" src="/api/australian_fire_watch/frontend/watchtowers-networks.jpg" alt="Watchtowers Networks" loading="lazy" width="1280" height="246"><span>Camera links generously provided by Watchtowers Networks.</span></div>
  </section>
`;

const renderIncidentActions = (incident) => {
  const moreInfo = incident.entityId
    ? `<button class="button" type="button" data-action="more-info" data-entity-id="${escapeHtml(
        incident.entityId,
      )}">Details in Home Assistant</button>`
    : "";
  return `
    <div class="incident-actions">
      <a class="button-link" href="${escapeHtml(
        incident.officialUrl,
      )}" target="_blank" rel="noopener noreferrer">
        Official source ${icon("external")}
      </a>
      ${moreInfo}
    </div>
  `;
};

const renderIncident = (incident, priority = false) => {
  const updated = incident.updatedAt
    ? `<span title="${escapeHtml(formatAbsolute(incident.updatedAt))}">${icon(
        "clock",
      )} Updated ${escapeHtml(formatRelative(incident.updatedAt))}</span>`
    : `<span>${icon("clock")} Update time not supplied</span>`;
  if (!priority) {
    return `
      <article class="incident-item ${severityClass(
        incident.warning,
      )}" data-incident-id="${escapeHtml(incident.id)}">
        ${renderBadges(incident)}
        <h3>${escapeHtml(incident.title)}</h3>
        <p class="incident-scanline"><strong>${escapeHtml(
          formatDistance(incident.distanceKm),
        )}</strong><span>${escapeHtml(incident.type)}</span>${updated}</p>
        <details class="incident-detail-drawer">
          <summary>Details &amp; official links</summary>
          ${renderIncidentMeta(incident)}
          ${renderIncidentActions(incident)}
        </details>
        ${renderIncidentCameras(incident)}
      </article>
    `;
  }
  return `
    <article class="priority-card ${severityClass(
      incident.warning,
    )}" data-incident-id="${escapeHtml(incident.id)}">
      ${renderBadges(incident)}
      <h3>${escapeHtml(incident.title)}</h3>
      <p>${escapeHtml(incident.type)}</p>
      ${renderIncidentMeta(incident)}
      <div class="incident-meta">${updated}</div>
      ${renderIncidentActions(incident)}
      ${renderIncidentCameras(incident)}
    </article>
  `;
};

const deriveHero = (model) => {
  const warning = warningKey(model.officialWarning);
  const rating = ratingKey(model.today.rating);
  const hasOfficialWarning = WARNING_WEIGHT[warning] >= 2;
  let title;
  if (warning === "emergency_warning") title = "Emergency Warning";
  else if (warning === "watch_and_act") title = "Watch and Act";
  else if (warning === "advice") title = "Advice";
  else if (rating === "catastrophic") title = "Catastrophic fire danger";
  else if (model.feed.stale) title = "Live updates unavailable";
  else if (model.state === "incident_nearby") title = "Incident nearby";
  else if (model.state === "planned_activity") title = "Planned fire activity nearby";
  else if (warning === "unknown" && model.state !== "no_current_warning") {
    title = "Official warning level unavailable";
  }
  else title = "No current warning";

  const severity = model.feed.stale && !hasOfficialWarning && rating !== "catastrophic"
    ? "severity-unknown"
    : severityClass(model.officialWarning, model.today.rating);

  let summary = model.summaryText;
  if (model.feed.stale) {
    summary = "Updates are incomplete or delayed. Displayed incidents may be out of date. Check official sources.";
    if (!hasOfficialWarning && rating !== "catastrophic") title = "Live updates unavailable";
    else if (hasOfficialWarning && (["stale", "unavailable", "no_current_warning"].includes(model.state) || model.feed.ageSeconds === null || model.feed.ageSeconds > model.feed.staleAfterSeconds))
      title = "Last reported " + title;
  }
  if (!model.feed.stale && model.state === "no_current_warning" && hasOfficialWarning) {
    title += " outside alert radius";
  }
  if (!summary && model.priorityIncident) {
    summary = `${model.priorityIncident.type} at ${model.priorityIncident.title}, ${formatDistance(
      model.priorityIncident.distanceKm,
    )}.`;
  }
  if (!summary && model.feed.stale) {
    summary = "The last known information is retained below and may no longer be current.";
  }
  if (!summary && warning === "unknown" && model.state !== "no_current_warning") {
    summary = "An official warning level was not supplied. Check the official emergency service before acting.";
  }
  if (!summary) {
    summary =
      "No official warning is currently shown for the monitored area. Conditions can change quickly.";
  }

  return {
    title,
    severity,
    action: model.feed.stale && (!hasOfficialWarning || model.state === "no_current_warning")
      ? "Check your official emergency service for current warnings."
      : model.recommendedAction || actionFor(model.officialWarning, model.today.rating),
    summary,
    hasOfficialWarning,
  };
};

const renderHeroControls = (model, hero, busy) => {
  const incident = model.priorityIncident;
  const warning = warningKey(model.officialWarning);
  const controls = [
    `<a class="button-link ${warning === "emergency_warning" ? "critical" : ""}" href="${escapeHtml(
      incident?.officialUrl || model.feed.officialUrl,
    )}" target="_blank" rel="noopener noreferrer">Official source ${icon("external")}</a>`,
  ];
  let reminderOptions = "";

  if (incident && hero.hasOfficialWarning) {
    controls.push(
      `<button class="button" type="button" data-action="acknowledge" data-incident-id="${escapeHtml(
        incident.id,
      )}" ${busy ? "disabled" : ""}>${icon("check")} Acknowledge</button>`,
    );
    if (warning !== "emergency_warning") {
      const options =
        warning === "watch_and_act"
          ? [15, 30]
          : [30, 60, 120];
      reminderOptions = `
        <details class="brief-alert-options">
          <summary>${icon("clock")} Snooze updates ${icon("chevron")}</summary>
          <div class="snooze-controls">
            <label>
              <span class="eyebrow">Snooze reminders</span>
              <select id="snooze-duration" aria-label="Snooze reminder duration">
                ${options
                  .map(
                    (minutes) =>
                      `<option value="${minutes}">${minutes < 60 ? `${minutes} min` : `${minutes / 60} hr`}</option>`,
                  )
                  .join("")}
              </select>
            </label>
            <button class="button" type="button" data-action="snooze" data-incident-id="${escapeHtml(
              incident.id,
            )}" ${busy ? "disabled" : ""}>${icon("clock")} Snooze</button>
          </div>
        </details>
      `;
    }
  }
  return `<div class="hero-controls brief-controls">${controls.join("")}${reminderOptions}</div>`;
};

const renderHero = (model, busy) => {
  const hero = deriveHero(model);
  const updated = model.feed.lastSuccessfulUpdate
    ? `Updated ${formatRelative(model.feed.lastSuccessfulUpdate)}`
    : "Update time unavailable";
  const staleChip = model.feed.stale
    ? `<span class="data-chip">${icon("warning")} Live feed delayed</span>`
    : `<span class="data-chip">${icon("radio")} Live feed current</span>`;
  return `
    <section class="hero ${hero.severity}" aria-labelledby="fire-watch-status">
      <div class="hero-status">
        <span class="hero-icon">${icon(
          hero.severity === "severity-emergency" ? "warning" : "fire",
        )}</span>
        <div>
          <span class="eyebrow">${escapeHtml(model.locationName)}</span>
          <h2 id="fire-watch-status">${escapeHtml(hero.title)}</h2>
          <p class="hero-action">${escapeHtml(hero.action)}</p>
          <p class="hero-summary">${escapeHtml(hero.summary)}</p>
          <div class="hero-meta">
            ${staleChip}
            <span class="data-chip" title="${escapeHtml(
              formatAbsolute(model.feed.lastSuccessfulUpdate),
            )}">${icon("clock")} ${escapeHtml(updated)}</span>
          </div>
        </div>
      </div>
      ${renderHeroControls(model, hero, busy)}
    </section>
  `;
};

const localClock = (value) => {
  const parts = /^(\d\d?):(\d\d)(?::(\d\d))?$/.exec(String(value));
  if (!parts || +parts[1] > 23 || +parts[2] > 59 || +parts[3] > 59) return "";
  const h = Number(parts[1]);
  return `${h % 12 || 12}:${parts[2]}${+parts[3] ? ":" + parts[3] : ""} ${h < 12 ? "am" : "pm"}`;
};

const renderDelivery = (model) => {
  const delivery = model.delivery || {};
  const clock = localClock(delivery.forecast_time);
  const immediate = clock === "12:00 am";
  const dates = asArray(delivery.forecast_dates).map((date) => {
    const day = new Date(String(date) + "T00:00:00Z");
    return Number.isFinite(day.getTime())
      ? day.toLocaleDateString("en-AU", { weekday:"short", day:"numeric", month:"short", timeZone:"UTC" })
      : "Unknown date";
  });
  const assigned = model.alertAssignment.count;
  const start = localClock(delivery.quiet_start);
  const end = localClock(delivery.quiet_end);
  const quiet = delivery.quiet_hours && start && end && start !== end;
  const scheduled = asNumber(delivery.scheduled_count) ?? 0;
  const outstanding = Math.max(0, (asNumber(delivery.pending_count) ?? 0) - scheduled);
  const problem = Boolean(delivery.last_error || outstanding);
  const next = clock && !immediate ? clock : "";
  const label = problem ? "Delivery problem" : model.alertAssignment.configured === false ? "No direct recipients" : dates.length && next
    ? "Forecast pending · " + next
    : next ? "Morning reminders · " + next : immediate ? "Forecasts sent immediately"
    : assigned ? assigned + " direct recipient" + (assigned === 1 ? "" : "s") : "Notification settings";
  const last = parseDate(delivery.last_successful_delivery);
  const detail = [
    ["Direct recipients", assigned || (model.alertAssignment.configured ? "Configured" : "None configured")],
    ["Routine quiet hours", quiet ? start + " to " + end : "Off"],
    ["Last accepted by HA", last ? formatRelative(last) : "No record"],
    [scheduled && !outstanding ? "Waiting for quiet hours to end" : "Delivery retries", outstanding || scheduled || "None"],
  ];
  return `
    <details class="delivery" ${model.deliveryOpen ? "open" : ""} ${problem ? 'data-problem' : ''} id="delivery-settings">
      <summary><span class="delivery-icon">${icon(problem ? "warning" : "bell")}</span>
        <span class="delivery-title">Notifications</span>
        <span class="delivery-summary" role="status">${escapeHtml(label)}</span>
        <span class="drawer-chevron">${icon("chevron")}</span>
      </summary>
      <div class="delivery-body">
        ${problem ? '<p role="alert">Delivery needs attention. Check the delivery problem sensor and recipient settings.</p>' : ""}
        ${next ? `<p>Overnight High forecasts and repeat ban reminders wait for the first current update at or after <strong>${next}</strong> (${escapeHtml(delivery.time_zone || "Home Assistant local time")}).</p>` : ""}
        ${dates.length ? `<p>Pending forecast${dates.length === 1 ? "" : "s"} · ${escapeHtml(dates.join(" and "))}</p>` : ""}
        ${next || quiet ? "<p>Incident warnings, new bans and worsening conditions bypass this schedule.</p>" : ""}
        ${delivery.reduce_routine_updates ? "<p>Fewer routine updates enabled. Low-level removals and control-only improvements are muted.</p>" : ""}
        <dl>${detail.map(([key, value]) => `<div><dt>${key}</dt><dd>${escapeHtml(value)}</dd></div>`).join("")}</dl>
        <a class="button-link" href="/config/integrations/integration/australian_fire_watch">Notification settings ${icon("external")}</a>
      </div>
    </details>`;
};

const renderCommandNav = (model, title, showHealth) => {
  const feedLabel = model.feed.stale ? "Delayed" : model.feed.partial ? "Partial" : "Live";
  const scheduled = localClock(model.delivery?.forecast_time);
  const issue = Boolean(model.delivery?.last_error ||
    (model.delivery?.pending_count || 0) > (model.delivery?.scheduled_count || 0));
  return `
    <nav class="command-nav" aria-label="Command centre navigation">
      <div class="watch-mark" aria-hidden="true">
        <svg viewBox="0 0 36 40"><path fill="#ffaf49" d="M19 0C20 9 7 14 11 22Q5 19 6 13C-5 28 7 40 18 39C35 39 38 19 29 11Q30 17 25 20Q29 9 19 0Z"/><path fill="#ffe8a2" d="M17 39C5 31 21 24 18 14C29 26 12 30 25 25Q28 35 17 39"/></svg>
      </div>
      <div class="command-nav-context">
        <strong>${escapeHtml(title || model.integrationName || "Australian Fire Watch")}</strong>
        <span>${icon("pin")} ${escapeHtml(model.locationName)}</span>
      </div>
      <div class="watch-tools">
        <span class="nav-feed-status ${model.feed.stale || model.feed.partial ? "delayed" : ""}" title="${escapeHtml(
          model.feed.lastSuccessfulUpdate ? formatAbsolute(model.feed.lastSuccessfulUpdate) : "Update time unavailable",
        )}">${feedLabel}</span>
        ${showHealth ? `<button type="button" data-action="open-notifications" class="watch-alerts ${issue ? "attention" : ""}" aria-label="Notification settings${issue ? ", delivery problem" : ""}" title="Notifications">${icon("bell")}${issue ? "<span>Check alerts</span>" : scheduled && scheduled !== "12:00 am" ? "<span>" + scheduled + "</span>" : ""}</button>` : ""}
        <a class="home-exit" href="/lovelace/default_view" aria-label="Return to Home dashboard" title="Home">${icon("home")}</a>
      </div>
    </nav>
  `;
};

// Categorical pointer only. Neither the FBI nor missing values are interpolated.
const ratingDial = (rating) => {
  const index = ["moderate", "high", "extreme", "catastrophic"].indexOf(ratingKey(rating));
  if (index < 0) return "";
  return `<svg class="rating-dial" viewBox="0 0 84 50" aria-hidden="true">
    ${[0,1,2,3].map(i => `<path d="M6 43A36 36 0 0 1 15.79 18.32" transform="rotate(${i*45} 42 43)" stroke="${i === index ? "var(--dot)" : "currentColor"}" opacity="${i === index ? 1 : .2}" stroke-width="9" fill="none"/>`).join("")}
    <path transform="rotate(${index*45-67.5} 42 43)" d="M38 43L42 15L46 43Z" fill="currentColor"/>
    <circle cx="42" cy="43" r="5" fill="currentColor"/>
  </svg>`;
};

const fact = (label, value, note, visual, target, rating = "") => {
  const tag = target ? "button" : "div";
  return `<${tag} class="brief-fact ${rating ? "rating-" + ratingKey(rating) : ""}"
    ${target ? 'type="button" data-action="open-' + target + '"' : ""}>
    <span>${label}</span>
    <strong>${value}${visual}</strong>
    <small>${escapeHtml(note)}</small>
  </${tag}>`;
};

const renderFacts = (model, display = {}) => {
  const todayRating = ratingLabel(model.today.rating);
  const tomorrowRating = ratingLabel(model.tomorrow.rating);
  const todayFbi =
    isPresent(model.today.fbi) && !isUnavailable(model.today.fbi)
      ? `FBI ${model.today.fbi}`
      : "FBI not supplied";
  const todayBan =
    model.today.totalFireBan === true
      ? '<b class="ban-declared">Declared</b>'
      : model.today.totalFireBan === false
        ? "Not declared"
        : "Unknown";
  const tomorrowBan =
    model.tomorrow.totalFireBan === true
      ? "Total Fire Ban"
      : model.tomorrow.totalFireBan === false
        ? "No total fire ban"
        : "Ban status not supplied";
  const nearestDistance = model.incidents
    .filter((incident) => isPresent(incident.distanceKm))
    .map((incident) => asNumber(incident.distanceKm))
    .filter((distance) => distance !== null)
    .reduce((nearest, distance) => Math.min(nearest, distance), Number.POSITIVE_INFINITY);
  const incidentSubline = Number.isFinite(nearestDistance)
    ? `Nearest ${formatDistance(nearestDistance)}`
    : model.feed.stale
      ? "List may be incomplete"
      : "None shown in radius";
  return `<div class="brief-facts" aria-label="Fire conditions at a glance">
        ${fact("Fire danger today", escapeHtml(todayRating), todayFbi,
          ratingDial(model.today.rating), display.showDanger && "forecast", model.today.rating)}
        ${fact("Tomorrow", escapeHtml(tomorrowRating), tomorrowBan,
          ratingDial(model.tomorrow.rating), display.showDanger && "tomorrow", model.tomorrow.rating)}
        ${fact(model.qldForecast ? "Local fire ban" : "Total fire ban", todayBan, model.today.totalFireBan === true ? "Restrictions apply today" :
          model.today.totalFireBan === false ? "Today" : "Check official sources",
          icon("ban"), display.showDanger && "forecast")}
        ${fact("Incidents in radius", model.feed.stale && !model.incidentCount ? "Unknown" : escapeHtml(model.incidentCount), incidentSubline,
          icon("map"), display.showIncidents && "incidents")}
      </div>`;
};

const renderCommandBrief = (model, busy, display) => {
  const hero = deriveHero(model);
  const updateText = model.feed.lastSuccessfulUpdate
    ? `Updated ${formatRelative(model.feed.lastSuccessfulUpdate)}`
    : "Update time unavailable";
  const weatherWarning = model.fireWeatherWarnings[0];

  let priority;
  if (model.priorityIncident) {
    const incident = model.priorityIncident;
    const updated = incident.updatedAt
      ? `Updated ${formatRelative(incident.updatedAt)}`
      : "Update time not supplied";
    priority = `
      <article class="brief-priority ${severityClass(incident.warning)}" aria-labelledby="brief-priority-heading">
        <div class="brief-priority-header">
          <span class="eyebrow">${icon("pin")} Priority incident</span>
          <span class="brief-distance">${escapeHtml(incident.direction && isPresent(incident.distanceKm)
            ? formatDistance(incident.distanceKm).replace(/ away$/, "") + " " + incident.direction
            : formatDistance(incident.distanceKm))}</span>
        </div>
        <h3 id="brief-priority-heading">${escapeHtml(incident.title)}</h3>
        <div class="brief-priority-meta">
          <span>${escapeHtml(incident.type)}</span>
          ${renderBadges(incident, hero.hasOfficialWarning && warningKey(incident.warning) === warningKey(model.officialWarning))}
          <span>${escapeHtml(updated)}</span>
        </div>
        ${renderIncidentCameras(incident)}
      </article>
    `;
  } else {
    priority = `
      <div class="brief-priority brief-empty" aria-label="Incident summary">
        <strong>${model.feed.stale ? "Incident list may be incomplete" : model.incidentCount
          ? "Check current incidents below" : "No incidents listed in your monitoring radius"}</strong>
        <p>${model.feed.stale ? "Check the official source for the latest information." : "Keep official alerts enabled."}</p>
      </div>
    `;
  }

  return `
    <section class="command-brief" aria-labelledby="fire-watch-status">
      <div class="brief-top">
      <div class="brief-status ${hero.severity}">
        <div class="brief-heading">
          <span class="eyebrow">${icon(hero.hasOfficialWarning || model.feed.stale ? "warning" : "radio")} ${hero.hasOfficialWarning ? "Official warning" : "Location update"}</span>
          <h2 id="fire-watch-status">${escapeHtml(hero.title)}</h2>
          <p class="brief-action">${escapeHtml(hero.action)}</p>
        </div>
        <p class="brief-summary">${escapeHtml(hero.summary)}</p>
        <span class="brief-freshness" title="${escapeHtml(
          formatAbsolute(model.feed.lastSuccessfulUpdate),
        )}">${icon(model.feed.stale ? "warning" : "radio")} ${escapeHtml(updateText)}${
          model.feed.stale ? " · feed delayed" : model.feed.partial ? " · some sources unavailable" : " · feed current"
        }</span>
      </div>

      <div class="brief-response">
        ${priority}
        ${renderHeroControls(model, hero, busy)}
      </div>
      </div>
      ${renderFacts(model, display)}

      ${
        weatherWarning
          ? `<${display.showDanger ? 'button type="button" data-action="open-weather"' : "div"} class="brief-warning-line">${icon("warning")}<span>${escapeHtml(
              weatherWarning.title || "BOM fire weather warning issued",
            )}</span>${display.showDanger ? icon("chevron") : ""}</${display.showDanger ? "button" : "div"}>`
          : ""
      }
    </section>
  `;
};

const renderCompact = (model, title, showMap = false) => {
  const hero = deriveHero(model);
  const updateText = model.feed.lastSuccessfulUpdate
    ? formatRelative(model.feed.lastSuccessfulUpdate)
    : "time unavailable";
  const freshness = model.feed.stale
    ? `${icon("warning")} Feed delayed · ${escapeHtml(updateText)}`
    : `${icon("radio")} ${model.feed.partial ? "Some sources unavailable" : "Feed current"} · ${escapeHtml(updateText)}`;

  let priority;
  if (model.priorityIncident) {
    const incident = model.priorityIncident;
    const updated = incident.updatedAt
      ? `Updated ${formatRelative(incident.updatedAt)}`
      : "Update time not supplied";
    priority = `
      <section class="compact-priority" aria-labelledby="compact-priority-heading">
        <span class="eyebrow">Highest priority incident</span>
        ${renderBadges(incident, hero.hasOfficialWarning && warningKey(incident.warning) === warningKey(model.officialWarning))}
        <h3 id="compact-priority-heading">${escapeHtml(incident.title)}</h3>
        <p>${escapeHtml(incident.type)}</p>
        <div class="compact-priority-meta">
          <span>${escapeHtml(formatDistance(incident.distanceKm))}</span>
          <span>${escapeHtml(updated)}</span>
        </div>
        ${renderIncidentCameras(incident)}
      </section>
    `;
  } else {
    priority = `
      <section class="compact-priority compact-priority-empty" aria-label="Incident summary">
        <strong>No current incidents are shown in the configured radius.</strong>
        <p>${
          model.feed.stale
            ? "The incident list may be incomplete while live updates are delayed."
            : "Conditions can change quickly; keep official alerts enabled."
        }</p>
      </section>
    `;
  }

  const feedMessage = model.feed.stale
    ? model.feed.message ||
      "Last known information is retained and may no longer be current. Check the official emergency service."
    : model.feed.message;

  return `
    <main class="compact-shell">
      <article class="compact-card" aria-labelledby="compact-status-heading">
        <header class="compact-status ${hero.severity}">
          <div class="compact-kicker-row">
            <span class="eyebrow">${escapeHtml(title || model.integrationName || "Australian Fire Watch")}</span>
          </div>
          <div class="compact-title-row">
            <span class="hero-icon">${icon(
              hero.hasOfficialWarning || model.feed.stale ? "warning" : "fire",
            )}</span>
            <div>
              <h2 id="compact-status-heading">${escapeHtml(hero.title)}</h2>
              <p>${escapeHtml(hero.action)}</p>
            </div>
          </div>
          <span class="compact-freshness" title="${escapeHtml(
              formatAbsolute(model.feed.lastSuccessfulUpdate),
            )}">${freshness}</span>
        </header>

        ${renderFacts(model)}

        ${priority}
        ${renderDelivery(model)}
        ${showMap ? renderCompactMap(model) : ""}
        ${renderCameraNetwork(model)}
        ${
          feedMessage
            ? `<p class="compact-feed-message">${escapeHtml(feedMessage)}</p>`
            : ""
        }
        <nav class="compact-actions" aria-label="Fire Watch links">
          <a class="button-link primary" href="/australian-fire-watch">Open command centre</a>
          <a class="button-link" href="${escapeHtml(
            model.feed.officialUrl,
          )}" target="_blank" rel="noopener noreferrer">Official source ${icon(
            "external",
          )}</a>
        </nav>
        <p class="compact-disclaimer">Keep official emergency alerts enabled.</p>
        <footer class="compact-source-footer">
        <p class="compact-attribution"><a href="${escapeHtml(
          model.feed.officialUrl,
        )}" target="_blank" rel="noopener noreferrer">${escapeHtml(
          model.feed.attribution,
        )}</a></p>
        ${
          model.qldForecast ? "Source · QFD" : model.saForecast ? "Source · SA CFS" : isPresent(model.today.fbi) || isPresent(model.tomorrow.fbi) || model.fireWeatherWarnings.length > 0
            ? renderCompactBomAttribution() : ""
        }
        </footer>
      </article>
    </main>
  `;
};

const renderPriority = (model) => {
  if (!model.priorityIncident) {
    const message = model.feed.stale
      ? "The incident list may be incomplete while live updates are unavailable."
      : "No current incidents are shown in your configured radius. Conditions can change quickly.";
    return `
      <section class="surface" aria-labelledby="priority-heading">
        <div class="section-heading"><h2 id="priority-heading">Highest priority incident</h2></div>
        <div class="empty-state">${icon("radio")}<p>${escapeHtml(message)}</p></div>
      </section>
    `;
  }
  return `
    <section class="surface" aria-labelledby="priority-heading">
      <div class="section-heading"><h2 id="priority-heading">Highest priority incident</h2></div>
      ${renderIncident(model.priorityIncident, true)}
    </section>
  `;
};

const renderDangerDetails = (model) => {
  const preview = `Today ${ratingLabel(model.today.rating)} · Tomorrow ${ratingLabel(
    model.tomorrow.rating,
  )}`;
  return `
    <details class="info-drawer" id="district-forecast">
      <summary>
        ${icon("sun")}
        <span class="drawer-title"><strong>Forecast &amp; fire weather</strong><small>${escapeHtml(
          preview,
        )}</small></span>
        <span class="drawer-chevron">${icon("chevron")}</span>
      </summary>
      <div class="drawer-content">
        ${model.dangerDistrict ? '<p>' + escapeHtml(model.dangerDistrict) + (model.qldForecast ? ' · QFD' : model.saForecast ? ' · SA CFS' : '') + '</p>' : ''}
        <div class="forecast-grid">
          ${renderForecastDay("Today", model.today, model)}
          ${renderForecastDay("Tomorrow", model.tomorrow, model)}
        </div>
        ${renderFireWeatherWarnings(model.fireWeatherWarnings)}
        ${
          model.qldForecast ? "Source · QFD" : model.saForecast ? "Source · SA CFS" : isPresent(model.today.fbi) ||
          isPresent(model.tomorrow.fbi) ||
          model.fireWeatherWarnings.length > 0
            ? renderBomAttribution()
            : ""
        }
      </div>
    </details>
  `;
};

const fallbackReadiness = () => [
  { id: "plan", label: "Review your household bush fire survival plan", complete: null },
  { id: "alerts", label: "Keep official emergency alerts audible", complete: null },
  { id: "leave", label: "Know when, where, and how your household will leave", complete: null },
];

const renderReadiness = (model) => {
  const readiness = model.readiness.length ? model.readiness : fallbackReadiness();
  const completeCount = readiness.filter((item) => item.complete === true).length;
  const items = readiness
    .map((item) => {
      const stateClass = item.complete === true ? "complete" : "";
      const stateIcon = item.complete === true ? icon("check") : icon("shield");
      const label = escapeHtml(item.label);
      const control =
        item.entityId && item.entityId.startsWith("input_boolean.")
          ? `<button class="readiness-toggle touch-target" type="button" data-action="toggle-readiness" data-entity-id="${escapeHtml(
              item.entityId,
            )}" aria-pressed="${item.complete === true}">${label}</button>`
          : `<span>${label}</span>`;
      return `
        <li class="readiness-item">
          <span class="readiness-state ${stateClass}">${stateIcon}</span>
          ${control}
        </li>
      `;
    })
    .join("");
  return `
    <details class="info-drawer" id="readiness">
      <summary>
        ${icon("shield")}
        <span class="drawer-title"><strong>Household readiness</strong><small>${completeCount} of ${readiness.length} checked</small></span>
        <span class="drawer-chevron">${icon("chevron")}</span>
      </summary>
      <div class="drawer-content">
        <p class="subtle small">Use your own bush fire survival plan. This dashboard does not decide whether it is safe to stay or leave.</p>
        <ul class="readiness-list">${items}</ul>
        <div class="incident-actions">
          <a class="button-link" href="${escapeHtml(model.feed.officialUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(model.feed.sourceName)} preparation guidance ${icon(
            "external",
          )}</a>
        </div>
      </div>
    </details>
  `;
};

const renderIncidentList = (model, showAll) => {
  const limit = Math.max(1, asNumber(model.config.max_incidents) || 10);
  const shown = showAll ? model.incidents : model.incidents.slice(0, limit);
  const hiddenCount = model.incidents.length - shown.length;
  const publisherHiddenCount = Math.max(0, model.incidentCount - model.incidents.length);
  let body;
  if (!shown.length) {
    body = `<div class="empty-state"><p>${escapeHtml(
      model.feed.stale
        ? "Live incident data is unavailable or delayed. Check official sources."
        : "No current incidents are shown in your configured radius.",
    )}</p></div>`;
  } else {
    body = `<ol class="incident-list">${shown.map((item) => `<li>${renderIncident(item)}</li>`).join("")}</ol>`;
  }
  const showAllButton = hiddenCount > 0
    ? `<button class="button" type="button" data-action="show-all-incidents">Show all ${model.incidents.length} incidents</button>`
    : "";
  return `
    <section class="surface" aria-labelledby="incidents-heading" tabindex="-1" id="incident-list">
      <div class="section-heading">
        <h2 id="incidents-heading">Current incidents</h2>
        <span class="badge meta">${model.incidentCount}</span>
      </div>
      <p class="subtle small">Nearest first · distances from the monitored point.</p>
      ${publisherHiddenCount ? `<p class="subtle small">Showing the ${model.incidents.length} nearest incidents of ${model.incidentCount}; use the official source for the complete live set.</p>` : ""}
      ${body}
      ${showAllButton ? `<div class="incident-actions">${showAllButton}</div>` : ""}
    </section>
  `;
};

const renderPlannedBurns = (model) => {
  if (!model.plannedBurns.length) return "";
  const publisherHiddenCount = Math.max(
    0,
    model.plannedBurnCount - model.plannedBurns.length,
  );
  return `
    <details class="info-drawer" id="planned-activity">
      <summary>
        ${icon("calendar")}
        <span class="drawer-title"><strong>Planned activity &amp; burn-offs</strong><small>${model.plannedBurnCount} reported in range</small></span>
        <span class="drawer-chevron">${icon("chevron")}</span>
      </summary>
      <div class="drawer-content">
        <p class="subtle small">Separated from active incidents so planned activity does not obscure official warnings.</p>
        ${publisherHiddenCount ? `<p class="subtle small">Showing the ${model.plannedBurns.length} nearest planned activities of ${model.plannedBurnCount}.</p>` : ""}
        <ol class="incident-list">
          ${model.plannedBurns.map((item) => `<li>${renderIncident(item)}</li>`).join("")}
        </ol>
      </div>
    </details>
  `;
};

const renderMapFallback = (
  message = "Loading the Home Assistant incident map…",
  officialUrl = DEFAULT_RFS_URL,
) => `
  <div class="map-fallback"><div>
    <p>${escapeHtml(message)}</p>
    <a class="button-link" href="${escapeHtml(
      safeUrl(officialUrl, DEFAULT_RFS_URL),
    )}" target="_blank" rel="noopener noreferrer">Open official incident source ${icon("external")}</a>
  </div></div>
`;

const renderMapKey = (model) => `
  ${model.areaIds?.length ? `
    <div class="area-switch">
      <button type="button" class="button" data-action="toggle-areas" aria-pressed="${model.areaView}">
        ${icon("map")} ${model.areaView ? "Back to incident pins" : "View warning areas"}
      </button>
      <small class="subtle">${model.feed.stale ? "Updates delayed. Check official maps." : "Published boundaries only"}</small>
    </div>` : ""}

  <details class="map-legend"><summary>Map key ${icon("chevron")}</summary>
  <div class="map-key" aria-label="Map marker legend">
    <strong>Event</strong>
    <span><ha-icon icon="mdi:pine-tree-fire"></ha-icon>Bush / vegetation</span>
    <span><ha-icon icon="mdi:grass"></ha-icon>Grass</span>
    <span><ha-icon icon="mdi:fire-off"></ha-icon>Planned burn</span>
    <span><ha-icon icon="mdi:fire"></ha-icon>Other fire</span>
    <strong>Marker colour</strong>
    <span><i class="map-key-dot emergency"></i>Emergency</span>
    <span><i class="map-key-dot watch"></i>Watch and Act</span>
    <span><i class="map-key-dot advice"></i>Advice</span>
    <span><i class="map-key-dot planned"></i>Planned</span>
    <span><i class="map-key-dot unclassified"></i>Unclassified</span>
  </div></details>
`;

const renderCompactMap = (model) => `
  <section class="compact-map" aria-labelledby="compact-map-heading">
    <div class="compact-map-heading">
      <strong id="compact-map-heading">Incidents near home</strong>
      <span>Home Assistant map · local view</span>
    </div>
    ${renderMapKey(model)}
    <div id="incident-map" class="map-host compact-map-host" aria-label="Fire incidents near the monitored location">
      ${renderMapFallback(undefined, model.feed.officialUrl)}
    </div>
  </section>
`;

const renderMap = (model) => `
  <section class="surface" aria-labelledby="map-heading">
    <div class="section-heading"><h2 id="map-heading">Incident map</h2>${icon("map")}</div>
    <p class="subtle small">Markers show reported locations. Check official maps for current warnings.</p>
    ${model.feed.stale ? '<p class="notice error">Map updates are incomplete or delayed. Check official sources.</p>' : ""}
    ${renderMapKey(model)}
    <div id="incident-map" class="map-host" aria-label="Fire incident map">
      ${renderMapFallback(undefined, model.feed.officialUrl)}
    </div>
  </section>
`;

const renderHealth = (model, busy) => {
  const status = model.feed.stale ? "Updates delayed or unavailable"
    : model.feed.partial ? "Some sources unavailable" : "Receiving updates";
  const statusClass = model.feed.stale || model.feed.partial ? "status-stale" : "status-fresh";
  const lastUpdate = model.feed.lastSuccessfulUpdate
    ? `${formatAbsolute(model.feed.lastSuccessfulUpdate)} (${formatRelative(
        model.feed.lastSuccessfulUpdate,
      )})`
    : "Not supplied";
  const alertAssignment =
    model.alertAssignment.configured === false
      ? "Not configured"
      : model.alertAssignment.count > 0
        ? `${model.alertAssignment.count} notification channel${
            model.alertAssignment.count === 1 ? "" : "s"
          }`
        : model.alertAssignment.configured === true
          ? "Configured"
          : "Status not supplied";
  return `
    <details class="info-drawer" id="source-health">
      <summary>
        ${icon("radio")}
        <span class="drawer-title"><strong>Sources, alerts &amp; data health</strong><small>${escapeHtml(
          status,
        )} · ${escapeHtml(alertAssignment)}</small></span>
        <span class="drawer-chevron">${icon("chevron")}</span>
      </summary>
      <div class="drawer-content">
        <div class="health-grid">
        <div class="health-item"><span>Feed status</span><strong class="${statusClass}">${escapeHtml(
          status,
        )}</strong></div>
        <div class="health-item"><span>Last successful update</span><strong>${escapeHtml(
          lastUpdate,
        )}</strong></div>
        <div class="health-item"><span>Incident source</span><strong>${escapeHtml(
          model.feed.sourceName,
        )}</strong></div>
        <div class="health-item"><span>Assigned alert delivery</span><strong>${escapeHtml(
          alertAssignment,
        )}</strong></div>
        </div>
        ${model.feed.message ? `<p class="notice ${model.feed.stale ? "error" : ""}">${escapeHtml(model.feed.message)}</p>` : ""}
        ${model.feed.sourceIssues.length ? '<p class="notice error">Check feeds &middot; ' + escapeHtml(model.feed.sourceIssues.join(", ")) + '</p>' : ""}
        <div class="official-links">
          ${(
            model.feed.officialSources.length
              ? model.feed.officialSources
              : [{ sourceName: model.feed.sourceName, officialUrl: model.feed.officialUrl }]
          )
            .map(
              (source) => `<a class="button-link" href="${escapeHtml(
                source.officialUrl,
              )}" target="_blank" rel="noopener noreferrer">Open ${escapeHtml(
                source.sourceName,
              )} ${icon("external")}</a>`,
            )
            .join("")}
          ${model.jurisdictions.includes("SA") ? '<a class="button-link" href="https://www.cfs.sa.gov.au/warnings-restrictions/restrictions/total-fire-bans-ratings/" target="_blank" rel="noopener noreferrer">SA fire bans and ratings</a>' : ""}
          ${model.jurisdictions.includes("NSW") ? `<a class="button-link" href="${DEFAULT_RATINGS_URL}" target="_blank" rel="noopener noreferrer">Fire danger ratings ${icon("external")}</a><a class="button-link" href="${DEFAULT_BOM_URL}" target="_blank" rel="noopener noreferrer">BOM NSW warnings ${icon("external")}</a>` : ""}
        </div>
        <p class="source-attribution">${(
          model.feed.officialSources.length
            ? model.feed.officialSources
            : [{ attribution: model.feed.attribution, officialUrl: model.feed.officialUrl }]
        )
          .map(
            (source) => `<a href="${escapeHtml(
              source.officialUrl,
            )}" target="_blank" rel="noopener noreferrer">${escapeHtml(
              source.attribution,
            )}</a>`,
          )
          .join(" · ")}</p>
        <details>
          <summary>Test assigned alert delivery</summary>
          <p class="subtle small">These buttons send a real, non-critical test to assigned recipients.</p>
          <div class="test-controls">
            <a class="button-link" href="/config/integrations/integration/australian_fire_watch">Manage alert assignment</a>
            <button class="button" type="button" data-action="test-alert" data-level="advice" ${busy ? "disabled" : ""}>Test Advice</button>
            <button class="button" type="button" data-action="test-alert" data-level="watch_and_act" ${busy ? "disabled" : ""}>Test Watch and Act</button>
            <button class="button" type="button" data-action="test-alert" data-level="emergency_warning" ${busy ? "disabled" : ""}>Test Emergency Warning</button>
          </div>
        </details>
        <p class="disclaimer"><strong>Supplementary information only.</strong> Do not rely on Home Assistant as your only warning channel. Follow ${escapeHtml(model.feed.sourceName)}, your official emergency app, emergency services, and local radio. Warnings may not precede a fast-moving fire. In an emergency, call Triple Zero (000).</p>
        <p class="support-link">Like Australian Fire Watch? <a href="https://buymeacoffee.com/hallyaus" target="_blank" rel="noopener noreferrer">Buy me a coffee</a>.</p>
      </div>
    </details>
  `;
};

const DISPLAY_MODES = new Set(["full", "compact", "map_only", "warnings_only", "custom"]);

const resolveDisplayOptions = (config = {}) => {
  const requested = String(config.display_mode || "").trim().toLowerCase();
  const mode = DISPLAY_MODES.has(requested)
    ? requested
    : asBoolean(config.compact) === true
      ? "compact"
      : "full";
  const full = {
    mode,
    compact: false,
    showSummary: true,
    showMap: config.show_map !== false,
    showIncidents: true,
    showDanger: true,
    showReadiness: config.show_readiness !== false,
    showPlanned: true,
    showCameras: true,
    showHealth: true,
  };
  if (mode === "compact") {
    return { ...full, compact: true, showMap: config.show_map === true };
  }
  if (mode === "map_only") {
    return {
      ...full,
      showSummary: false,
      showMap: true,
      showIncidents: false,
      showDanger: false,
      showReadiness: false,
      showPlanned: false,
      showCameras: false,
      showHealth: false,
    };
  }
  if (mode === "warnings_only") {
    return {
      ...full,
      showMap: false,
      showDanger: false,
      showReadiness: false,
      showPlanned: false,
      showCameras: false,
    };
  }
  if (mode === "custom") {
    return {
      ...full,
      showSummary: config.show_summary !== false,
      showIncidents: config.show_incidents !== false,
      showDanger: config.show_danger !== false,
      showPlanned: config.show_planned !== false,
      showCameras: config.show_cameras !== false,
      showHealth: config.show_health !== false,
    };
  }
  return full;
};

class AustralianFireWatchBase extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._hass = null;
    this._config = {};
    this._panel = null;
    this._signature = null;
    this._incidentMap = null;
    this._renderToken = 0;
    this._showAllIncidents = false;
    this._busy = false;
    this._notice = null;
    this._minuteTimer = null;
    this.shadowRoot.addEventListener("click", (event) => this._handleClick(event));
  }

  connectedCallback() {
    if (!this._minuteTimer) {
      this._minuteTimer = window.setInterval(() => this._render(true), 300_000);
    }
    this._render(true);
  }

  disconnectedCallback() {
    if (this._minuteTimer) window.clearInterval(this._minuteTimer);
    this._minuteTimer = null;
    this._destroyIncidentMap();
  }

  set hass(value) {
    this._hass = value;
    const model = normalizeModel(value, this._config);
    const readinessStates = model.readiness?.map((item) => [item.entityId, item.state]);
    let signature;
    try {
      signature = JSON.stringify({
        entity: model.entityId,
        state: model.summary?.state,
        updated: model.summary?.last_updated,
        stale: model.feed?.stale,
        extraMarkers: model.extraMarkers,
        areaIds: model.areaIds,
        attributes: model.summary?.attributes,
        readinessStates,
        config: this._config,
        notice: this._notice,
        busy: this._busy,
        showAll: this._showAllIncidents,
        refreshBucket: Math.floor(Date.now() / 300_000),
      });
    } catch (_error) {
      signature = `${Date.now()}`;
    }
    if (signature === this._signature) {
      if (this._incidentMap) this._incidentMap.hass = value;
      return;
    }
    this._signature = signature;
    this._render(false, model);
  }

  get hass() {
    return this._hass;
  }

  set panel(value) {
    this._panel = value;
    this._config = { ...(value?.config || {}) };
    this._signature = null;
    this._render(true);
  }

  get panel() {
    return this._panel;
  }

  set narrow(_value) {
    // Layout is driven by container width; property retained for the panel API.
  }

  set route(_value) {
    // The panel currently has one route; property retained for the panel API.
  }

  setConfig(config) {
    if (!config || typeof config !== "object") {
      throw new Error("Australian Fire Watch card configuration must be an object.");
    }
    this._config = { ...config };
    this._signature = null;
    this._render(true);
  }

  getCardSize() {
    const display = resolveDisplayOptions(this._config);
    if (display.compact) {
      return display.showMap ? 8 : 4;
    }
    if (display.mode === "map_only") return 8;
    return 12;
  }

  _render(force = false, suppliedModel = null) {
    if (!this.isConnected && !force) return;
    const model = suppliedModel || normalizeModel(this._hass, this._config);
    model.areaView = Boolean(model.areaIds?.length && model.entryId && this._areasFor === model.entryId);
    model.deliveryOpen = this.shadowRoot.querySelector(".delivery")?.open;
    const opened = Array.from(this.shadowRoot.querySelectorAll(".info-drawer[open]"), item => item.id);
    const restoreDetails = () => {
      for (const id of opened) {
        const drawer = id && this.shadowRoot.getElementById(id);
        if (drawer) drawer.open = true;
      }
    };
    const display = resolveDisplayOptions(this._config);
    const compact = display.compact;
    const token = ++this._renderToken;
    this._destroyIncidentMap();

    if (!model.configured) {
      if (compact) {
        const setupMessage = model.connected
          ? "No Australian Fire Watch summary entity is available yet. Finish configuring the integration, then reload this page."
          : "Connecting to Home Assistant…";
        this.shadowRoot.innerHTML = `
          <style>${STYLES}</style>
          <main class="compact-shell">
            <section class="compact-card compact-setup" aria-labelledby="setup-heading">
              <span class="eyebrow">Australian Fire Watch</span>
              <h1 id="setup-heading">Finish integration setup</h1>
              <p>${escapeHtml(setupMessage)}</p>
              <a class="button-link primary" href="/config/integrations/integration/australian_fire_watch">Open integration settings</a>
              <p class="compact-disclaimer"><strong>Missing dashboard data does not mean conditions are safe.</strong></p>
            </section>
          </main>
        `;
        return;
      }
      this.shadowRoot.innerHTML = `
        <style>${STYLES}</style>
        <main class="app-shell">
          <section class="surface setup" aria-labelledby="setup-heading">
            ${icon("fire")}
            <span class="eyebrow">Australian Fire Watch</span>
            <h1 id="setup-heading">Finish integration setup</h1>
            <p>${
              model.connected
                ? "No Australian Fire Watch summary entity is available yet. Add or finish configuring the integration, then reload this page."
                : "Connecting to Home Assistant…"
            }</p>
            <p class="subtle">If you have multiple monitored locations, set the card’s <code class="setup-code">entity: sensor.australian_fire_watch_…</code> option.</p>
            <a class="button-link primary" href="/config/integrations/integration/australian_fire_watch">Configure Australian Fire Watch</a>
            <p class="disclaimer"><strong>Do not treat missing dashboard data as safe.</strong> Continue to use your state or territory’s official warnings and emergency app.</p>
          </section>
        </main>
      `;
      return;
    }

    if (compact) {
      this.shadowRoot.innerHTML = `
        <style>${STYLES}</style>
        ${renderCompact(model, this._config.title, display.showMap)}
      `;
      if (display.showMap) this._mountIncidentMap(model, token);
      return;
    }

    const notice = this._notice
      ? `<div class="notice ${this._notice.error ? "error" : ""}" role="status" aria-live="polite">${escapeHtml(
          this._notice.message,
        )}</div>`
      : `<div class="visually-hidden" aria-live="polite"></div>`;

    this.shadowRoot.innerHTML = `
      <style>${STYLES}</style>
      <main class="app-shell">
        <h1 class="visually-hidden">${escapeHtml(
          this._config.title || "Australian Fire Watch command centre",
        )}</h1>
        ${renderCommandNav(model, this._config.title, display.showHealth)}
        ${notice}
        ${display.showSummary ? renderCommandBrief(model, this._busy, display) : ""}
          ${display.showHealth ? renderDelivery(model) : ""}
        ${display.showMap || display.showIncidents ? `<div class="operations-grid">
          ${display.showMap ? renderMap(model) : ""}
          ${display.showIncidents ? renderIncidentList(model, this._showAllIncidents) : ""}
        </div>` : ""}
        ${display.showDanger || display.showReadiness || display.showPlanned || display.showCameras || display.showHealth ? `<section class="surface detail-hub" aria-label="More fire information and settings">
          ${display.showDanger ? renderDangerDetails(model) : ""}
          ${display.showReadiness ? renderReadiness(model) : ""}
          ${display.showPlanned ? renderPlannedBurns(model) : ""}
          ${display.showCameras ? renderCameraNetwork(model) : ""}
          ${display.showHealth ? renderHealth(model, this._busy) : ""}
        </section>` : ""}
      </main>
    `;

    restoreDetails();
    if (display.showMap) this._mountIncidentMap(model, token);
  }

  _destroyIncidentMap() {
    this._areaResize?.disconnect();
    this._areaMap?.remove();
    window.clearTimeout?.(this._expiryTimer);
    this._areaResize = this._areaMap = this._expiryTimer = null;
    this._incidentMap = null;
  }

  _showMapFailure(host, model) {
    this._destroyIncidentMap();
    if (!host?.isConnected) return;
    host.innerHTML = renderMapFallback(
      "The Home Assistant map is unavailable on this device. Incident status and distance remain available above.",
      model.feed.officialUrl,
    );
  }

  async _mountWarningAreas(host, model, token) {
    const current = () => token === this._renderToken && host.isConnected;
    const base = "/api/australian_fire_watch/frontend/leaflet-1.9.4";
    const css = document.createElement("link");
    css.rel = "stylesheet";
    css.href = base + ".css";
    const styled = new Promise((resolve, reject) => {
      css.onload = resolve;
      css.onerror = reject;
    });
    this.shadowRoot.append(css);
    try {
      const [L, rows] = await Promise.all([
        import(base + ".js"),
        this._hass.callWS({ type: DOMAIN + "/warning_areas", entry_id: model.entryId }),
        styled,
      ]);
      if (!current()) return;
      const active = rows.filter(row => model.areaIds.includes(row.entity_id) &&
        (!row.expires || Date.parse(row.expires) > Date.now()));
      if (!active.length) throw new Error("No current boundaries");
      const canvas = document.createElement("div");
      canvas.className = "area-canvas";
      canvas.setAttribute("aria-label", "Publisher warning boundaries");
      const list = document.createElement("div");
      list.className = "area-list";
      const note = document.createElement("small");
      note.textContent = "Only incidents with a published boundary are shown. Select a warning to zoom.";
      const source = document.createElement("a");
      source.textContent = "Check official map";
      source.href = safeUrl(model.feed.officialUrl, DEFAULT_RFS_URL);
      source.target = "_blank";
      source.rel = "noopener noreferrer";
      list.append(note, source);
      host.replaceChildren(canvas, list);
      const map = this._areaMap = L.map(canvas, { scrollWheelZoom:false, maxZoom:18 });
      map.attributionControl.setPrefix(false);
      const bounds = L.latLngBounds([]);
      for (const row of active) {
        const color = mapMarkerColor(row);
        const layer = L.polygon(row.areas, { color, weight:3, fillOpacity:0.25, smoothFactor:0 });
        const title = row.warning + " · " + row.title;
        const label = document.createElement("span");
        label.textContent = title;
        layer.bindTooltip(label).addTo(map);
        bounds.extend(layer.getBounds());
        if (row.point?.every(Number.isFinite)) {
          L.circleMarker(row.point, { color:"#202931", weight:2, fillColor:color,
            fillOpacity:1, radius:6 }).bindTooltip(label.cloneNode(true)).addTo(map);
        }
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = title;
        button.style.setProperty("--level", color);
        button.setAttribute("aria-pressed", "false");
        button.onclick = () => {
          const reset = button.getAttribute("aria-pressed") === "true";
          for (const item of list.querySelectorAll("button")) item.setAttribute("aria-pressed","false");
          button.setAttribute("aria-pressed", String(!reset));
          map.fitBounds(reset ? bounds : layer.getBounds(), { padding:[22,22], maxZoom:15 });
        };
        list.append(button);
      }
      map.fitBounds(bounds, { padding:[22,22], maxZoom:15 });
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
        maxZoom:18,
      }).on("tileerror", () => {
        note.textContent = "Background map incomplete. Check the official map for location details.";
      }).addTo(map);
      this._areaResize = new ResizeObserver(() => { if (current()) map.invalidateSize(); });
      this._areaResize.observe(canvas);
      const until = Math.min(...active.filter(r => r.expires).map(r => Date.parse(r.expires)));
      if (Number.isFinite(until)) {
        this._expiryTimer = window.setTimeout(() => {
          if (current()) this._render(true);
        }, Math.max(0, Math.min(300000, until - Date.now())));
      }
    } catch {
      if (!current()) return;
      this._destroyIncidentMap();
      host.innerHTML = renderMapFallback(
        "Warning boundaries unavailable. Check the official map for current warnings.",
        model.feed.officialUrl);
    }
  }

  async _mountIncidentMap(model, token) {
    const host = this.shadowRoot.getElementById("incident-map");
    if (!host) return;
    try {
      if (model.areaView) {
        await this._mountWarningAreas(host, model, token);
        return;
      }
      if (typeof window.loadCardHelpers !== "function") {
        throw new Error("Home Assistant card helpers are unavailable");
      }
      const helpers = await window.loadCardHelpers();
      if (token !== this._renderToken || !host.isConnected) return;
      const entities = [];
      if (model.zoneEntityId) {
        entities.push({ entity: model.zoneEntityId, focus: true });
      }
      const seenIncidentIds = new Set();
      for (const incident of [
        model.priorityIncident,
        ...model.incidents,
        ...model.plannedBurns,
        ...model.extraMarkers,
      ]) {
        if (!incident?.entityId || seenIncidentIds.has(incident.entityId)) continue;
        seenIncidentIds.add(incident.entityId);
        entities.push({
          entity: incident.entityId,
          focus: false,
          label_mode: "icon",
          color: mapMarkerColor(incident),
        });
      }
      const mapCard = helpers.createCardElement({
        type: "map",
        entities,
        default_zoom: MAP_DEFAULT_ZOOM,
        aspect_ratio:
          asBoolean(this._config.compact) === true ? "16:9" : "4:3",
        auto_fit: false,
        fit_zones: false,
        hours_to_show: 0,
        cluster: true,
      });
      mapCard.hass = this._hass;
      host.replaceChildren(mapCard);
      this._incidentMap = mapCard;
    } catch (_error) {
      if (token !== this._renderToken) return;
      console.warn("Australian Fire Watch native map unavailable", _error);
      this._showMapFailure(host, model);
    }
  }

  async _handleClick(event) {
    const target = event.target.closest?.("[data-action]");
    if (!target || !this.shadowRoot.contains(target)) return;
    const action = target.dataset.action;

    const destination = {
      "open-forecast": "district-forecast", "open-incidents": "incident-list",
      "open-notifications": "delivery-settings", "open-weather": "district-forecast",
      "open-tomorrow": "district-forecast",
    }[action];
    if (destination) {
      const panel = this.shadowRoot.getElementById(destination);
      if (!panel) return;
      if (panel.tagName === "DETAILS") panel.open = true;
      const detail = action === "open-weather" ? panel.querySelector(".weather-warning-list")
        : action === "open-tomorrow" ? panel.querySelector(".forecast-card:last-child") : null;
      (detail || panel.querySelector(":scope > summary") || panel).focus({ preventScroll: true });
      (detail || panel).scrollIntoView({ block: "start" });
      return;
    }

    if (action === "toggle-areas") {
      const model = normalizeModel(this._hass, this._config);
      this._areasFor = this._areasFor === model.entryId ? null : model.entryId;
      this._render(true, model);
      this.shadowRoot.querySelector('[data-action="toggle-areas"]')?.focus({ preventScroll:true });
      return;
    }

    if (action === "show-all-incidents") {
      this._showAllIncidents = true;
      this._signature = null;
      this._render(true);
      return;
    }

    if (action === "more-info") {
      this.dispatchEvent(
        new CustomEvent("hass-more-info", {
          bubbles: true,
          composed: true,
          detail: { entityId: target.dataset.entityId },
        }),
      );
      return;
    }

    if (action === "toggle-readiness") {
      const entityId = target.dataset.entityId;
      if (entityId?.startsWith("input_boolean.")) {
        await this._callService(
          "input_boolean",
          "toggle",
          { entity_id: entityId },
          "Readiness item updated.",
        );
      }
      return;
    }

    const model = normalizeModel(this._hass, this._config);
    const incidentId = target.dataset.incidentId;
    if (action === "acknowledge") {
      await this._callIntegrationService(
        "acknowledge",
        { incident_id: incidentId },
        "Alert acknowledged. Escalations will still notify you.",
        model,
      );
      return;
    }

    if (action === "snooze") {
      const duration = asNumber(this.shadowRoot.getElementById("snooze-duration")?.value);
      if (!duration) return;
      await this._callIntegrationService(
        "snooze",
        { incident_id: incidentId, duration_minutes: duration },
        `Reminders snoozed for ${duration} minutes. Any escalation will override the snooze.`,
        model,
      );
      return;
    }

    if (action === "test-alert") {
      const level = target.dataset.level;
      const label = warningLabel(level);
      if (!window.confirm(`Send a clearly labelled test ${label} notification?`)) return;
      await this._callIntegrationService(
        "test_alert",
        { level },
        `Test ${label} event sent to your assigned alert automation.`,
        model,
      );
    }
  }

  async _callIntegrationService(service, data, successMessage, model) {
    const serviceData = { ...data };
    if (model.entryId) serviceData.entry_id = model.entryId;
    await this._callService(DOMAIN, service, serviceData, successMessage);
  }

  async _callService(domain, service, data, successMessage) {
    if (!this._hass?.callService || this._busy) return;
    this._busy = true;
    this._notice = { message: "Sending request…", error: false };
    this._signature = null;
    this._render(true);
    try {
      await this._hass.callService(domain, service, data);
      this._notice = { message: successMessage, error: false };
    } catch (error) {
      this._notice = {
        message: `Request failed: ${error?.message || "Home Assistant did not accept the service call."}`,
        error: true,
      };
    } finally {
      this._busy = false;
      this._signature = null;
      this._render(true);
    }
  }
}

class AustralianFireWatchPanel extends AustralianFireWatchBase {}

class AustralianFireWatchCard extends AustralianFireWatchBase {
  static getConfigElement() {
    return document.createElement("australian-fire-watch-card-editor");
  }

  static getStubConfig(hass) {
    const entity = entityIdForState(hass, discoverSummaryEntity(hass));
    return entity ? { entity } : {};
  }
}

class AustralianFireWatchCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
  }

  setConfig(config) {
    this._config = { ...(config || {}) };
    this._render();
  }

  set hass(value) {
    this._hass = value;
    this._render();
  }

  _render() {
    const candidates = this._hass
      ? Object.entries(this._hass.states)
          .filter(([entityId, state]) =>
            entityId.startsWith("sensor.") &&
            (state.attributes?.integration === DOMAIN || entityId.includes("australian_fire_watch")),
          )
          .map(([entityId, state]) => [
            entityId,
            state.attributes?.friendly_name || entityId,
          ])
      : [];
    const display = resolveDisplayOptions(this._config);
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; padding: 12px 0; color: var(--primary-text-color); font: 16px/1.4 system-ui, sans-serif; }
        label { display: grid; gap: 5px; margin-bottom: 12px; font-weight: 700; }
        input, select { min-height: 44px; padding: 8px 10px; border: 1px solid var(--divider-color); border-radius: 8px; background: var(--card-background-color); color: var(--primary-text-color); font: inherit; }
        .check { display: flex; align-items: center; gap: 9px; min-height: 44px; }
        .check input { width: 22px; min-height: 22px; }
        fieldset { margin: 0; padding: 12px; border: 1px solid var(--divider-color); border-radius: 10px; }
        legend { padding: 0 5px; font-weight: 700; }
        .help { margin: -4px 0 12px; color: var(--secondary-text-color); font-size: .9rem; }
        [hidden] { display: none !important; }
        p { color: var(--secondary-text-color); }
      </style>
      <p>Select the summary entity created for the monitored location.</p>
      <label>Summary entity
        <select id="entity">
          <option value="">Auto-discover</option>
          ${candidates
            .map(
              ([entityId, name]) =>
                `<option value="${escapeHtml(entityId)}" ${this._config.entity === entityId ? "selected" : ""}>${escapeHtml(
                  name,
                )} (${escapeHtml(entityId)})</option>`,
            )
            .join("")}
        </select>
      </label>
      <label>Dashboard title
        <input id="title" type="text" value="${escapeHtml(
          this._config.title || "Australian Fire Watch",
        )}" />
      </label>
      <label>Display preset
        <select id="display-mode">
          <option value="full" ${display.mode === "full" ? "selected" : ""}>Full command centre</option>
          <option value="compact" ${display.mode === "compact" ? "selected" : ""}>Compact Home card</option>
          <option value="map_only" ${display.mode === "map_only" ? "selected" : ""}>Map only</option>
          <option value="warnings_only" ${display.mode === "warnings_only" ? "selected" : ""}>Warnings only</option>
          <option value="custom" ${display.mode === "custom" ? "selected" : ""}>Custom sections</option>
        </select>
      </label>
      <p class="help">Presets keep setup simple. Choose Custom sections only when you need individual controls.</p>
      <fieldset ${display.mode === "custom" ? "" : "hidden"}>
        <legend>Custom sections</legend>
        <label class="check"><input id="show-summary" type="checkbox" ${display.showSummary ? "checked" : ""} /> Status summary and priority incident</label>
        <label class="check"><input id="show-map" type="checkbox" ${display.showMap ? "checked" : ""} /> Incident map</label>
        <label class="check"><input id="show-incidents" type="checkbox" ${display.showIncidents ? "checked" : ""} /> Current incidents</label>
        <label class="check"><input id="show-danger" type="checkbox" ${display.showDanger ? "checked" : ""} /> Fire conditions and weather</label>
        <label class="check"><input id="show-readiness" type="checkbox" ${display.showReadiness ? "checked" : ""} /> Household readiness</label>
        <label class="check"><input id="show-planned" type="checkbox" ${display.showPlanned ? "checked" : ""} /> Planned activity</label>
        <label class="check"><input id="show-cameras" type="checkbox" ${display.showCameras ? "checked" : ""} /> Watchtowers cameras</label>
        <label class="check"><input id="show-health" type="checkbox" ${display.showHealth ? "checked" : ""} /> Sources, alerts and data health</label>
      </fieldset>
    `;
    this.shadowRoot.querySelectorAll("input, select").forEach((element) => {
      element.addEventListener("change", () => this._changed());
    });
  }

  _changed() {
    const entity = this.shadowRoot.getElementById("entity")?.value;
    const title = this.shadowRoot.getElementById("title")?.value;
    const displayMode = this.shadowRoot.getElementById("display-mode")?.value || "full";
    const config = {
      ...this._config,
      ...(entity ? { entity } : {}),
      title: title || "Australian Fire Watch",
      display_mode: displayMode,
      compact: displayMode === "compact",
      show_summary: this.shadowRoot.getElementById("show-summary")?.checked !== false,
      show_map: this.shadowRoot.getElementById("show-map")?.checked !== false,
      show_incidents: this.shadowRoot.getElementById("show-incidents")?.checked !== false,
      show_danger: this.shadowRoot.getElementById("show-danger")?.checked !== false,
      show_readiness:
        this.shadowRoot.getElementById("show-readiness")?.checked !== false,
      show_planned: this.shadowRoot.getElementById("show-planned")?.checked !== false,
      show_cameras: this.shadowRoot.getElementById("show-cameras")?.checked !== false,
      show_health: this.shadowRoot.getElementById("show-health")?.checked !== false,
    };
    if (!entity) delete config.entity;
    this._config = config;
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        bubbles: true,
        composed: true,
        detail: { config },
      }),
    );
    this._render();
  }
}

class AustralianFireWatchDashboardStrategy extends HTMLElement {
  static noEditor = true;

  static getCreateSuggestions(_hass) {
    return {
      title: "Australian Fire Watch",
      icon: "mdi:fire-alert",
    };
  }

  static async generate(config, hass) {
    const entity = firstPresent(
      config.entity,
      entityIdForState(hass, discoverSummaryEntity(hass)),
    );
    const cardConfig = {
      type: "custom:australian-fire-watch-card",
      ...(entity ? { entity } : {}),
      title: firstPresent(config.card_title, "Australian Fire Watch"),
      display_mode: firstPresent(config.display_mode, "full"),
      show_map: config.show_map !== false,
      show_readiness: config.show_readiness !== false,
      ...(config.zone_entity ? { zone_entity: config.zone_entity } : {}),
      ...(config.geo_location_source
        ? { geo_location_source: config.geo_location_source }
        : {}),
      ...(config.readiness_entities
        ? { readiness_entities: config.readiness_entities }
        : {}),
    };
    return {
      title: firstPresent(config.title, "Australian Fire Watch"),
      views: [
        {
          title: "Fire Watch",
          path: "fire-watch",
          icon: "mdi:fire-alert",
          type: "panel",
          cards: [cardConfig],
        },
      ],
    };
  }
}

const elementTagName = (element) =>
  String(element?.localName || element?.tagName || "").toLowerCase();

const composedElements = (root) => {
  const elements = [];
  const visited = new Set();
  const pending = [root];
  for (let index = 0; index < pending.length; index += 1) {
    const current = pending[index];
    if (!current || visited.has(current)) continue;
    visited.add(current);
    if (elementTagName(current)) elements.push(current);
    if (current.shadowRoot) pending.push(current.shadowRoot);
    if (current.children) pending.push(...Array.from(current.children));
  }
  return elements;
};

const isMissingFireWatchElementError = (element) => {
  if (elementTagName(element) !== "hui-error-card") return false;
  const config = element._config || element.config || {};
  const rawMessage = config.message ?? config.error ?? element.message;
  const message = rawMessage instanceof Error ? rawMessage.message : rawMessage;
  return /^custom element (?:doesn't exist|not found): australian-fire-watch-card\.?$/i.test(
    String(message || "").trim(),
  );
};

const dispatchFireWatchRebuild = (element) => {
  if (!element || typeof element.dispatchEvent !== "function") return false;
  try {
    element.dispatchEvent(
      new CustomEvent("ll-rebuild", { bubbles: true, composed: true }),
    );
    return true;
  } catch (error) {
    console.warn("Australian Fire Watch could not request a Lovelace card rebuild", error);
    return false;
  }
};

const reloadFireWatchWrapper = (wrapper) => {
  if (!wrapper || typeof wrapper.load !== "function") return false;
  try {
    // hui-card.load() recreates its current child from the saved config. This
    // does not depend on a detached hui-error-card bubbling ll-rebuild.
    wrapper.load();
    return true;
  } catch (error) {
    console.warn("Australian Fire Watch could not reload a Lovelace card", error);
    return false;
  }
};

const recoverFailedFireWatchCards = (root = document) => {
  if (!customElements.get(FIRE_WATCH_CARD_TAG)) return 0;
  const elements = composedElements(root);
  let recovered = 0;
  const requestRebuild = (element, rebuild = dispatchFireWatchRebuild) => {
    if (!element || element.isConnected === false) return false;
    const lastAttempt = fireWatchRecoveryAttempts.get(element);
    const now = Date.now();
    if (lastAttempt !== undefined && now - lastAttempt < 1000) return false;
    // Rate-limit a stuck wrapper, but allow retry if its listener was not ready.
    fireWatchRecoveryAttempts.set(element, now);
    if (rebuild(element)) return true;
    fireWatchRecoveryAttempts.delete(element);
    return false;
  };
  const handledErrors = new Set();
  for (const wrapper of elements) {
    if (elementTagName(wrapper) !== "hui-card") continue;
    const config = wrapper.config || wrapper._config || {};
    const errorElement = wrapper._element;
    if (
      config.type !== FIRE_WATCH_CARD_TYPE ||
      !isMissingFireWatchElementError(errorElement) ||
      wrapper.isConnected === false
    ) {
      continue;
    }
    // HA can detach hui-error-card before this bundle finishes loading. Ask
    // the still-connected hui-card wrapper to recreate its configured child.
    handledErrors.add(errorElement);
    if (
      requestRebuild(wrapper, () =>
        reloadFireWatchWrapper(wrapper) ||
        (errorElement.isConnected !== false &&
          dispatchFireWatchRebuild(errorElement)),
      )
    ) {
      recovered += 1;
    }
  }
  for (const errorElement of elements) {
    if (
      handledErrors.has(errorElement) ||
      !isMissingFireWatchElementError(errorElement) ||
      errorElement.isConnected === false
    ) {
      continue;
    }
    if (requestRebuild(errorElement)) {
      recovered += 1;
    }
  }
  return recovered;
};

const scheduleFireWatchCardRecovery = () => {
  if (window[FIRE_WATCH_RECOVERY_FLAG]) return;
  window[FIRE_WATCH_RECOVERY_FLAG] = true;
  let scheduled = false;
  const schedule = () => {
    if (scheduled || document.visibilityState === "hidden") return;
    scheduled = true;
    for (const delay of FIRE_WATCH_RECOVERY_DELAYS) {
      window.setTimeout(() => {
        if (document.visibilityState !== "hidden") recoverFailedFireWatchCards();
        if (delay === FIRE_WATCH_RECOVERY_DELAYS.at(-1)) scheduled = false;
      }, delay);
    }
  };
  // Mobile sessions can return to Home long after the initial recovery window.
  for (const event of ["location-changed", "pageshow", "online", "connection-status"]) {
    window.addEventListener(event, schedule);
  }
  document.addEventListener("visibilitychange", schedule);
  // An always-on display can create the Lovelace error card after the initial
  // four-second recovery window and without a navigation/visibility event.
  window.setInterval(() => {
    if (document.visibilityState !== "hidden") recoverFailedFireWatchCards();
  }, FIRE_WATCH_RECOVERY_INTERVAL_MS);
  schedule();
};

const defineElement = (name, constructor) => {
  if (!customElements.get(name)) customElements.define(name, constructor);
};

defineElement("australian-fire-watch-panel", AustralianFireWatchPanel);
defineElement(FIRE_WATCH_CARD_TAG, AustralianFireWatchCard);
scheduleFireWatchCardRecovery();
defineElement("australian-fire-watch-card-editor", AustralianFireWatchCardEditor);
defineElement("ll-strategy-dashboard-australian-fire-watch", AustralianFireWatchDashboardStrategy);

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === "australian-fire-watch-card")) {
  window.customCards.push({
    type: "australian-fire-watch-card",
    name: "Australian Fire Watch",
    description:
      "Mobile-first Australian fire incident, readiness, and alert dashboard.",
    preview: true,
    documentationURL: "https://github.com/hallyaus/australian-fire-watch",
  });
}

window.customStrategies = window.customStrategies || [];
if (!window.customStrategies.some((strategy) => strategy.type === "australian-fire-watch")) {
  window.customStrategies.push({
    type: "australian-fire-watch",
    strategyType: "dashboard",
    name: "Australian Fire Watch",
    description:
      "A severity-first dashboard for official Australian fire incidents and assigned alerts.",
    documentationURL: "https://github.com/hallyaus/australian-fire-watch",
  });
}

console.info(
  "%c AUSTRALIAN FIRE WATCH %c frontend loaded",
  "background:#b91c1c;color:white;font-weight:800;padding:3px 6px;border-radius:4px 0 0 4px",
  "background:#17212b;color:white;padding:3px 6px;border-radius:0 4px 4px 0",
);
