/* TBSH Sports standings v1.1.0. No external JS or network requests. */
(() => {
  "use strict";
  const DASH = "–";
  const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const arr = v => Array.isArray(v) ? v : [];
  const numeric = v => v !== null && v !== undefined && v !== "" && typeof v !== "boolean" && Number.isFinite(Number(v)) ? Number(v) : null;
  const color = v => /^#[a-f0-9]{6}$/i.test(v || "") ? v : "";
  const logoUrl = v => typeof v === "string" && (/^https:\/\//i.test(v) || /^\/local\//.test(v)) ? v : "";
  const state = (hass, id) => hass?.states?.[id];
  const attrs = (hass,id) => {const s=state(hass,id);return s && !["unknown","unavailable"].includes(s.state) ? s.attributes || {} : null;};
  const stats = e => Object.fromEntries(arr(e?.stats).filter(s=>s?.name).map(s=>[s.name,s]));
  const get = (s, ...keys) => {
    for (const k of keys) {const o=s[k];if(o && o.value !== undefined && o.value !== null && o.value !== "") return o.value;
      if(o && o.displayValue!==undefined && o.displayValue!==null && o.displayValue!=="") return o.displayValue;}
    return null;
  };
  const disp = (s,...keys) => {
    for(const k of keys){const o=s[k];if(o && o.displayValue!==undefined && o.displayValue!==null && o.displayValue!=="") return o.displayValue;
      if(o && o.value!==undefined && o.value!==null && o.value!=="") return o.value;}
    return null;
  };
  const num = (s,...keys) => numeric(get(s,...keys));
  const count = (s,...keys) => {const v=num(s,...keys);return v !== null && Number.isInteger(v) && v>=0?v:null;};
  const sum = (...a) => a.every(x=>x!==null) ? a.reduce((t,x)=>t+x,0):null;
  const diff = (a,b) => a===null||b===null?null:a-b;
  const signed = n => n===null?DASH:n>0?"+"+n:String(n);
  const pct = n => n===null?DASH:n.toFixed(3).replace(/^0\./,".");
  const pcent = n => n===null?DASH:n.toFixed(1)+"%";
  const idOf = e => String(e?.team?.id ?? "");
  const idSet = rows => arr(rows).map(idOf).filter(Boolean).sort().join("|");

  // Root REST sensors retain the actual season metadata. The template division
  // sensors do not. Match by team IDs and records before using the root metadata.
  const leaves = (node, out=[]) => {
    if (node?.standings && Array.isArray(node.standings.entries)) out.push(node.standings);
    for (const child of arr(node?.children)) leaves(child,out);
    return out;
  };
  function rawRecord(e) {
    const s=stats(e);
    return [idOf(e),...["wins","losses","ties","gamesPlayed","pointsFor","pointsAgainst"].map(k=>get(s,k))].join("|");
  }
  function sourceData(hass, id, root) {
    const a=attrs(hass,id);
    if (!a || !Array.isArray(a.entries) || !a.entries.length) return null;
    let meta=a;
    if (a.season==null && root) {
      const ids=idSet(a.entries), records=a.entries.map(rawRecord).sort().join(";");
      const matches=leaves(root).filter(l=>idSet(l.entries)===ids && l.entries.map(rawRecord).sort().join(";")===records);
      if(matches.length===1) meta=matches[0];
    }
    return {entries:a.entries,season:meta.season??null,type:meta.seasonType??null,label:meta.seasonDisplayName??null};
  }

  function rowFor(e, meta, profile, favourite) {
    const s=stats(e), t=e?.team??{};
    const w=count(s,"wins","gamesWon","matchesWon"), l=count(s,"losses","gamesLost","matchesLost");
    const d=count(s,"ties","gamesDrawn","gamesDrawed","matchesTied","matchesDraw");
    const ot=count(s,"otLosses","overtimeLosses");
    const nr=count(s,"noresult");
    const p=count(s,"gamesPlayed","matchesPlayed") ?? (profile==="nhl_division" ? sum(w,l,ot) : sum(w,l,d??0));
    const pf=num(s,"pointsFor"), pa=num(s,"pointsAgainst");
    const win=num(s,"winPercent") ?? (p>0&&w!==null?(w+(d??0)*.5)/p:null);
    const name=t.displayName||t.fullName||t.name||t.shortDisplayName||"Unknown team";
    const fav=[t.displayName,t.shortDisplayName,t.name,t.abbreviation].some(n=>n&&favourite.has(String(n).toLowerCase()));
    const rank=count(s,"rank"), seed=count(s,"playoffSeed");
    return {id:idOf(e),name,full:t.displayName||name,logo:logoUrl(t.logos?.[0]?.href??t.logo),
      fav,rank,seed,p,w,l,d,ot,nr,pf,pa,win,points:num(s,"matchPoints","points"),pointsDisplay:disp(s,"matchPoints","points"),
      delta:num(s,"pointDifferential","pointsDifference","pointsDiff")??diff(pf,pa),
      percentage:num(s,"percentage"),nrr:num(s,"netrr"),bye:count(s,"gamesBye"),bp:num(s,"bonusPoints"),
      gb:disp(s,"divisionGamesBehind","gamesBehind"),ppg:num(s,"avgPointsFor"),opp:num(s,"avgPointsAgainst"),
      div:disp(s,"divisionRecord"),clincher:disp(s,"clincher"),clinchLabel:s.clincher?.description??"",last10:disp(s,"Last Ten Games"),streak:disp(s,"streak"),
      nativeForm:String(disp(s,"form")??""),note:e.note?.description??"",noteColor:color(e.note?.color),
      season:meta.season,type:meta.type,seasonLabel:meta.label,profile};
  }
  const formCounts = str => [..."WDL"].map(c=>[...str].filter(x=>x===c).length);
  function checkedForm(row, form, now=Date.now()) {
    if(!form || !row.id || row.season===null || row.type===null || String(form.season_type)!==String(row.type)) return null;
    // Do not use a retained collector result indefinitely, or a result from the future.
    const updated=Date.parse(form.updated);
    if(!Number.isFinite(updated)||updated>now+300000||now-updated>24*3600*1000||form.error) return null;
    const rec=form.seasons?.[String(row.season)]?.[row.id];
    if(!rec) return null;
    if(![rec.home,rec.away].every(a=>Array.isArray(a)&&a.length===5&&a.every(n=>Number.isInteger(n)&&n>=0))) return null;
    const total=rec.home.map((x,i)=>x+rec.away[i]);
    if(row.w===null||row.l===null||row.d===null||row.p===null||
       total[0]!==row.w||total[1]!==row.d||total[2]!==row.l||sum(...total.slice(0,3))!==row.p) return null;
    if(row.pf!==null&&total[3]!==row.pf||row.pa!==null&&total[4]!==row.pa||
       row.delta!==null&&total[3]-total[4]!==row.delta) return null;
    if(typeof rec.last5!=="string"||!/^([WDL]{1,5})$/.test(rec.last5)||rec.last5.length!==Math.min(row.p,5)||
       formCounts(rec.last5).some((v,i)=>v>total[i])) return null;
    return rec;
  }
  function nativeForm(row) {
    const f=row.nativeForm;
    if(row.p>0&&f.length===row.p&&/^[WDL]+$/.test(f)&&
       formCounts(f).every((n,i)=>n===[row.w,row.d,row.l][i])) return f.slice(-5);
    return "";
  }
  function buildGroup(config, group, hass, now=Date.now()) {
    const form=attrs(hass,config.form_source);
    const root=attrs(hass,config.root_source);
    const fav=new Set(arr(config.favourites).map(x=>String(x).toLowerCase()));
    const rows=[], missing=[], ids=new Set();
    for(const id of arr(group.sources)){
      const data=sourceData(hass,id,root);
      if(!data){missing.push(id);continue;}
      for(const e of data.entries){
        if(!idOf(e)||ids.has(idOf(e)))continue;
        ids.add(idOf(e));
        const row=rowFor(e,data,group.profile||config.profile,fav);
        row.form=checkedForm(row,form,now);
        row.last5=row.form?.last5||nativeForm(row);
        rows.push(row);
      }
    }
    const seasons=new Set(rows.map(r=>r.season??"unknown"));
    const consistent=seasons.size===1 && !seasons.has("unknown");
    // One incomplete source or unverified team disables all split comparisons in this group.
    const splits=rows.length>0&&!missing.length&&consistent&&rows.every(r=>r.form);
    const label=consistent?(rows[0]?.seasonLabel||String(rows[0]?.season)):"";
    return {rows,missing,consistent,splits,label,mixed:seasons.size>1,profile:group.profile||config.profile};
  }
  const rankValue = (r, key) => r[key]??Number.POSITIVE_INFINITY;
  const desc = (a,b,k) => (b[k]??-Infinity)-(a[k]??-Infinity);
  function sortRows(rows, profile, mode, split) {
    const copy=rows.map(r=>({...r}));
    if(split!=="all"){
      for(const r of copy) {
        const a=r.form[split];
        [r.w,r.d,r.l,r.pf,r.pa]=a;
        r.p=sum(r.w,r.d,r.l);r.delta=diff(r.pf,r.pa);
        r.win=r.p?(r.w+.5*r.d)/r.p:null;
        r.percentage=r.pa>0?r.pf/r.pa*100:null;
        r.points=profile==="football_ladder"?r.w*3+r.d:null;
        r.pointsDisplay=r.points;
        r.note="";r.noteColor="";
      }
      copy.sort((a,b)=>(profile==="football_ladder"?desc(a,b,"points"):desc(a,b,"win"))||desc(a,b,"delta")||desc(a,b,"pf")||a.name.localeCompare(b.name));
      return {rows:copy,rankKind:"derived"};
    }
    const nfl=profile==="nfl_division"||profile==="nfl_seeding";
    const nba=profile==="basketball_ladder"||profile==="nba_conference";
    const seed=(nfl&&mode!=="league")||(nba&&mode==="conference");
    const rankKey=seed?"seed":"rank";
    const official=mode!=="league" && (mode!=="conference"||seed) &&
      copy.every(r=>r[rankKey]!==null&&r[rankKey]>0) && new Set(copy.map(r=>r[rankKey])).size===copy.length;
    if(official){
      copy.sort((a,b)=>rankValue(a,rankKey)-rankValue(b,rankKey));
      return {rows:copy,rankKind:seed&&mode==="division"?"seed-order":seed?"seed":"rank",rankKey};
    }
    const points=["football_ladder","afl_ladder","nrl_ladder","rugby_union_ladder","big_bash","sheffield_shield","nhl_division"].includes(profile);
    copy.sort((a,b)=>(points?desc(a,b,"points"):desc(a,b,"win"))||
      (profile==="afl_ladder"?desc(a,b,"percentage"):profile==="big_bash"?desc(a,b,"nrr"):0)||
      desc(a,b,"delta")||a.name.localeCompare(b.name));
    return {rows:copy,rankKind:"derived"};
  }

  const C = (label,key,tip=label,format=x=>x) => ({label,key,tip,format});
  const P=C("P","p","Played"), W=C("W","w","Won"), D=C("D","d","Drawn"), L=C("L","l","Lost");
  const DIFF=C("Diff","delta","Points / goal differential",signed), PTS=C("Pts","pointsDisplay","Competition points");
  const WIN=C("Pct","win","Win percentage",pct), FORM=C("Last 5","last5","Last five results, oldest to newest");
  const PF=C("For","pf","Points for"), PA=C("Agst","pa","Points against"), GOALS=C("GF:GA","goals","Goals for and against");
  const STREAK=C("Streak","streak","Current streak"), L10=C("L10","last10","Last ten games aggregate");
  function columns(profile, split, mode){
    if(split!=="all"){
      if(profile==="football_ladder")return [P,W,D,L,DIFF,GOALS,PTS];
      return [P,W,D,L,PF,PA,DIFF,WIN];
    }
    switch(profile){
      case "football_ladder":return [P,W,D,L,DIFF,GOALS,FORM,PTS];
      case "afl_ladder":return [P,W,D,L,C("%","percentage","Percentage",pcent),FORM,PTS];
      case "nrl_ladder":return [P,W,D,L,C("Bye","bye","Byes"),DIFF,FORM,PTS];
      case "rugby_union_ladder":return [P,W,D,L,C("BP","bp","Bonus points"),DIFF,STREAK,PTS];
      case "big_bash":return [P,W,L,C("T","d","Tied matches"),C("NR","nr","No result"),C("NRR","nrr","Net run rate",v=>v===null?DASH:v.toFixed(3)),PTS];
      case "sheffield_shield":return [P,W,D,L,PTS];
      case "nfl_division":case "nfl_seeding":
        return [P,W,C("T","d","Ties"),L,DIFF,FORM,WIN,...(mode==="division"?[C("Div","div","Division record")]:[])];
      case "basketball_ladder":case "nba_conference":
        return [P,W,L,WIN,...(mode==="division"||mode==="single"?[C("GB","gb","Games behind")]:[]),DIFF,STREAK,L10];
      case "baseball_division":
        return [P,W,L,WIN,...(mode==="division"?[C("GB","gb","Division games behind")]:[]),DIFF,STREAK,L10];
      case "nhl_division":return [P,W,L,C("OTL","ot","Overtime losses"),PF,PA,DIFF,STREAK,L10,PTS];
      default:return [P,W,D,L,PTS];
    }
  }

  const css = `
    :host{display:block;min-width:0;color:var(--primary-text-color)}
    ha-card{overflow:hidden;min-width:0;background:var(--ha-card-background,var(--card-background-color));border-radius:var(--ha-card-border-radius,16px);box-shadow:none}
    .top{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:16px 16px 12px}
    h2{font-size:17px;font-weight:700;margin:0;line-height:1.35;letter-spacing:.01em}
    .meta,.muted{font-size:11px;color:var(--secondary-text-color);font-weight:400}
    .meta{margin-top:4px}.controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
    .tabs{display:flex;flex-wrap:wrap;gap:3px;border:1px solid var(--divider-color);padding:3px;border-radius:9px;background:rgba(128,128,128,.05)}
    button{font:inherit;font-size:12px;line-height:1.2;min-height:32px;padding:7px 11px;border:0;border-radius:6px;color:var(--secondary-text-color);background:transparent;cursor:pointer;touch-action:manipulation}
    button.active{background:color-mix(in srgb,var(--sport-accent) 20%,transparent);color:var(--primary-text-color);font-weight:650}
    button:focus-visible{outline:2px solid var(--sport-accent)}
    button:disabled{opacity:.38;cursor:default}
    .tables{display:grid;grid-template-columns:minmax(0,1fr);gap:14px;padding:0 10px 10px}
    .tables.multi{grid-template-columns:repeat(auto-fit,minmax(min(100%,540px),1fr))}
    .group{min-width:0;overflow:hidden;border:1px solid var(--divider-color);border-radius:10px}
    h3{margin:0;padding:10px 12px 8px;font-size:13px;font-weight:650;background:rgba(128,128,128,.05);display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
    .scroll{overflow-x:auto;max-width:100%;scrollbar-width:thin;overscroll-behavior-x:contain}
    table{border-collapse:collapse;width:100%;font-size:12px;white-space:nowrap;font-variant-numeric:tabular-nums;line-height:1.3}
    thead th{font-size:10px;text-transform:uppercase;letter-spacing:.025em;color:var(--secondary-text-color);font-weight:650;background:rgba(128,128,128,.07);padding:9px 5px;text-align:right}
    thead th:first-child,td:first-child{text-align:center;width:27px;padding-left:7px}
    thead th:nth-child(2){text-align:left;padding-left:6px}
    td{padding:8px 5px;text-align:right;border-top:1px solid color-mix(in srgb,var(--divider-color) 65%,transparent)}
    .team{min-width:110px;text-align:left;padding-left:6px}
    .teamWrap{display:flex;gap:7px;align-items:center;min-width:0}
    .team img,.initial{width:23px;height:23px;object-fit:contain;flex-shrink:0;border-radius:3px}
    .initial{display:grid;place-items:center;background:rgba(128,128,128,.12);font-weight:650;font-size:10px}
    .teamname{font-weight:600;white-space:normal;overflow-wrap:anywhere;max-width:220px;line-height:1.18}
    .position{color:var(--secondary-text-color);font-weight:600;border-left:3px solid transparent}
    tr.favourite{background:color-mix(in srgb,var(--sport-accent) 14%,transparent)}
    tr.favourite .teamname{color:var(--primary-text-color);font-weight:750}
    .star{color:var(--sport-accent);font-size:13px}
    .note{display:block;color:var(--secondary-text-color);font-size:9px;font-weight:500;white-space:normal;margin-top:3px}
    .form{display:inline-flex;gap:3px;justify-content:flex-end;vertical-align:middle}
    .chip{display:grid;place-items:center;width:16px;height:18px;border-radius:4px;background:#64748b;color:white;font-size:10px;font-weight:700}
    .chip.W{background:#16794d}.chip.L{background:#ab3a3d}.chip.D{background:#64748b}.chip.empty{color:var(--secondary-text-color);background:rgba(128,128,128,.08)}
    .last{font-weight:750;color:var(--primary-text-color);background:rgba(128,128,128,.045)}
    .legend{padding:8px 13px 11px;color:var(--secondary-text-color);font-size:11px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
    .legend span{display:inline-flex;align-items:center;gap:5px}
    .swatch{display:inline-block;width:8px;height:8px;border-radius:2px;background:var(--sport-accent)}
    .message{padding:12px;color:var(--secondary-text-color);font-size:12px;white-space:normal}
    .partial{color:#dc9c49}
    .foot{padding:0 13px 12px;font-size:11px;color:var(--secondary-text-color)}
    @media(max-width:420px){.top{padding:12px 10px 10px}.tables{padding:0 5px 5px}.team{min-width:100px}.teamname{max-width:110px}.team img,.initial{width:20px;height:20px}td{padding:6px 4px}.chip{width:14px}}
  `;
  function formCell(row){
    if(!row.last5) return '<span class="muted">'+DASH+'</span>';
    return '<span class="form" title="Oldest to newest">'+row.last5.padStart(5," ").split("").map(c=>'<span class="chip '+(c===" "?"empty":c)+'">'+(c===" "?"·":c==="D"&&row.profile.startsWith("nfl_")?"T":c)+'</span>').join("")+'</span>';
  }
  function valueCell(row,c){
    if(c.key==="last5")return formCell(row);
    if(c.key==="goals")return row.pf!==null&&row.pa!==null?esc(row.pf+":"+row.pa):DASH;
    const v=row[c.key];
    return esc(v===null||v===undefined||v===""?DASH:c.format(v));
  }
  function rowMarkup(r, position, cols, zone, split){
    const n=split==="all"?(r.note||zone?.label||r.clinchLabel||""):"";
    const b=split==="all"?(r.noteColor||color(zone?.color)||((r.note||zone)?"#619bc2":r.clinchLabel?(/eliminated/i.test(r.clinchLabel)?"#a86f72":"#48a47c"):"")):"";
    const teamLogo=r.logo?'<img alt="" loading="lazy" src="'+esc(r.logo)+'">':'<span class="initial">'+esc(r.name.slice(0,2).toUpperCase())+'</span>';
    const extra=r.clincher&&split==="all"&&r.profile!=="football_ladder"?" · "+r.clincher:"";
    return '<tr class="'+(r.fav?"favourite":"")+'"><td class="position"'+(b?' style="border-left-color:'+b+'"':"")+'>'+esc(position)+'</td>'+
      '<td class="team"><div class="teamWrap">'+teamLogo+'<div class="teamname" title="'+esc(r.full+extra)+'">'+esc(r.name)+
      (r.fav?' <span class="star" aria-label="Favourite">★</span>':"")+(n?'<span class="note">'+esc(n)+'</span>':"")+'</div></div></td>'+
      cols.map((c,i)=>'<td'+(i===cols.length-1?' class="last"':"")+'>'+valueCell(r,c)+'</td>').join("")+'</tr>';
  }
  function renderGroup(config,g,data,split,multi){
    const selected=data.splits?split:"all", mode=g.rank_mode||"single";
    const sorted=sortRows(data.rows,data.profile, g.rank_mode|| (data.profile==="nfl_seeding"?"conference":data.profile==="nfl_division"?"division":"single"), selected);
    const columnsFor=columns(data.profile,selected,mode);
    const label=sorted.rankKind==="rank"?"ESPN rank":sorted.rankKind==="seed"?"Playoff seed":sorted.rankKind==="seed-order"?"Seed order":"Calculated order";
    let info=[data.label,label].filter(Boolean).join(" · ");
    if(data.mixed)info="Mixed / unverified seasons · "+label;
    const legend=new Map();
    const html=sorted.rows.map((r,i)=>{
      const position=sorted.rankKind==="rank"||sorted.rankKind==="seed"?r[sorted.rankKey]:i+1;
      const zone=selected==="all"&&sorted.rankKind==="rank" ? arr(config.qualification_zones).find(z=>position>=z.from&&position<=z.to):null;
      if(selected==="all"&&(r.note||zone?.label||r.clinchLabel))legend.set(r.note||zone?.label||r.clinchLabel,r.noteColor||color(zone?.color)||(r.note||zone?"#619bc2":/eliminated/i.test(r.clinchLabel)?"#a86f72":"#48a47c"));
      return rowMarkup(r,position,columnsFor,zone,selected);
    }).join("");
    return '<section class="group">'+(multi||g.title?'<h3>'+esc(g.title||config.title)+'<span class="muted">'+esc(info)+'</span></h3>':'<h3><span class="muted">'+esc(info)+'</span></h3>')+
      (data.missing.length?'<div class="message partial">'+esc(data.missing.length)+' configured source(s) unavailable. Showing available entries.</div>':"")+
      (!data.rows.length?'<div class="message">No standings available from the configured entities.</div>':
      '<div class="scroll"><table><thead><tr><th>#</th><th>Team</th>'+columnsFor.map(c=>'<th title="'+esc(c.tip)+'">'+esc(c.label)+'</th>').join("")+'</tr></thead><tbody>'+html+'</tbody></table></div>')+
      (legend.size?'<div class="legend">'+[...legend].map(([n,c])=>'<span><i class="swatch" style="background:'+c+'"></i>'+esc(n)+'</span>').join("")+'</div>':"")+'</section>';
  }

  // Export pure helpers for offline regression tests, but no dependency in HA.
  if(typeof module!=="undefined"&&module.exports)module.exports={sourceData, rowFor, checkedForm, nativeForm, buildGroup,sortRows,columns,renderGroup};
  if(typeof customElements==="undefined"||customElements.get("tbsh-sports-standings"))return;
  class TBSHSportsStandings extends HTMLElement {
    constructor(){super();this.attachShadow({mode:"open"});this._view=0;this._split="all";this._refs=[];}
    setConfig(config){
      if(!config.profile||(!arr(config.sources).length&&!arr(config.views).length))throw new Error("Standings requires profile and sources or views");
      this._config=config;
      this._views=arr(config.views).length?config.views:[{label:"Standings",groups:[{sources:config.sources}]}];
      this._ids=[...new Set([config.form_source,config.root_source,...this._views.flatMap(v=>v.groups.flatMap(g=>g.sources))].filter(Boolean))];
      this._view=0;this._split="all";this._refs=[];this.render();
    }
    set hass(hass){
      this._hass=hass;
      if(!this._config)return;
      const refs=this._ids.map(id=>state(hass,id));
      if(refs.some((s,i)=>s!==this._refs[i])||refs.length!==this._refs.length||!this._rendered){
        this._refs=refs;this.render();
      }
    }
    getCardSize(){return 8;}
    render(){
      if(!this._config||!this._hass)return;
      const cfg=this._config,view=this._views[this._view];
      const data=view.groups.map(g=>buildGroup(cfg,g,this._hass));
      const splits=data.length>0&&data.every(d=>d.splits);
      if(!splits)this._split="all";
      const tab=(name,index,active,kind,disabled=false)=>'<button type="button" data-'+kind+'="'+esc(index)+'" class="'+(active?"active":"")+'" aria-pressed="'+active+'" '+(disabled?'disabled title="Complete, matching match history required"':"")+'>'+esc(name)+'</button>';
      const controlViews=this._views.length>1?'<div class="tabs" aria-label="Standings grouping">'+this._views.map((v,i)=>tab(v.label,i,i===this._view,"view")).join("")+'</div>':"";
      const controlsSplit=cfg.form_source?'<div class="tabs" aria-label="Venue split">'+["all","home","away"].map(v=>tab(v[0].toUpperCase()+v.slice(1),v,v===this._split,"split",v!=="all"&&!splits)).join("")+'</div>':"";
      let detail=[];
      if(this._split!=="all")detail.push("Calculated "+this._split+" records; official tie-breaks, deductions and qualification zones are not applied. Designated home/away teams include neutral venues.");
      else if(cfg.form_source){
        const played=data.flatMap(d=>d.rows).filter(r=>r.p>0);
        const matched=played.filter(r=>r.form).length;
        if(played.length&&matched)detail.push("Verified match history: "+matched+"/"+played.length+" teams. Form runs oldest to newest.");
        if(played.length&&!splits)detail.push("Home/away requires every team's record to match; unmatched form is left blank unless supplied and verified natively.");
        if(!played.length)detail.push("No completed matches for the table season.");
      }
      if(this._split==="all"&&data.some(d=>d.rows.some(r=>r.last5)))detail.push("W win · D draw · T tie · L loss");
      if(data.some(d=>d.mixed))detail.push("Sources contain different or unverified seasons; do not treat comparisons as official.");
      if(view.groups.some(g=>g.rank_mode==="league"))detail.push("League comparison is calculated; cross-division tie-breaks are not official.");
      if(data.some((d,i)=>d.rows.length&&sortRows(d.rows,d.profile,view.groups[i].rank_mode||"single",this._split).rankKind==="derived")&&this._split==="all")detail.push("Calculated rankings use available primary statistics; exact tie-break order may differ from ESPN.");
      const accent=color(cfg.accent)||"#1a89f5", scrolls=[...this.shadowRoot.querySelectorAll(".scroll")].map(e=>e.scrollLeft);
      const seasonLabels=[...new Set(data.map(d=>d.label).filter(Boolean))];
      const topMeta="ESPN"+(seasonLabels.length===1?" · "+seasonLabels[0]:"")+" · "+data.reduce((n,d)=>n+d.rows.length,0)+" teams";
      this.shadowRoot.innerHTML='<style>'+css+'</style><ha-card style="--sport-accent:'+accent+'"><header class="top"><div><h2>'+esc(cfg.title||"Standings")+'</h2><div class="meta">'+esc(topMeta)+'</div></div><div class="controls">'+controlViews+controlsSplit+'</div></header>'+
        '<div class="tables '+(view.groups.length>1?"multi":"")+'">'+view.groups.map((g,i)=>renderGroup(cfg,g,data[i],this._split,view.groups.length>1)).join("")+'</div>'+
        (detail.length?'<div class="foot">'+esc(detail.join(" "))+'</div>':"")+'</ha-card>';
      this.shadowRoot.querySelectorAll(".scroll").forEach((e,i)=>e.scrollLeft=scrolls[i]||0);
      this.shadowRoot.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>{this._view=Number(b.dataset.view);this._split="all";this.render();});
      this.shadowRoot.querySelectorAll("[data-split]").forEach(b=>b.onclick=()=>{this._split=b.dataset.split;this.render();});
      this.shadowRoot.querySelectorAll("img").forEach(img=>img.addEventListener("error",()=>{img.style.visibility="hidden";},{once:true}));
      this._rendered=true;
    }
  }
  customElements.define("tbsh-sports-standings",TBSHSportsStandings);
  window.customCards=window.customCards||[];
  window.customCards.push({type:"tbsh-sports-standings",name:"TBSH Sports standings",description:"Competition tables from ESPN entities"});
})();

/* Inline Results navigation and match history, v1.1.0. */
(() => {
  "use strict";
  const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const validColor = v => /^#[a-f0-9]{6}$/i.test(v||"") ? v : "var(--primary-color)";
  function historyConfig(card, full) {
    const config={...card};
    if(full)delete config.max_rows;
    return config;
  }
  if(typeof module!=="undefined"&&module.exports)module.exports.historyConfig=historyConfig;
  if(typeof customElements==="undefined")return;

  // Build only the selected card. Destroy the previous child immediately,
  // and discard outdated asynchronous loads (including during view changes).
  class InlineHost extends HTMLElement {
    constructor(){
      super();
      this.attachShadow({mode:"open"});
      this._request=0;this._child=null;
    }
    set hass(hass){
      this._hass=hass;
      if(this._child)this._child.hass=hass;
      else if(this.isConnected&&this._config&&!this._loading&&!this._failed)this.mount();
    }
    connectedCallback(){
      if(this._config&&this._hass&&!this._child&&!this._loading)this.mount();
    }
    disconnectedCallback(){
      this._request++;this._loading=false;this._failed=false;
      this._child?.remove();this._child=null;
    }
    getCardSize(){return this._child?.getCardSize?.()??8;}
    async mount(){
      if(!this._config||!this._hass||!this.isConnected)return;
      const slot=this.shadowRoot.querySelector(".content");
      if(!slot)return;
      const ticket=++this._request;
      this._child?.remove();this._child=null;
      this._loading=true;this._failed=false;
      slot.innerHTML='<div class="loading" role="status">Loading…</div>';
      try{
        if(typeof window.loadCardHelpers!=="function")throw new Error("Home Assistant card helper is not available");
        const helpers=await window.loadCardHelpers();
        if(ticket!==this._request||!this.isConnected)return;
        const child=await helpers.createCardElement(this.currentCard());
        if(ticket!==this._request||!this.isConnected)return;
        this._child=child;
        slot.replaceChildren(child);
        child.hass=this._hass;
      }catch(err){
        if(ticket!==this._request||!this.isConnected)return;
        this._child?.remove();this._child=null;this._failed=true;
        slot.innerHTML='<div class="loading" role="alert">Unable to load this section: '+esc(err?.message||err)+' <button type="button" class="retry">Retry</button></div>';
        slot.querySelector(".retry").onclick=()=>this.mount();
      }finally{
        if(ticket===this._request)this._loading=false;
      }
    }
    refresh(){
      // Cancel outstanding loads even if no hass has arrived yet.
      this._request++;this._loading=false;this._failed=false;
      this._child?.remove();this._child=null;
      if(this.isConnected&&this._hass)this.mount();
    }
  }

  const sharedCss=`
    :host{display:block;min-width:0;max-width:100%;color:var(--primary-text-color)}
    .content{min-width:0;width:100%}.content>*{display:block;min-width:0;max-width:100%}
    button{font:inherit;cursor:pointer;touch-action:manipulation}
    button:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
    .loading{padding:16px;border:1px solid var(--divider-color);background:var(--ha-card-background,var(--card-background-color));border-radius:12px;color:var(--secondary-text-color);font-size:13px}
    .retry{margin-left:8px;background:transparent;color:var(--primary-color);border:0;font-weight:600}
  `;
  class SportsResultsBrowser extends InlineHost {
    setConfig(config){
      if(!Array.isArray(config.pages)||!config.pages.length||config.pages.some(p=>!p.id||!p.title||!p.card?.type))
        throw new Error("Sports Results browser requires pages with ID, title and card");
      if(new Set(config.pages.map(p=>p.id)).size!==config.pages.length)throw new Error("Duplicate sport page ID");
      const selected=this._config?.pages?.[this._active]?.id;
      this._config=config;this._active=Math.max(0,config.pages.findIndex(p=>p.id===selected));
      this.draw();this.refresh();
    }
    currentCard(){return this._config.pages[this._active].card;}
    draw(){
      this.shadowRoot.innerHTML='<style>'+sharedCss+`
        .nav{position:sticky;top:0;z-index:2;background:var(--ha-card-background,var(--card-background-color));border:1px solid var(--divider-color);border-radius:var(--ha-card-border-radius,16px);padding:12px;margin-bottom:12px;box-shadow:none}
        .nav-grid{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
        .nav-button{display:inline-flex;align-items:center;justify-content:center;gap:7px;color:var(--secondary-text-color);border:1px solid transparent;background:transparent;border-radius:9px;padding:9px 12px;min-height:40px;font-size:13px;font-weight:550;text-align:left;line-height:1.2;transition:background .12s}
        .nav-button ha-icon{--mdc-icon-size:19px;color:var(--sport-accent);flex-shrink:0}
        .nav-button:hover{background:rgba(128,128,128,.1)}
        .nav-button[aria-pressed="true"]{color:var(--primary-text-color);font-weight:700;border-color:color-mix(in srgb,var(--sport-accent) 55%,transparent);background:color-mix(in srgb,var(--sport-accent) 15%,transparent)}
        @media(max-width:650px){.nav{padding:8px}.nav-grid{gap:4px}.nav-button{padding:8px 9px;flex:1 1 auto;font-size:12px;min-height:42px}}
      `+'</style><nav class="nav" aria-label="Sport results sections"><div class="nav-grid">'+this._config.pages.map((p,i)=>
        '<button type="button" class="nav-button" data-page="'+i+'" aria-pressed="'+(i===this._active)+'" style="--sport-accent:'+validColor(p.accent)+'"><ha-icon icon="'+esc(p.icon||"mdi:trophy-outline")+'"></ha-icon><span>'+esc(p.title)+'</span></button>'
      ).join("")+'</div></nav><div class="content"></div>';
      this.shadowRoot.querySelectorAll("[data-page]").forEach(b=>b.onclick=()=>{
        const index=Number(b.dataset.page);
        if(index===this._active)return;
        this._active=index;
        this.shadowRoot.querySelectorAll("[data-page]").forEach(el=>el.setAttribute("aria-pressed",String(Number(el.dataset.page)===index)));
        this.refresh();
      });
    }
  }
  class SportsHistory extends InlineHost {
    setConfig(config){
      if(!config.card||typeof config.card.type!=="string")throw new Error("Sports history requires a card");
      this._config=config;this._full=false;
      this.shadowRoot.innerHTML='<style>'+sharedCss+`
        .history-controls{display:flex;justify-content:flex-end;align-items:center;gap:8px;margin:2px 0 10px}
        .history-toggle{display:inline-flex;align-items:center;gap:7px;background:var(--ha-card-background,var(--card-background-color));color:var(--primary-text-color);border:1px solid var(--divider-color);border-radius:8px;padding:8px 12px;font-size:12px;font-weight:600;min-height:36px}
        .history-toggle:hover{border-color:var(--primary-color)}
        .history-toggle ha-icon{--mdc-icon-size:17px;color:var(--primary-color)}
        .hint{font-size:11px;color:var(--secondary-text-color)}
      `+'</style><div class="history-controls"><span class="hint"></span><button type="button" class="history-toggle"><ha-icon icon="mdi:history"></ha-icon><span></span></button></div><div class="content"></div>';
      const button=this.shadowRoot.querySelector(".history-toggle");
      button.onclick=()=>{
        this._full=!this._full;
        this.updateButton();
        this.refresh();
      };
      this.updateButton();this.refresh();
    }
    currentCard(){return historyConfig(this._config.card,this._full);}
    updateButton(){
      const hint=this.shadowRoot.querySelector(".hint"),button=this.shadowRoot.querySelector(".history-toggle");
      const n=this._config.card.max_rows;
      hint.textContent=this._full?"All supplied completed matches":Number.isInteger(n)?"Up to "+n+" recent matches":"Recent matches";
      button.setAttribute("aria-pressed",String(this._full));
      button.querySelector("span").textContent=this._full?"Show recent results":"Show full history";
    }
  }
  if(!customElements.get("tbsh-sports-results-browser"))customElements.define("tbsh-sports-results-browser",SportsResultsBrowser);
  if(!customElements.get("tbsh-sports-history"))customElements.define("tbsh-sports-history",SportsHistory);
})();
