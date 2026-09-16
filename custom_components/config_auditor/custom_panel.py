"""H.A.C.A Custom Panel and Lovelace Card Registration.

Panel: sidebar entry "H.A.C.A" → loads haca-panel.js
Cards: auto-registered as Lovelace resources so they appear in the card picker

Card registration follows the official HA pattern:
  - manifest.json declares dependencies: ["frontend", "http"]
  - Static path registered for /haca-cards/ serving JS files
  - Lovelace resources created via lovelace.resources.async_create_item
  - Registration happens via async_register_cards() called from async_setup
  - The resource collection is loaded explicitly so registration never has to
    wait for a browser to open a dashboard first

Reference: https://community.home-assistant.io/t/974909
"""
from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from homeassistant.components.http import StaticPathConfig
from homeassistant.components import frontend
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_call_later

from .const import DOMAIN, VERSION
from .report_view import REPORT_URL_PREFIX, HacaReportView

_LOGGER = logging.getLogger(__name__)

# ── Keys in hass.data to track registration state ──────────────────────────
_STATIC_PATHS_KEY = f"{DOMAIN}_static_paths_registered"
_CARDS_PATH_KEY = f"{DOMAIN}_cards_path_registered"
_CARDS_REGISTERED_KEY = f"{DOMAIN}_cards_registered"

# ── Panel bundle ───────────────────────────────────────────────────────────
# www/build.sh emits one bundle, named after the hash of its own contents, and
# www/haca-panel.hash records that hash. This matches the name so a bundle can
# still be found when the hash file is missing or stale.
_BUNDLE_NAME_RE = re.compile(r"haca-panel\.([0-9a-f]{8})\.js")

# ── Base URL for card JS files ─────────────────────────────────────────────
CARDS_URL_BASE = "/haca-cards"

# ── Card modules to register ──────────────────────────────────────────────
HACA_CARDS = [
    {"name": "HACA Dashboard", "filename": "haca-dashboard-card.js"},
    {"name": "HACA Score",     "filename": "haca-score-card.js"},
]


# ═══════════════════════════════════════════════════════════════════════════
#  LOVELACE CARD REGISTRATION (called from async_setup — once per domain)
# ═══════════════════════════════════════════════════════════════════════════

async def async_register_cards(hass: HomeAssistant) -> None:
    """Register HACA card JS files as Lovelace resources.

    MUST be called from async_setup (not async_setup_entry) so it runs
    exactly once per integration domain, not per config entry.
    """
    if hass.data.get(_CARDS_REGISTERED_KEY):
        return

    # Read build hash for cache-busting (changes with every JS rebuild)
    try:
        _hash_path = Path(__file__).parent / "www" / "haca-panel.hash"
        card_version = await hass.async_add_executor_job(
            lambda: _hash_path.read_text(encoding="utf-8").strip()
        )
    except Exception:
        card_version = VERSION.replace(".", "_")

    # 1. Register static HTTP path for the card JS files
    www_dir = Path(__file__).parent / "www"
    if not hass.data.get(_CARDS_PATH_KEY):
        try:
            await hass.http.async_register_static_paths(
                [StaticPathConfig(CARDS_URL_BASE, str(www_dir), True)]
            )
            _LOGGER.debug("[HACA] Card static path registered: %s -> %s", CARDS_URL_BASE, www_dir)
        except Exception as exc:
            _LOGGER.debug("[HACA] Card static path already registered (safe): %s", exc)
        hass.data[_CARDS_PATH_KEY] = True

    # 2. Register Lovelace resources (only works in storage mode)
    lovelace = hass.data.get("lovelace")
    if not lovelace:
        _LOGGER.warning(
            "[HACA] Lovelace component not available — cards cannot be auto-registered"
        )
        return

    # HA 2026.x uses resource_mode; older versions used mode
    resource_mode = getattr(lovelace, "resource_mode", None) or getattr(lovelace, "mode", "storage")

    if resource_mode == "yaml":
        _LOGGER.info(
            "[HACA] Lovelace resources in YAML mode — add card resources manually:\n%s",
            "\n".join(
                f"  - url: {CARDS_URL_BASE}/{c['filename']}?v={card_version}\n    type: module"
                for c in HACA_CARDS
            ),
        )
        return

    # 3. Make sure the resource collection is loaded, then register
    await _async_load_resources_and_register(hass, lovelace, card_version)


async def _async_load_resources_and_register(
    hass: HomeAssistant, lovelace: Any, card_version: str
) -> None:
    """Load the Lovelace resource collection, then register the card modules.

    `resources.loaded` only flips to True inside Home Assistant's own
    `lovelace/resources` websocket handler — that is, when a browser loads a
    dashboard. Waiting for the flag therefore guaranteed the registration
    always landed *after* the frontend had already fetched and imported the
    resource list for that page, leaving the dashboard with
    "Custom element not found: haca-dashboard-card" until the next full
    reload. Loading the collection ourselves (the same two lines HA runs in
    that handler) removes the chicken-and-egg.
    """
    resources = lovelace.resources

    if not getattr(resources, "loaded", False):
        try:
            await resources.async_load()
            resources.loaded = True
        except Exception as exc:  # storage unavailable / API changed
            _LOGGER.debug("[HACA] Could not load Lovelace resources: %s", exc)
            _async_retry_when_resources_load(hass, lovelace, card_version)
            return

    await _async_register_card_modules(hass, lovelace, card_version)


def _async_retry_when_resources_load(
    hass: HomeAssistant, lovelace: Any, card_version: str, attempt: int = 0
) -> None:
    """Fallback: poll `resources.loaded` if we could not load them ourselves."""
    if attempt >= 12:  # ~1 minute, then give up rather than poll forever
        _LOGGER.warning(
            "[HACA] Lovelace resources never became available — cards not registered"
        )
        return

    async def _check_loaded(_now: Any) -> None:
        if getattr(lovelace.resources, "loaded", False):
            await _async_register_card_modules(hass, lovelace, card_version)
        else:
            _async_retry_when_resources_load(hass, lovelace, card_version, attempt + 1)

    async_call_later(hass, 5, _check_loaded)


async def _async_register_card_modules(
    hass: HomeAssistant, lovelace: Any, card_version: str
) -> None:
    """Register or update HACA card JS modules in Lovelace resources."""
    if hass.data.get(_CARDS_REGISTERED_KEY):
        return

    # ── Cleanup: remove stale resources from old paths ─────────────────────
    # Previous versions registered cards at /config_auditor_static/ which
    # causes double-loading. Remove any old entries before registering new ones.
    _OLD_PREFIXES = [f"/{DOMAIN}_static/haca-", "/config_auditor_static/haca-"]
    for resource in lovelace.resources.async_items():
        res_url = resource.get("url", "")
        for old_prefix in _OLD_PREFIXES:
            if res_url.startswith(old_prefix) and ("card" in res_url):
                try:
                    await lovelace.resources.async_delete_item(resource["id"])
                    _LOGGER.info("[HACA] Removed stale resource: %s", res_url)
                except Exception:
                    pass

    existing_resources = [
        r for r in lovelace.resources.async_items()
        if r["url"].startswith(CARDS_URL_BASE)
    ]

    registered = 0

    for card in HACA_CARDS:
        url = f"{CARDS_URL_BASE}/{card['filename']}"
        versioned_url = f"{url}?v={card_version}"
        found = False

        for resource in existing_resources:
            if _url_path(resource["url"]) == url:
                found = True
                if _url_version(resource["url"]) != card_version:
                    _LOGGER.info(
                        "[HACA] Updating card '%s' to v%s", card["name"], card_version
                    )
                    await lovelace.resources.async_update_item(
                        resource["id"],
                        {"res_type": "module", "url": versioned_url},
                    )
                registered += 1
                break

        if not found:
            _LOGGER.info("[HACA] Registering card '%s' v%s", card["name"], card_version)
            await lovelace.resources.async_create_item(
                {"res_type": "module", "url": versioned_url}
            )
            registered += 1

    hass.data[_CARDS_REGISTERED_KEY] = True
    _LOGGER.info("[HACA] %d Lovelace card(s) registered", registered)


async def async_unregister_cards(hass: HomeAssistant) -> None:
    """Remove HACA card Lovelace resources (called on integration removal)."""
    lovelace = hass.data.get("lovelace")
    if not lovelace:
        return
    resource_mode = getattr(lovelace, "resource_mode", None) or getattr(lovelace, "mode", "storage")
    if resource_mode == "yaml":
        return
    try:
        for card in HACA_CARDS:
            url = f"{CARDS_URL_BASE}/{card['filename']}"
            resources = [
                r for r in lovelace.resources.async_items()
                if r["url"].startswith(url)
            ]
            for resource in resources:
                await lovelace.resources.async_delete_item(resource["id"])
                _LOGGER.info("[HACA] Lovelace resource removed: %s", resource["url"])
    except Exception as exc:
        _LOGGER.debug("[HACA] Could not remove Lovelace resources: %s", exc)


def _url_path(url: str) -> str:
    """Extract path without query parameters."""
    return url.split("?")[0]


def _url_version(url: str) -> str:
    """Extract version from ?v=X.X.X URL parameter."""
    parts = url.split("?")
    if len(parts) > 1 and parts[1].startswith("v="):
        return parts[1][2:]
    return "0"


# ═══════════════════════════════════════════════════════════════════════════
#  SIDEBAR PANEL (called from async_setup_entry — once per config entry)
# ═══════════════════════════════════════════════════════════════════════════

async def async_register_panel(hass: HomeAssistant) -> None:
    """Register H.A.C.A custom panel in the sidebar."""
    integration_dir = Path(__file__).parent
    www_dir = integration_dir / "www"

    def _probe_bundle() -> tuple[str, bool, bool]:
        """Read the bundle hash and look for the bundle — one executor hop.

        Everything here touches the filesystem, so it stays off the event loop:
        Home Assistant warns about a blocking call for a bare `exists()` too.

        Only ``haca-panel.<hash>.js`` is shipped. When the hash file is missing
        or names a bundle that is not on disk, any hashed bundle that *is* there
        still loads the panel and its own name still busts the cache, so the
        directory is scanned before giving up.
        """
        www_exists = www_dir.is_dir()
        if not www_exists:
            return VERSION.replace(".", "_"), False, False
        try:
            cache_bust = (www_dir / "haca-panel.hash").read_text(encoding="utf-8").strip()
        except Exception:  # noqa: BLE001 — no hash file: look at what shipped
            cache_bust = ""
        if cache_bust and (www_dir / f"haca-panel.{cache_bust}.js").is_file():
            return cache_bust, True, True
        for path in sorted(www_dir.glob("haca-panel.*.js")):
            found = _BUNDLE_NAME_RE.fullmatch(path.name)
            if found:
                return found.group(1), True, True
        return cache_bust or VERSION.replace(".", "_"), True, False

    try:
        cache_bust, www_exists, hashed_exists = await hass.async_add_executor_job(_probe_bundle)
    except Exception:  # noqa: BLE001
        cache_bust, www_exists, hashed_exists = VERSION.replace(".", "_"), True, False

    try:
        if not www_exists:
            _LOGGER.error("WWW directory not found: %s", www_dir)
            return

        # ── Static paths : once per HA process ────────────────────────────
        if not hass.data.get(_STATIC_PATHS_KEY):
            reports_dir = Path(hass.config.path("haca_reports"))
            await hass.async_add_executor_job(
                lambda: reports_dir.mkdir(parents=True, exist_ok=True)
            )

            brand_dir = integration_dir / "brand"
            # The reports directory is deliberately NOT a static path: HA serves
            # those without authentication (like /local/) and report filenames
            # are guessable. It goes through HacaReportView, which requires an
            # authenticated admin. See report_view.py.
            static_paths = [
                StaticPathConfig(f"/{DOMAIN}_static", str(www_dir), cache_headers=True),
                StaticPathConfig(f"/{DOMAIN}_brand", str(brand_dir), cache_headers=True),
            ]
            try:
                await hass.http.async_register_static_paths(static_paths)
                hass.data[_STATIC_PATHS_KEY] = True
            except Exception as static_err:
                _LOGGER.debug("Static path already registered (safe): %s", static_err)
                hass.data[_STATIC_PATHS_KEY] = True

            try:
                hass.http.register_view(HacaReportView(hass))
            except Exception as view_err:
                _LOGGER.debug("Report view already registered (safe): %s", view_err)
            _LOGGER.info(
                "Static paths registered: /%s_static, /%s_brand — reports served on %s",
                DOMAIN, DOMAIN, REPORT_URL_PREFIX,
            )

        # ── Panel : register or update ────────────────────────────────────
        # The bundle filename embeds the content hash (haca-panel.<hash>.js)
        # so the URL itself changes with every rebuild. This is immune to
        # browser cache AND to the HA frontend service worker, which had been
        # observed serving stale `haca-panel.js?v=…` to some users despite
        # the query-string bust.
        bundle_filename = f"haca-panel.{cache_bust}.js"
        if not hashed_exists:
            # Register anyway: the sidebar entry and this log line are what tell
            # the user which file the browser will fail to fetch.
            _LOGGER.error(
                "No panel bundle in %s — expected %s. Reinstall H.A.C.A, or run "
                "www/build.sh if you are working from a checkout.",
                www_dir, bundle_filename,
            )

        frontend.async_register_built_in_panel(
            hass,
            component_name="custom",
            sidebar_title="H.A.C.A",
            sidebar_icon="mdi:shield-check",
            frontend_url_path=DOMAIN,
            require_admin=True,
            config={
                "_panel_custom": {
                    "name": "haca-panel",
                    "js_url": f"/{DOMAIN}_static/{bundle_filename}?v={cache_bust}",
                    "embed_iframe": True,
                    "trust_external": False,
                }
            },
            update=True,
        )
        _LOGGER.info("Panel registered: /%s (bundle=%s, hash=%s)", DOMAIN, bundle_filename, cache_bust)

    except Exception as e:
        _LOGGER.error("Panel registration error: %s", e, exc_info=True)


async def async_unregister_panel(hass: HomeAssistant) -> None:
    """Unregister sidebar panel and Lovelace card resources."""
    try:
        frontend.async_remove_panel(hass, DOMAIN)
        _LOGGER.info("Panel unregistered")
    except Exception as e:
        _LOGGER.warning("Unregister failed: %s", e)

    await async_unregister_cards(hass)
