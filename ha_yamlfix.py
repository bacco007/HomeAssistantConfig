#!/usr/bin/env python3
"""Conservative, opt-in whitespace fixes for YAML. No YAML constructors run."""
from __future__ import annotations

import argparse
import difflib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

try:
    import yaml
    from yaml import tokens as T
except ImportError:
    sys.exit("Install yamllint (which includes PyYAML) in this Python environment.")

# Hard exclusions are a second safety layer beside yamllint's ignore settings.
BLOCK_DIRS = {
    ".git", ".storage", ".cloud", ".ha-yamlfix-backup", "custom_components",
    "www", ".venv", "venv", "deps", "node_modules", "backups",
}
BLOCK_FILES = {"secrets.yaml", "fake_secrets.yaml", "known_devices.yaml"}
HSPACE = re.compile(r"[ \t]*\Z")


def fingerprint(text: str) -> tuple:
    """Compare syntax events without constructing HA tags or coercing scalars.

    Keep node style, order, implicitness, anchors, aliases, tags, exact decoded
    scalar values, versions and tag directives. Only ignore source positions
    and explicitness of document markers (not the number of documents).
    """
    result = []
    for event in yaml.parse(text):
        fields = vars(event).copy()
        fields.pop("start_mark", None)
        fields.pop("end_mark", None)
        if isinstance(event, (yaml.DocumentStartEvent, yaml.DocumentEndEvent)):
            fields.pop("explicit", None)
        # PyYAML denotes indentless block sequences with None rather than False.
        # Both represent the same block collection, not flow style.
        if isinstance(event, yaml.SequenceStartEvent) and fields.get("flow_style") is None:
            fields["flow_style"] = False
        result.append((type(event).__name__, fields))
    return tuple(result)


def tokens(text):
    return list(yaml.scan(text))


def apply_edits(text, edits):
    # Deduplicate edits and refuse overlaps, including overlapping insertions.
    work = sorted(set(edits), key=lambda e: (e[0], e[1]))
    last = -1
    out = []
    cursor = 0
    for start, end, value in work:
        if start < last:
            raise ValueError("overlapping formatting edits")
        out.extend((text[cursor:start], value))
        cursor, last = end, end
    out.append(text[cursor:])
    return "".join(out)


def trim_and_blank_lines(text):
    # Protect all scalar spans, including literal, folded, quoted and multiline
    # plain strings. In particular, preserve keep-chomp and indented blank lines.
    scalar_spans = [(t.start_mark.index, t.end_mark.index)
                    for t in tokens(text) if isinstance(t, T.ScalarToken)]
    result = []
    pos = 0
    ix = 0
    blank_run = 0
    seen_content = False
    for line in text.splitlines(keepends=True):
        end = pos + len(line)
        while ix < len(scalar_spans) and scalar_spans[ix][1] <= pos:
            ix += 1
        intersects = ix < len(scalar_spans) and scalar_spans[ix][0] < end
        # Trim only suffixes outside scalar spans, including after a scalar
        # that ends earlier on the same line. Never trim block scalar lines.
        has_lf = line.endswith("\n")
        raw = line[:-1] if has_lf else line
        trimmed = raw.rstrip(" \t")
        trim_start = pos + len(trimmed)
        protected_suffix = False
        if intersects:
            j = ix
            while j < len(scalar_spans) and scalar_spans[j][0] < end:
                a, b = scalar_spans[j]
                if a < pos + len(raw) and b > trim_start:
                    protected_suffix = True
                    break
                j += 1
        if not protected_suffix:
            raw = trimmed
        # Blank lines intersecting scalars are kept exactly.
        blank = not raw.strip()
        if blank and not intersects:
            blank_run += 1
            if not seen_content or blank_run > 1:
                pos = end
                continue
        else:
            blank_run = 0
            seen_content = True
        result.append(raw + ("\n" if has_lf else ""))
        pos = end
    return "".join(result)


def normalize_token_spacing(text):
    # Work only on actual YAML punctuation tokens and horizontal whitespace.
    # Never treat colons, commas, braces, brackets, or hyphens inside scripts
    # and templates as YAML punctuation.
    visible = [t for t in tokens(text) if t.end_mark.index > t.start_mark.index]
    edits = []
    def gap(a, b, value, max_only=False):
        if a is None or b is None or a.end_mark.line != b.start_mark.line:
            return
        i, j = a.end_mark.index, b.start_mark.index
        old = text[i:j]
        if i > j or not HSPACE.fullmatch(old):
            return
        if max_only and len(old) <= len(value):
            return
        if old != value:
            edits.append((i, j, value))
    for i, tok in enumerate(visible):
        before = visible[i-1] if i else None
        after = visible[i+1] if i+1 < len(visible) else None
        if isinstance(tok, T.ValueToken):
            gap(before, tok, "")
            gap(tok, after, " ", max_only=True)
        elif isinstance(tok, T.FlowEntryToken):
            gap(before, tok, "")
            if not isinstance(after, (T.FlowMappingEndToken, T.FlowSequenceEndToken)):
                gap(tok, after, " ")
        elif isinstance(tok, T.BlockEntryToken):
            gap(tok, after, " ", max_only=True)
        elif isinstance(tok, T.FlowSequenceStartToken):
            if not isinstance(after, T.FlowSequenceEndToken):
                gap(tok, after, "")
        elif isinstance(tok, T.FlowSequenceEndToken):
            if not isinstance(before, T.FlowSequenceStartToken):
                gap(before, tok, "")
        elif isinstance(tok, T.FlowMappingStartToken):
            if not isinstance(after, T.FlowMappingEndToken):
                gap(tok, after, " ", max_only=True)
        elif isinstance(tok, T.FlowMappingEndToken):
            if not isinstance(before, T.FlowMappingStartToken):
                gap(before, tok, " ", max_only=True)
    # Keep only unambiguous gap fixes. Two rules can target the same gap, e.g.
    # a comma before a closing bracket. Identical edits are safe; conflicts skip.
    grouped = {}
    for i,j,v in edits:
        grouped.setdefault((i,j),set()).add(v)
    return apply_edits(text, [(i,j,next(iter(vs))) for (i,j),vs in grouped.items() if len(vs)==1])


def add_document_start(text):
    toks = tokens(text)
    if any(isinstance(t, T.DocumentStartToken) for t in toks):
        return text
    if not any(isinstance(t, (T.ScalarToken, T.FlowMappingStartToken,
                               T.FlowSequenceStartToken, T.BlockEntryToken,
                               T.TagToken, T.AliasToken)) for t in toks):
        return text
    return "---\n" + text


def normalize_indentation(text):
    """Reindent parseable block structures to two spaces, preserving scalar content.

    Deliberately avoid interpreting malformed YAML, explicit complex keys,
    and unusual inline layout. The caller compares the complete event stream.
    """
    events = iter(yaml.parse(text))
    dash_tokens = iter(t for t in tokens(text) if isinstance(t, T.BlockEntryToken))
    lines = text.splitlines(keepends=True)
    desired = {}
    spans = []

    def request(mark, col):
        if mark.line >= len(lines):
            return
        prefix = lines[mark.line][:mark.column]
        if not prefix.strip():
            old = desired.setdefault(mark.line, col - mark.column)
            if old != col - mark.column:
                raise ValueError("conflicting indentation")

    def span(start, end):
        if end.line > start.line:
            spans.append((start.line, end.line + int(end.column > 0)))

    def node(ev, col):
        if isinstance(ev, (yaml.ScalarEvent, yaml.AliasEvent)):
            request(ev.start_mark, col)
            span(ev.start_mark, ev.end_mark)
            return
        if not isinstance(ev, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
            raise ValueError("unexpected node")
        if ev.flow_style:
            request(ev.start_mark, col)
            depth = 1
            while depth:
                item = next(events)
                if isinstance(item, (yaml.MappingStartEvent, yaml.SequenceStartEvent)):
                    depth += 1
                elif isinstance(item, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
                    depth -= 1
            span(ev.start_mark, item.end_mark)
            return
        if isinstance(ev, yaml.MappingStartEvent):
            while True:
                key = next(events)
                if isinstance(key, yaml.MappingEndEvent):
                    return
                if not isinstance(key, (yaml.ScalarEvent, yaml.AliasEvent)):
                    raise ValueError("complex mapping key")
                if key.start_mark.line != key.end_mark.line:
                    raise ValueError("multiline mapping key")
                request(key.start_mark, col)
                val = next(events)
                node(val, col + 2)
        else:
            while True:
                item = next(events)
                if isinstance(item, yaml.SequenceEndEvent):
                    return
                dash = next(dash_tokens)
                if dash.start_mark.index > item.start_mark.index:
                    raise ValueError("unmatched sequence entry")
                request(dash.start_mark, col)
                node(item, col + 2)

    for ev in events:
        if isinstance(ev, yaml.DocumentStartEvent):
            node(next(events), 0)
        elif not isinstance(ev, (yaml.StreamStartEvent, yaml.DocumentEndEvent,
                                 yaml.StreamEndEvent)):
            raise ValueError("unexpected document event")

    # Shift continuation lines together with their scalar or flow header.
    # Never change scalar-relative indentation. The event guard also checks
    # decoded values and styles, including literal/folded and quoted strings.
    for first, stop in spans:
        shift = desired.get(first, 0)
        if shift:
            for line_no in range(first + 1, min(stop, len(lines))):
                if not lines[line_no].strip():
                    continue
                old = desired.setdefault(line_no, shift)
                if old != shift:
                    raise ValueError("overlapping indentation spans")

    for line_no, shift in desired.items():
        if shift > 0:
            lines[line_no] = " " * shift + lines[line_no]
        elif shift < 0:
            if not lines[line_no].startswith(" " * -shift):
                raise ValueError("cannot safely remove indentation")
            lines[line_no] = lines[line_no][-shift:]
    return "".join(lines)


def fix(text, fix_indentation=False):
    base = fingerprint(text)  # Invalid syntax raises before any write.
    result = text
    stages = (
        lambda x: x.replace("\r\n", "\n").replace("\r", "\n"),
        trim_and_blank_lines,
        *((normalize_indentation,) if fix_indentation else ()),
        normalize_token_spacing,
        add_document_start,
        lambda x: x if not x or x.endswith("\n") else x+"\n",
    )
    for stage in stages:
        # A candidate that cannot be parsed or changes ANY syntax event is skipped.
        try:
            candidate = stage(result)
            if candidate != result and fingerprint(candidate) == base:
                result = candidate
        except (yaml.YAMLError, ValueError, StopIteration):
            continue
    assert fingerprint(result) == base
    return result


def eligible(root, name):
    path = root / name
    try:
        relative = path.relative_to(root)
    except ValueError:
        return None
    if any(part in BLOCK_DIRS or part == ".." for part in relative.parts):
        return None
    if path.name in BLOCK_FILES or path.name.startswith("._"):
        return None
    if path.suffix not in (".yaml",".yml") or path.is_symlink():
        return None
    if path.resolve() != path.absolute() or not path.is_file():
        return None
    if path.stat().st_nlink != 1:  # Do not replace hard-linked files.
        return None
    return path


def atomic_write(path, data, expected):
    if path.read_bytes() != expected:
        raise RuntimeError("File changed since inspection; skipped")
    old_stat = path.stat()
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".ha-yamlfix-",
                                         delete=False) as stream:
            temp = Path(stream.name)
            os.fchmod(stream.fileno(), stat.S_IMODE(old_stat.st_mode))
            if hasattr(os, "fchown"):
                fs = os.fstat(stream.fileno())
                if (fs.st_uid,fs.st_gid) != (old_stat.st_uid,old_stat.st_gid):
                    os.fchown(stream.fileno(), old_stat.st_uid, old_stat.st_gid)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if path.is_symlink() or path.read_bytes() != expected:
            raise RuntimeError("File changed since inspection; skipped")
        os.replace(temp,path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path.cwd(),help="HA repository root")
    p.add_argument("--config",type=Path,default=Path(".yamllint"),help="yamllint config relative to root")
    p.add_argument("--apply",action="store_true",help="write verified changes; default is dry run")
    p.add_argument("--fix-indentation", action="store_true", help="also reindent parseable block YAML to two spaces")
    p.add_argument("--diff",action="store_true",help="show unified diff of proposed changes")
    p.add_argument("paths",nargs="*",help="optional paths under root; default: all linted YAML")
    args=p.parse_args()
    root=args.root.resolve()
    config=(root / args.config).resolve()
    if not config.is_file():
        p.error(f"configuration not found: {config}")
    cmd=["yamllint","-c",str(config),"--list-files",*(args.paths or ["."])]
    try:
        proc=subprocess.run(cmd,cwd=root,text=True,check=True,capture_output=True)
    except FileNotFoundError:
        p.error("yamllint not found on PATH")
    except subprocess.CalledProcessError as exc:
        p.error(exc.stderr.strip() or "yamllint file enumeration failed")
    files=sorted(set(proc.stdout.splitlines()))
    changed=skipped=errors=examined=0
    backup_dir=None
    for name in files:
        path=eligible(root,name)
        if path is None:
            skipped+=1
            continue
        relative=path.relative_to(root)
        examined+=1
        try:
            original=path.read_bytes()
            if original.startswith(b"\xef\xbb\xbf"):
                print(f"SKIP {relative}: UTF-8 BOM; review manually")
                skipped+=1
                continue
            text=original.decode("utf-8")
            if re.search(r"#\s*yamllint\s+disable", text):
                print(f"SKIP {relative}: explicit yamllint disable directive")
                skipped+=1
                continue
            candidate=fix(text, fix_indentation=args.fix_indentation)
            if candidate==text:
                continue
            if args.diff:
                print("".join(difflib.unified_diff(text.splitlines(keepends=True),
                    candidate.splitlines(keepends=True),fromfile=str(relative),
                    tofile=str(relative)+" (fixed)")),end="")
            if args.apply:
                if backup_dir is None:
                    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
                    backup_dir=root/".ha-yamlfix-backup"/stamp
                    backup_dir.mkdir(mode=0o700,parents=True,exist_ok=False)
                dest=backup_dir/relative
                dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
                dest.write_bytes(original)
                shutil.copymode(path,dest)
                atomic_write(path,candidate.encode("utf-8"),original)
            changed+=1
            print(f"{'FIXED' if args.apply else 'WOULD FIX'} {relative}")
        except (yaml.YAMLError,UnicodeError,ValueError,OSError,RuntimeError) as exc:
            # Don't print parser excerpts that may expose secrets embedded in YAML.
            mark=getattr(exc,"problem_mark",None)
            where=f" at line {mark.line+1}" if mark else ""
            print(f"SKIP {relative}: {type(exc).__name__}{where}; review manually")
            errors+=1
    print(f"\n{'APPLY' if args.apply else 'DRY RUN'}: {examined} examined; "
          f"{changed} {'changed' if args.apply else 'would change'}; {skipped} skipped; "
          f"{errors} errors.")
    if backup_dir:
        print(f"Original changed files saved to {backup_dir}")
    print("Run yamllint again for remaining issues. No syntax errors or semantic changes were auto-repaired.")
    return int(errors>0)


if __name__=="__main__":
    sys.exit(main())
