#!/usr/bin/env python3
"""Read-only static audit of tracked HA YAML and custom Jinja files."""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import subprocess
from pathlib import Path
from typing import NamedTuple

import jinja2
from jinja2 import meta
import yaml
from yaml.nodes import MappingNode, ScalarNode, SequenceNode

# Exclude runtime data, generated files, vendor code and non-HA configurations.
EXCLUDED = {
    ".git", ".github", ".storage", ".ssh", ".venv", "__pycache__",
    "custom_components", "www", "deps", "esphome", "zigbee2mqtt",
    "notebooks", "handy-code", "node_modules", "blueprints", "themes",
}
SECRET_FILES = {"secrets.yaml", "secrets.yml", "secrets_fake.yaml",
                "secrets_fake.yml", "fake_secrets.yaml", "fake-secrets.yaml"}
SUFFIXES = {".yaml", ".yml", ".jinja"}
DIR_TAGS = {"!include_dir_list", "!include_dir_named",
            "!include_dir_merge_list", "!include_dir_merge_named"}
ENV = jinja2.Environment(extensions=["jinja2.ext.do", "jinja2.ext.loopcontrols"])
PATTERNS = {
    "Whole-state scan": re.compile(r"\b(?:for\s+\w+\s+in\s+states\b(?!\s*[.\[(])|states\s*\|)"),
    "Domain-wide state scan": re.compile(r"\b(?:for\s+\w+\s+in\s+states\.\w+\b(?!\s*\.)|states\.\w+\s*\|)"),
}

class Finding(NamedTuple):
    category: str
    file: str
    line: int
    message: str

def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL)

def allowed(path: Path) -> bool:
    return (path.suffix.lower() in SUFFIXES and
            path.name not in SECRET_FILES and
            not any(p in EXCLUDED or p.startswith(".") for p in path.parts))

def paths(root: Path) -> tuple[list[Path], str]:
    try:
        names = git(root, "ls-files", "-z").decode("utf-8", "surrogateescape").split("\0")
        candidates = [Path(n) for n in names if n]
        mode = "tracked files"
    except (subprocess.CalledProcessError, FileNotFoundError):
        candidates = []
        for directory, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if d not in EXCLUDED and not d.startswith(".")]
            candidates.extend((Path(directory) / f).relative_to(root) for f in files)
        mode = "filesystem fallback"
    return sorted(p for p in candidates if allowed(p) and
                  (root / p).is_file() and not (root / p).is_symlink() and
                  (root / p).resolve().is_relative_to(root)), mode

def mapping(node: yaml.Node) -> dict:
    if not isinstance(node, MappingNode):
        return {}
    return {k.value: v for k, v in node.value if isinstance(k, ScalarNode)}

def literal(node: yaml.Node | None) -> str | None:
    return node.value if isinstance(node, ScalarNode) and node.tag == "tag:yaml.org,2002:str" else None

class Audit:
    def __init__(self, root: Path, ui_roots: list[str]):
        self.root = root.resolve()
        self.files, self.mode = paths(self.root)
        self.file_set = set(self.files)
        self.ui_roots = ui_roots
        self.findings: list[Finding] = []
        self.edges: dict[Path, set[Path]] = collections.defaultdict(set)
        self.ids: dict[tuple[str, str], list[tuple[Path, int]]] = collections.defaultdict(list)
        self.stats = collections.Counter()
        self.secret_keys: set[str] = set()
        self.stub_available = False

    def add(self, kind: str, path: Path, line: int, message: str):
        self.findings.append(Finding(kind, path.as_posix(), line, message))

    def relative(self, origin: Path, target: str) -> Path | None:
        if target.startswith("/config/"):
            p = self.root / target.removeprefix("/config/")
        elif target.startswith("/"):
            return None
        else:
            p = self.root / origin.parent / target
        resolved = p.resolve()
        return resolved.relative_to(self.root) if resolved.is_relative_to(self.root) else None

    def edge(self, path: Path, target: str, line: int, directory: bool = False):
        if "{{" in target or "{%" in target:
            self.add("Unresolved reference", path, line, "Dynamic include target")
            return
        rel = self.relative(path, target)
        if rel is None:
            self.add("Unresolved reference", path, line, "Include outside repository")
            return
        p = self.root / rel
        if directory:
            if not p.is_dir():
                self.add("Missing include", path, line, f"Directory: {rel}")
                return
            # HA directory includes recursively load .yaml files.
            self.edges[path].update(x for x in self.file_set if x.suffix == ".yaml" and x.is_relative_to(rel))
        elif not p.is_file():
            # Actual secrets files are intentionally untracked.
            if rel.name in {"secrets.yaml", "secrets.yml"} and self.stub_available:
                return
            self.add("Missing include", path, line, f"File: {rel}")
        elif rel in self.file_set:
            self.edges[path].add(rel)

    def template(self, path: Path, source: str, start: int):
        self.stats["jinja_templates"] += 1
        try:
            tree = ENV.parse(source)
        except jinja2.TemplateSyntaxError as exc:
            # Don't include template content or exception text (may contain credentials).
            self.add("Jinja syntax", path, start + (exc.lineno or 1) - 1,
                     "Jinja parser rejected this template; inspect the source")
            return
        for ref in meta.find_referenced_templates(tree):
            if ref is None:
                self.add("Unresolved reference", path, start, "Dynamic Jinja template import")
                continue
            target = self.relative(Path("custom_templates/root.jinja"), ref)
            if target is None or not (self.root / target).is_file():
                self.add("Missing Jinja import", path, start, f"Template: {ref}")
        for label, pattern in PATTERNS.items():
            match = pattern.search(source)
            if match:
                self.add("Performance review", path, start + source[:match.start()].count("\n"), label)
        if len(re.findall(r"\bintegration_entities\s*\(", source)) > 1:
            self.add("Performance review", path, start, "Repeated integration_entities() calls in one template")
        if len(re.findall(r"\bnow\s*\(", source)) and PATTERNS["Whole-state scan"].search(source):
            self.add("Performance review", path, start, "Whole-state scan combined with now()")

    def walk(self, path: Path, node: yaml.Node, seen: set[int]):
        # Alias references are shared nodes; process once to avoid loops/duplicate reports.
        if id(node) in seen:
            return
        seen.add(id(node))
        line = node.start_mark.line + 1
        if isinstance(node, ScalarNode):
            if node.tag == "!include" or node.tag in DIR_TAGS:
                self.stats["include_directives"] += 1
                self.edge(path, node.value, line, node.tag in DIR_TAGS)
            elif node.tag == "!secret" and self.stub_available and node.value not in self.secret_keys:
                # Report the location, not the secret name/value.
                self.add("Missing fake secret", path, line, "Secret key not in root fake_secrets.yaml; may resolve in a nested stub")
            elif node.tag == "tag:yaml.org,2002:str" and ("{{" in node.value or "{%" in node.value):
                # Skip JS templates (button-card triple bracket blocks) and literal JS/HTML.
                if "[[[" not in node.value:
                    self.template(path, node.value, line + (1 if node.style in {"|", ">"} else 0))
            return
        if isinstance(node, SequenceNode):
            for child in node.value:
                self.walk(path, child, seen)
            return
        if not isinstance(node, MappingNode):
            return
        values = mapping(node)
        if "filename" in values:
            filename = literal(values["filename"])
            if filename and (filename.startswith("ui/") or filename.startswith("/config/ui/") or
                             filename.endswith((".yaml", ".yml")) and not path.is_relative_to("ui")):
                # Lovelace dashboard filenames are config-relative.
                # Other filename keys may refer to runtime data, so only flag missing for UI paths.
                target = self.relative(Path("configuration.yaml"), filename)
                if target in self.file_set:
                    self.edges[path].add(target)
                elif filename.startswith(("ui/", "/config/ui/")):
                    self.add("Missing dashboard reference", path, line, f"Filename: {filename}")
        if ("trigger" in values or "triggers" in values) and ("action" in values or "actions" in values):
            self.stats["automation_mappings"] += 1
            ident = values.get("id")
            if isinstance(ident, ScalarNode) and not ident.tag.startswith("!"):
                self.ids[("Duplicate automation ID", ident.value)].append((path, line))
        if not path.is_relative_to("ui"):
            ident = values.get("unique_id")
            if isinstance(ident, ScalarNode) and not ident.tag.startswith("!"):
                self.stats["unique_id_declarations"] += 1
                self.ids[("Repeated unique_id (review scope)", ident.value)].append((path, line))
        if literal(values.get("platform")) in {"time_pattern", "state"} or literal(values.get("trigger")) in {"time_pattern", "state"}:
            kind = literal(values.get("platform")) or literal(values.get("trigger"))
            if kind == "time_pattern":
                sec = values.get("seconds")
                if isinstance(sec, ScalarNode) and (sec.value == "*" or re.fullmatch(r"/(?:[1-9]|1[0-5])", sec.value)):
                    self.add("Performance review", path, line, "Time-pattern trigger every 15 seconds or less")
            elif not any(k in values for k in ("entity_id", "target")):
                self.add("Performance review", path, line, "State trigger without an explicit entity filter")
        if literal(values.get("event_type")) == "state_changed":
            self.add("Performance review", path, line, "state_changed event listener; review event filtering")
        for key, child in node.value:
            self.walk(path, key, seen)
            self.walk(path, child, seen)

    def load_stub(self):
        for name in ("fake_secrets.yaml", "fake-secrets.yaml"):
            path = self.root / name
            if not path.is_file() or path.is_symlink():
                continue
            try:
                node = yaml.compose(path.read_text(encoding="utf-8"), Loader=yaml.SafeLoader)
                if isinstance(node, MappingNode):
                    self.secret_keys = set(mapping(node))
                    self.stub_available = True
                    return
            except (yaml.YAMLError, OSError, UnicodeError):
                self.add("Fake secrets", Path(name), 1, "Unable to parse fake secrets mapping")
        self.add("Fake secrets", Path("fake_secrets.yaml"), 1, "No usable root fake secrets mapping; secret coverage not checked")

    def run(self):
        self.load_stub()
        self.stats["ui_yaml_files"] = sum(p.is_relative_to("ui") and p.suffix in {".yaml", ".yml"} for p in self.files)
        for path in self.files:
            try:
                source = (self.root / path).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                self.add("Read error", path, 1, "Unable to read UTF-8 file")
                continue
            if path.suffix == ".jinja":
                self.stats["jinja_files"] += 1
                self.stats["jinja_lines"] += len(source.splitlines())
                self.template(path, source, 1)
                continue
            self.stats["yaml_files"] += 1
            self.stats["yaml_lines"] += len(source.splitlines())
            try:
                for doc in yaml.compose_all(source, Loader=yaml.SafeLoader):
                    if doc is not None:
                        self.walk(path, doc, set())
            except yaml.YAMLError as exc:
                mark = getattr(exc, "problem_mark", None)
                self.add("YAML parse", path, mark.line + 1 if mark else 1, "Unable to parse YAML")
        for (kind, _ident), locations in self.ids.items():
            if len(locations) > 1:
                for path, line in locations:
                    others = [f"{p}:{n}" for p, n in locations if (p, n) != (path, line)]
                    self.add(kind, path, line, "Also declared at " + ", ".join(others[:8]))
        roots = {Path("configuration.yaml")}
        for name in self.ui_roots:
            p = self.relative(Path("configuration.yaml"), name)
            if p is not None and p in self.file_set:
                roots.add(p)
            else:
                self.add("Unresolved reference", Path("configuration.yaml"), 1, f"Explicit UI root not found: {name}")
        if Path("configuration.yaml") not in self.file_set:
            self.add("Unresolved reference", Path("configuration.yaml"), 1, "No tracked configuration.yaml; UI reachability may be incomplete")
        reachable = set()
        queue = list(roots)
        while queue:
            current = queue.pop()
            if current in reachable:
                continue
            reachable.add(current)
            queue.extend(self.edges[current] - reachable)
        self.stats["reachable_ui_yaml"] = sum(p.is_relative_to("ui") and p.suffix in {".yaml", ".yml"} for p in reachable)
        for p in sorted(self.file_set - reachable):
            if p.is_relative_to("ui") and p.suffix in {".yaml", ".yml"}:
                self.add("UI reachability candidate", p, 1, "Not reachable from known configuration/dashboard roots; review before removal")
        self.findings.sort()
        return self

    def changes(self):
        try:
            base = git(self.root, "rev-parse", "HEAD^").decode().strip()
            old = {Path(p) for p in git(self.root, "ls-tree", "-r", "--name-only", "-z", base).decode().split("\0") if p and allowed(Path(p))}
            new = {p for p in self.file_set}
            added = removed = 0
            # Disable rename detection so old and new paths can be filtered independently.
            output = git(self.root, "diff", "--no-renames", "--numstat", "-z", base, "HEAD")
            for row in output.decode("utf-8", "replace").split("\0"):
                parts = row.split("\t", 2)
                if len(parts) == 3 and allowed(Path(parts[2])) and parts[0].isdigit() and parts[1].isdigit():
                    added += int(parts[0])
                    removed += int(parts[1])
            return {"base": base[:12], "files_added": len(new-old), "files_removed": len(old-new),
                    "lines_added": added, "lines_removed": removed}
        except (subprocess.CalledProcessError, FileNotFoundError, UnicodeError):
            return None

    def report(self, out: Path):
        out.mkdir(parents=True, exist_ok=True)
        counts = collections.Counter(f.category for f in self.findings)
        changes = self.changes()
        def safe(s):
            return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("\n", " ")
        lines = ["# Home Assistant configuration audit", "",
                 f"Scope: {self.mode}; vendor, runtime and secrets files excluded.", "",
                 "| Metric | Value |", "|---|---:|"]
        for key in ("yaml_files", "yaml_lines", "jinja_files", "jinja_lines", "jinja_templates", "ui_yaml_files",
                    "reachable_ui_yaml", "automation_mappings", "unique_id_declarations", "include_directives"):
            lines.append(f"| {key.replace('_', ' ').title()} | {self.stats[key]:,} |")
        if changes:
            lines += ["", f"Compared with parent commit `{changes['base']}`: "
                       f"+{changes['files_added']} / -{changes['files_removed']} files, "
                       f"+{changes['lines_added']} / -{changes['lines_removed']} lines."]
        lines += ["", "## Findings (advisory)", "", "| Category | Count |", "|---|---:|"]
        lines += [f"| {safe(k)} | {v} |" for k, v in sorted(counts.items())] or ["| None detected | 0 |"]
        lines += ["", "Static checks are not runtime validation. UI reachability is incomplete if dashboards are registered in storage, referenced dynamically, or use external roots. Repeated unique IDs may be valid across domains/platforms. Fake secrets may resolve from nested files.", "",
                  "Full report and machine-readable findings are available as a workflow artifact."]
        (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        full = lines + [""]
        for category in sorted(counts):
            full.extend([f"## {safe(category)}", "", "| File | Line | Finding |", "|---|---:|---|"])
            for f in self.findings:
                if f.category == category:
                    full.append(f"| {safe(f.file)} | {f.line} | {safe(f.message)} |")
            full.append("")
        (out / "report.md").write_text("\n".join(full) + "\n", encoding="utf-8")
        (out / "report.json").write_text(json.dumps({"scope": self.mode, "metrics": dict(self.stats),
            "counts": dict(counts), "changes": changes, "findings": [f._asdict() for f in self.findings]}, indent=2) + "\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--ui-root", action="append", default=[], help="Additional config-relative dashboard root; repeat as required")
    args = parser.parse_args()
    roots = args.ui_root
    root_file = args.root / ".github/ha-ci/ui-roots.txt"
    if root_file.is_file():
        roots += [line.strip() for line in root_file.read_text().splitlines()
                  if line.strip() and not line.lstrip().startswith("#")]
    Audit(args.root, roots).run().report(args.out)

if __name__ == "__main__":
    main()
