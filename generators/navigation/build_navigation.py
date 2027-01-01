#!/usr/bin/env python3
"""Compile the constant navigation.jinja lists into three static Lovelace menus.

Requires Python 3 and PyYAML. Dry run by default. Only rewrites managed
blocks in already installed phase 9 menu files. Does not execute Jinja.
"""
import argparse
import ast
import difflib
import io
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import tokenize
import yaml

BEGIN = "# BEGIN GENERATED NAVIGATION"
END = "# END GENERATED NAVIGATION"
FILES = ("sidebar-menu.yaml", "mobile-menu.yaml", "mobile-navigation-popup.yaml")


def literal_list(source, name):
    # Refuse computed or conditional macros instead of silently changing behaviour.
    pattern = (
        r"{%-?\s*macro\s+" + re.escape(name) +
        r"\s*\(\s*returns\s*\)\s*-?%}\s*"
        r"{%-?\s*do\s+returns\s*\((.*?)\)\s*-?%}\s*"
        r"{%-?\s*endmacro\s*-?%}"
    )
    matches = re.findall(pattern, source, re.S)
    if len(matches) != 1:
        raise ValueError(f"{name}: expected exactly one constant returns([...]) macro")
    tokens = []
    for t in tokenize.generate_tokens(io.StringIO(matches[0].strip()).readline):
        if t.type == tokenize.NAME:
            t = (t.type, {"true": "True", "false": "False", "none": "None"}.get(t.string, t.string))
        else:
            t = (t.type, t.string)
        tokens.append(t)
    result = ast.literal_eval(tokenize.untokenize(tokens).strip())
    if not isinstance(result, list) or any(not isinstance(x, dict) for x in result):
        raise ValueError(f"{name}: expected a list of dictionaries")
    return result


def validate(destinations, groups):
    def unique(items, key):
        values = [item[key] for item in items]
        if len(values) != len(set(values)):
            raise ValueError(f"Duplicate {key}")
    for g in groups:
        if set(g) != {"id", "name", "icon"} or any(not isinstance(g[k], str) or not g[k] for k in g):
            raise ValueError(f"Invalid navigation group: {g!r}")
    unique(groups, "id")
    gids = {g["id"] for g in groups}
    for d in destinations:
        required = {"name", "path", "icon", "group", "desktop_order"}
        if not required <= set(d) or set(d) - required - {"primary", "primary_order"}:
            raise ValueError(f"Unrecognised destination fields: {d!r}")
        if any(not isinstance(d[k], str) or not d[k] for k in ["name", "path", "icon", "group"]):
            raise ValueError(f"Invalid destination: {d!r}")
        if d["group"] not in gids or type(d["desktop_order"]) is not int:
            raise ValueError(f"Invalid group or desktop_order: {d!r}")
        if type(d.get("primary", False)) is not bool:
            raise ValueError(f"Invalid primary flag: {d!r}")
        if d.get("primary") and type(d.get("primary_order")) is not int:
            raise ValueError(f"Primary destination needs integer primary_order: {d!r}")
    unique(destinations, "path")
    unique(destinations, "desktop_order")
    unique([d for d in destinations if d.get("primary")], "primary_order")


def tile(d, template):
    return {"type": "custom:button-card", "template": template, "name": d["name"],
            "icon": d["icon"], "variables": {"path": d["path"]}}


def generate(source):
    destinations = literal_list(source, "get_navigation")
    groups = literal_list(source, "get_navigation_groups")
    validate(destinations, groups)
    desktop = [{"type": "action", "icon": d["icon"], "icon_color": "grey",
                "tap_action": {"action": "navigate", "navigation_path": d["path"]}}
               for d in sorted(destinations, key=lambda d: d["desktop_order"])]
    mobile = [tile(d, "mobile_navigation")
              for d in sorted((d for d in destinations if d.get("primary")), key=lambda d: d["primary_order"])]
    mobile.append(tile({"name": "More", "icon": "mdi:menu", "path": "#mobile-navigation"}, "mobile_navigation"))
    popup = []
    for g in groups:
        tiles = [tile(d, "mobile_navigation_tile") for d in destinations if d["group"] == g["id"]]
        if tiles:
            popup.extend([{"type": "custom:bubble-card", "card_type": "separator", "name": g["name"], "icon": g["icon"]},
                          {"type": "grid", "columns": 4, "square": False, "cards": tiles}])
    return dict(zip(FILES, (desktop, mobile, popup)))


def block(items, indent):
    data = yaml.safe_dump(items, sort_keys=False, allow_unicode=True, default_flow_style=False, width=120).rstrip()
    return "\n".join(" " * indent + line for line in [BEGIN, *data.splitlines(), END])


def replace_block(original, items):
    match = re.search(r"(?m)^([ ]*)" + re.escape(BEGIN) + r"\n[\s\S]*?^\1" + re.escape(END) + r"$", original)
    if not match or original.count(BEGIN) != 1 or original.count(END) != 1:
        raise ValueError("Missing or ambiguous generated navigation markers; install the phase 9 YAML files first")
    return original[:match.start()] + block(items, len(match.group(1))) + original[match.end():]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-root", type=Path, default=Path("/config"))
    parser.add_argument("--install", action="store_true", help="Write only changed generated lists (with backups)")
    args = parser.parse_args()
    root = args.config_root.resolve()
    try:
        rendered = generate((root / "custom_templates/navigation.jinja").read_text(encoding="utf-8"))
        changes = []
        for name, items in rendered.items():
            path = root / "ui/cards/common" / name
            before = path.read_text(encoding="utf-8")
            after = replace_block(before, items)
            yaml.safe_load(after)
            if before != after:
                changes.append((path, before, after))
                print(f"CHANGE {path}")
                if not args.install:
                    print("".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile=name, tofile=name+" (generated)")), end="")
            else:
                print(f"UNCHANGED {path}")
        if changes and args.install:
            backup = Path(tempfile.mkdtemp(prefix="ha-navigation-"))
            for path, _, _ in changes:
                shutil.copy2(path, backup / path.name)
            print(f"Backups: {backup}")
            for path, _, after in changes:
                fd, name = tempfile.mkstemp(prefix=".navigation-", dir=path.parent)
                try:
                    with os.fdopen(fd, "w", encoding="utf-8") as fp:
                        fp.write(after)
                    os.chmod(name, path.stat().st_mode & 0o777)
                    os.replace(name, path)
                finally:
                    if os.path.exists(name):
                        os.unlink(name)
        print(f"{len(changes)} file(s) {'updated' if args.install else 'would change'}")
        return 0
    except (OSError, SyntaxError, ValueError, KeyError, TypeError, tokenize.TokenError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
