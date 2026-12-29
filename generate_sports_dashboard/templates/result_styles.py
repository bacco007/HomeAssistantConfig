"""Shared visual presentation for the existing flex-table profile contracts."""
import json

def polish(obj, scope, accent):
    css=obj["css"]
    css.update({
        "table+": "width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums;",
        "th+": "padding:9px 6px;border-bottom:1px solid var(--divider-color);font-weight:600;white-space:nowrap;color:var(--secondary-text-color);font-size:10px;text-transform:uppercase;letter-spacing:.025em;background:rgba(128,128,128,.07);",
        "td+": "padding:7px 6px;border-bottom:1px solid var(--divider-color);vertical-align:middle;white-space:nowrap;",
        "tbody tr:nth-child(even)": "background:rgba(128,128,128,.045);",
        "tbody tr:last-child td": "border-bottom:0;",
        "tbody tr:hover": "background:rgba(128,128,128,.12);",
        "tbody tr:has(.sport-fav)": "background:rgba(26,137,245,.13);font-weight:600;",
        ".sport-fav": "color:var(--accent-color,var(--primary-color));font-weight:700;",
        ".sports-score": "display:inline-block;border-radius:6px;background:rgba(128,128,128,.15);padding:3px 6px;white-space:nowrap;font-weight:700;",
        ".sports-win": "color:#4ade80;",
        ".sports-loss": "color:#f87171;",
        ".sports-draw": "color:#fbbf24;",
        ".sports-rank": "font-weight:600;color:var(--secondary-text-color);",
        ".sports-key": "font-weight:700;color:var(--primary-text-color);",
        ".sports-streak": "display:inline-block;padding:2px 5px;border-radius:4px;background:rgba(128,128,128,.10);font-weight:600;",
        ".sports-team": "display:inline-flex;align-items:center;gap:5px;white-space:normal;line-height:1.25;min-width:60px;",
        ".sports-team img": "flex-shrink:0;object-fit:contain;",
    })
    obj["card_mod"]={"style":f"""ha-card {{
      overflow-x: auto;
      max-width: 100%;
      min-width: 0;
      box-sizing: border-box;
      box-shadow: none !important;
      border-radius: 14px;
      border-top: 3px solid {accent};
    }}
    .card-header {{
      font-size: 15px;
      line-height: 1.35;
      font-weight: 700;
      padding: 12px 12px 9px;
      white-space: normal;
    }}
    """}
    aliases=json.dumps(scope,ensure_ascii=True)
    for c in obj["columns"]:
        m=c.get("modify")
        if not m or c.get("hidden"):continue
        name=c["name"]
        if name in ("#","Seed"):
            c["modify"]=wrap(m,'sports-rank')
        elif name in ("Pts","PCT"):
            c["modify"]=wrap(m,'sports-key')
        elif name in ("GD","PD","RD","DIFF","NRR"):
            c["modify"]=f"""(()=>{{const v=({m}); const n=Number(String(v).replace(/,/g,""));const cls=Number.isFinite(n)?(n>0?"sports-win":n<0?"sports-loss":""):"";return `<span class="${{cls}}">${{esc(v)}}</span>`;}})()""".replace("const v=",ESC+"const v=",1)
        elif name=="STRK":
            c["modify"]=rf"""(()=>{{{ESC}const v=({m});const s=String(v).trim();const cls=/^(W\d|\d+W|W\b)/i.test(s)?"sports-win":/^(L\d|\d+L|L\b)/i.test(s)?"sports-loss":"";return `<span class="sports-streak ${{cls}}">${{esc(v)}}</span>`;}})()"""
        elif name=="Team":
            # Preserve existing source-specific ranking logic and qualification
            # note; only change presentation.
            c["modify"]=m.replace('class="${fav?"sport-fav":""}"','class="sports-team ${fav?"sport-fav":""}"').replace('width:20px;height:20px','width:23px;height:23px')
        elif name in ("Home","Away"):
            c["modify"]=m.replace('const im=l?',f'const fav=[t.displayName,t.fullName,t.name,t.shortDisplayName].some(n=>n&&{aliases}.includes(String(n).toLowerCase()));const im=l?').replace('return `<span style="display:inline-flex;align-items:center;gap:5px;', 'return `<span class="sports-team ${fav?"sport-fav":""}" style="').replace('width:20px;height:20px','width:23px;height:23px')
        elif name=="Score":
            c["modify"]=m.replace('return `<b>${esc(score(h))} : ${esc(score(v))}</b>`;', f'''const fav=p=>[p?.team?.displayName,p?.team?.fullName,p?.team?.name,p?.team?.shortDisplayName].some(n=>n&&{aliases}.includes(String(n).toLowerCase()));const hf=fav(h),vf=fav(v);const p=hf&&!vf?h:vf&&!hf?v:null;const q=p===h?v:p===v?h:null;const outcome=p?.winner===true?"W":q?.winner===true?"L":p&&Number.isFinite(Number(score(p)))&&String(score(p))===String(score(q))?"D":"";const cls=outcome==="W"?"sports-win":outcome==="L"?"sports-loss":"sports-draw";return `<span class="sports-score"><span style="font-weight:${{h?.winner===true?800:500}}">${{esc(score(h))}}</span> : <span style="font-weight:${{v?.winner===true?800:500}}">${{esc(score(v))}}</span></span>${{outcome?` <span class="${{cls}}" style="font-size:10px;font-weight:700">${{outcome}}</span>`:""}}`;''')
    return obj

ESC="""const esc=v=>String(v??"–").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));"""
def wrap(m,cls):
    return f"""(()=>{{{ESC}const v=({m});return `<span class="{cls}">${{esc(v)}}</span>`;}})()"""
