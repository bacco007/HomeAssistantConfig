#!/usr/bin/env python3
"""Generate backwards-compatible Home Assistant Sonos actions without SoCo."""

import argparse
import copy
import json
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request

import yaml

HERE = Path(__file__).resolve().parent
LOGOS = Path("ui/dashboards/display/common/sonos_favorite_logos.yaml")
HOME_MUSIC = Path("ui/cards/home/music.yaml")
HOME_FAVOURITES = Path("ui/cards/home/music_favourites.yaml")
HOME_INCLUDE = "  - !include /config/" + HOME_FAVOURITES.as_posix()
CORE = Path("scripts/sonos_play_favourite.yaml")
SCRIPT_DIR = Path("scripts/sonos_favourites")
AUTOMATION_DIR = Path("automations/sonos_favourites")


def dump(data):
    return (
        "---\n"
        + yaml.safe_dump(
            data,
            sort_keys=False,
            allow_unicode=True,
            default_flow_style=False,
            width=1000,
        )
    ).encode("utf-8")


class HomeCardDumper(yaml.SafeDumper):
    """Make multiline CSS and HTML convenient to edit."""

    pass


def _home_string(dumper, value):
    return dumper.represent_scalar(
        "tag:yaml.org,2002:str", value, style="|" if "\n" in value else None
    )


HomeCardDumper.add_representer(str, _home_string)


def dump_home(data):
    return (
        "---\n"
        + yaml.dump(
            data,
            Dumper=HomeCardDumper,
            sort_keys=False,
            allow_unicode=True,
            default_flow_style=False,
            width=1000,
        )
    ).encode("utf-8")


def read_mapping(path, loader=yaml.SafeLoader):
    if not path.exists():
        return {}
    result = yaml.load(path.read_text(encoding="utf-8"), Loader=loader)
    if result is None:
        return {}
    if not isinstance(result, dict):
        raise ValueError(f"{path}: expected a YAML mapping")
    return result


def slug(name):
    # Deliberately matches the original generator for existing IDs.
    return re.sub(
        "_{2,}", "_", "".join(c if c.isalnum() else "_" for c in name).rstrip("_")
    ).lower()


def entity(value, domain):
    return isinstance(value, str) and bool(
        re.fullmatch(domain + r"\.[a-z0-9_]+", value)
    )


def validate_settings(cfg):
    players = cfg.get("allowed_players")
    if (
        not isinstance(players, list)
        or not players
        or not all(entity(x, "media_player") for x in players)
    ):
        raise ValueError(
            "allowed_players must be a nonempty list of media_player entity IDs"
        )
    if cfg.get("default_player") not in players:
        raise ValueError("default_player must be listed in allowed_players")
    if not entity(cfg.get("favorites_sensor"), "sensor"):
        raise ValueError("favorites_sensor must be a sensor entity ID")
    helper = cfg.get("last_requested_helper")
    if helper is not None and (
        not entity(helper, "input_text")
        or cfg.get("last_requested_player") not in players
    ):
        raise ValueError(
            "last_requested_helper needs a valid input_text and allowed player"
        )
    for k in ("slug_overrides", "logo_overrides"):
        if not isinstance(cfg.get(k, {}), dict):
            raise ValueError(f"{k} must be a mapping")
    for k in (
        "generate_scripts",
        "generate_webhooks",
        "infer_logo_paths",
        "generate_home_music",
    ):
        if not isinstance(cfg.get(k, True), bool):
            raise ValueError(f"{k} must be true or false")

    for k in ("home_music_include", "home_music_exclude"):
        values = cfg.get(k, [])
        if not isinstance(values, list) or not all(
            isinstance(x, str) and x.strip() for x in values
        ):
            raise ValueError(f"{k} must be a list of exact favourite titles")
        if len(set(values)) != len(values):
            raise ValueError(f"{k} contains duplicate titles")
    home_player = cfg.get("home_music_player")
    if home_player is not None and home_player not in players:
        raise ValueError("home_music_player must be an allowed player or null")
    labels = cfg.get("home_music_fallback_labels", {})
    if not isinstance(labels, dict) or not all(
        isinstance(k, str)
        and isinstance(v, str)
        and v.strip()
        and not any(c in v for c in ("{{", "{%", "{#", "\n", "\r"))
        for k, v in labels.items()
    ):
        raise ValueError(
            "home_music_fallback_labels must map exact titles to plain text labels"
        )


def get_state(cfg, snapshot, base_url):
    if snapshot:
        return json.loads(Path(snapshot).read_text(encoding="utf-8"))
    token = os.environ.get("HA_TOKEN") or os.environ.get("SUPERVISOR_TOKEN")
    base = (
        base_url
        or os.environ.get("HA_URL")
        or (
            "http://supervisor/core"
            if os.environ.get("SUPERVISOR_TOKEN") and not os.environ.get("HA_TOKEN")
            else None
        )
    )
    if not token or not base:
        raise ValueError(
            "Use SUPERVISOR_TOKEN on HA CLI, or set HA_URL and HA_TOKEN, or use --snapshot"
        )
    parts = urlsplit(base)
    if (
        parts.scheme not in ("http", "https")
        or not parts.netloc
        or parts.username
        or parts.password
        or parts.query
        or parts.fragment
    ):
        raise ValueError(
            "HA URL must be an HTTP(S) base URL, without credentials, query or fragment"
        )
    url = base.rstrip("/") + "/api/states/" + cfg["favorites_sensor"]
    req = Request(
        url, headers={"Authorization": "Bearer " + token, "Accept": "application/json"}
    )
    # Do not forward the token to any redirect destination.
    from urllib.request import HTTPRedirectHandler, build_opener

    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    with build_opener(NoRedirect).open(req, timeout=20) as response:
        return json.load(response)


def get_favourites(state, cfg):
    if not isinstance(state, dict) or state.get("state") in (
        None,
        "unknown",
        "unavailable",
    ):
        raise ValueError("Sonos favorites sensor unavailable; no files written")
    attrs = state.get("attributes")
    items = attrs.get("items") if isinstance(attrs, dict) else None
    if not isinstance(items, dict) or not items:
        raise ValueError("Missing or empty favorites items mapping; no files written")
    result = []
    for item_id, name in items.items():
        if not isinstance(item_id, str) or not re.fullmatch(r"(?:FV:|SQ:).+", item_id):
            raise ValueError(
                f"Unsupported media ID {item_id!r}; review before generating"
            )
        if (
            not isinstance(name, str)
            or not name.strip()
            or any(c in name for c in ("{{", "{%", "{#", "\n", "\r", "\x00"))
        ):
            raise ValueError(f"Invalid or template-like favourite title {name!r}")
        key = cfg.get("slug_overrides", {}).get(name, slug(name))
        if (
            not isinstance(key, str)
            or not re.fullmatch(r"[a-z0-9_]+", key)
            or len(key) > 120
        ):
            raise ValueError(
                f"Invalid object ID for {name!r}: set an ASCII slug_overrides value"
            )
        result.append((name, item_id, key))
    for col, label in ((0, "titles"), (2, "slugs")):
        duplicates = [x for x, n in Counter(r[col] for r in result).items() if n > 1]
        if duplicates:
            raise ValueError(
                f"Duplicate {label}: {duplicates!r}; rename the favourite or configure a unique slug override"
            )
    return sorted(result, key=lambda r: (r[0].casefold(), r[0]))


def stop_if(condition, message):
    return {
        "if": [{"condition": "template", "value_template": condition}],
        "then": [{"stop": message, "error": True}],
    }


def core_script(cfg):
    helper = cfg.get("last_requested_helper")
    seq = [
        {
            "variables": {
                "requested_player": "{{ player | default("
                + repr(cfg["default_player"])
                + ", true) | string }}",
                "allowed_players": cfg["allowed_players"],
                "items": "{{ state_attr("
                + repr(cfg["favorites_sensor"])
                + ", 'items') }}",
                "wanted": "{{ [favourite | default('', true) | string] }}",
                "set_volume": "{{ volume is defined and volume is not none }}",
            }
        },
        stop_if(
            "{{ requested_player not in allowed_players or not has_value(requested_player) }}",
            "Requested Sonos speaker is not allowed or is unavailable",
        ),
        stop_if(
            "{{ not has_value("
            + repr(cfg["favorites_sensor"])
            + ") or items is not mapping or wanted[0] | trim == '' }}",
            "Sonos favourites are unavailable or no favourite was supplied",
        ),
        {
            "variables": {
                "matches": """{% set ns = namespace(ids=[]) %}
{% for media_id, name in items.items() %}
  {% if name == wanted[0] %}
    {% set ns.ids = ns.ids + [media_id] %}
  {% endif %}
{% endfor %}
{{ ns.ids }}""",
            }
        },
        stop_if(
            "{{ matches | count != 1 }}",
            "Favourite not found, or its title is ambiguous",
        ),
        {"variables": {"resolved_id": "{{ matches[0] | string }}"}},
        stop_if(
            "{{ not (resolved_id.startswith('FV:') or resolved_id.startswith('SQ:')) }}",
            "Unsupported Sonos favourite ID",
        ),
        stop_if(
            "{{ set_volume and (volume | float(none) is none or not (0 <= volume | float(0) <= 1)) }}",
            "Volume must be a number between 0 and 1",
        ),
        {
            "if": [{"condition": "template", "value_template": "{{ set_volume }}"}],
            "then": [
                {
                    "action": "media_player.volume_set",
                    "target": {"entity_id": "{{ requested_player }}"},
                    "data": {"volume_level": "{{ volume | float }}"},
                }
            ],
        },
        {
            "action": "media_player.play_media",
            "target": {"entity_id": "{{ requested_player }}"},
            "data": {
                "media_content_type": "{{ 'playlist' if resolved_id.startswith('SQ:') else 'favorite_item_id' }}",
                "media_content_id": "{{ wanted[0] if resolved_id.startswith('SQ:') else resolved_id }}",
            },
        },
    ]
    if helper:
        seq.append(
            {
                "if": [
                    {
                        "condition": "template",
                        "value_template": "{{ requested_player == "
                        + repr(cfg["last_requested_player"])
                        + " and has_value("
                        + repr(helper)
                        + ") and (wanted[0] | length) <= (state_attr("
                        + repr(helper)
                        + ", 'max') | int(255)) }}",
                    }
                ],
                "then": [
                    {
                        "action": "input_text.set_value",
                        "target": {"entity_id": helper},
                        "data": {"value": "{{ wanted[0] }}"},
                    }
                ],
            }
        )
    return {
        "alias": "[Sonos] Play favourite",
        "description": "Resolve the current Sonos favourite ID by exact title and play on an allowed speaker.",
        "icon": "si:sonos",
        "mode": "queued",
        "max": 10,
        "fields": {
            "favourite": {
                "name": "Favourite",
                "description": "Exact title from sensor.sonos_favorites",
                "required": True,
                "selector": {"text": {"type": "text", "multiline": False}},
            },
            "player": {
                "name": "Speaker",
                "description": "Optional; defaults to " + cfg["default_player"],
                "required": False,
                "selector": {
                    "entity": {
                        "filter": [{"domain": "media_player", "integration": "sonos"}]
                    }
                },
            },
            "volume": {
                "name": "Volume",
                "description": "Optional; 0 to 1, otherwise unchanged",
                "required": False,
                "selector": {
                    "number": {"min": 0, "max": 1, "step": 0.01, "mode": "box"}
                },
            },
        },
        "sequence": seq,
    }


def play_action(name):
    return {
        "action": "script.turn_on",
        "target": {
            "entity_id": "script.sonos_play_favourite"
        },
        "data": {
            "variables": {
                "favourite": name
            }
        }
    }


def legacy_script(name):
    return {
        "alias": "[Sonos Favourites] " + name,
        "description": "Play Sonos favourite - " + name,
        "mode": "single",
        "icon": "si:sonos",
        "sequence": [play_action(name)],
    }


def legacy_automation(name, key):
    return {
        "alias": "[Sonos Favourites] Play " + name,
        "description": "Play " + name + " on Sonos",
        "id": "sonos_favourites_play_" + key,
        "mode": "single",
        "triggers": [
            {
                "trigger": "webhook",
                "webhook_id": "sonos_" + key,
                "allowed_methods": ["POST", "PUT"],
                "local_only": True,
            }
        ],
        "actions": [play_action(name)],
    }


def valid_logo(path):
    return (
        isinstance(path, str)
        and path.startswith("/local/radioicons/")
        and not any(p in path.split("/") for p in ("..", "."))
        and not any(c in path for c in ("\\", "\n", "\r", "?", "#"))
    )


def select_home_rows(cfg, rows):
    by_name = {row[0]: row for row in rows}
    include = cfg.get("home_music_include", [])
    exclude = set(cfg.get("home_music_exclude", []))
    ordered = include or list(by_name)
    if include:
        for name in include:
            if name not in by_name:
                print(f"Home music: requested favourite not found: {name}")
    return [
        by_name[name] for name in ordered if name in by_name and name not in exclude
    ]


def make_home_card(cfg, rows, logos, root):
    template = read_mapping(HERE / "home_music_template.yaml")
    card = template["card"]
    grid = card["cards"][0]
    selected = select_home_rows(cfg, rows)
    count = len(selected)
    card["title-card"]["content"] = card["title-card"]["content"].replace(
        "FAVOURITES_COUNT", f"{count} favourite" + ("" if count == 1 else "s")
    )
    labels = cfg.get("home_music_fallback_labels", {})
    known = read_mapping(HERE / "known_logos.yaml", yaml.BaseLoader)
    overrides = cfg.get("logo_overrides", {})
    check_assets = (root / "www/radioicons").is_dir()
    for name, _, key in selected:
        logo = logos.get(name)
        # Live builds check even explicitly mapped logos. In offline builds
        # prefer a labelled fallback for paths derived only from the slug.
        if (
            check_assets
            and logo
            and not (root / "www" / logo.removeprefix("/local/")).is_file()
        ):
            logo = None
        if (
            not check_assets
            and name not in known
            and not overrides.get(name)
            and logo == "/local/radioicons/" + key + ".png"
        ):
            logo = None
        data = {"favourite": name}
        if cfg.get("home_music_player"):
            data["player"] = cfg["home_music_player"]
        chip = {
            "type": "template",
            "tap_action": {
                "action": "perform-action",
                "perform_action": "script.sonos_play_favourite",
                "data": data,
            },
            "hold_action": {"action": "none"},
            "double_tap_action": {"action": "none"},
            "card_mod": copy.deepcopy(template["chip_style"]),
        }
        if logo:
            chip["picture"] = logo
        else:
            chip["content"] = labels.get(name, name)
        grid["chips"].append(chip)
    if not count:
        card["cards"] = [
            {
                "type": "markdown",
                "content": "No matching Sonos favourites.",
                "card_mod": copy.deepcopy(card["title-card"]["card_mod"]),
            }
        ]
    print(
        f"Home music: {count} favourites, {sum('picture' not in c for c in grid['chips'])} text fallbacks"
    )
    # Share the common style object to let PyYAML emit an anchor within
    # this standalone include instead of repeating the same CSS 31 times.
    if count:
        for chip in grid["chips"]:
            chip["card_mod"] = template["chip_style"]
    return card


def migrate_home_music(raw):
    # Only edit the exact, marked legacy section. Preserve all other bytes,
    # comments, anchors and custom card definitions. Never guess at a changed
    # layout or replace the entire user's music card.
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    clean = [line.rstrip("\r\n") for line in lines]
    includes = [i for i, line in enumerate(clean) if line == HOME_INCLUDE]
    starts = [
        i
        for i, line in enumerate(clean)
        if line.strip() == "# Radio favourites" and line.startswith("  #")
    ]
    ends = [
        i
        for i, line in enumerate(clean)
        if line.strip() == "# Your Spotify listening summary" and line.startswith("  #")
    ]
    if len(includes) == 1 and not starts:
        return raw
    if includes or len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError(
            f"{HOME_MUSIC}: legacy Radio favourites section not recognised; manually insert {HOME_INCLUDE!r} instead"
        )
    a, b = starts[0], ends[0]
    block = "".join(lines[a:b])
    if (
        "  - type: custom:expander-card" not in block
        or "Radio favourites" not in block
        or "type: custom:mushroom-chips-card" not in block
        or "entity: script.sonos_favourites_" not in block
        or len(re.findall(r"(?m)^  - ", block)) != 1
    ):
        raise ValueError(
            f"{HOME_MUSIC}: unexpected content in legacy favourites section; review manually"
        )
    # Refuse to remove an anchor that is referenced elsewhere.
    outside = "".join(lines[:a] + lines[b:])
    for anchor in re.findall(r"&([A-Za-z0-9_-]+)", block):
        if re.search(r"\*" + re.escape(anchor) + r"(?![A-Za-z0-9_-])", outside):
            raise ValueError(
                f"{HOME_MUSIC}: legacy section defines anchor {anchor!r} used elsewhere; review manually"
            )
    newline = "\r\n" if lines[a].endswith("\r\n") else "\n"
    replacement = (
        "  # Sonos favourites (generated include)"
        + newline
        + newline
        + HOME_INCLUDE
        + newline
        + newline
    )
    return ("".join(lines[:a]) + replacement + "".join(lines[b:])).encode("utf-8")


def generate(cfg, rows, root):
    files = {CORE: dump(core_script(cfg))}
    logos = read_mapping(HERE / "known_logos.yaml", yaml.BaseLoader)
    # Preserve hand-maintained entries, even for temporarily removed favourites.
    logos.update(read_mapping(root / LOGOS, yaml.BaseLoader))
    for name, path in cfg.get("logo_overrides", {}).items():
        if path is None:
            logos.pop(name, None)
        elif valid_logo(path):
            logos[name] = path
        else:
            raise ValueError(f"Invalid logo override for {name!r}")
    for name, path in logos.items():
        if not isinstance(name, str) or not valid_logo(path):
            raise ValueError(
                f"Invalid logo entry: {name!r}: {path!r}; review existing logo map"
            )
    missing = []
    known_dir = (root / "www/radioicons").is_dir()
    for name, item_id, key in rows:
        if cfg.get("generate_scripts", True):
            files[SCRIPT_DIR / ("sonos_favourites_" + key + ".yaml")] = dump(
                legacy_script(name)
            )
        if cfg.get("generate_webhooks", True):
            files[AUTOMATION_DIR / (key + ".yaml")] = dump(legacy_automation(name, key))
        if (
            name not in logos
            and cfg.get("logo_overrides", {}).get(name, True) is not None
            and cfg.get("infer_logo_paths", True)
        ):
            candidate = "/local/radioicons/" + key + ".png"
            if (
                not known_dir
                or (root / "www" / candidate.removeprefix("/local/")).is_file()
            ):
                logos[name] = candidate
        img = logos.get(name)
        if not img or (
            known_dir and not (root / "www" / img.removeprefix("/local/")).is_file()
        ):
            missing.append(name)
    files[LOGOS] = dump(
        dict(sorted(logos.items(), key=lambda pair: pair[0].casefold()))
    )
    if cfg.get("generate_home_music", True):
        files[HOME_FAVOURITES] = dump_home(make_home_card(cfg, rows, logos, root))
        music = safe_target(root, HOME_MUSIC)
        if music.exists():
            original = music.read_bytes()
            revised = migrate_home_music(original)
            if revised != original:
                files[HOME_MUSIC] = revised
                print("Home music: one-time include migration")
        else:
            print(f"Home music: {HOME_MUSIC} not present; generated include only")
    return files, missing, known_dir


def safe_target(root, rel):
    target = root / rel
    # Refuse symlink escapes rather than writing outside the config directory.
    if not target.resolve().is_relative_to(root):
        raise ValueError(f"Output path escapes config root: {rel}")
    if target.is_symlink():
        raise ValueError(f"Refusing to replace symbolic link: {rel}")
    return target


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".sonos-build-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(tmp, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-root", type=Path, default=Path("/config"))
    parser.add_argument("--settings", type=Path, default=HERE / "settings.yaml")
    parser.add_argument(
        "--snapshot",
        type=Path,
        help="Read a saved HA state JSON object instead of contacting HA",
    )
    parser.add_argument("--url", help="HA base URL; otherwise HA_URL or Supervisor")
    parser.add_argument(
        "--install", action="store_true", help="Write changes; defaults to dry run"
    )
    parser.add_argument(
        "--backup-dir", type=Path, help="Parent directory for backups; defaults to /tmp"
    )
    args = parser.parse_args()
    root = args.config_root.resolve()
    if not root.is_dir():
        raise ValueError(f"Config root does not exist: {root}")
    cfg = read_mapping(args.settings)
    validate_settings(cfg)
    rows = get_favourites(get_state(cfg, args.snapshot, args.url), cfg)
    files, missing, checked = generate(cfg, rows, root)
    changed = {}
    for rel, body in files.items():
        path = safe_target(root, rel)
        if not path.exists() or path.read_bytes() != body:
            changed[rel] = body
            print(f"{'UPDATE' if path.exists() else 'CREATE'} {rel}")
    for folder, enabled in (
        (SCRIPT_DIR, cfg.get("generate_scripts", True)),
        (AUTOMATION_DIR, cfg.get("generate_webhooks", True)),
    ):
        if enabled:
            for path in sorted((root / folder).glob("*.yaml")):
                if path.relative_to(root) not in files:
                    print(
                        f"REVIEW stale/unmanaged (not deleted): {path.relative_to(root)}"
                    )
    print(
        f"Favourites: {len(rows)} ({sum(r[1].startswith('SQ:') for r in rows)} saved playlists)"
    )
    print(f"Planned files: {len(files)}; changed: {len(changed)}")
    if not checked:
        print("Logo assets not verified: www/radioicons not present in config root")
    for name in missing:
        print(f"Missing logo or mapping: {name}")
    if not args.install:
        print("Dry run only. Add --install to apply.")
        return
    if not changed:
        print("No changes required.")
        return
    # Back up *all* existing changed files before replacing any.
    old = [rel for rel in changed if (root / rel).exists()]
    if old:
        base = args.backup_dir or Path(tempfile.gettempdir())
        base.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix="sonos-favourites-backup-", dir=base))
        for rel in old:
            dest = backup / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / rel, dest)
        print(f"Backup: {backup}")
    for rel, body in changed.items():
        atomic_write(root / rel, body)
    print("Installed. Check HA configuration and reload scripts/automations manually.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
