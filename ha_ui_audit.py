#!/usr/bin/env python3
"""Read-only static inventory of HA YAML dashboard files.

Run from /config: python3 ha_ui_audit.py > /tmp/ha_ui_audit.txt
Requires PyYAML (also installed with yamllint). Use --entry to add dashboard
roots; --only-entry disables automatic discovery. --ui defaults to ui.
No files are deleted, edited or moved. Results are candidates, not proof
that a file is safe to remove. See --help.
"""
import argparse
from collections import defaultdict, deque
import os
from pathlib import Path
import sys
try:
    import yaml
    from yaml.nodes import ScalarNode, MappingNode, SequenceNode
except ImportError:
    sys.exit("PyYAML required. Use the Python environment containing yamllint.")

TAGS = {"!include", "!include_dir_list", "!include_dir_named",
        "!include_dir_merge_list", "!include_dir_merge_named"}
SKIP = {".git", ".storage", ".cloud", "custom_components", "www", "deps",
        "node_modules", "venv", ".venv", "backups", ".ha-yamlfix-backup",
        "zigbee2mqtt", "esphome", "notebooks"}
SECRET = {"secrets.yaml", "secrets.yml", "fake_secrets.yaml"}

def yaml_files(folder, suffixes=(".yaml", ".yml"), exclude=frozenset()):
    for current, dirs, files in os.walk(folder, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in exclude
                         and not (Path(current)/d).is_symlink())
        for name in sorted(files):
            p = Path(current)/name
            if (not name.startswith(".") and name not in SECRET
                    and p.suffix in suffixes and (not p.is_symlink() or p.is_file())):
                yield p

def walk_nodes(nodes):
    # Alias references can make recursive YAML objects. Avoid endless loops.
    pending = list(reversed(nodes))
    seen = set()
    while pending:
        n = pending.pop()
        if n is None or id(n) in seen:
            continue
        seen.add(id(n))
        yield n
        if isinstance(n, MappingNode):
            pending.extend(reversed([v for pair in n.value for v in pair]))
        elif isinstance(n, SequenceNode):
            pending.extend(reversed(n.value))

def fields(n):
    if not isinstance(n, MappingNode):
        return {}
    return {k.value: v for k, v in n.value if isinstance(k, ScalarNode)}

class Audit:
    def __init__(self, root):
        self.root = root.resolve()
        self.cache = {}
        self.graph = {}
        self.issues = defaultdict(set)
        self.registry = set()
        self.roots = set()

    def label(self, p):
        try: return str(p.relative_to(self.root))
        except ValueError: return str(p)

    def path(self, value, base):
        p = Path(value)
        if p.is_absolute():
            if p == Path("/config") or Path("/config") in p.parents:
                p = self.root / p.relative_to("/config")
        else:
            p = base / p
        p = p.resolve()
        if not p.is_relative_to(self.root):
            raise ValueError("path outside configuration root")
        if p.name in SECRET:
            raise ValueError("secret file intentionally excluded")
        return p

    def parse(self, p):
        if p in self.cache:
            return self.cache[p]
        try:
            if not p.is_relative_to(self.root) or p.name in SECRET:
                raise ValueError("outside root or secret")
            docs = list(yaml.compose_all(p.read_text(encoding="utf-8-sig")))
        except (OSError, UnicodeError, yaml.YAMLError, ValueError, RecursionError) as e:
            mark = getattr(e, "problem_mark", None)
            detail = f" line {mark.line+1}" if mark else ""
            self.issues[p].add(f"Cannot parse/read ({type(e).__name__}{detail})")
            docs = []
        self.cache[p] = docs
        return docs

    def targets(self, n, source):
        if not isinstance(n, ScalarNode) or n.tag not in TAGS:
            return []
        line = n.start_mark.line + 1
        try:
            p = self.path(n.value, source.parent)
            if n.tag == "!include":
                if not p.is_file():
                    self.issues[source].add(f"line {line}: missing include {self.label(p)}")
                    return []
                return [p]
            if not p.is_dir():
                self.issues[source].add(f"line {line}: missing include directory {self.label(p)}")
                return []
            # HA directory includes recurse and select .yaml (not .yml).
            result = []
            for f in yaml_files(p, (".yaml",)):
                real = f.resolve()
                if real.is_relative_to(self.root) and real.name not in SECRET:
                    result.append(real)
                else:
                    self.issues[source].add(f"line {line}: excluded directory member {self.label(f)}")
            return sorted(set(result))
        except (ValueError, OSError, RuntimeError):
            self.issues[source].add(f"line {line}: unresolved include path")
            return []

    def edges(self, p):
        if p not in self.graph:
            result = set()
            for n in walk_nodes(self.parse(p)):
                result.update(self.targets(n, p))
            self.graph[p] = result
        return self.graph[p]

    def closure(self, roots):
        found = set()
        pending = deque(sorted(roots))
        while pending:
            p = pending.popleft()
            if p in found: continue
            found.add(p)
            pending.extend(sorted(self.edges(p)-found))
        return found

    def add_root(self, name, source, base=None):
        try:
            p = self.path(name, self.root if base is None else base)
            if not p.is_file(): raise FileNotFoundError
            self.roots.add(p)
        except (ValueError, OSError, RuntimeError):
            self.issues[source].add(f"Unresolved dashboard entry: {name}")

    def discover(self):
        config = self.root/"configuration.yaml"
        if not config.exists():
            self.issues[config].add("Automatic dashboard discovery unavailable; supply --entry")
            return
        # Discover the top-level lovelace configuration, following only its
        # includes; avoid treating unrelated integration filenames as roots.
        pending = []
        for doc in self.parse(config):
            for k,v in fields(doc).items():
                if k == "lovelace" or k.startswith("lovelace "):
                    pending.append((config,v))
        seen = set()
        while pending:
            source,node = pending.pop()
            if (source,id(node)) in seen: continue
            seen.add((source,id(node)))
            for n in walk_nodes([node]):
                if isinstance(n, MappingNode):
                    f = fields(n)
                    filename = f.get("filename")
                    mode = f.get("mode")
                    if isinstance(filename,ScalarNode) and filename.tag.endswith(":str"):
                        if not isinstance(mode,ScalarNode) or mode.value == "yaml":
                            self.add_root(filename.value,source)
                    # Legacy main dashboard configuration.
                    if n is node and isinstance(mode,ScalarNode) and mode.value=="yaml" and filename is None:
                        # Only use default if no explicit filename and file exists.
                        if (self.root/"ui-lovelace.yaml").is_file():
                            self.roots.add((self.root/"ui-lovelace.yaml").resolve())
                if isinstance(n, ScalarNode) and n.tag in TAGS:
                    for target in self.targets(n,source):
                        self.registry.add(target)
                        pending.extend((target,d) for d in self.parse(target))

    def report(self, ui, scan_external=True):
        inventory = {p.resolve() for p in yaml_files(ui) if p.resolve().is_relative_to(ui)}
        used = self.closure(self.roots | self.registry)
        reachable = inventory & used
        unused = inventory - reachable
        # Inspect every UI file, including disconnected chains. Inbound
        # references alone do not make a file reachable from a dashboard.
        for p in sorted(inventory): self.edges(p)
        external = set()
        if scan_external:
            for p in yaml_files(self.root, exclude=SKIP):
                p=p.resolve()
                if p in inventory or p in used: continue
                if not p.is_relative_to(self.root): continue
                external.update(self.edges(p) & inventory)
            external = self.closure(external) & unused
        candidates = unused - external
        rev = defaultdict(set)
        for p, children in self.graph.items():
            for c in children:
                if c in inventory: rev[c].add(p)
        orphan_roots = {p for p in candidates if not (rev[p] & candidates)}
        print("HOME ASSISTANT UI YAML AUDIT (READ ONLY)")
        print("Config:",self.root)
        print("UI directory:",ui)
        print("External YAML reference scan:", "enabled" if scan_external else "disabled")
        print("\nDASHBOARD ENTRY FILES")
        for p in sorted(self.roots): print(" ", self.label(p))
        print("\nSUMMARY")
        print(" UI YAML files:                       ",len(inventory))
        print(" Reachable from dashboard/registry:  ",len(reachable))
        print(" Not reachable from known dashboards:",len(unused))
        print("   Possibly referenced outside UI:   ",len(external))
        print("   Candidate unused:                  ",len(candidates))
        print("   Candidate roots (no inbound link): ",len(orphan_roots))
        print(" Parse/include issues (all scanned):  ",sum(map(len,self.issues.values())))
        if any(p in used or p == self.root/"configuration.yaml" or p in self.registry for p in self.issues):
            print(" WARNING: known root graph has issues; unused results may be incomplete.")
        groups=defaultdict(lambda:[0,0,0])
        for p in inventory:
            d=p.relative_to(ui).parts[0] if p.parent!=ui else "(root)"
            groups[d][0]+=1
            groups[d][1]+=p in reachable
            groups[d][2]+=p in candidates
        print("\nDIRECTORY BREAKDOWN (total / reachable / candidate)")
        for d, counts in sorted(groups.items()): print(" ",d,":", " / ".join(map(str,counts)))
        def section(title, files, parents=False):
            print(f"\n{title} ({len(files)})")
            for p in sorted(files):
                print(self.label(p))
                if parents:
                    for parent in sorted(rev[p]):
                        print("    included by:",self.label(parent))
        section("CANDIDATE ROOTS (not included by other candidates)", orphan_roots)
        section("ALL CANDIDATE UNUSED FILES (including disconnected dependencies)",candidates,True)
        section("NOT REACHABLE, BUT POSSIBLY REFERENCED OUTSIDE UI",external,True)
        section("REACHABLE UI FILES",reachable)
        print("\nPARSE AND INCLUDE ISSUES")
        for p,items in sorted(self.issues.items()):
            for item in sorted(items): print(self.label(p)+": "+item)
        print("\nLIMITS")
        print(" Static YAML include analysis only. Review discovered entry files.")
        print(" Does not evaluate custom cards, templates, storage dashboards, dynamic")
        print(" paths, runtime usage, or unused individual templates within included files.")
        print(" External scan considers all eligible YAML, even unconfigured files.")
        print(" This intentionally errs toward retaining files. No deletion is supported.")
        return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path.cwd(),help="HA configuration directory")
    p.add_argument("--ui",default="ui",help="directory to audit, relative to root")
    p.add_argument("--entry",action="append",default=[],help="additional YAML dashboard entry (repeatable)")
    p.add_argument("--only-entry",action="store_true",help="skip automatic discovery; use --entry only")
    p.add_argument("--skip-external",action="store_true",help="skip possible references from non-UI YAML")
    a=p.parse_args()
    audit=Audit(a.root)
    try: ui=audit.path(a.ui,audit.root)
    except ValueError as e: p.error(str(e))
    if not ui.is_dir(): p.error(f"UI directory not found: {ui}")
    if not a.only_entry: audit.discover()
    for e in a.entry: audit.add_root(e,audit.root/"configuration.yaml")
    if not audit.roots:
        for source,issues in audit.issues.items():
            for issue in issues: print(f"{audit.label(source)}: {issue}",file=sys.stderr)
        p.error("No dashboard roots found. Supply --entry with your main YAML dashboard file(s).")
    return audit.report(ui,not a.skip_external)

if __name__=="__main__":
    sys.exit(main())
