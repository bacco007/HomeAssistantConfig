#!/usr/bin/env python3
"""Read-only Home Assistant usage audit; Python 3.9+, standard library only."""
import argparse
import collections as C
import csv
import fnmatch
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

EXT={".yaml",".yml",".jinja",".j2",".py",".js",".ts",".json",".sh"}
SKIP=set(".git .storage .cloud .ssh .cache .backup .haca-backups .haca_history .haca_battery_history haca_reports .mypy_cache __pycache__ deps node_modules temp backups backup notebooks tts image images_cache zigbee2mqtt esphome themes logs custom_components_dev www custom_components .github handy-code gtfs_static_cache f1_replay_cache .ha-yamlfix-backup xmltv venv .venv".split())
FOUNDATION=set("homeassistant default_config frontend lovelace http api websocket_api auth system_health recorder history logbook automation script scene template group mqtt mobile_app backup hassio hacs network logger cloud person zone sun time_date input_boolean input_number input_select input_text input_datetime counter timer utility_meter integration statistics influxdb pyscript command_line rest rest_command shell_command file system_log persistent_notification config energy schedule tag device_tracker".split())
COMMON=set("sensor binary_sensor switch light button number select text update weather camera media_player climate cover fan vacuum lock alarm_control_panel event calendar geo_location remote siren water_heater humidifier image todo stt tts notify device_tracker automation script scene group person zone input_boolean input_button input_number input_text input_select input_datetime counter timer sun schedule lawn_mower valve conversation assist_satellite".split())
INC=re.compile(r"""!(include(?:_dir_(?:merge_)?(?:list|named))?)\s+(?:"([^"]+)"|'([^']+)'|([^\s#},\]]+))""")
IMPORT=re.compile(r"""\{%[-]?\s*(?:from|import|include)\s+['"]([^'"]+\.(?:jinja|j2))['"]""")
FILENAME=re.compile(r"""^\s*filename\s*:\s*['"]?([^'"#\s]+\.ya?ml)""")
EXACT=re.compile(r"(?<![\w.])([a-z][a-z0-9_]*\.[a-z0-9_]+)(?![\w.*?\[])")
STATE=re.compile(r"\bstates\.([a-z][a-z0-9_]*\.[a-z0-9_]+)\b")
GLOB=re.compile(r"(?<![\w.])([a-z][a-z0-9_]*\.[a-z0-9_*?]*[*?][a-z0-9_*?]*)(?![\w.])")
SERVICE=re.compile(r"""(?:\b(?:action|service)\s*['"]?\s*:\s*['"]?|\bcall_service\s*\(\s*['"])([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)""")
JS_SERVICE=re.compile(r"""\bcallService\s*\(\s*['"]([a-z0-9_]+)['"]\s*,\s*['"]([a-z0-9_]+)['"]""")
INTEG=re.compile(r"""(?:\bintegration_entities\s*\(\s*['"]|\bintegration\s*['"]?\s*:\s*['"]?)([a-z][a-z0-9_]+)\b""")
FUNC_SCOPE=re.compile(r"""\b(device_entities|area_entities|label_entities|label_devices|label_areas|config_entry_attr|config_entry_state)\s*\(\s*['"]([^'"]+)['"]""")
KEY_SCOPE=re.compile(r"""\b(device_id|area_id|label_id|config_entry_id|entry_id|area|label|device)\s*['"]?\s*:\s*(?:"([^"]+)"|'([^']+)'|([a-zA-Z0-9_-]+))""")
SCOPE={"device_id":"device","device":"device","device_entities":"device","area":"area","area_id":"area","area_entities":"area","label":"label","label_id":"label","label_entities":"label","label_devices":"label","label_areas":"label","config_entry_id":"entry","entry_id":"entry","config_entry_attr":"entry","config_entry_state":"entry"}
DYNAMIC=re.compile(r"""\b(?:states(?:\.[a-z_]+)?\s*\||in\s+states(?:\.[a-z_]+)?\b|states\s*\[[^'"]|(?:states|state_attr|is_state|has_value|expand|integration_entities|device_entities|area_entities|label_entities)\s*\(\s*[^'"\s)]|regex_search\s*\(|regex_match\s*\(|hass\.states\s*\[|Object\.(?:keys|values|entries)\s*\(\s*hass\.states|(?:domain|device_class)\s*:\s*[a-z_]+|(?:entity_id|name)\s*:\s*/|(?:entity_id|entity)\s*:\s*[^#]*\{[{%])""")

def within(p,root):
    try: return p.relative_to(root)
    except ValueError: return None

def skip_file(p):
    n=p.name.lower()
    return (n.startswith((".","secrets","fake_secrets")) or n in
            {"known_devices.yaml","google_calendars.yaml","flows_cred.json","manifest.json","package-lock.json","package.json"}
            or any(t in n for t in ("_cred.json","token","password","private_key",".bak",".backup"))
            or n.endswith((".min.js",".map",".log")) or p.resolve()==Path(__file__).resolve())

def source_lines(p):
    s=p.read_text(encoding="utf-8",errors="replace")
    if p.suffix==".json" or p.parent.name==".storage":
        try: s=json.dumps(json.loads(s),ensure_ascii=False,indent=2)
        except (ValueError,RecursionError): pass
    for i,line in enumerate(s.splitlines(),1):
        if not line.lstrip().startswith(("#","//")):
            yield i,line

def csv_write(p,fields,rows):
    with p.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f);w.writerow(fields)
        for row in rows:
            w.writerow(["'"+v if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")) else v for v in row])

def audit(args):
    root=Path(args.config).resolve()
    out=Path(args.output).resolve() if args.output else root/"temp"/"ha_usage_audit"
    if not (root/"configuration.yaml").is_file(): raise RuntimeError("configuration.yaml not found")
    if within(root,out) is not None or within(out,root/".storage") is not None:
        raise RuntimeError("Choose a dedicated report directory, not configuration root or .storage")
    warnings=[]; skipped=[]; missing=[]; files={}
    def reg(filename,key,required=False):
        try:
            rows=json.loads((root/".storage"/filename).read_text())["data"].get(key,[])
            if not isinstance(rows,list): raise ValueError("not a list")
            return [r for r in rows if isinstance(r,dict)]
        except (OSError,ValueError,KeyError,TypeError) as e:
            if required: raise RuntimeError(f"Cannot read required registry {filename}: {type(e).__name__}") from None
            warnings.append(f"Optional registry unavailable: {filename} ({type(e).__name__})")
            return []
    ents=reg("core.entity_registry","entities",True)
    entries=reg("core.config_entries","entries",True)
    devices=reg("core.device_registry","devices")
    areas=reg("core.area_registry","areas")
    labels=reg("core.label_registry","labels")
    live={}
    if args.live:
        token=os.getenv("HA_TOKEN") or os.getenv("SUPERVISOR_TOKEN")
        url=os.getenv("HA_URL") or ("http://supervisor/core" if not os.getenv("HA_TOKEN") else "")
        if not token or not url: raise RuntimeError("--live requires HA_URL and HA_TOKEN, or SUPERVISOR_TOKEN")
        try:
            with urlopen(Request(url.rstrip("/")+"/api/states",headers={"Authorization":"Bearer "+token}),timeout=30) as response:
                data=json.load(response)
            if not isinstance(data,list): raise ValueError("Invalid states response")
            live={r["entity_id"]:r.get("state") if r.get("state") in ("unknown","unavailable") else "present"
                  for r in data if isinstance(r,dict) and isinstance(r.get("entity_id"),str)}
        except Exception as e: raise RuntimeError("Live state request failed: "+type(e).__name__) from None
    E={r["entity_id"]:r for r in ents if isinstance(r.get("entity_id"),str)}
    for e in live:E.setdefault(e,{"entity_id":e,"platform":"(runtime only)"})
    CE={r["entry_id"]:r for r in entries if r.get("entry_id")}
    DV={r["id"]:r for r in devices if r.get("id")}
    DOM={r.get("domain") for r in entries if r.get("domain")}
    EDOM={e.split(".")[0] for e in E}|COMMON
    scope=C.defaultdict(set);aliases=C.defaultdict(set); groups=C.defaultdict(set); entry_groups=C.defaultdict(set)
    def integration(r):return CE.get(r.get("config_entry_id"),{}).get("domain") or r.get("platform") or "(unknown)"
    for r in areas:
        for v in [r.get("id"),r.get("name"),*(r.get("aliases") or [])]:
            if v:aliases["area",str(v).casefold()].add(r.get("id"))
    for r in labels:
        for v in [r.get("label_id"),r.get("id"),r.get("name")]:
            if v:aliases["label",str(v).casefold()].add(r.get("label_id") or r.get("id"))
    for e,r in E.items():
        d=DV.get(r.get("device_id"),{});domain=integration(r)
        groups[domain].add(e);DOM.add(domain)
        entry=r.get("config_entry_id")
        if entry:entry_groups[entry].add(e)
        for typ,ids in [("entry",[entry]),("device",[r.get("device_id")]),("area",[r.get("area_id") or d.get("area_id")]),("label",list(r.get("labels") or [])+list(d.get("labels") or []))]:
            for v in ids:
                if v:scope[typ,str(v)].add(e)
    for r in areas:
        for label in r.get("labels") or []:scope["label",str(label)].update(scope["area",str(r.get("id"))])
    exclude=SKIP|set(args.exclude_dir)
    if args.include_www:exclude.discard("www")
    if args.include_custom_components:exclude.discard("custom_components")
    def add_file(p,storage=False):
        if p.is_symlink():return
        if not storage and (p.suffix.lower() not in EXT or skip_file(p)):return
        rel=p.relative_to(root).as_posix()
        try:
            if p.stat().st_size>args.max_file_mb*1024*1024:skipped.append((rel,"size limit"));return
            files[rel]=p
        except OSError:skipped.append((rel,"stat error"))
    for base,dirs,names in os.walk(root,followlinks=False):
        bp=Path(base)
        dirs[:]=[d for d in dirs if d not in exclude and not d.startswith(".") and not (bp/d).is_symlink() and (bp/d).resolve()!=out]
        for n in names:
            p=bp/n
            if within(p.resolve(),root) is not None and within(p.resolve(),out) is None:add_file(p)
    for p in (root/".storage").glob("lovelace*"):
        if p.is_file() and (p.name=="lovelace" or p.name.startswith("lovelace.")):add_file(p,True)
    # Traverse actual YAML include graph. Also consider runtime script/Node-RED roots.
    graph=C.defaultdict(set)
    def include(path,num,m,base):
        word=next(x for x in m.groups()[1:] if x is not None)
        dest=(root/word[8:] if word.startswith("/config/") else Path(word) if word.startswith("/") else base.parent/word).resolve()
        local=within(dest,root)
        if local is None:missing.append((path,num,"external include"));return
        key=local.as_posix()
        if m[1]=="include":
            if key in files:graph[path].add(key)
            else:missing.append((path,num,"missing or unscanned include"))
        else:
            children=[x for x in files if x.startswith(key.rstrip("/")+"/") and x.endswith(".yaml")]
            graph[path].update(children)
            if not children:missing.append((path,num,"empty or unscanned include directory"))
    for path,p in files.items():
        if p.suffix not in {".yaml",".yml",".jinja",".j2"}:continue
        try:
            for n,line in source_lines(p):
                for m in INC.finditer(line):include(path,n,m,p)
                for m in IMPORT.finditer(line):
                    key="custom_templates/"+m[1]
                    if key in files:graph[path].add(key)
                    else:missing.append((path,n,"missing or unscanned Jinja macro"))
                m=FILENAME.search(line)
                if m:
                    key=m[1].removeprefix("/config/")
                    if key in files:graph[path].add(key)
        except OSError:skipped.append((path,"read error (include graph)"))
    reachable={k for k in files if k=="configuration.yaml" or k.startswith((".storage/lovelace","pyscript/","python_scripts/","appdaemon/apps/")) or (k.startswith("node-red/") and Path(k).name.startswith("flows") and k.endswith(".json"))}
    todo=list(reachable)
    while todo:
        for k in graph[todo.pop()]-reachable:reachable.add(k);todo.append(k)
    ev=C.defaultdict(set);iev=C.defaultdict(set);dynamic=set();unmatched=set();patterns={}
    def ref_scope(typ,v,path,num):
        for k in aliases.get((typ,v.casefold()),{v}):
            for e in scope.get((typ,str(k)),()):ev[e].add((typ,path,num))
            if typ=="entry" and k in CE:iev[CE[k].get("domain")].add(("entry selector",path,num))
    for path,p in sorted(files.items()):
        try:
            pending=None
            for n,line in source_lines(p):
                sv={(m[1],m[2]) for m in SERVICE.finditer(line)}|{(m[1],m[2]) for m in JS_SERVICE.finditer(line)}
                for d,s in sv:
                    if d in DOM or d in FOUNDATION or d in EDOM:iev[d].add(("service/action",path,n))
                for m in EXACT.finditer(line):
                    e=m[1]
                    if e in E:ev[e].add(("exact",path,n))
                    elif e.split(".")[0] in EDOM and tuple(e.split(".")) not in sv:unmatched.add((e,path,n))
                for m in STATE.finditer(line):
                    if m[1] in E:ev[m[1]].add(("exact",path,n))
                for m in GLOB.finditer(line):
                    pat=m[1]
                    if pat.split(".")[0] not in EDOM:continue
                    if pat not in patterns:patterns[pat]=[e for e in E if fnmatch.fnmatchcase(e,pat)]
                    for e in patterns[pat]:ev[e].add(("wildcard",path,n))
                for m in INTEG.finditer(line):
                    if m[1] in DOM:
                        iev[m[1]].add(("integration selector",path,n))
                        for e in groups[m[1]]:ev[e].add(("integration",path,n))
                for m in FUNC_SCOPE.finditer(line):ref_scope(SCOPE[m[1]],m[2],path,n)
                for m in KEY_SCOPE.finditer(line):ref_scope(SCOPE[m[1]],next(x for x in m.groups()[1:] if x is not None),path,n)
                for m in re.finditer(r"""^\s*(?:-\s+)?(area|label|area_id|label_id)\s*:\s*([^'"#\[\]{},]+?)\s*(?:#.*)?$""",line):ref_scope(SCOPE[m[1]],m[2].strip(),path,n)
                header=re.search(r"""\b(device_id|area_id|label_id|config_entry_id|entry_id)\s*['"]?\s*:\s*(?:\[\s*)?$""",line)
                item=re.match(r"""^\s*(?:-\s+|["'])([a-zA-Z0-9_-]+)['"]?\s*,?\s*$""",line)
                if header:pending=SCOPE[header[1]]
                elif pending and item:ref_scope(pending,item[1],path,n)
                else:pending=None
                for m in re.finditer(r"""\b(device_id|area_id|label_id|config_entry_id|entry_id)\s*['"]?\s*:\s*\[([^\]]*)\]""",line):
                    for v in re.findall(r"[a-zA-Z0-9_-]+",m[2]):ref_scope(SCOPE[m[1]],v,path,n)
                if DYNAMIC.search(line):dynamic.add((path,n,"dynamic selector / expression"))
        except OSError:skipped.append((path,"read error (references)"))
    # Keep source location evidence separate from aggregate review rows.
    out.mkdir(parents=True,exist_ok=True,mode=0o700)
    result={};rows=[]
    for e,r in E.items():
        refs=ev[e];active={v for v in refs if v[1] in reachable}
        exact=sum(v[0]=="exact" for v in active);potential=len(active)-exact;other=len(refs)-len(active)
        disabled=r.get("disabled_by") or ""
        status="referenced" if exact else "potentially referenced" if potential else "unverified file references" if other else "disabled, no reference found" if disabled else "no reference found"
        result[e]=status
        rows.append((e,integration(r),r.get("platform") or "",CE.get(r.get("config_entry_id"),{}).get("title") or "",r.get("config_entry_id") or "",r.get("device_id") or "",r.get("entity_category") or "",disabled,r.get("hidden_by") or "",live.get(e,"not in live snapshot" if args.live else "not checked"),status,exact,potential,other,len({v[1] for v in refs}),"; ".join(f"{p}:{n} ({k})" for k,p,n in sorted(refs,key=lambda v:(v[1] not in reachable,v))[:8])))
    order=["no reference found","disabled, no reference found","unverified file references","potentially referenced","referenced"]
    rows.sort(key=lambda r:(order.index(r[10]),r[1],r[0]))
    cols=["entity_id","integration","platform","entry_title","config_entry_id","device_id","entity_category","disabled_by","hidden_by","live_status","assessment","reachable_exact","reachable_indirect","unverified_refs","distinct_files","examples"]
    csv_write(out/"entities.csv",cols,rows)
    csv_write(out/"entity_review.csv",cols,[r for r in rows if r[10] in order[:3]])
    def reach(p):return "reachable / possible entrypoint" if p in reachable else "unverified"
    csv_write(out/"reference_locations.csv",["entity_id","kind","file","line","reachability"],((e,k,p,n,reach(p)) for e,refs in sorted(ev.items()) for k,p,n in sorted(refs)))
    def assess(d,es,refs):
        cc=C.Counter(result[e] for e in es); rr=sum(p in reachable for _,p,_ in refs)
        status=("infrastructure / review manually" if d in FOUNDATION else
                "reference found" if cc["referenced"] or cc["potentially referenced"] or rr else
                "unverified references" if refs or cc["unverified file references"] else
                "no entities; backend/service possible" if not es else "no static reference found")
        return (status,len(es),sum(not E[e].get("disabled_by") for e in es),cc["referenced"],cc["potentially referenced"],cc["unverified file references"],cc["no reference found"],cc["disabled, no reference found"],rr,len(refs)-rr)
    icols=["assessment","entities","enabled_registry_entities","exact_entities","potential_entities","unverified_entities","enabled_no_reference","disabled_no_reference","reachable_integration_refs","unverified_integration_refs"]
    ir=[]
    for d in sorted(DOM|set(iev),key=str):
        if d:ir.append((d,sum(r.get("domain")==d for r in entries),*assess(d,groups[d],iev[d])))
    ir.sort(key=lambda r:(r[2]!="no static reference found",-r[8],r[0]))
    csv_write(out/"integrations.csv",["integration","config_entries"]+icols,ir)
    csv_write(out/"config_entries.csv",["integration","title","entry_id","disabled_by"]+icols+["caution"],((r.get("domain") or "(unknown)",r.get("title") or "",eid,r.get("disabled_by") or "",*assess(r.get("domain"),entry_groups[eid],iev[r.get("domain")]),"domain-wide service references are not entry-specific") for eid,r in sorted(CE.items())))
    dev_rows=[]
    for did,r in sorted(DV.items()):
        es=scope["device",did];cc=C.Counter(result[e] for e in es)
        ds=sorted({CE[k].get("domain") or "(unknown)" for k in (r.get("config_entries") or []) if k in CE})
        dev_rows.append((did,r.get("name_by_user") or r.get("name") or "",", ".join(ds),r.get("disabled_by") or "",len(es),cc["referenced"],cc["potentially referenced"],cc["unverified file references"],cc["no reference found"],cc["disabled, no reference found"]))
    csv_write(out/"devices.csv",["device_id","name","integrations","disabled_by","entities","exact_entities","potential_entities","unverified_entities","enabled_no_reference","disabled_no_reference"],dev_rows)
    csv_write(out/"integration_reference_locations.csv",["integration","kind","file","line","reachability"],((d,k,p,n,reach(p)) for d,refs in sorted(iev.items(),key=lambda v:str(v[0])) for k,p,n in sorted(refs)))
    csv_write(out/"dynamic_references.csv",["file","line","reason"],sorted(dynamic))
    csv_write(out/"unmatched_tokens.csv",["token","file","line"],sorted(unmatched))
    csv_write(out/"source_files.csv",["path","reachability"],[(p,reach(p)) for p in sorted(files)])
    csv_write(out/"ui_review.csv",["path","assessment"],[(p,"no recognised include path; review") for p in sorted(files) if p.startswith(("ui/","lovelace/")) and p not in reachable])
    csv_write(out/"include_warnings.csv",["file","line","reason"],missing)
    csv_write(out/"skipped_files.csv",["file","reason"],sorted(set(skipped)))
    custom=[]
    for p in sorted((root/"custom_components").glob("*/manifest.json")):
        if p.is_symlink() or p.parent.is_symlink():continue
        try:
            m=json.loads(p.read_text());d=m.get("domain") or p.parent.name
            custom.append((d,m.get("name",""),m.get("version",""),sum(r.get("domain")==d for r in entries),len(groups[d]),"seen in registry" if d in DOM else "not seen in registries; YAML/dependency possible"))
        except (OSError,ValueError,TypeError):warnings.append("Unreadable manifest: "+p.parent.name)
    csv_write(out/"custom_components.csv",["domain","name","version","config_entries","entities","assessment"],custom)
    counts=C.Counter(result.values())
    lines=["# HA usage audit","",f"Generated: {datetime.now(timezone.utc).isoformat()}","",
           f"- Entities: {len(E):,} ({len(ents):,} registry rows)",f"- Config entries: {len(entries):,}",
           f"- Source files: {len(files):,}; reachable/possible entrypoints: {len(reachable):,}",f"- Dynamic selectors: {len(dynamic):,}",
           f"- Include warnings: {len(missing):,}; skipped files: {len(skipped):,}",f"- Live API: {'enabled' if args.live else 'not requested'}",
           "","## Entity assessments","","| Assessment | Count |","|---|---:|"]
    lines += [f"| {k} | {counts[k]:,} |" for k in order]
    lines += ["","## Integrations with no static reference found","","| Integration | Entities | Enabled no reference | Disabled no reference |","|---|---:|---:|---:|"]
    lines += [f"| {r[0]} | {r[3]} | {r[8]} | {r[9]} |" for r in ir if r[2]=="no static reference found"]
    lines += ["","## Largest groups of enabled entities with no reference found","","| Integration | Candidates |","|---|---:|"]
    lines += [f"| {d} | {n} |" for d,n in C.Counter(r[1] for r in rows if r[10]=="no reference found").most_common(40)]
    lines += ["","## Important limitations","","- No reference found is not proof of non-use. Dynamic IDs, external clients, dependencies, voice assistant exposure, device automation triggers, historical graphs and vendor code may be missed.",
              "- Literal references can be definitions, inactive automation paths or exclusions. Wildcard/device/area/label/integration selectors are potential references.",
              "- Unverified files are retained as evidence. Runtime script and Node-RED roots are possible entrypoints, not proof of deployment.",
              "- JSON line numbers refer to pretty-printed JSON, not original physical lines.",
              "- No HA config, registry, recorder or InfluxDB changes were made. No state values or source code are included in reports. Review names and IDs before sharing."]
    if warnings:lines+=["","## Warnings",""]+["- "+w for w in warnings]
    (out/"summary.md").write_text("\n".join(lines)+"\n")
    print(f"Scanned {len(files):,} files, {len(E):,} entities and {len(entries):,} configuration entries.")
    print(f"Enabled entities with no detected reference: {counts['no reference found']:,}")
    print(f"Reports: {out}")
    if warnings or missing or skipped:print("Coverage warnings: see summary and CSVs.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",default="/config")
    p.add_argument("--output",help="Default CONFIG/temp/ha_usage_audit")
    p.add_argument("--live",action="store_true",help="Optional API snapshot; HA_TOKEN + HA_URL or SUPERVISOR_TOKEN")
    p.add_argument("--include-www",action="store_true")
    p.add_argument("--include-custom-components",action="store_true")
    p.add_argument("--exclude-dir",action="append",default=[])
    p.add_argument("--max-file-mb",type=int,default=8)
    args=p.parse_args()
    if args.max_file_mb<1:p.error("--max-file-mb must be positive")
    try:audit(args)
    except (RuntimeError,OSError) as e:print("ERROR:",e,file=sys.stderr);return 1
    return 0
if __name__=="__main__":sys.exit(main())
