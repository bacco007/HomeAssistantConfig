/* TBSH display panels, v8.0.0. Standalone Lovelace card, no external JS. */
const EMPTY = "—";
const INVALID = new Set(["", "unknown", "unavailable", "none", "null", "nan"]);
const num = v => v == null || typeof v === "boolean" || typeof v === "object" || INVALID.has(String(v).trim().toLowerCase()) || !Number.isFinite(Number(v)) ? null : Number(v);
const str = v => v == null || typeof v === "object" || INVALID.has(String(v).trim().toLowerCase()) ? EMPTY : String(v);
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt = (v,d=0) => num(v) === null ? EMPTY : num(v).toLocaleString("en-AU",{minimumFractionDigits:d,maximumFractionDigits:d});
const dateMs = v => v == null ? NaN : typeof v === "number" ? (Math.abs(v)<1e12 ? v*1000 : v) : Date.parse(v);
const clamp = (v,a,b) => Math.min(b,Math.max(a,v));
const icon = (name,extra="") => `<ha-icon icon="${esc(name)}" class="${extra}"></ha-icon>`;
const weatherIcon = c => ({sunny:"mdi:weather-sunny","clear-night":"mdi:weather-night",partlycloudy:"mdi:weather-partly-cloudy",cloudy:"mdi:weather-cloudy",rainy:"mdi:weather-rainy",pouring:"mdi:weather-pouring",lightning:"mdi:weather-lightning","lightning-rainy":"mdi:weather-lightning-rainy",fog:"mdi:weather-fog",windy:"mdi:weather-windy","windy-variant":"mdi:weather-windy-variant",hail:"mdi:weather-hail",snowy:"mdi:weather-snowy","snowy-rainy":"mdi:weather-snowy-rainy",exceptional:"mdi:alert-outline"})[c] || "mdi:weather-cloudy";
const labelCondition = c => c === "partlycloudy" ? "Partly cloudy" : c === "clear-night" ? "Clear night" : str(c).replace(/[-_]/g," ").replace(/^./,a=>a.toUpperCase());
const scaleUnit = (v,u,d=1) => num(v) === null ? EMPTY : `${fmt(v,d)}<small> ${esc(u)}</small>`;
const watts = v => num(v) === null ? EMPTY : scaleUnit(v/1000,"kW",2);
const money = v => num(v) === null ? EMPTY : `$${fmt(v,2)}`;
const title = (s,detail="") => `<div class="section-head"><h2>${esc(s)}</h2>${detail? `<span class="section-hint">${detail}</span>`:""}</div>`;
const metric = (label,v,u="",d=1,cls="") => `<div class="metric ${cls}"><span class="label">${esc(label)}</span><b>${scaleUnit(v,u,d)}</b></div>`;
const pair = (label,v) => `<div class="pair"><span>${esc(label)}</span><strong>${v}</strong></div>`;
const pill = (s,c="") => `<span class="pill ${c}">${s}</span>`;
const ring = (v,lo,hi,colour,display,caption) => {
  const p=num(v)===null?0:clamp((v-lo)/(hi-lo),0,1);
  return `<div class="ring"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="41" fill="none" stroke="var(--track)" stroke-width="8"/><circle cx="50" cy="50" r="41" fill="none" stroke="${colour}" stroke-width="8" stroke-linecap="round" stroke-dasharray="${(p*257.61).toFixed(1)} 257.61" opacity="${num(v)===null||p===0?0:1}" transform="rotate(-90 50 50)"/></svg><div class="ring-copy"><b>${display}</b><span>${esc(caption)}</span></div></div>`;
};
const cardinal = n => num(n)===null ? EMPTY : ["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"][Math.round(((n%360)+360)%360/22.5)%16];
const compass = (dir,speed) => `<div class="compass"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="44" fill="none" stroke="var(--track)" stroke-width="1.5"/><circle cx="60" cy="60" r="34" fill="none" stroke="var(--line)" stroke-dasharray="2 5" stroke-width="1"/>${Array.from({length:24},(_,i)=>`<line x1="60" y1="16" x2="60" y2="${i%6===0?24:20}" transform="rotate(${i*15} 60 60)" stroke="var(--muted)" stroke-width="${i%6===0?1.7:0.8}"/>`).join("")}<g font-size="10" fill="var(--muted)" text-anchor="middle"><text x="60" y="11">N</text><text x="113" y="64">E</text><text x="60" y="117">S</text><text x="7" y="64">W</text></g>${num(dir)!==null&&num(speed)!==0?`<g transform="rotate(${dir%360} 60 60)"><path d="M60 18 L54 30 L60 27 L66 30 Z" fill="var(--cyan)"/></g>`:""}</svg><div class="ring-copy"><b>${fmt(speed,1)}</b><span>km/h · ${num(speed)===0?"Calm":cardinal(dir)}</span></div></div>`;

/* The chart uses the actual timestamps. Missing data breaks a line instead of adding a zero. */
function pathSegments(points, x, y, gapMs) {
  let out="",prev=null;
  for(const pt of points){
    if(num(pt.v)===null || !Number.isFinite(pt.t)){prev=null;continue;}
    out+=(prev===null || pt.t-prev>gapMs?"M":"L")+x(pt.t).toFixed(2)+","+y(pt.v).toFixed(2)+" ";
    prev=pt.t;
  }
  return out.trim();
}
function chartDimensions(size, base, fallbackW, fallbackH) {
  const w=Math.max(100,Math.round(size?.w||fallbackW)),h=Math.max(25,Math.round(size?.h||fallbackH));
  const font=clamp((base||13)*.82,8,18);
  return {w,h,font};
}
function sparkline(points,size,base,colour,options={}){
  const vals=points.filter(p=>num(p.v)!==null&&Number.isFinite(p.t));
  if(!vals.length)return "";
  const {w,h,font}=chartDimensions(size,base,220,48),pad=Math.min(h*.2,font*.55);
  const start=options.start??points[0].t,end=Math.max(start+1,options.end??points.at(-1).t);
  const min=options.min??Math.min(...vals.map(p=>p.v)),max=options.max??Math.max(...vals.map(p=>p.v)),span=Math.max(max-min,1);
  const x=t=>pad+clamp((t-start)/(end-start),0,1)*(w-2*pad);
  const y=v=>pad+clamp((max-v+(span-(max-min))/2)/span,0,1)*(h-2*pad);
  const line=pathSegments(points,x,y,options.gap??Infinity),mean=options.mean;
  const rule=num(mean)!==null?'<line x1="'+pad+'" x2="'+(w-pad)+'" y1="'+y(mean)+'" y2="'+y(mean)+'" stroke="var(--muted)" opacity=".6" stroke-dasharray="3 4"/>':"";
  return '<svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(options.label||"Recorded trend")+'">'+rule+'<path d="'+line+'" fill="none" stroke="'+colour+'" stroke-width="'+font*.19+'" stroke-linejoin="round" stroke-linecap="round"/>'+vals.map(p=>'<circle cx="'+x(p.t)+'" cy="'+y(p.v)+'" r="'+font*.11+'" fill="'+colour+'"/>').join("")+'</svg>';
}
const mediaText=v=>str(v)!==EMPTY&&!/^\s*(?:asset\s+(?:start|stop)|ad\s+(?:start|stop)|commercial\s+break)(?:\s|:|$)/i.test(String(v))?String(v).trim():"";
const stationKey=v=>mediaText(v).toLowerCase().normalize("NFKC").replace(/[^\p{L}\p{N}]+/gu," ").trim();
const INFRA_ALIASES={
  pvenuc_cpu:["sensor.node_pvenuc2_cpu_used_percentage","sensor.node_pvenuc2_cpu_usage"],
  pvenuc_memory:["sensor.node_pvenuc2_memory_used_percent","sensor.node_pvenuc2_memory_usage"],
  pvenuc_disk:["sensor.node_pvenuc2_disk_used_percent","sensor.node_pvenuc2_disk_usage"],
  pvenuc_vms:["sensor.node_pvenuc2_running_virtual_machines"],
  pvenuc_ct:["sensor.node_pvenuc2_running_containers"],
  pvenuc_online:["binary_sensor.node_pvenuc2_online"],
  pvenuc_status:["sensor.node_pvenuc2_node_status"]
};
function forecastGeometry(rows,size,base){
  const {w,h,font}=chartDimensions(size,base,680,240);
  const l=Math.min(w*.22,Math.ceil(font*3.6)),r=Math.min(w*.22,Math.ceil(font*3.6));
  const t=Math.min(h*.24,font*1.7),b=Math.min(h*.28,font*2.1),plotW=w-l-r,plotH=h-t-b;
  const first=rows[0]?.t||0,last=Math.max(first+3600000,rows.at(-1)?.t||0);
  const x=v=>l+(v-first)/(last-first)*plotW;
  const count=clamp(Math.floor(plotW/(font*5.5)),2,12);
  const step=Math.max(1,Math.ceil(rows.length/count));
  const samples=rows.filter((_,i)=>i%step===0);
  return {w,h,font,l,r,t,b,plotW,plotH,x,samples,step};
}
function forecastChart(rows, hourLabel, size, base, nightRanges=[]) {
  const temps=rows.map(r=>num(r.temperature)).filter(v=>v!==null);
  const probs=rows.map(r=>num(r.precipitation_probability)).filter(v=>v!==null);
  if(!rows.length || (!temps.length && !probs.length)) return '<div class="empty">No upcoming hourly forecast data</div>';
  const {w,h,font,l,r,t,b,plotW,plotH,x,samples}=forecastGeometry(rows,size,base);
  const lo=temps.length?Math.floor((Math.min(...temps)-2)/5)*5:0;
  const hi=temps.length?Math.max(lo+5,Math.ceil((Math.max(...temps)+2)/5)*5):30;
  const y=v=>t+(1-(v-lo)/(hi-lo))*plotH;
  const yP=v=>t+plotH*(1-clamp(v,0,100)/100);
  const ticks=Array.from({length:5},(_,i)=>lo+(hi-lo)*i/4);
  const shade=nightRanges.map(([start,end])=>'<rect class="night-range" x="'+x(start)+'" y="'+t+'" width="'+Math.max(0,x(end)-x(start))+'" height="'+plotH+'" fill="var(--night-chart)"/>').join("");
  const lines=ticks.map((v,i)=>`<line x1="${l}" y1="${y(v)}" x2="${w-r}" y2="${y(v)}" stroke="var(--line)" stroke-dasharray="3 4"/><text x="${l-6}" y="${y(v)+font*.34}" text-anchor="end" fill="var(--muted)">${fmt(v,0)}°</text><text x="${w-r+7}" y="${y(v)+font*.34}" fill="var(--muted)">${i*25}%</text>`).join("");
  const bw=Math.min(font*1.3,plotW/Math.max(rows.length,1)*.68);
  const bars=rows.map(a=>num(a.precipitation_probability)===null?"":`<rect x="${x(a.t)-bw/2}" y="${yP(a.precipitation_probability)}" width="${bw}" height="${t+plotH-yP(a.precipitation_probability)}" rx="3" fill="var(--cyan)" opacity=".28"/>`).join("");
  const pts=rows.map(a=>({t:a.t,v:num(a.temperature)}));
  const path=pathSegments(pts,x,y,2.5*3600000);
  const dots=pts.filter(a=>a.v!==null).map((a,i)=>`<circle cx="${x(a.t)}" cy="${y(a.v)}" r="${font*.26}" fill="var(--surface)" stroke="var(--orange)" stroke-width="${font*.15}"/>${samples.some(p=>p.t===a.t)?`<text x="${x(a.t)}" y="${y(a.v)-font*.8}" text-anchor="middle" fill="var(--txt)" font-weight="600">${fmt(a.v,0)}°</text>`:""}`).join("");
  const labels=samples.map(a=>`<text x="${x(a.t)}" y="${h-font*.7}" text-anchor="middle" fill="var(--muted)">${esc(hourLabel(a.t))}</text>`).join("");
  return `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid meet" class="plot" role="img" aria-label="Next 24 hours: temperature and rain probability"><g font-size="${font}">${shade}${lines}${bars}<path d="${path}" fill="none" stroke="var(--orange)" stroke-width="${font*.23}" stroke-linecap="round" stroke-linejoin="round"/>${dots}${labels}</g></svg>`;
}
function powerChart(series, start, end, hourLabel, size, base) {
  const available=series.filter(s=>s.points.some(p=>num(p.v)!==null));
  if(!available.length)return '<div class="empty">No recorded power statistics yet</div>';
  const {w,h,font}=chartDimensions(size,base,680,245);
  const l=Math.min(w*.23,font*4.2),r=font*.9,t=Math.min(h*.2,font*1.2),b=Math.min(h*.28,font*2.3),ph=h-b-t,pw=w-r-l;
  const values=available.flatMap(s=>s.points.map(p=>p.v)).filter(v=>num(v)!==null);
  const max=Math.max(1,Math.ceil(Math.max(...values.filter(v=>v>=0))));
  const step=max>12?5:max>6?2:1,hi=Math.ceil(max/step)*step;
  const low=Math.min(0,Math.floor(Math.min(...values)/step)*step);
  const x=v=>l+clamp((v-start)/(end-start),0,1)*pw,y=v=>t+(hi-v)/(hi-low)*ph;
  const ticks=Array.from({length:5},(_,i)=>low+(hi-low)*i/4);
  const grid=ticks.map(v=>`<line x1="${l}" y1="${y(v)}" x2="${w-r}" y2="${y(v)}" stroke="var(--line)" stroke-dasharray="3 4"/><text x="${l-6}" y="${y(v)+font*.34}" fill="var(--muted)" text-anchor="end">${fmt(v,1)}</text>`).join("");
  const timeCount=clamp(Math.floor(pw/(font*6)),2,12);
  const times=Array.from({length:timeCount},(_,i)=>start+(end-start)*i/(timeCount-1));
  const labels=times.map((v,i)=>`<text x="${x(v)}" y="${h-font*.7}" fill="var(--muted)" text-anchor="${i===0?"start":i===times.length-1?"end":"middle"}">${esc(hourLabel(v))}</text>`).join("");
  const paths=available.map(s=>`<path d="${pathSegments(s.points,x,y,11*60000)}" fill="none" stroke="${s.color}" stroke-width="${font*.22}" stroke-linejoin="round" stroke-linecap="round"/>`).join("");
  return `<svg viewBox="0 0 ${w} ${h}" class="plot" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Power, five minute mean, in kilowatts"><g font-size="${font}">${grid}${low<0?`<line x1="${l}" x2="${w-r}" y1="${y(0)}" y2="${y(0)}" stroke="var(--muted)" opacity=".35"/>`:""}${paths}${labels}</g></svg>`;
}

const PANELS = {
  home:["Home","mdi:home-outline","Home Assistant"],
  clock:["Clock","mdi:clock-outline","Local time"],
  weather:["Weather","mdi:weather-partly-cloudy","WeatherFlow / BOM"],
  solar:["Solar & battery","mdi:solar-power-variant","GoodWe · Energy"],
  local:["Tamworth & Aviation","mdi:airplane","Local services / YSTW"],
  infrastructure:["Infrastructure","mdi:server-network","UniFi / Proxmox"],
  media:["Media & downloads","mdi:movie-open-outline","Sonarr / Radarr / downloads"],
  sport:["Sport","mdi:football-australian","SportsRadar / planner"],
  sonos:["Sonos","mdi:speaker-multiple","Sonos"],
  health:["Health","mdi:heart-pulse","Withings / WHOOP / Apple Health"]
};
const ORDER=Object.keys(PANELS);
const AUTO=ORDER.filter(k=>!["sonos","health","clock"].includes(k));
const CSS = `
:host{display:block;min-width:0;width:100%;color-scheme:dark;box-sizing:border-box}
*,*::before,*::after{box-sizing:border-box}
.screen{--bg:#0c111c;--surface:#151e2d;--surface2:#192536;--line:rgba(145,169,197,.16);--track:#29384c;--txt:#f1f5fb;--muted:#9baec3;--cyan:#58c8e9;--green:#5bd6a3;--orange:#ffbf69;--red:#fb8e91;--purple:#b5a4f7;--gap:clamp(5px,1.02em,14px);
 background:var(--bg);color:var(--txt);font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums;line-height:1.23;padding:var(--gap);display:grid;grid-template-rows:auto minmax(0,1fr) auto;gap:var(--gap);border-radius:12px;min-width:0;overflow:hidden;font-size:var(--base,13px)}
h1,h2,p{margin:0}button,a{font:inherit}
ha-icon{--mdc-icon-size:1.6em;color:inherit;flex:none}
.top{display:flex;align-items:center;justify-content:space-between;gap:1em;min-width:0;min-height:3.65em;padding:.4em .65em .5em;border-bottom:1px solid var(--line)}
.identity{display:flex;align-items:center;gap:.8em;min-width:0}
.identity>div{min-width:0}.identity ha-icon{--mdc-icon-size:2.6em;color:var(--cyan)}
.identity .sunicon{color:var(--orange)}
.heading{max-width:100%;overflow:hidden;text-overflow:ellipsis;font-size:1.55em;font-weight:750;letter-spacing:-.035em;white-space:nowrap}
.sub{font-size:.83em;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.top-right{display:flex;align-items:center;gap:.7em;text-align:right;min-width:0;flex:none}
.clock{font-weight:750;font-size:2em;line-height:1;letter-spacing:-.045em;white-space:nowrap}
.date{font-size:.78em;color:var(--muted);white-space:nowrap;margin-top:.2em}
.header-hero{display:flex;align-items:baseline;gap:.45em;min-width:0;white-space:nowrap}
.header-hero b{font-size:2.1em;letter-spacing:-.045em;color:var(--txt)}
.header-hero span{font-size:.95em;color:var(--muted)}
.body{display:grid;gap:var(--gap);min-height:0;min-width:0}
.weather{grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:minmax(0,1fr) minmax(0,1.28fr)}
.solar{grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:minmax(0,1fr) minmax(0,1fr)}
.panel{display:flex;flex-direction:column;min-width:0;min-height:0;background:linear-gradient(155deg,var(--surface2),var(--surface) 50%);border:1px solid var(--line);border-radius:12px;padding:clamp(6px,.85em,15px);gap:.47em;overflow:hidden}
.section-head{display:flex;justify-content:space-between;align-items:center;gap:.4em;min-height:1.45em;flex:none}
h2{font-size:1em;letter-spacing:.035em;font-weight:750;color:var(--txt);white-space:nowrap}
.section-hint{font-size:.78em;color:var(--muted);text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.thermal,.wind,.rain,.sky{grid-column:span 3}
.hourly{grid-column:span 7}
.daily{grid-column:span 5}
.flow{grid-column:span 6}
.battery,.tariff{grid-column:span 3}
.power-chart{grid-column:span 7}
.energy-today{grid-column:span 5}
.label,.muted{color:var(--muted);font-size:.86em}
b,strong{font-weight:690}
.metric{display:flex;flex-direction:column;justify-content:center;gap:.14em;min-width:0;background:rgba(0,0,0,.13);border-radius:7px;padding:.47em .6em}
.metric b{font-size:1.3em;letter-spacing:-.035em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
small{font-size:.65em;font-weight:550;color:var(--muted);letter-spacing:0}
.cyan{color:var(--cyan)}.green{color:var(--green)}.orange{color:var(--orange)}.red{color:var(--red)}.purple{color:var(--purple)}
.metrics2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.4em;min-height:0}
.metric .label{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pair{display:flex;align-items:baseline;justify-content:space-between;gap:.4em;font-size:.9em;border-bottom:1px solid var(--line);min-width:0;padding:.32em 0}
.pair span{color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pair strong{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:right;min-width:0}
.pair:last-child{border-bottom:none}
.ring-row{flex:1;min-height:0;display:flex;gap:.35em;align-items:center;justify-content:center}
.ring,.compass{position:relative;display:flex;align-items:center;justify-content:center;min-height:0;min-width:0;aspect-ratio:1;max-height:100%;width:min(49%,11em)}
.ring svg,.compass svg{width:100%;height:100%;display:block}
.ring-copy{position:absolute;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;max-width:82%;gap:.1em}
.ring-copy b{font-size:1.8em;letter-spacing:-.06em;line-height:1.1;white-space:nowrap}
.ring-copy span{font-size:.68em;color:var(--muted);white-space:nowrap}
.compass{width:min(53%,11.2em)}
.wind-body{display:flex;align-items:center;flex:1;min-height:0;gap:.5em}
.wind-bars{flex:1;min-width:0;display:flex;flex-direction:column;gap:.65em}
.bar-label{display:flex;justify-content:space-between;font-size:.83em;gap:.2em}
.track{height:.48em;background:var(--track);border-radius:1em;overflow:hidden;margin-top:.21em}
.fill{height:100%;border-radius:1em}
.bars{display:flex;flex-direction:column;gap:.5em}
.rain-main{display:flex;gap:.45em;flex:1;min-height:0}
.rain-main .metric{flex:1}
.rain-main b{font-size:2.05em}
.rain-year{display:flex;flex-direction:column;gap:.12em;padding:.4em .2em .15em;font-size:.88em}
.rain-year b{font-size:1.55em;color:var(--cyan)}
.sky-body{display:grid;grid-template-columns:1fr;gap:.42em;flex:1;min-height:0}
.big-pressure{display:flex;justify-content:space-between;align-items:baseline;gap:.3em;padding:.25em 0}
.big-pressure b{font-size:1.8em;letter-spacing:-.04em}
.pill{border:1px solid var(--line);background:rgba(145,169,197,.06);border-radius:6px;display:inline-flex;align-items:center;padding:.26em .55em;font-size:.78em;white-space:nowrap;gap:.3em;min-height:1.65em}
.chart-key{display:flex;gap:.85em;color:var(--muted);align-items:center;flex-wrap:wrap;font-size:.8em;flex:none}
.key:before{content:"";display:inline-block;width:.9em;height:.27em;background:var(--key);border-radius:2px;margin-right:.34em;vertical-align:middle}
.plot{display:block;width:100%;height:100%;min-height:0;overflow:visible}
.plot-wrap{min-width:0;min-height:0;flex:1;display:flex;align-items:stretch;justify-content:center;overflow:hidden}
.summary-line{display:flex;align-items:center;gap:.4em;flex-wrap:wrap}
.empty{flex:1;display:grid;place-items:center;color:var(--muted);font-size:1em;text-align:center;padding:1em}
.daily-head,.day{display:grid;grid-template-columns:minmax(0,1.17fr) minmax(0,.5fr) minmax(0,1.08fr) minmax(0,.75fr) minmax(0,.85fr);gap:.3em;align-items:center;min-width:0}
.daily-head{font-size:.72em;color:var(--muted);text-transform:uppercase;flex:none;padding:0 .35em}
.daily-head span:not(:first-child){text-align:right}
.day-list{display:grid;grid-template-rows:repeat(var(--days,7),minmax(0,1fr));gap:.28em;flex:1;min-height:0}
.day{background:rgba(0,0,0,.10);border:1px solid transparent;border-radius:6px;padding:.15em .35em;font-size:.91em}
.day.today{border-color:rgba(88,200,233,.30);background:rgba(88,200,233,.08)}
.day span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.day .when{font-weight:650}.day ha-icon{--mdc-icon-size:1.45em;justify-self:center;color:var(--orange)}
.day .numbers{text-align:right}.hi{color:var(--orange)}.lo{color:var(--cyan)}
.footer{display:flex;justify-content:space-between;align-items:center;gap:var(--gap);padding:0 .15em;min-width:0;min-height:2.8em}
.source{display:flex;align-items:center;gap:.35em;font-size:.78em;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.dot{height:.56em;width:.56em;border-radius:50%;background:var(--green);flex:none}
.dot.off{background:var(--red)}
.nav{display:flex;gap:.4em;align-items:center;justify-content:flex-end;flex:none}
.nav a,.nav button{display:inline-flex;align-items:center;justify-content:center;gap:.4em;border:1px solid var(--line);border-radius:7px;color:var(--muted);background:var(--surface);text-decoration:none;padding:.56em .85em;cursor:pointer;white-space:nowrap;min-height:2.55em}
.nav a[aria-current="page"],.nav button.active{color:var(--txt);border-color:rgba(88,200,233,.45);background:rgba(88,200,233,.11)}
.nav button:hover,.nav a:hover{color:var(--txt)}.nav a:focus-visible,.nav button:focus-visible{outline:2px solid var(--cyan)}
.flow-map{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.26fr) minmax(0,1fr) minmax(0,.26fr) minmax(0,1fr);grid-template-rows:repeat(2,minmax(0,1fr));min-height:0;flex:1;gap:.22em;align-items:stretch}
.flow-node{background:rgba(0,0,0,.17);border:1px solid var(--line);border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.18em;padding:.40em;min-width:0;min-height:0}
.flow-node strong{font-size:1.7em;line-height:1.1;letter-spacing:-.04em;white-space:nowrap}
.flow-node .label{font-size:.82em;text-align:center;white-space:nowrap}
.flow-node ha-icon{--mdc-icon-size:2em}.flow-node .mini{font-size:.74em;color:var(--muted);white-space:nowrap}
.solar-node{grid-area:1/1/2/2;color:var(--orange)}
.grid-node{grid-area:2/1/3/2;color:var(--cyan)}
.home-node{grid-area:1/3/3/4;color:var(--txt)}
.battery-node{grid-area:1/5/3/6;color:var(--green)}
.arrow{display:grid;place-items:center;color:var(--muted);font-size:1.4em;min-width:0}
.arrow svg{width:100%;height:1.8em;overflow:visible}
.solar-arr{grid-area:1/2/2/3}.grid-arr{grid-area:2/2/3/3}.battery-arr{grid-area:1/4/3/5}
.battery-ring{display:flex;justify-content:center;flex:1;min-height:0;align-items:center}
.battery-ring .ring{width:min(72%,11em)}
.tariff-main{display:flex;align-items:baseline;justify-content:space-between;gap:.3em;flex-wrap:wrap}
.tariff-main b{font-size:1.55em;white-space:nowrap}
.tariff-timeline{position:relative;display:flex;height:1.1em;border-radius:6px;overflow:visible;margin:.5em 0 .25em;background:var(--track)}
.tariff-timeline i:first-child{border-radius:6px 0 0 6px}.tariff-timeline i:nth-child(5){border-radius:0 6px 6px 0}
.marker{position:absolute;top:-.25em;height:1.6em;width:2px;background:var(--txt);box-shadow:0 0 2px #000;transform:translateX(-1px)}
.tick-labels{display:flex;justify-content:space-between;color:var(--muted);font-size:.69em}
.tariff-foot{font-size:.72em;color:var(--muted)}
.cost{display:flex;justify-content:space-between;align-items:center;gap:.5em;padding:.45em .6em;border:1px solid var(--line);background:rgba(0,0,0,.16);border-radius:8px}
.cost b{font-size:1.65em;letter-spacing:-.04em;white-space:nowrap}
.energy-today .metrics2{flex:1;grid-template-rows:repeat(2,minmax(0,1fr))}
.forecast-foot{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.4em;margin-top:.2em}
.forecast-foot .metric{padding:.3em .45em}.forecast-foot .metric b{font-size:1.15em}
.portrait .weather{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:minmax(0,1fr) minmax(0,1fr) minmax(0,1.21fr) minmax(0,1.35fr)}
.portrait .thermal,.portrait .wind,.portrait .rain,.portrait .sky{grid-column:span 3}
.portrait .hourly,.portrait .daily{grid-column:span 6}
.portrait .solar{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:minmax(0,1.03fr) minmax(0,1fr) minmax(0,1.25fr) minmax(0,.96fr)}
.portrait .flow,.portrait .power-chart,.portrait .energy-today{grid-column:span 6}
.portrait .battery,.portrait .tariff{grid-column:span 3}
.portrait .ring{width:min(38%,9em)}.portrait .battery-ring .ring{width:min(66%,9em)}
.portrait .day{font-size:.88em}
.portrait .energy-today .metrics2{grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:minmax(0,1fr)}
.compact .panel{gap:.30em;padding:.55em}
.compact .top{min-height:2.9em;padding:.15em .35em .3em}
.compact .footer .source{max-width:45%}
.compact .hide-compact{display:none!important}
.compact .pair{padding:.19em 0}
.compact .heading{font-size:1.35em}.compact .header-hero b{font-size:1.65em}
.compact .wind-bars{gap:.33em}
.compact .day-list{gap:.15em}
.compact .battery-ring .ring-copy b{font-size:1.5em}
.compact .energy-today .metric b{font-size:1.13em}
.tiny .header-hero span,.tiny .date,.tiny .source .long,.tiny .nav .nav-label,.tiny .section-hint{display:none}
.tiny .identity ha-icon{--mdc-icon-size:1.8em}
.tiny .nav a,.tiny .nav button{padding:.4em .55em}
.tiny .metric{padding:.28em .4em}
.tiny .ring-copy b{font-size:1.45em}.tiny .ring-copy span{font-size:.6em}
.tiny .footer .source{font-size:.7em}
.nav select,.action-select{font:inherit;color:var(--txt);background:var(--surface);border:1px solid var(--line);border-radius:7px;padding:.55em .7em;min-width:0;max-width:100%}
.nav select{min-width:9em;height:2.55em}
.nav .short-nav{padding:.45em .6em}
.extra-grid{grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:repeat(2,minmax(0,1fr))}
.extra-grid .wide{grid-column:span 6}.extra-grid .third{grid-column:span 4}
.extra-grid .full{grid-column:span 12}
.extra-grid .metric b{font-size:1.8em}
.extra-grid .metrics2{flex:1;grid-auto-rows:minmax(0,1fr)}
.extra-grid .metrics2 .metric{min-height:0}
.extra-grid .metric .label{font-size:.88em}
.hero-number{font-size:clamp(2em,3.3em,4em);font-weight:750;letter-spacing:-.05em;line-height:1.12}
.list{display:flex;flex-direction:column;gap:.35em;min-height:0;flex:1;overflow:hidden}
.list-row{display:grid;grid-template-columns:minmax(3.5em,.65fr) minmax(0,2.3fr) minmax(0,1.05fr);align-items:center;gap:.55em;padding:.5em .55em;border:1px solid var(--line);border-radius:7px;background:rgba(0,0,0,.10);min-height:0;flex:1}
.list-row>div{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.list-row b{font-size:1.05em}.list-row .muted{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.list-row .end{text-align:right}.list-row .time{color:var(--cyan);font-weight:700}
.issue-list{display:flex;flex-wrap:wrap;align-content:flex-start;gap:.4em;overflow:hidden}
.controls{display:flex;align-items:center;gap:.55em;justify-content:center;flex-wrap:wrap}
.control,.mode-switch{font:inherit;border:1px solid var(--line);color:var(--txt);background:var(--surface2);border-radius:8px;cursor:pointer;padding:.63em .8em;min-height:2.8em;display:inline-flex;justify-content:center;align-items:center;gap:.4em}
.control[disabled],.mode-switch[disabled]{opacity:.38;cursor:default}
.control.active,.mode-switch.active{border-color:var(--cyan);background:rgba(88,200,233,.14);color:var(--cyan)}
.control.primary{background:var(--cyan);color:var(--bg);border-color:var(--cyan);font-weight:700}
.control:focus-visible,.mode-switch:focus-visible,.action-select:focus-visible{outline:2px solid var(--cyan)}
.weather-toggle{display:flex;gap:.35em;flex:none}
.weather-toggle button{min-height:2.5em;padding:.4em .7em;font-size:.88em}
.weather-alert{font-size:.72em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.storms{grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:minmax(0,1fr) minmax(0,.8fr)}
.ifd{grid-column:span 8;grid-row:span 2}
.storm-info,.warnings{grid-column:span 4}
.ifd-table{display:grid;grid-template-columns:.6fr repeat(4,minmax(0,1fr));grid-template-rows:auto repeat(9,minmax(0,1fr));gap:.22em;flex:1;min-height:0}
.ifd-cell{min-width:0;overflow:hidden;display:flex;flex-direction:column;justify-content:center;border-bottom:1px solid var(--line);padding:.12em .4em;line-height:1.1}
.ifd-cell b{font-size:1.2em}.ifd-cell small{color:var(--orange);font-size:.68em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ifd-head{font-size:.8em;color:var(--muted);text-transform:uppercase;font-weight:650}
.sonos{grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:minmax(0,1.35fr) minmax(0,1fr)}
.now-playing{grid-column:span 7}.sonos-sources{grid-column:span 5}.room-panel{grid-column:span 6}
.playing-layout{display:flex;gap:1em;align-items:center;min-height:0;flex:1}
.album{flex:0 1 40%;min-width:0;max-height:100%;aspect-ratio:1;display:grid;place-items:center;overflow:hidden;border:1px solid var(--line);border-radius:11px;background:linear-gradient(135deg,#253b56,#172236)}
.album img{width:100%;height:100%;object-fit:cover}.album ha-icon{--mdc-icon-size:4em;color:var(--cyan)}
.track-details{min-width:0;flex:1;display:flex;flex-direction:column;gap:.45em}
.track-title{font-size:1.75em;font-weight:750;line-height:1.15;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.track-artist{font-size:1.05em;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.track-details .controls{justify-content:flex-start}.track-details .control{padding:.45em .8em}
.volume{display:flex;align-items:center;gap:.7em;min-height:2.7em}.volume input{flex:1;min-width:0;accent-color:var(--cyan);height:2.5em}.volume output{min-width:3em;text-align:right;color:var(--muted)}
.room-panel .volume{margin-top:auto}
.source-field{display:flex;flex-direction:column;gap:.32em;min-width:0}
.room-header{display:flex;align-items:center;gap:.6em;min-width:0}
.room-header>div{min-width:0;flex:1}.room-header b{font-size:1.4em;display:block;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}
.status-message{font-size:.82em;color:var(--muted);min-height:1.1em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.portrait .extra-grid{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:repeat(3,minmax(0,1fr))}
.portrait .extra-grid .wide,.portrait .extra-grid .third{grid-column:span 3}
.portrait .extra-grid .full{grid-column:span 6}
.portrait .storms{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:minmax(0,1.7fr) minmax(0,1fr)}
.portrait .ifd{grid-column:span 6;grid-row:span 1}
.portrait .storm-info,.portrait .warnings{grid-column:span 3}
.portrait .sonos{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:minmax(0,1.3fr) minmax(0,1fr) minmax(0,.83fr)}
.portrait .now-playing,.portrait .sonos-sources{grid-column:span 6}
.portrait .room-panel{grid-column:span 3}
.compact .extra-grid .metric b{font-size:1.45em}.compact .list-row{padding:.22em .4em}
.compact .control{padding:.38em .55em;min-height:2.5em}.compact .volume{gap:.25em}.compact .album{flex-basis:32%}
.tiny .top:has(.weather-toggle) .header-hero{display:none}.tiny .weather-toggle{gap:.15em}.tiny .weather-toggle button{padding:.3em;font-size:.7em}.tiny .top:has(.weather-toggle) .identity ha-icon{display:none}.tiny .nav select{min-width:6.5em;max-width:9em}.tiny .nav .short-nav{display:none}
.tiny .room-header b{font-size:1em}.tiny .track-title{font-size:1.25em}.tiny .control{font-size:.85em}
/* Weather hazard strip and shared footer notifications */
.weather{grid-template-rows:minmax(0,1fr) auto minmax(0,1.28fr)}
.portrait .weather{grid-template-rows:minmax(0,1fr) minmax(0,1fr) auto minmax(0,1.21fr) minmax(0,1.35fr)}
.weather-hazards{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,2fr);align-items:stretch;gap:.8em;padding:.55em .85em;min-height:4.9em}
.weather-warning{display:flex;gap:.6em;align-items:center;min-width:0;border-right:1px solid var(--line);padding-right:.7em}
.weather-warning>ha-icon{--mdc-icon-size:2.15em;color:var(--green)}
.weather-warning.active>ha-icon,.weather-warning.active .warning-value{color:var(--red)}
.weather-warning.incomplete>ha-icon,.weather-warning.incomplete .warning-value{color:var(--orange)}
.warning-copy{min-width:0;flex:1}
.warning-copy .warning-caption{font-size:.8em;color:var(--muted);display:flex;gap:.5em;align-items:center;flex-wrap:wrap}
.warning-value{font-size:1.05em;font-weight:700;line-height:1.2;color:var(--green);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.warning-names{font-size:.81em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--muted);margin-top:.14em}
.weather-warning a{color:var(--muted);font-size:.8em;text-decoration:none;display:inline-flex;align-items:center;gap:.25em}
.weather-warning a:focus-visible,.notice-link:focus-visible{outline:2px solid var(--cyan)}
.lightning-tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));align-items:center;gap:.45em;min-width:0}
.lightning-tile{padding:.3em .6em;min-width:0;border-radius:6px;background:rgba(0,0,0,.18);overflow:hidden}
.lightning-tile .label{font-size:.73em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lightning-tile b{display:block;font-size:1.35em;letter-spacing:-.03em;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.lightning-tile .lightning-time{font-size:.9em;white-space:nowrap}
.footer{gap:.55em}
.footer-summary{display:inline-flex;flex:1 1 0;min-width:0;gap:.45em;align-items:center;overflow:hidden;justify-content:flex-start}
.footer-summary .dot{margin:0 .12em}
.notice-button{border:none;background:transparent;padding:0;display:flex;align-items:center;gap:.42em;justify-content:flex-start;min-width:0;color:var(--txt);cursor:pointer;text-align:left;flex:1 1 auto;overflow:hidden}
.notice-button:focus-visible{outline:2px solid var(--cyan);outline-offset:-2px;border-radius:8px}
.notice-chip{display:flex;align-items:center;gap:.38em;border:1px solid var(--line);border-radius:7px;min-height:2.55em;padding:.42em .66em;font-size:.87em;background:var(--surface);min-width:0;flex:0 1 auto}
.notice-chip ha-icon{--mdc-icon-size:1.45em}
.notice-chip .notice-label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.notice-chip .notice-count{font-weight:750;white-space:nowrap}
.notice-chip.critical{background:rgba(251,142,145,.12);border-color:rgba(251,142,145,.4);color:var(--red)}
.notice-chip.warning{background:rgba(255,191,105,.10);border-color:rgba(255,191,105,.27);color:var(--orange)}
.notice-chip.info{color:var(--cyan);background:rgba(88,200,233,.07)}
.notice-chip.bin-soon{border-color:rgba(255,191,105,.33);background:rgba(255,191,105,.08)}
.notice-chip .bin-icons{display:flex;align-items:center;gap:.13em;flex:none}
.bin-icon{--mdc-icon-size:1.25em}
.bin-general{color:var(--red)}.bin-recycle{color:var(--orange)}.bin-green{color:var(--green)}
.notice-chip .long-notice{font-weight:500}
.notice-chip .short-notice{display:none}
.connection-message{color:var(--red);font-size:.78em;white-space:nowrap;flex:none}.notice-ok{color:var(--muted);font-size:.78em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.notice-dialog{background:var(--surface);color:var(--txt);border:1px solid var(--line);border-radius:16px;box-shadow:0 20px 70px rgba(0,0,0,.55);padding:1.25em;max-width:min(92vw,44em);width:44em;max-height:min(85dvh,48em);overflow:auto;font-family:inherit;font-size:var(--base,13px)}
.notice-dialog:not([open]){display:none}
.notice-dialog::backdrop{background:rgba(5,10,18,.72)}
.notice-dialog-head{display:flex;justify-content:space-between;align-items:center;gap:1em;margin-bottom:1em}
.notice-dialog-head h2{font-size:1.35em}
.notice-dialog-head button{background:var(--surface2);color:var(--txt);border:1px solid var(--line);border-radius:8px;cursor:pointer;padding:.5em .75em}
.notice-dialog h3{font-size:.93em;text-transform:uppercase;letter-spacing:.055em;color:var(--muted);margin:1.2em 0 .6em}
.notice-dialog .notice-bin-list{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.65em}
.notice-bin-cell{display:flex;gap:.6em;align-items:center;min-width:0;padding:.75em .6em;border:1px solid var(--line);background:rgba(0,0,0,.13);border-radius:9px}
.notice-bin-cell ha-icon{--mdc-icon-size:1.8em}
.notice-bin-cell div{min-width:0}
.notice-bin-cell strong{font-size:1.12em;display:block;margin-top:.15em}
.notice-dialog-row{display:flex;gap:.7em;align-items:center;padding:.65em .3em;border-bottom:1px solid var(--line)}
.notice-dialog-row>div{min-width:0;flex:1}
.notice-dialog-row.critical ha-icon{color:var(--red)}.notice-dialog-row.warning ha-icon{color:var(--orange)}.notice-dialog-row.info ha-icon{color:var(--cyan)}
.notice-dialog-row .small{color:var(--muted);font-size:.8em}
.notice-dialog .notice-meta{margin-top:.75em;color:var(--muted);font-size:.82em}
.notice-link{font-size:.8em;color:var(--cyan)}
.portrait .weather-hazards{grid-column:1/-1;grid-template-columns:minmax(0,1fr) minmax(0,1.65fr)}
.compact .weather-hazards{min-height:4.3em;padding:.38em .55em;gap:.5em}
.compact .lightning-tile{padding:.22em .34em}
.compact .notice-chip{padding:.36em .48em}
.compact .notice-chip .bin-icons{gap:.12em}
.tiny .weather-hazards{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr)}
.tiny .weather-warning{gap:.3em;padding-right:.35em}
.tiny .weather-warning>ha-icon{--mdc-icon-size:1.6em}
.tiny .lightning-tiles{grid-template-columns:repeat(2,minmax(0,1fr))}
.tiny .lightning-last,.tiny .lightning-distance{display:none}
.tiny .notice-chip .bin-icons{display:none}
.tiny .notice-chip .notice-label{max-width:6em}
.tiny .notice-chip .long-notice{display:none}.tiny .notice-chip .short-notice{display:inline}
.tiny .notice-ok{display:none}
.tiny .notice-dialog .notice-bin-list{grid-template-columns:1fr}
/* v4: display-first visual hierarchy and direction-aware diagram. */
.flow-labels{display:flex;justify-content:space-between;color:var(--muted);font-size:.72em;text-transform:uppercase;letter-spacing:.1em;padding:0 .35em}
.flow-map{grid-template-columns:minmax(0,1fr) minmax(0,.23fr) minmax(0,.49fr) minmax(0,.23fr) minmax(0,1fr);gap:.15em}
.home-node{grid-area:1/5/2/6}.battery-node{grid-area:2/5/3/6}.battery-arr{grid-area:2/4/3/5}.home-arr{grid-area:1/4/2/5}
.flow-bus{grid-area:1/3/3/4;position:relative;display:grid;place-items:center;min-width:0}
.bus-rail{position:absolute;top:25%;bottom:25%;width:3px;background:var(--muted);opacity:.6;border-radius:3px}
.flow-bus:before,.flow-bus:after{content:"";position:absolute;left:0;right:0;height:2px;background:var(--muted);opacity:.6}
.flow-bus:before{top:25%}.flow-bus:after{bottom:25%}
.bus-hub{z-index:1;display:flex;flex-direction:column;align-items:center;gap:.12em;padding:.4em .15em;background:var(--surface);border:1px solid var(--line);border-radius:8px;color:var(--cyan);width:100%;max-width:4.6em;line-height:1.2}
.bus-hub ha-icon{--mdc-icon-size:1.5em}.bus-hub small{font-size:.65em}
.flow-node strong{font-size:1.5em}.flow-node ha-icon{--mdc-icon-size:1.6em}.flow-node .mini{font-size:.73em}
.home-hero{display:flex;align-items:center;justify-content:center;gap:1em;flex:1;min-height:0}
.home-hero ha-icon{--mdc-icon-size:3.8em;color:var(--orange)}.home-hero .hero-number{font-size:3.25em;color:var(--cyan)}
.home-outside .metrics2{flex:0 1 50%}
.sun-events{display:grid;grid-template-columns:1fr 1fr;gap:.45em;flex:1;min-height:0}
.sun-event{border-radius:9px;display:flex;align-items:center;justify-content:center;gap:.4em;background:rgba(255,174,69,.075);padding:.55em .4em;min-width:0}
.sun-event ha-icon{--mdc-icon-size:2.1em;color:var(--orange);flex:none}
.sun-event>div{display:flex;flex-direction:column;gap:.18em;min-width:0}
.sun-event b{font-size:1.65em;line-height:1.12;white-space:nowrap}.sun-event small{font-size:.75em}
.sun-progress{padding:.55em .15em}.sun-progress .track{height:.65em;margin-top:.45em}
.world-clock{flex:1;min-height:0;display:flex;justify-content:space-between;align-items:center;gap:.6em;padding:.64em .85em;background:rgba(0,0,0,.16);border:1px solid var(--line);border-radius:9px}
.world-clock>div{display:flex;flex-direction:column;gap:.4em;min-width:0}.world-clock .label{font-size:1.1em;color:var(--txt);font-weight:650}.world-clock small{font-size:.78em}
.world-clock b{font-size:2.5em;letter-spacing:-.05em;line-height:1;white-space:nowrap}
.home-energy-main{display:flex;flex:1;align-items:center;min-height:0;gap:.6em}.home-energy-main .battery-ring{flex:1}.home-energy-main .ring{width:100%}.home-energy-readings{flex:1.25;min-width:0}
.transport-item{min-width:0;display:flex;align-items:center;gap:.75em;flex:1;border:1px solid var(--line);background:rgba(0,0,0,.12);border-radius:9px;padding:.55em}
.transport-item>div{display:flex;flex-direction:column;gap:.27em;min-width:0}.transport-item ha-icon{--mdc-icon-size:2em;color:var(--cyan);flex:none}.transport-item b{font-size:1.55em;line-height:1.15}
.status-hero{display:flex;align-items:center;gap:.6em;flex:1;min-height:0;padding:.3em}.status-hero ha-icon{--mdc-icon-size:2.7em}.status-hero b{font-size:2.8em;line-height:1}.status-hero .label{display:block}
.match-list{flex:1;min-height:0;display:flex;flex-direction:column;gap:.35em}
.match-row{min-height:0;flex:1;display:flex;flex-direction:column;justify-content:center;gap:.25em;border:1px solid var(--line);background:rgba(0,0,0,.13);border-radius:8px;padding:.4em .5em}
.match-date{display:flex;justify-content:space-between;align-items:center;gap:.35em;font-size:.81em;color:var(--cyan);font-weight:650;white-space:nowrap}
.match-date small{font-size:.9em;overflow:hidden;text-overflow:ellipsis}
.match-body{display:flex;align-items:center;gap:.5em;min-height:0}
.match-teams{display:flex;flex-direction:column;gap:.19em;min-width:0;flex:1}
.match-team{display:flex;align-items:center;gap:.45em;min-width:0;font-weight:650;line-height:1.15}
.match-team>span:last-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.logo-shell{display:grid;place-items:center;position:relative;overflow:hidden;flex:none}
.logo-shell img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:var(--surface2)}
.logo-shell img[hidden],.album img[hidden]{display:none}
.logo-fallback{display:grid;place-items:center;font-weight:700;color:var(--cyan);width:100%;height:100%;text-align:center}
.team-logo{width:1.5em;height:1.5em;border-radius:4px;background:rgba(88,200,233,.1)}.team-logo .logo-fallback{font-size:.65em}
.match-score{font-size:1.45em;font-weight:750;text-align:right;white-space:nowrap;letter-spacing:-.05em}.match-score ha-icon{--mdc-icon-size:1.2em;color:var(--muted)}
.match-venue{display:flex;gap:.3em;align-items:center;font-size:.76em;color:var(--muted);line-height:1.2}
.match-venue ha-icon{--mdc-icon-size:1em;flex:none}.match-venue span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sonos{grid-template-rows:minmax(0,1fr) minmax(0,1fr)}
.sonos .now-playing{grid-column:1/span 5;grid-row:1}.sonos .sonos-sources{grid-column:6/-1;grid-row:1/span 2}.sonos .room-panel{grid-column:1/span 5;grid-row:2}
.sonos .album{position:relative;flex-basis:36%}.sonos .album img{position:absolute;inset:0}.sonos .track-details .pill{align-self:flex-start}
.favorite-grid{display:grid;grid-template-columns:repeat(var(--fav-cols),minmax(0,1fr));grid-template-rows:repeat(var(--fav-rows),minmax(0,1fr));gap:.5em;flex:1;min-height:0}
.favorite-button{display:flex;flex-direction:column;justify-content:center;align-items:stretch;gap:.35em;min-height:0;min-width:0;border:1px solid var(--line);border-radius:9px;background:rgba(0,0,0,.16);color:var(--txt);font:inherit;cursor:pointer;padding:.45em .35em;overflow:hidden}
.favorite-button:hover,.favorite-button:focus-visible{border-color:var(--cyan);background:rgba(88,200,233,.1);outline:none}
.favorite-button[disabled]{opacity:.5;cursor:default}
.station-logo{width:100%;flex:1;min-height:0;border-radius:5px}
.station-logo img{background:none;object-fit:contain}.station-logo .logo-fallback ha-icon{--mdc-icon-size:2em;color:var(--muted)}
.station-label{font-size:.78em;line-height:1.15;font-weight:650;text-align:center;min-height:2.3em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.favorite-footer{display:flex;align-items:center;justify-content:space-between;gap:.5em;color:var(--muted);font-size:.9em}
.page-control{min-width:3.6em;padding:.3em}.page-control ha-icon{--mdc-icon-size:1.5em}
.room-rows{display:flex;flex-direction:column;gap:.35em;flex:1;min-height:0}
.room-row{display:flex;align-items:center;justify-content:space-between;gap:.4em;border:1px solid var(--line);border-radius:8px;background:rgba(0,0,0,.12);padding:.2em .35em;min-height:0;flex:1}
.room-row.chosen{border-color:rgba(88,200,233,.5);background:rgba(88,200,233,.08)}
.room-select{display:flex;align-items:center;gap:.4em;flex:0 1 42%;min-width:0;background:none;border:0;color:var(--txt);text-align:left;font:inherit;cursor:pointer;padding:.35em .05em}
.room-select ha-icon{color:var(--cyan);--mdc-icon-size:1.55em}.room-select span{display:flex;flex-direction:column;min-width:0}.room-select small{font-size:.7em}
.room-row .volume{flex:1;margin:0;min-width:0;gap:.25em}.room-row .volume output{font-size:.8em;min-width:2.8em}.room-row .volume .control{padding:.25em;min-width:1.8em}.auto-room{font-size:.9em;padding:.22em .65em;min-height:1.8em}
.airport-weather{grid-column:span 6}.local-summary,.local-storage{grid-column:span 3}.local-summary .metric b{font-size:1.42em}.local-storage .bar-label{flex-wrap:wrap;gap:.1em}
.airport-body{display:flex;gap:.6em;min-height:0;flex:1}
.airport-hero{flex:0 1 37%;min-width:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:.25em;text-align:center}
.airport-hero ha-icon{--mdc-icon-size:2.3em;color:var(--cyan)}.airport-hero .hero-number{font-size:2.7em;white-space:nowrap}
.airport-hero .pair{font-size:.75em;flex-wrap:wrap;justify-content:center}
.airport-metrics{flex:1;min-width:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(3,minmax(0,1fr));gap:.35em}
.airport-metrics .metric b{font-size:1.35em}
.dam-row{display:flex;flex-direction:column;justify-content:center;flex:1;min-height:0;padding:.2em .1em}.dam-row .track{height:.65em;margin-top:.4em}
.portrait .sonos{grid-template-rows:minmax(0,1fr) minmax(0,.93fr) minmax(0,1.45fr)}
.portrait .sonos .now-playing{grid-column:1/-1;grid-row:1}.portrait .sonos .room-panel{grid-column:1/-1;grid-row:2}.portrait .sonos .sonos-sources{grid-column:1/-1;grid-row:3}
.portrait .local.extra-grid{grid-template-rows:minmax(0,1.2fr) minmax(0,.8fr) minmax(0,1fr) minmax(0,.8fr)}
.portrait .local .airport-weather,.portrait .local .aircraft-panel{grid-column:span 6}
.portrait .local-summary,.portrait .local-storage{grid-column:span 3}
.portrait .aircraft-panel .metrics2{grid-template-columns:repeat(4,minmax(0,1fr))}
.compact .home-hero ha-icon{--mdc-icon-size:2.6em}.compact .home-hero .hero-number{font-size:2.5em}.compact .world-clock b{font-size:2em}
.compact .sun-event ha-icon{--mdc-icon-size:1.5em}.compact .sun-event b{font-size:1.4em}.compact .sun-event{gap:.25em;padding:.3em}
.compact .match-row{padding:.3em .4em}.compact .sonos .control{padding:.3em .45em;min-height:2em}
.compact .room-panel{gap:.25em}.compact .room-row{padding:.1em .25em}.compact .room-row .volume input{height:1.9em}.compact .room-row .volume{min-height:2em}
.tiny .sonos .album{flex-basis:28%}.tiny .track-title{font-size:1.35em}.tiny .sonos .room-panel .source-field select{min-height:1.8em;font-size:.76em}
.tiny .home .sun-events{grid-template-columns:1fr}.tiny .home .sun-event{padding:.12em}.tiny .home .sun-progress{display:none}
.tiny .world-clock{padding:.25em .35em;gap:.15em}.tiny .world-clock b{font-size:1.55em}.tiny .world-clock .label{font-size:.85em}
.tiny .flow-node strong{font-size:1.15em}.tiny .bus-hub small{font-size:.55em}
/* Version 5: larger focal metrics, differentiated visual summaries and fixed-screen clock. */
.panel{background:linear-gradient(145deg,#192638,#121c2a 72%);border-color:rgba(142,175,210,.2)}
.section-head{padding-bottom:.15em}.section-hint{font-size:.78em}.metric{background:rgba(5,11,20,.26)}
.screen.clock-screen{grid-template-rows:minmax(0,1fr) auto}.clock-screen .top{display:none}
.clock-screen .body.clock{display:flex;align-items:center;justify-content:center;min-height:0;container-type:size}
.clock-display{display:flex;flex-direction:column;justify-content:center;align-items:center;width:100%;height:100%;text-align:center;gap:.6em}
.clock-display .clock-time{font-size:clamp(48px,20vw,320px);font-size:clamp(48px, min(23cqw, 53cqh), 320px);line-height:.9;letter-spacing:-.06em;font-weight:730;font-variant-numeric:tabular-nums;color:var(--txt);white-space:nowrap}
.clock-display .clock-date{font-size:clamp(15px,4vw,48px);font-size:clamp(15px,min(4.2cqw,9cqh),48px);line-height:1.3;letter-spacing:.01em;color:var(--muted);font-weight:500;text-align:center}
.nav .sonos-shortcut{border-color:rgba(88,200,233,.43);background:rgba(88,200,233,.11);color:var(--cyan);font-weight:650;gap:.4em}
.nav .sonos-shortcut[aria-current="page"]{background:var(--cyan);color:var(--bg)}
.nav .sonos-shortcut ha-icon{--mdc-icon-size:1.4em}
.tiny .nav .sonos-shortcut{padding:.38em .45em}.tiny .nav .sonos-shortcut span{display:none}
.health{grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:minmax(0,1.12fr) minmax(0,1fr)}
.health-recovery,.health-sleep,.health-activity,.health-trends{grid-column:span 4}
.health-history{grid-column:span 8}
.recovery-hero{display:flex;align-items:center;justify-content:space-between;gap:.65em;flex:1;min-height:0}
.recovery-hero .ring{width:53%;max-width:12em;flex:none}.recovery-hero .ring-copy b{font-size:2.1em}
.recovery-readings{display:flex;flex:1;flex-direction:column;gap:.36em;min-width:0;min-height:0;align-self:stretch;justify-content:center}
.recovery-readings .metric{flex:1;max-height:4.6em}.recovery-readings .metric b{font-size:1.4em}
.reading-time{font-size:.7em;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:none}
.sleep-hero{display:flex;align-items:center;justify-content:space-between;min-width:0;gap:.6em}
.sleep-total{font-size:2.5em;line-height:1.05;font-weight:730;color:var(--purple);white-space:nowrap;letter-spacing:-.045em}.sleep-total small{font-size:.55em;color:var(--purple)}
.sleep-moon{color:var(--purple)}.sleep-moon ha-icon{--mdc-icon-size:2.5em}
.sleep-stack{display:flex;gap:2px;width:100%;height:.8em;border-radius:5px;overflow:hidden;background:var(--track);flex:none}
.sleep-stage-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.25em .5em;flex:1;align-content:center;min-height:0}
.sleep-stage-list>div{display:flex;align-items:center;gap:.3em;min-width:0;font-size:.84em;white-space:nowrap}
.sleep-stage-list i{width:.48em;height:.48em;border-radius:2px;flex:none}.sleep-stage-list b{margin-left:auto;white-space:nowrap}
.sleep-stage-list b small{font-size:.75em}
.sleep-scores,.activity-secondary{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.38em;flex:none}
.sleep-scores .metric b,.activity-secondary .metric b{font-size:1.25em}
.activity-stack{display:flex;flex-direction:column;flex:1;min-height:0;gap:.4em}
.activity-line{flex:1;min-height:0;display:flex;align-items:center;gap:.7em;border-radius:8px;padding:.38em .55em;background:rgba(0,0,0,.13);border:1px solid var(--line)}
.activity-icon{width:2.5em;height:2.5em;border-radius:8px;background:rgba(128,160,200,.07);display:grid;place-items:center;flex:none}
.activity-icon ha-icon{--mdc-icon-size:1.7em}
.activity-line>div{display:flex;flex-direction:column;min-width:0}.activity-line b{font-size:1.8em;line-height:1.1;white-space:nowrap;letter-spacing:-.035em}
.health-history .health-chart-wrap{flex:1;min-height:0;min-width:0;display:flex;align-items:stretch;overflow:hidden}
.health-plot{height:100%;width:100%;min-height:0}
.health-trend{display:flex;flex-direction:column;min-height:0;flex:1;border-bottom:1px solid var(--line);padding:.2em 0 .35em;gap:.16em}
.trend-label,.trend-meta{display:flex;justify-content:space-between;align-items:baseline;gap:.35em;min-width:0}
.trend-label{font-size:.87em}.trend-label b{font-size:1.45em;white-space:nowrap}.trend-label span{color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.health-spark-wrap{flex:1;min-width:0;min-height:0;overflow:hidden}.health-spark-wrap svg{display:block;width:100%;height:100%;min-height:0}
.trend-meta{font-size:.74em;color:var(--muted);white-space:nowrap}
.trend-empty{flex:1;display:grid;place-items:center;color:var(--muted);font-size:.8em}
.weight-line{display:flex;align-items:flex-end;justify-content:space-between;gap:.3em;min-width:0}
.weight-line>div:first-child{display:flex;flex-direction:column;gap:.18em;min-width:0}.weight-line b{font-size:1.45em;white-space:nowrap}.weight-line .reading-time{max-width:50%;text-align:right}
.portrait .health{grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:minmax(0,1fr) minmax(0,1fr) minmax(0,1.05fr)}
.portrait .health-recovery{grid-area:1/1/2/4}.portrait .health-sleep{grid-area:1/4/2/7}
.portrait .health-activity{grid-area:2/1/3/4}.portrait .health-trends{grid-area:2/4/3/7}.portrait .health-history{grid-area:3/1/4/7}
.compact .sleep-total{font-size:2em}.compact .sleep-stage-list{gap:.15em .35em}.compact .sleep-stage-list>div{font-size:.77em}
.compact .recovery-hero{gap:.35em}.compact .recovery-hero .ring-copy b{font-size:1.7em}.compact .recovery-readings .metric b{font-size:1.15em}
.compact .activity-line{padding:.2em .4em;gap:.4em}.compact .activity-icon{width:2em;height:2em}.compact .activity-line b{font-size:1.5em}
.compact .weight-line{flex-wrap:wrap}.compact .weight-line .reading-time{max-width:100%;text-align:left}
.tiny .health .reading-time{display:none}.tiny .recovery-hero{flex-direction:column;justify-content:center}.tiny .recovery-hero .ring{width:48%;max-height:6.5em}.tiny .recovery-readings{flex-direction:row;gap:.15em;width:100%}.tiny .recovery-readings .metric:last-child{display:none}.tiny .recovery-readings .metric b{font-size:1em}.tiny .sleep-stage-list{grid-template-columns:1fr;gap:.05em}.tiny .sleep-moon{display:none}
.tiny .sleep-scores .metric b{font-size:1em}.tiny .activity-line b{font-size:1.2em}.tiny .trend-meta{font-size:.66em}
.forecast-visual{display:flex;flex-direction:column;gap:.3em;padding:.35em .45em;border:1px solid var(--line);border-radius:8px;background:rgba(0,0,0,.12);flex:none;min-width:0}
.forecast-visual .bar-label{font-size:.78em}.forecast-visual .track{height:.65em;margin:0}.forecast-visual .forecast-labels{display:flex;justify-content:space-between;gap:.3em;white-space:nowrap;color:var(--muted);font-size:.78em}.forecast-visual .forecast-labels b{color:var(--txt)}
.battery-outlook{font-size:.73em;color:var(--muted);line-height:1.15}
.host-rings{display:flex;align-items:center;justify-content:space-between;gap:.25em;flex:1;min-height:0}.host-rings .ring{width:33%;max-width:8em}.host-rings .ring-copy b{font-size:1.35em}.host-rings .ring-copy span{font-size:.68em}
.host-vms{display:flex;align-items:center;justify-content:space-between;gap:.6em;padding:.55em .7em;background:rgba(0,0,0,.12);border:1px solid var(--line);border-radius:8px}
.host-vms b{font-size:1.65em}
.network-hero{display:flex;flex:1;min-height:0;align-items:center;gap:.55em}.network-hero>div{min-width:0;flex:1}.network-hero ha-icon{--mdc-icon-size:3em;color:var(--cyan)}
.network-hero strong{font-size:1.4em;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.network-speed{display:grid;grid-template-columns:1fr 1fr;gap:.4em}.network-speed .metric b{font-size:1.25em}
.tunnel-row{display:flex;align-items:center;gap:.65em;min-width:0;flex:1;background:rgba(0,0,0,.12);border:1px solid var(--line);border-radius:8px;padding:.45em .6em}
.tunnel-row ha-icon{--mdc-icon-size:1.7em;flex:none}.tunnel-row>div{min-width:0}.tunnel-row b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:1.05em}.tunnel-row small{font-size:.8em}
.aircraft-radar{display:flex;align-items:center;gap:.5em;flex:1;min-height:0}.aircraft-radar svg{width:35%;max-height:100%;aspect-ratio:1;flex:none}.nearest-details{min-width:0;flex:1}.nearest-details b{font-size:1.5em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.aircraft-counts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.3em}.aircraft-counts .metric b{font-size:1.2em}
.feature-match{display:flex;flex-direction:column;justify-content:center;flex:1;min-height:0;gap:.4em;text-align:center}
.feature-teams{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:.4em;flex:1;min-height:0}
.feature-team{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.35em;min-width:0;min-height:0}.feature-team .team-logo{width:3.5em;height:3.5em;max-height:100%}.feature-team b{font-size:.92em;line-height:1.13;overflow:hidden;text-overflow:ellipsis;max-height:2.3em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.feature-score{font-size:1.7em;font-weight:750;white-space:nowrap}
.feature-date,.feature-venue{font-size:.89em;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.feature-venue{font-size:.82em}.feature-venue ha-icon{--mdc-icon-size:1.1em}
.compact .feature-team .team-logo{width:2.6em;height:2.6em}.compact .feature-score{font-size:1.35em}
.portrait .local .aircraft-radar{gap:1em}.portrait .local .aircraft-radar svg{width:22%}
/* Version 6: a darker, low-luminance night palette (not hardware brightness). */
.screen.night{--bg:#070a10;--surface:#0c121d;--surface2:#101927;--track:#1d2937;--line:rgba(110,140,166,.16);--txt:#bac8d8;--muted:#8194a8;--cyan:#4895b0;--green:#589d82;--orange:#bd965f;--red:#e5797c;--purple:#9282bc}
.home.extra-grid,.local.extra-grid{grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(2,minmax(0,1fr))}
.home.extra-grid>section,.local.extra-grid>section{grid-column:span 1}
.local.extra-grid>.airport-weather{grid-column:span 2}
.home .hero-number{font-size:2.55em}.home .home-hero ha-icon{--mdc-icon-size:2.9em}
.home .sun-events{gap:.3em}.home .sun-event{padding:.3em;gap:.3em}.home .sun-event b{font-size:1.35em}
.home .sun-event ha-icon{--mdc-icon-size:1.3em}
.home .world-clock b{font-size:2em}
.fuel-list{display:flex;flex:1;flex-direction:column;min-height:0;gap:.4em}
.fuel-row{display:flex;align-items:center;justify-content:space-between;gap:.4em;flex:1;min-height:0;border-radius:8px;border:1px solid var(--line);padding:.42em .55em;background:rgba(0,0,0,.13)}
.fuel-row:first-child.good-price{border-color:rgba(91,214,163,.35);background:rgba(91,214,163,.07)}
.fuel-row>div{min-width:0;overflow:hidden}.fuel-row .station{font-size:.92em;font-weight:650;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fuel-row b{font-size:1.5em;white-space:nowrap;letter-spacing:-.035em}.fuel-row .label{font-size:.73em}
.dam-source{font-size:.73em;color:var(--muted);margin-top:.24em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.home .aircraft-radar svg,.local .aircraft-radar svg{max-width:38%;flex:none}
.home .nearest-details,.local .nearest-details{min-width:0;flex:1}
.nearest-details>b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.home .aircraft-counts{display:none}
.home .context-alert{display:flex;min-height:0;flex:1;align-items:center;gap:.55em;padding:.5em .45em;border-radius:8px;border:1px solid var(--line);background:rgba(0,0,0,.12)}
.context-alert ha-icon{--mdc-icon-size:2em}.context-alert>div{min-width:0}.context-alert b{display:block;font-size:1.25em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.context-alert .label{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sport-controls{display:flex;gap:.3em;align-items:center;flex:none}
.sport-controls button,.settings-choice{font:inherit;color:var(--txt);background:var(--surface);border:1px solid var(--line);border-radius:7px;min-height:2.5em;padding:.35em .6em;cursor:pointer}
.sport-controls button.active{color:var(--cyan);border-color:var(--cyan)}
.sport-page{color:var(--cyan);font-weight:650}
.settings-dialog{width:min(34em,92%);color:var(--txt);background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:1.2em;max-height:90%;overflow:auto}
.settings-dialog::backdrop{background:rgba(0,0,0,.68)}
.settings-dialog .setting-row{display:flex;justify-content:space-between;align-items:center;gap:1em;padding:.8em 0;border-bottom:1px solid var(--line)}
.settings-dialog .setting-row:last-child{border-bottom:0}
.settings-choice{max-width:13em;flex:none}
.settings-dialog button{color:var(--txt);font:inherit;background:var(--surface2);border:1px solid var(--line);border-radius:7px;padding:.4em .7em;cursor:pointer}
.settings-dialog label{font-weight:650}.settings-dialog .muted{display:block;margin-top:.2em;max-width:22em}
.privacy-screen{display:flex;align-items:center;justify-content:center;text-align:center;flex-direction:column;gap:1em;grid-column:1/-1;grid-row:1/-1;padding:2em;background:var(--surface);border-radius:12px}
.privacy-screen ha-icon{--mdc-icon-size:3em;color:var(--cyan)}
.portrait .home.extra-grid,.portrait .local.extra-grid{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(4,minmax(0,1fr))}
.portrait .local.extra-grid>.airport-weather{grid-column:span 2}
.portrait .local.extra-grid>.aircraft-panel{grid-column:span 1}
.compact .fuel-row{padding:.25em .35em;gap:.2em}.compact .fuel-row b{font-size:1.25em}
.compact .dam-source{font-size:.67em}.compact .home .sun-event b{font-size:1.2em}
.tiny .sport-controls button{padding:.25em}.tiny .sport-controls .sport-label,.tiny .nav .settings-label{display:none}
.tiny .home .home-hero ha-icon{display:none}.tiny .home .hero-number{font-size:2em}
.forecast-conditions{position:relative;width:100%;height:2.6em;flex:none;color:var(--orange)}
.forecast-conditions>div{position:absolute;top:0;transform:translateX(-50%);display:grid;justify-items:center;gap:.1em;min-width:0;white-space:nowrap}.forecast-conditions small{font-size:.72em}.forecast-conditions ha-icon{--mdc-icon-size:1.55em}
.home.extra-grid{grid-template-columns:repeat(12,minmax(0,1fr))}.home.extra-grid>section{grid-column:span 3}.home.extra-grid>.home-transport{grid-column:span 2}.home.extra-grid>.home-aircraft{grid-column:span 4}
.portrait .home.extra-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.portrait .home.extra-grid>section{grid-column:span 1}
.aircraft-head{display:flex;align-items:center;gap:.6em;min-width:0;flex:1}.aircraft-head>div{min-width:0}.aircraft-head b{font-size:1.65em}.aircraft-head .muted{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.aircraft-logo{width:3.6em;height:3.6em;flex:none}.aircraft-route{display:flex;align-items:center;justify-content:center;gap:.5em;font-weight:700;color:var(--cyan);text-overflow:ellipsis;white-space:nowrap;overflow:hidden}.aircraft-route-names{font-size:.72em;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:center}.aircraft-readings{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.3em}.aircraft-readings .metric b{font-size:1.25em}
.favorite-shell{container-type:size;flex:1;min-height:0;min-width:0}.favorite-grid{height:100%;min-width:0;--fav-size:min(calc((100cqw - (var(--fav-cols) - 1)*.5em)/var(--fav-cols)),calc((100cqh - (var(--fav-rows) - 1)*.5em)/var(--fav-rows)));grid-template-columns:repeat(var(--fav-cols),var(--fav-size));grid-template-rows:repeat(var(--fav-rows),var(--fav-size));justify-content:center;align-content:center}
.favorite-button{aspect-ratio:1;min-width:0;min-height:0}.favorite-button .station-logo{min-height:0}
.clock-display{position:relative;padding:1em 1em 4em;gap:1em}.word-clock{display:flex;flex-direction:column;align-items:center;gap:.6em;max-width:92%;color:var(--txt)}.word-clock>span{letter-spacing:.28em;font-weight:650;color:var(--cyan);font-size:clamp(14px,3cqw,36px)}.word-clock strong{font-size:clamp(28px,min(8cqw,15cqh),125px);letter-spacing:-.055em;line-height:1.03;text-wrap:balance;font-weight:720}.word-clock small{font-size:clamp(12px,2cqw,24px);letter-spacing:.1em}.clock-choices{position:absolute;bottom:.8em;display:flex;justify-content:center;gap:.5em;flex-wrap:wrap}.clock-choices button{font:inherit;color:var(--muted);background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:.55em .85em;cursor:pointer}.clock-choices button[aria-pressed=true]{color:var(--cyan);border-color:var(--cyan)}.analogue-face{width:min(60cqw,60cqh);aspect-ratio:1;max-height:60%}.split-clock{display:flex;gap:.06em;font-size:clamp(42px,min(20cqw,40cqh),280px);font-weight:750;line-height:1}.split-clock span{background:var(--surface);border:1px solid var(--line);border-radius:.08em;padding:.12em .10em;letter-spacing:-.05em}.split-clock span:last-child{color:var(--cyan)}
.infrastructure .metric b,.media .metric b{font-size:1.45em}.host-extra{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.3em .7em}.host-extra .pair{font-size:.8em}.host-vms{padding:.3em .5em}.host-vms b{font-size:1.3em}.host-rings .ring{max-width:7em}.media-hero{display:flex;align-items:center;gap:.8em;min-height:0;flex:1}.media-hero ha-icon{--mdc-icon-size:3.1em;color:var(--cyan)}.media-hero strong{font-size:2.5em;letter-spacing:-.05em;display:block}.media .metrics2{flex:1}.media .section-hint{max-width:58%}.storage-row .track{margin-bottom:.25em}


/* V8 display modes; preserve fixed-screen layout and reserve room for overlays. */
.screen{--night-chart:rgba(141,154,230,.14);padding-left:max(var(--gap),env(safe-area-inset-left,0px));padding-right:max(var(--gap),env(safe-area-inset-right,0px),var(--edge-clearance,0px));padding-bottom:max(var(--gap),env(safe-area-inset-bottom,0px))}
.screen.density-compact{--gap:clamp(4px,.72em,10px)}
.screen.density-compact .panel{padding:.55em;gap:.30em}
.screen.density-distance .panel{gap:.28em;padding:.53em}
.screen.density-distance .nav .nav-label,.screen.density-distance .hide-compact{display:none}
.screen.density-distance .reading-time{font-size:.68em}
.screen.night .panel{background:linear-gradient(145deg,var(--surface2),var(--surface) 72%);border-color:var(--line)}
.notice-chip.critical{background:rgba(251,142,145,.19);border-color:var(--red);font-weight:750;box-shadow:inset 3px 0 var(--red)}
.notice-chip.critical .long-notice,.notice-chip.warning .long-notice{font-weight:700}
.notice-chip.bin-soon{color:var(--orange);border-color:var(--orange)}
.home .context-alert{width:100%;text-align:left;color:var(--txt);font:inherit;cursor:pointer}
.home .context-alert.red{color:var(--red);border-color:var(--red);box-shadow:inset 3px 0 var(--red);background:rgba(251,142,145,.12)}
.home .context-alert.orange{color:var(--orange);border-color:rgba(255,191,105,.65);background:rgba(255,191,105,.08)}
.home .context-alert.green{color:var(--green)}.home .context-alert.cyan{color:var(--cyan)}
.context-alert b,.context-alert .label{white-space:normal;overflow-wrap:anywhere;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2}
.context-alert .label{color:var(--muted)}.context-alert:focus-visible{outline:2px solid var(--cyan)}
.context-alert .priority-more{display:block;color:var(--muted);font-size:.68em;margin-top:.2em}
.fuel-row .station{white-space:normal;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow-wrap:anywhere;line-height:1.15}
.local .list-row{grid-template-columns:minmax(3.3em,.75fr) minmax(0,2.2fr) minmax(0,1.3fr)}
.local .list-row .end{white-space:normal;overflow-wrap:anywhere;font-size:.82em;line-height:1.15}
.local .list-row .muted,.aircraft-head .muted,.aircraft-route-names{white-space:normal;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow-wrap:anywhere}
.sport .match-list{justify-content:flex-start}
.sport .match-row{flex:0 1 auto;min-height:0;max-height:100%;gap:.28em;padding:.44em .52em}
.sport .match-list.many .match-row{flex:1 1 0}
.sport .match-list.single .match-row{flex:1;justify-content:center;gap:.65em}
.sport .match-list.single .team-logo{width:2.8em;height:2.8em}
.sport .match-list.single .match-team{font-size:1.15em}
.sport .match-team>span:last-child,.sport .match-venue span{white-space:normal;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow-wrap:anywhere}
.sport .match-date{align-items:flex-start;white-space:normal;line-height:1.15}
.sport .match-date small{text-align:right;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2}
.sport .feature-venue{white-space:normal;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;line-height:1.15}
.sport .fixture-list{display:flex;flex-direction:column;gap:.38em;flex:1;min-height:0;overflow:hidden}
.sport .fixture-row{border:1px solid var(--line);background:rgba(0,0,0,.13);border-radius:8px;padding:.44em .55em;display:flex;flex-direction:column;justify-content:center;gap:.22em;flex:0 1 auto;min-height:0}
.sport .fixture-list.many .fixture-row{flex:1 1 0}
.sport .fixture-head{display:flex;justify-content:space-between;align-items:baseline;font-size:.79em;gap:.5em;color:var(--muted)}
.sport .fixture-time{color:var(--cyan);font-weight:700}
.sport .fixture-title{font-weight:650;line-height:1.18;overflow-wrap:anywhere;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}
.sport .fixture-venue{font-size:.8em;color:var(--muted);line-height:1.12;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}
.sport .fixture-venue ha-icon{--mdc-icon-size:1em;vertical-align:middle}
.sport .fixture-list.single .fixture-title{-webkit-line-clamp:4;font-size:1.16em}
.sport .fixture-list.single .fixture-row{flex:0 1 auto;padding:.8em;gap:.45em}
.compact .sport .fixture-row{padding:.27em .38em;gap:.14em}
.compact .sport .match-list.single .team-logo{width:2em;height:2em}
.sleep-stage-list{flex:0 1 auto;align-content:start;gap:.36em}
.sleep-stage-list>div{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:.24em;padding:.4em .45em;border:1px solid var(--line);border-radius:6px;background:rgba(0,0,0,.12)}
.sleep-stage-list b{margin-left:0}.sleep-stage-list .stage-share{grid-column:2/-1;color:var(--muted);font-size:.77em}
.sleep-scores{margin-top:auto}
.recovery-baseline{display:flex;align-items:center;gap:.3em;justify-content:space-between;font-size:.82em;background:rgba(88,200,233,.065);border:1px solid var(--line);border-radius:7px;padding:.4em .5em;color:var(--muted);flex:none}
.recovery-baseline b{color:var(--cyan);white-space:nowrap}
.health-trend.weight-trend{flex:1.15;border:0;padding-bottom:0}
.health-trend .trend-meta span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.compact .sleep-stage-list>div{padding:.22em .27em}
.tiny .sleep-stage-list{grid-template-columns:repeat(2,minmax(0,1fr))}.tiny .sleep-stage-list .stage-share{display:none}
.tiny .recovery-baseline{font-size:.72em;padding:.2em}
.infra-host .host-rings{flex:1;min-height:0}
.infra-host .host-extra{flex:none}
.infra-trends{display:flex;gap:.4em;flex:0 1 3.75em;min-height:2.4em}
.infra-trend{display:flex;flex:1;min-width:0;min-height:0;flex-direction:column;gap:.13em;border-radius:6px;background:rgba(0,0,0,.11);padding:.22em .34em}
.infra-trend-label{display:flex;justify-content:space-between;gap:.24em;font-size:.74em;color:var(--muted);white-space:nowrap}
.infra-trend-label b{color:var(--txt)}
.infra-spark{flex:1;min-width:0;min-height:0;overflow:hidden}
.infra-spark svg{display:block;width:100%;height:100%}
.infra-no-history{font-size:.72em;color:var(--muted);margin:auto;text-align:center}
.infra-internet .network-hero{flex:.7}
.infra-internet .infra-trends{flex:1;min-height:3em}
.infra-history-status{font-size:.67em;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:none}
.compact .infra-trends{min-height:2em;flex-basis:2.7em}
.favorite-button.playing-favorite{border-color:var(--cyan);background:rgba(88,200,233,.12);box-shadow:inset 0 0 0 1px var(--cyan);position:relative}
.favorite-button .playing-marker{position:absolute;top:.32em;right:.32em;background:var(--cyan);color:var(--bg);border-radius:20px;padding:.25em;display:grid;place-items:center;z-index:1}
.playing-marker ha-icon{--mdc-icon-size:1em}
.station-label,.track-details .track-title{overflow-wrap:anywhere}
`;

// Share history responses between view mounts during automatic panel rotation.
const historyCache = new Map();
const calendarId=v=>typeof v==="string"?v.trim().toLowerCase().replace(/^calendar\./,""):"";
const timeMins=v=>typeof v==="string"&&/^([01]\d|2[0-3]):[0-5]\d$/.test(v)?Number(v.slice(0,2))*60+Number(v.slice(3)):null;
const inWindow=(m,a,b)=>m!==null&&a!==null&&b!==null&&a!==b&&(a<b?m>=a&&m<b:m>=a||m<b);
const DEFAULT_SPORT_EXCLUSIONS=["ical_nextspaceflight","ical_home_assistant_devs","ical_igtc","ical_itgc","ical_tcr_australia","ical_extreme_e"];

class TBSHDisplayPanel extends HTMLElement {
  constructor(){
    super(); this.attachShadow({mode:"open"});
    this._lastRefs=[];this._history=null;this._lastHistory=0;this._historyError=false;
    this._raf=0;this._timer=0;this._rotationTimer=0;this._generation=0;this._rotate=false;
    this._onResize=()=>this._size();
    this._onVisibility=()=>{if(!document.hidden){this._update(true);this._fetchHistory();this._armRotation();this._armSport();}else{clearTimeout(this._rotationTimer);clearTimeout(this._sportTimer);}};
    this.shadowRoot.innerHTML='<style>'+CSS+'</style><div class="screen"><header class="top"></header><main class="body"></main><footer class="footer"></footer><dialog class="notice-dialog" aria-labelledby="notice-title"><div class="notice-dialog-head"><h2 id="notice-title">Notifications</h2><button type="button" data-close-notices aria-label="Close notifications">Close</button></div><div class="notice-dialog-body"></div></dialog><dialog class="settings-dialog" aria-labelledby="settings-title"><div class="notice-dialog-head"><h2 id="settings-title">Display settings</h2><button type="button" data-close-settings>Close</button></div><div class="settings-content"></div></dialog></div>';
    this.screen=this.shadowRoot.querySelector(".screen");
    this.header=this.shadowRoot.querySelector(".top");
    this.body=this.shadowRoot.querySelector(".body");
    this.footer=this.shadowRoot.querySelector(".footer");
    this.noticeDialog=this.shadowRoot.querySelector(".notice-dialog");
    this.settingsDialog=this.shadowRoot.querySelector(".settings-dialog");
    this.settingsDialog.addEventListener("click",e=>{if(e.target.closest("[data-close-settings]")||e.target===this.settingsDialog)this._closeSettings();if(e.target.closest("[data-reset-settings]")){this._prefs={};this._storePrefs();this._rotate=this._pref("auto_rotate",false);try{if(this._userKey)sessionStorage.removeItem(this._storageKey("rotate"));}catch{}this._renderSettings();this._settingsChanged();}});
    this.settingsDialog.addEventListener("change",e=>{const k=e.target.dataset.setting;if(!["appearance","privacy","scheduled_rotation","clock_style","density","edge_clearance"].includes(k))return;this._prefs={...(this._prefs||{}),[k]:k==="edge_clearance"?Number(e.target.value):["appearance","clock_style","density"].includes(k)?e.target.value:e.target.checked};this._storePrefs();this._settingsChanged();});
    this.settingsDialog.addEventListener("close",()=>{this._armRotation();this._armSport();this.footer.querySelector('[data-action="settings"]')?.focus();});
    this.noticeDialog.addEventListener("click",e=>{if(e.target.closest("[data-close-notices]")||e.target===this.noticeDialog)this._closeNotices();});
    this.noticeDialog.addEventListener("close",()=>{this._armRotation();this._armSport();this.footer.querySelector(".notice-button")?.focus();});
    this.footer.addEventListener("click",e=>this._click(e));
    this.footer.addEventListener("change",e=>{if(e.target.matches("select[data-nav]"))this._navigate(e.target.value);});
    this.header.addEventListener("click",e=>this._bodyClick(e));
    this.body.addEventListener("click",e=>this._bodyClick(e));
    this.body.addEventListener("change",e=>this._bodyChange(e));
    this.body.addEventListener("error",e=>{if(e.target.matches?.("img[data-fallback]"))e.target.hidden=true;},true);
    this.body.addEventListener("load",e=>{if(e.target.matches?.("img[data-fallback]")){const f=e.target.previousElementSibling;if(f?.matches(".logo-fallback,ha-icon"))f.style.visibility="hidden";}},true);
    this.body.addEventListener("input",e=>{if(e.target.matches("input[data-volume]"))e.target.nextElementSibling.textContent=e.target.value+"%";});
    this.body.addEventListener("focusout",()=>this._update(true));
  }
  setConfig(config){
    if(!ORDER.includes(config.panel))throw new Error("Unknown display panel");
    if(!config.entities || typeof config.entities!=="object")throw new Error("entities mapping required");
    this._config={...config,base_path:config.base_path||"/tbsh-display",rotate_seconds:Math.max(15,Number(config.rotate_seconds)||45)};
    this._panelKeys=Object.values(config.entities).filter(v=>typeof v==="string"&&v.includes("."));
    this._keys=[...new Set([...this._panelKeys,...this._notificationIds(config),...(config.panel==="infrastructure"?Object.values(INFRA_ALIASES).flat():[]),config.display_settings?.sun_entity||"sun.sun"])];
    this._userKey=null;this._userLoaded=false;this._loadUserPrefs();
    this._sportAuto=config.sport_rotation!==false;this._sportPage=0;this._sportPageCounts={};clearTimeout(this._sportTimer);
    this._noticeHtml="";if(this.noticeDialog?.open)this._closeNotices();if(this.settingsDialog?.open)this._closeSettings();
    this._lastRefs=[];this._history=null;this._lastHistory=0;this._historyError=false;this._healthHistory=null;this._healthHistoryError=false;this._lastHealthFetch=0;this._healthPending=false;this._infraHistory=null;this._infraError=false;this._infraPending=false;this._lastInfraFetch=0;this._generation++;

    this._chartSizes={};this._weatherMode="overview";this._selectedSpeaker=null;this._favPage=0;this._serviceMessage="";
    this.body.className="body "+config.panel;
    if(this.isConnected){this._size();this._update(true);this._fetchHistory();this._armRotation();this._armSport();}
  }
  set hass(hass){
    this._hass=hass;
    if(!this._config)return;
    const userChanged=this._loadUserPrefs();
    const refs=this._keys.map(k=>hass.states[k]);
    const changed=refs.length!==this._lastRefs.length||refs.some((v,i)=>v!==this._lastRefs[i]);
    this._lastRefs=refs;
    if(userChanged||changed||this._connectedStatus!==hass.connected){this._connectedStatus=hass.connected;this._update();}
    if(userChanged){this._size();this._armRotation();this._armSport();}
    if(this.isConnected && ["solar","health","infrastructure"].includes(this._config.panel))this._fetchHistory();
  }
  get hass(){return this._hass}
  getCardSize(){return 10}
  connectedCallback(){
    window.addEventListener("resize",this._onResize);
    window.visualViewport?.addEventListener("resize",this._onResize);
    document.addEventListener("visibilitychange",this._onVisibility);
    if(window.ResizeObserver){this._ro=new ResizeObserver(this._onResize); this._ro.observe(this);}
    this._size();this._update(true);this._fetchHistory();this._armRotation();this._armSport();
    this._timer=setInterval(()=>{if(!document.hidden){this._size();this._update(true);this._fetchHistory();}},60000);
    this._clockTimer=setInterval(()=>{if(!document.hidden&&this._config?.panel==="clock"){const minute=this._hour(Date.now());if(this._lastClockMinute!==minute&&this._navOrder().includes("clock"))this._update(true);}},1000);
  }
  disconnectedCallback(){
    window.removeEventListener("resize",this._onResize);
    window.visualViewport?.removeEventListener("resize",this._onResize);
    document.removeEventListener("visibilitychange",this._onVisibility);
    if(this.noticeDialog?.open)this._closeNotices();if(this.settingsDialog?.open)this._closeSettings();clearTimeout(this._sportTimer);this._ro?.disconnect();clearInterval(this._timer);clearInterval(this._clockTimer);clearTimeout(this._rotationTimer);clearTimeout(this._renderTimer);
    if(this._raf)cancelAnimationFrame(this._raf);
    this._raf=0;this._renderTimer=0;this._generation++;
  }
  _storageKey(kind){return this._config.base_path+":display-v7:"+encodeURIComponent(this._userKey||"anonymous")+":"+kind;}
  _loadUserPrefs(){
    const u=this._hass?.user, id=u?.id||u?.name||null, name=String(u?.name||"").trim().toLowerCase();
    if(this._userKey===id&&this._userLoaded)return false;
    this._userLoaded=true;this._userKey=id;this._prefs={};this._profile={};
    const profiles=this._config?.display_settings?.user_profiles||{};
    const match=Object.keys(profiles).find(k=>k.trim().toLowerCase()===name||k===u?.id);
    if(match&&profiles[match]&&typeof profiles[match]==="object")this._profile=profiles[match];
    this._rotate=this._pref("auto_rotate",false);
    try{if(id){const saved=JSON.parse(localStorage.getItem(this._storageKey("settings"))||"{}");if(saved&&typeof saved==="object"&&!Array.isArray(saved))this._prefs=saved;const rotate=sessionStorage.getItem(this._storageKey("rotate"));if(rotate==="true"||rotate==="false")this._rotate=rotate==="true";}}catch{}
    this._footerPanel=null;this._healthHistory=null;this._history=null;this._infraHistory=null;this._infraError=false;this._infraPending=false;this._lastInfraFetch=0;this._healthPending=false;this._lastHealthFetch=0;this._lastHistory=0;this._generation++;
    return true;
  }
  _pref(key,fallback){
    const v=this._prefs?.[key]??this._profile?.[key]??this._config?.display_settings?.[key]??fallback;
    return key==="density"?["comfortable","compact","distance"].includes(v)?v:"comfortable":key==="edge_clearance"?clamp(num(v)??0,0,48):key==="appearance"?["auto","day","night"].includes(v)?v:"auto":key==="clock_style"?["words","digital","analogue","split"].includes(v)?v:"words":typeof fallback==="boolean"?typeof v==="boolean"?v:fallback:v;
  }
  _private(){return this._pref("privacy",false);}
  _navOrder(){const hidden=this._pref("hidden_views",[]);return ORDER.filter(k=>(!Array.isArray(hidden)||!hidden.includes(k))&&(k!=="health"||!this._private()));}
  _night(now){
    const mode=this._pref("appearance","auto");
    if(mode!=="auto")return mode==="night";
    const sun=this._hass?.states?.[this._config?.display_settings?.sun_entity||"sun.sun"]?.state;
    if(sun==="above_horizon"||sun==="below_horizon")return sun==="below_horizon";
    return inWindow(this._mins(now),timeMins(this._config?.display_settings?.night_start||"21:00"),timeMins(this._config?.display_settings?.night_end||"06:00"));
  }
  _rotationPool(){
    const requested=this._pref("rotation_panels",null);
    const rows=this._pref("rotation_schedule",[]);
    // Explicit allowlist, otherwise the standard views plus any scheduled view.
    const scheduled=this._pref("scheduled_rotation",true)&&Array.isArray(rows)
      ? rows.flatMap(r=>Array.isArray(r?.panels)?r.panels:[]) : [];
    const allowed=Array.isArray(requested)?requested:[...AUTO,...scheduled];
    return [...new Set(allowed)].filter(k=>this._navOrder().includes(k));
  }
  _rotationOrder(now){
    const allowed=this._rotationPool(),requested=this._pref("rotation_panels",null);
    const fallback=(Array.isArray(requested)?[...new Set(requested)]:AUTO).filter(k=>allowed.includes(k));
    if(!this._pref("scheduled_rotation",true))return fallback;
    const rows=this._pref("rotation_schedule",[]);
    const active=Array.isArray(rows)?rows.find(r=>r&&inWindow(this._mins(now),timeMins(r.from),timeMins(r.to))):null;
    return active&&Array.isArray(active.panels)?[...new Set(active.panels.filter(k=>allowed.includes(k)))]:fallback;
  }
  _rotationDelay(now){
    const interval=Math.max(15,Number(this._pref("rotate_seconds",this._config.rotate_seconds))||45)*1000;
    if(!this._pref("scheduled_rotation",true))return interval;
    const rows=this._pref("rotation_schedule",[]),m=this._mins(now);
    if(!Array.isArray(rows)||m===null)return interval;
    // Recheck at a schedule boundary, even when a single panel has been
    // displayed all night or a scheduled window has no eligible views.
    const boundaries=rows.flatMap(r=>[timeMins(r?.from),timeMins(r?.to)]).filter(v=>v!==null);
    const until=boundaries.map(v=>((v-m+1440)%1440||1440)*60000-(now%60000));
    return Math.max(100,Math.min(interval,...until));
  }
  _storePrefs(){try{if(this._userKey)localStorage.setItem(this._storageKey("settings"),JSON.stringify(this._prefs||{}));}catch{}}
  _settingsChanged(){
    this._footerPanel=null;
    if(!this._navOrder().includes("health")&&this._config?.panel==="health"){this._healthHistory=null;this._lastHealthFetch=0;}
    this._size();this._update(true);this._fetchHistory();this._armRotation();this._armSport();
  }
  _renderSettings(){
    const el=this.settingsDialog?.querySelector(".settings-content");if(!el)return;
    const mode=this._pref("appearance","auto"),privacy=this._private(),schedule=this._pref("scheduled_rotation",true),density=this._pref("density","comfortable"),edge=this._pref("edge_clearance",0);
    el.innerHTML='<div class="setting-row"><div><label for="appearance">Appearance</label><span class="muted">Auto follows sunrise and sunset. Night uses a lower-luminance palette.</span></div><select id="appearance" class="settings-choice" data-setting="appearance">'+["auto","day","night"].map(m=>'<option value="'+m+'" '+(m===mode?"selected":"")+'>'+m[0].toUpperCase()+m.slice(1)+'</option>').join("")+'</select></div><div class="setting-row"><div><label for="density">Display density</label><span class="muted">Comfortable for tablets, compact for desktops, distance for larger text.</span></div><select id="density" data-setting="density" class="settings-choice">'+["comfortable","compact","distance"].map(m=>'<option value="'+m+'" '+(m===density?"selected":"")+'>'+m[0].toUpperCase()+m.slice(1)+'</option>').join("")+'</select></div><div class="setting-row"><div><label for="edge-clearance">Right edge clearance</label><span class="muted">Reserve room for device overlay controls.</span></div><select id="edge-clearance" class="settings-choice" data-setting="edge_clearance">'+[0,12,24,36,48].map(v=>'<option value="'+v+'" '+(v===edge?"selected":"")+'>'+v+' px</option>').join("")+'</select></div><div class="setting-row"><div><label for="scheduled">Scheduled rotation</label><span class="muted">Use time-of-day panel schedules when Auto is on.</span></div><input type="checkbox" id="scheduled" data-setting="scheduled_rotation" '+(schedule?"checked":"")+'></div><div class="setting-row"><div><label for="privacy">Hide health panel</label><span class="muted">Local display preference only, not a security restriction.</span></div><input type="checkbox" id="privacy" data-setting="privacy" '+(privacy?"checked":"")+'></div><div class="setting-row"><div><label for="clock-style">Clock design</label></div><select id="clock-style" class="settings-choice" data-setting="clock_style">'+["words","digital","analogue","split"].map(m=>'<option value="'+m+'" '+(m===this._pref("clock_style","words")?"selected":"")+'>'+m[0].toUpperCase()+m.slice(1)+'</option>').join("")+'</select></div><div class="setting-row"><span class="muted">Preferences for this user on this browser.</span><button data-reset-settings>Reset defaults</button></div>';
  }
  _openSettings(){
    if(!this.settingsDialog||this.settingsDialog.open)return;
    this._renderSettings();try{this.settingsDialog.showModal();}catch{this.settingsDialog.setAttribute("open","");}
    this._armRotation();this._armSport();
  }
  _closeSettings(){
    const d=this.settingsDialog;if(!d?.open)return;
    if(typeof d.close==="function")d.close();else{d.removeAttribute("open");this._armRotation();this._armSport();}
  }
  _armSport(){
    clearTimeout(this._sportTimer);
    if(this._config?.panel!=="sport"||!this._navOrder().includes("sport")||!this._sportAuto||!this.isConnected||document.hidden||this.noticeDialog?.open||this.settingsDialog?.open)return;
    this._sportTimer=setTimeout(()=>{
      if(!document.hidden&&this.isConnected&&Object.values(this._sportPageCounts||{}).some(x=>x>1)){this._sportPage=(this._sportPage||0)+1;this._update(true);}
      this._armSport();
    },clamp(Number(this._config.sport_rotate_seconds)||12,5,120)*1000);
  }
  _sportSlice(key,items,limit){
    const pages=Math.max(1,Math.ceil(items.length/limit)),pos=((this._sportPage||0)%pages+pages)%pages;
    this._sportPageCounts={...(this._sportPageCounts||{}),[key]:pages};
    let start=pos*limit,end=(pos+1)*limit;
    if(pages>1&&limit>=3&&items.length%limit===1){if(pos===pages-2)end--;if(pos===pages-1)start--;}
    return {items:items.slice(start,end),hint:pages>1?'<span class="sport-page">'+(pos+1)+'/'+pages+'</span>':""};
  }
  _size(){
    if(!this.isConnected)return;
    const width=this.getBoundingClientRect().width;
    if(width<100)return;
    const viewport=window.visualViewport;
    const top=Math.max(0,this.getBoundingClientRect().top-(viewport?.offsetTop||0));
    const available=Math.max(100,Math.floor((viewport?.height||window.innerHeight)-top-12));
    const portrait=width/available<1.18;
    // Scale against the actual card bounds, not screen resolution or model.
    const density=this._pref("density","comfortable"),edge=this._pref("edge_clearance",0),usableWidth=Math.max(100,width-edge);
    const nominal=portrait?clamp(Math.min(usableWidth/57,available/75),9,17):clamp(Math.min(usableWidth/85,available/49),9,21);
    const base=clamp(nominal*(density==="compact"?.88:density==="distance"?1.15:1),9,24);
    const compact=density==="compact"||available<600||(portrait&&available<850)||usableWidth<750;
    const tiny=width<500||available<410;
    const key=[Math.floor(width),available,portrait,compact,tiny,base.toFixed(2),density,edge].join(":");
    if(key===this._sizeKey)return;
    this._sizeKey=key;this._base=base;
    this.screen.style.height=available+"px";
    this.screen.style.setProperty("--base",base.toFixed(2)+"px");
    this.screen.style.setProperty("--edge-clearance",edge+"px");
    for(const d of ["comfortable","compact","distance"])this.screen.classList.toggle("density-"+d,d===density);
    this.screen.classList.toggle("portrait",portrait);
    this.screen.classList.toggle("compact",compact);
    this.screen.classList.toggle("tiny",tiny);
    this._tiny=tiny;this._compact=compact;this._portrait=portrait;this._distance=density==="distance";
    this._update(true);
  }
  _update(force=false){
    if(!this.isConnected||!this._hass||!this._config||document.hidden)return;
    if(this._renderTimer||this._raf)return;
    // Collapse bursts of state_changed events into at most two paints/second.
    const delay=force?0:Math.max(0,500-(Date.now()-(this._lastRender||0)));
    this._renderTimer=setTimeout(()=>{this._renderTimer=0;this._raf=requestAnimationFrame(()=>{this._raf=0;this._render();this._lastRender=Date.now();});},delay);
  }
  _measureVisuals(){
    if(!this.isConnected||!this.body?.querySelectorAll)return;
    const sizes=this._chartSizes||(this._chartSizes={});
    let changed=false;
    // All wrappers flex to available space, independently of the SVG's intrinsic ratio.
    // One additional render only when the actual wrapper dimensions change.
    for(const el of this.body.querySelectorAll("[data-chart-size]")){
      const key=el.dataset.chartSize,w=el.clientWidth,h=el.clientHeight,prev=sizes[key];
      if(w<50||h<25)continue;
      if(!prev||Math.abs(prev.w-w)>1||Math.abs(prev.h-h)>1){sizes[key]={w,h};changed=true;}
    }
    if(changed)this._update(true);
  }
  _entityId(k){
    const id=this._config?.entities?.[k],states=this._hass?.states||{};
    if(this._config?.panel!=="infrastructure"||!id?.includes("pvenuc2")||!INFRA_ALIASES[k])return id;
    return [id,...INFRA_ALIASES[k]].find(e=>states[e]&&str(states[e].state)!==EMPTY)||id;
  }
  _state(k){return this._hass?.states?.[this._entityId(k)];}
  _v(k){return this._state(k)?.state;}
  _n(k){return num(this._v(k));}
  _text(k){return esc(str(this._v(k)));}
  _unit(k,fallback=""){return this._state(k)?.attributes?.unit_of_measurement||fallback;}
  _tz(){return this._hass?.config?.time_zone||"Australia/Sydney";}
  _date(t,options){try{return new Intl.DateTimeFormat("en-AU",{timeZone:this._tz(),...options}).format(new Date(t));}catch{return EMPTY;}}
  _day(t){try{const p=new Intl.DateTimeFormat("en-CA",{timeZone:this._tz(),year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(new Date(t));return p.filter(x=>x.type!=="literal").map(x=>x.value).join("-");}catch{return "";}}
  _hour(t){return this._date(t,{hour:"2-digit",minute:"2-digit",hourCycle:"h23"});}
  _mins(t){const p=this._hour(t).split(":").map(Number);return p.length===2&&p.every(Number.isFinite)?p[0]*60+p[1]:null;}
  _forecastNights(rows,now){
    if(!rows.length)return [];
    const sun=this._hass?.states?.[this._config?.display_settings?.sun_entity||"sun.sun"];
    if(!["above_horizon","below_horizon"].includes(sun?.state))return [];
    const rise=dateMs(sun.attributes?.next_rising),set=dateMs(sun.attributes?.next_setting);
    if(!Number.isFinite(rise)||!Number.isFinite(set)||rise<now||set<now)return [];
    const first=rows[0].t,last=Math.max(first+3600000,rows.at(-1).t);
    const ranges=sun.state==="below_horizon"?[[now,rise],[set,last]]:[[set,rise]];
    return ranges.map(([a,b])=>[Math.max(first,a),Math.min(last,b)]).filter(([a,b])=>a<b);
  }
  _forecast(key,hourly){
    const s=this._state("forecasts");const raw=s?.attributes?.[key];
    if(!Array.isArray(raw)||!s||["unknown","unavailable"].includes(s.state))return [];
    const now=Date.now(),today=this._day(now),seen=new Set();
    return raw.filter(r=>r&&typeof r==="object").map(r=>({...r,t:dateMs(r.datetime)})).filter(r=>Number.isFinite(r.t)&&(hourly?r.t>=now&&r.t<now+86400000:this._day(r.t)>=today)).sort((a,b)=>a.t-b.t).filter(r=>{const k=hourly?r.t:this._day(r.t);if(seen.has(k))return false;seen.add(k);return true;}).slice(0,hourly?24:7);
  }
  _panel(cls,name,hint,body){return `<section class="panel ${cls}">${title(name,hint)}${body}</section>`;}
  _render(){
    const now=Date.now(),key=this._config.panel,weather=key==="weather",solar=key==="solar",meta=PANELS[key],primary=weather?this._n("temperature"):solar?this._n("solar"):null;
    const allowed=this._navOrder().includes(key),condition=allowed?str(this._v("condition")):EMPTY,storm=weather&&this._weatherMode==="storms";
    const weatherSwitch=weather&&allowed?'<div class="weather-toggle"><button class="mode-switch '+(!storm?"active":"")+'" data-mode="overview">Overview</button><button class="mode-switch '+(storm?"active":"")+'" data-mode="storms">Rain &amp; storms</button></div>':"";
    const hero=!allowed?"":weather?'<div class="header-hero"><b>'+scaleUnit(primary,"°C",1)+'</b><span>'+esc(labelCondition(condition))+'</span></div>':solar?'<div class="header-hero"><b>'+watts(primary)+'</b><span>Solar generation</span></div>':"";
    this.screen.classList.toggle("clock-screen",key==="clock"&&allowed);
    this.screen.classList.toggle("night",this._night(now));
    const sportSwitch=key==="sport"&&allowed?'<div class="sport-controls"><button data-sport="prev" title="Previous sports page" aria-label="Previous sports page">'+icon("mdi:chevron-left")+'</button><button data-sport="auto" class="'+(this._sportAuto?"active":"")+'" aria-label="Automatic sports paging" aria-pressed="'+!!this._sportAuto+'">'+icon(this._sportAuto?"mdi:pause":"mdi:play")+'<span class="sport-label"> '+(this._sportAuto?"Paging":"Paused")+'</span></button><button data-sport="next" title="Next sports page" aria-label="Next sports page">'+icon("mdi:chevron-right")+'</button></div>':"";
    const retainedSportFocus=this.shadowRoot.activeElement?.dataset?.sport;
    this.header.innerHTML='<div class="identity">'+icon(weather?weatherIcon(condition):meta[1],solar?"sunicon":"")+'<div><div class="heading">'+esc(meta[0])+'</div><div class="sub">'+esc(this._config.location||"Tamworth")+' · '+esc(meta[2])+'</div>'+'</div></div>'+hero+weatherSwitch+sportSwitch+'<div class="top-right"><div><div class="clock">'+esc(this._hour(now))+'</div><div class="date">'+esc(this._date(now,{weekday:"short",day:"numeric",month:"short",year:"numeric"}))+'</div></div></div>';
    if(retainedSportFocus)this.header.querySelector('[data-sport="'+retainedSportFocus+'"]')?.focus({preventScroll:true});
    this.body.className="body "+(storm?"storms":key)+(weather||solar||["sonos","health","clock"].includes(key)?"":" extra-grid");
    // Preserve controls as the user moves a volume slider or opens a source list.
    const focused=this.shadowRoot.activeElement;
    if(!allowed||key!=="sonos"||!focused?.matches("input[data-volume],select[data-sonos-select]")){
      this.body.innerHTML=!allowed?'<div class="privacy-screen">'+icon("mdi:lock-outline")+'<h2>Panel hidden</h2><div class="muted">Choose an available view from the navigation menu.</div></div>':weather?(storm?this._storms():this._weather(now)):solar?this._solar(now):this["_"+key](now);
    }
    const any=this._panelKeys.some(id=>str(this._hass.states[id]?.state)!==EMPTY);
    const status=this._hass.connected===false?"Disconnected":key!=="clock"&&(!any||(weather||solar)&&primary===null)?"Data unavailable":"Connected";
    const description=this._noticeFooter(now,status);
    if(!this.footer.querySelector(".nav")||this._footerPanel!==key){
      this._footerPanel=key;
      const fullscreen=typeof document.documentElement.requestFullscreen==="function"&&!/iPad|iPhone|iPod/.test(navigator.userAgent)?'<button data-action="fullscreen" title="Toggle fullscreen" aria-label="Toggle fullscreen">'+icon("mdi:fullscreen")+'</button>':"";
      this.footer.innerHTML='<div class="footer-summary">'+description+'</div><nav class="nav"><button class="short-nav" data-action="prev" title="Previous panel" aria-label="Previous panel">'+icon("mdi:chevron-left")+'</button><select data-nav aria-label="Choose display panel">'+this._navOrder().map(k=>'<option value="'+k+'" '+(k===key?"selected":"")+'>'+esc(PANELS[k][0])+'</option>').join("")+'</select><button class="short-nav" data-action="next" title="Next panel" aria-label="Next panel">'+icon("mdi:chevron-right")+'</button>'+(this._config.allow_rotation===false||!this._rotationPool().includes(key)||!allowed?"":'<button data-action="rotate" title="Cycle information panels automatically" aria-label="Cycle panels automatically" aria-pressed="'+this._rotate+'">'+icon("mdi:play-circle-outline")+'<span class="nav-label">Auto</span></button>')+fullscreen+'<button data-action="settings" title="Display settings" aria-label="Display settings">'+icon("mdi:cog-outline")+'</button>'+(this._navOrder().includes("sonos")?'<button class="sonos-shortcut" data-action="sonos" title="Open Sonos" aria-label="Open Sonos" '+(key==="sonos"?'aria-current="page"':"")+'>'+icon("mdi:speaker-multiple")+'<span>Sonos</span></button>':"")+'</nav>';
      this._syncRotate();
    }else{
      const summary=this.footer.querySelector(".footer-summary");
      // Only touch the footer when text changes; preserve button focus.
      if(summary&&description!==this._lastNoticeFooter){
        const hadFocus=this.shadowRoot.activeElement?.matches(".notice-button");
        summary.innerHTML=description;
        if(hadFocus)summary.querySelector(".notice-button")?.focus();
      }
    }
    this._lastNoticeFooter=description;this._refreshNotices(now);this._measureVisuals();
  }
  _weather(now){
    const n=k=>this._n(k),txt=k=>this._text(k);
    const thermal=this._panel("thermal","Thermal & comfort","",`
      <div class="ring-row">${ring(n("temperature"),-5,45,"var(--orange)",scaleUnit(n("temperature"),"°",1),"Air temperature")}${ring(n("humidity"),0,100,"var(--cyan)",scaleUnit(n("humidity"),"%",0),"Humidity")}</div>
      <div class="metrics2">${metric("Feels like",n("feels"),"°C",1,"orange")}${metric("Dew point",n("dew"),"°C",1,"cyan")}</div>
      <div class="pair"><span>Today's high / low</span><strong><span class="hi">${scaleUnit(n("temp_max"),"°",1)}</span> / <span class="lo">${scaleUnit(n("temp_min"),"°",1)}</span></strong></div>
      <div class="pair hide-compact"><span>Wet bulb</span><strong>${scaleUnit(n("wet_bulb"),"°C",1)}</strong></div>`);
    const windValues=[["Live","wind","var(--cyan)"],["Average","wind_avg","var(--purple)"],["Gust","gust","var(--orange)"],["Lull","lull","var(--green)"]];
    const vmax=Math.max(30,...windValues.map(v=>n(v[1])||0));
    const wind=this._panel("wind","Wind",n("wind")===0?"Calm":str(this._v("beaufort"))===EMPTY?"":esc(labelCondition(this._v("beaufort"))),`
      <div class="wind-body">${compass(n("wind_dir"),n("wind"))}<div class="wind-bars">${windValues.map(([label,k,c])=>`<div><div class="bar-label"><span class="muted">${label}</span><b>${fmt(n(k),1)}</b></div><div class="track"><div class="fill" style="background:${c};width:${clamp((n(k)||0)/vmax*100,0,100)}%"></div></div></div>`).join("")}</div></div>
      ${pair("Direction",n("wind")===0?"Calm":n("wind_dir")!==null?`${cardinal(n("wind_dir"))} · ${fmt(n("wind_dir"),0)}°`:EMPTY)}
      ${pair("Wind speeds","km/h")}`);
    const rain=this._panel("rain","Rainfall",`${scaleUnit(n("rain_rate"),"mm/h",1)}`,`
      <div class="rain-main">${metric("Today",n("rain_today"),"mm",1,"cyan")}${metric("Yesterday",n("rain_yesterday"),"mm",1)}</div>
      <div class="metrics2">${metric("Past hour",n("rain_hour"),"mm",1)}${metric("Duration today",n("rain_duration"),"min",0)}</div>
      <div class="rain-year"><span class="muted">Year to date · station</span><b>${scaleUnit(n("rain_year"),"mm",1)}</b></div>
      <div class="pair"><span>5-min intensity</span><strong>${scaleUnit(n("intensity_5"),"mm/h",1)}</strong></div><div class="pair hide-compact"><span>Rain days this year</span><strong>${fmt(n("rain_days"),0)}</strong></div>`);
    const sky=this._panel("sky","Atmosphere & UV",esc(labelCondition(this._v("pressure_trend"))),`
      <div class="sky-body"><div class="big-pressure"><div><div class="label">Sea-level pressure</div><div class="muted">${n("pressure_change")===null?"1h change —":(n("pressure_change")>0?"+":"")+fmt(n("pressure_change"),1)+" hPa / 1h"}</div></div><b>${scaleUnit(n("pressure"),"hPa",1)}</b></div>
      <div class="metrics2">${metric("UV index",n("uv"),"",1,"orange")}${metric("Solar radiation",n("irradiance"),"W/m²",0,"orange")}</div>
      <div class="metrics2">${metric("Visibility",n("visibility"),"km",1)}${metric("Cloud base",n("cloud_base"),"m",0)}</div></div>
      <div class="pair"><span>Station battery</span><strong>${scaleUnit(n("station_battery"),"%",0)}</strong></div>`);
    const hourly=this._forecast(this._config.hourly_attribute||"weatherflow_forecast_brisbane_st_hourly",true);
    const temps=hourly.map(r=>num(r.temperature)).filter(v=>v!==null);
    const probs=hourly.map(r=>num(r.precipitation_probability)).filter(v=>v!==null);
    const geo=forecastGeometry(hourly,this._chartSizes?.forecast,this._base),nights=this._forecastNights(hourly,now);
    const conditionFor=r=>{const c=str(r.condition),night=nights.some(([a,b])=>r.t>=a&&r.t<b)||c==="clear-night";return {icon:c===EMPTY?"mdi:help-circle-outline":night&&c==="partlycloudy"?"mdi:weather-night-partly-cloudy":weatherIcon(c),colour:["lightning","lightning-rainy"].includes(c)?"var(--purple)":["rainy","pouring","hail","snowy","snowy-rainy"].includes(c)?"var(--cyan)":night&&["partlycloudy","clear-night"].includes(c)?"var(--purple)":c==="sunny"||c==="partlycloudy"?"var(--orange)":"var(--muted)"};};
    const hourlyContent=this._panel("hourly","Next 24 hours","WeatherFlow",`
      <div class="summary-line">${pill("Range "+(temps.length?`${fmt(Math.min(...temps))}° – ${fmt(Math.max(...temps))}°`:EMPTY))}${pill("Peak rain chance "+(probs.length?fmt(Math.max(...probs))+"%":EMPTY),"cyan")}${pill(hourly.length+" forecast hours")}</div>
      ${hourly.length?`<div class="forecast-conditions">${geo.samples.map(r=>{const c=conditionFor(r);return '<div style="left:'+(100*geo.x(r.t)/geo.w).toFixed(3)+'%" title="'+esc(this._hour(r.t)+" · "+labelCondition(r.condition))+'"><span style="color:'+c.colour+'">'+icon(c.icon)+'</span><small>'+esc(this._hour(r.t))+'</small></div>';}).join("")}</div>`:""}
      <div class="plot-wrap" data-chart-size="forecast">${forecastChart(hourly,t=>this._hour(t),this._chartSizes?.forecast,this._base,nights)}</div>
      <div class="chart-key"><span class="key" style="--key:var(--orange)">Temperature °C</span><span class="key" style="--key:var(--cyan)">Rain chance %</span>${nights.length?'<span class="key" style="--key:var(--night-chart)">Night</span>':""}</div>`);
    const days=this._forecast(this._config.daily_attribute||"east_tamworth_daily",false);
    const shown=this._tiny?days.slice(0,5):days;
    const daily=this._panel("daily","Extended outlook","BOM",`
      <div class="daily-head"><span>Day</span><span>Sky</span><span>High / low</span><span>Rain</span><span>Amount</span></div>
      ${shown.length?`<div class="day-list" style="--days:${shown.length}">${shown.map(a=>{const today=this._day(a.t)===this._day(now);return `<div class="day ${today?"today":""}"><span class="when">${today?"Today":esc(this._date(a.t,{weekday:"short",day:"numeric"}))}</span>${icon(weatherIcon(a.condition))}<span class="numbers"><b class="hi">${num(a.temperature)===null?EMPTY:fmt(a.temperature)+"°"}</b> <span class="lo">${num(a.templow)===null?EMPTY:fmt(a.templow)+"°"}</span></span><span class="numbers cyan">${num(a.precipitation_probability)===null?EMPTY:fmt(a.precipitation_probability)+"%"}</span><span class="numbers">${scaleUnit(a.precipitation,"mm",1)}</span></div>`}).join("")}</div>`:'<div class="empty">Daily forecast unavailable</div>'}
      <div class="muted">Chance and amount per forecast period</div>`);
    return thermal+wind+rain+sky+this._weatherHazards()+hourlyContent+daily;
  }
  _solar(now){
    const n=k=>this._n(k),txt=k=>this._text(k);
    const directional=(inflow,outflow,a,b)=>{
      if(inflow===null||outflow===null)return {text:"Unknown",value:null,dir:"none"};
      if(inflow>10&&outflow>10)return {text:"Both directions",value:null,dir:"none"};
      return inflow>10?{text:a,value:inflow,dir:"right"}:outflow>10?{text:b,value:outflow,dir:"left"}:{text:"Idle",value:Math.max(0,inflow,outflow),dir:"none"};
    };
    const grid=directional(n("grid_import"),n("grid_export"),"Importing","Exporting");
    const batt=directional(n("discharge"),n("charge"),"Discharging","Charging");
    const node=(cls,ic,label,value,sub="")=>`<div class="flow-node ${cls}">${icon(ic)}<div class="label">${label}</div><strong>${value}</strong>${sub?`<span class="mini">${sub}</span>`:""}</div>`;
    const arrow=(dir,c,cls)=>`<div class="arrow ${cls}" aria-hidden="true"><svg viewBox="0 0 60 24"><path d="M3 12 H57" fill="none" stroke="${dir==="none"?"var(--track)":c}" stroke-width="2.8" stroke-linecap="round"/>${dir==="right"?`<path d="M46 5 L57 12 L46 19" stroke="${c}" fill="none" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`:dir==="left"?`<path d="M14 5 L3 12 L14 19" stroke="${c}" fill="none" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`:""}</svg></div>`;
    const flow=this._panel("flow","Live energy flow","Instantaneous",`
      <div class="flow-labels"><span>Generation &amp; grid</span><span>Loads &amp; storage</span></div>
      <div class="flow-map">
      ${node("solar-node","mdi:solar-power","Solar",watts(n("solar")))}
      ${arrow(n("solar")>10?"right":"none","var(--orange)","solar-arr")}
      ${node("grid-node","mdi:transmission-tower","Grid",watts(grid.value),grid.text)}
      ${arrow(grid.dir,"var(--cyan)","grid-arr")}
      <div class="flow-bus"><div class="bus-rail"></div><span class="bus-hub">${icon("mdi:lightning-bolt")}<small>Inverter</small></span></div>
      ${arrow(n("house")>10?"right":"none","var(--txt)","home-arr")}
      ${node("home-node","mdi:home-lightning-bolt","House",watts(n("house")))}
      ${arrow(batt.dir==="right"?"left":batt.dir==="left"?"right":"none","var(--green)","battery-arr")}
      ${node("battery-node","mdi:battery-high","Battery",watts(batt.value),batt.text)}
      </div>
      <div class="summary-line">${pill("PV array "+scaleUnit(n("solar_capacity"),"kWp",1))}${pill("Inverter "+scaleUnit(n("inverter_capacity"),"kW",3))}${pill("Residual "+scaleUnit(n("balance"),"W",0))}</div>`);
    const runtime=n("runtime"),toFull=n("time_full");
    const battSub=batt.dir==="left"?pair("Time to full",scaleUnit(toFull,"h",1))+(toFull!==null&&toFull>=0&&toFull<48?'<div class="battery-outlook">At current charge rate · '+esc(this._date(now+toFull*3600000,{weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}))+'</div>':""):pair("Runtime at current load",scaleUnit(runtime,"h",1))+(runtime!==null&&runtime>=0&&runtime<72?'<div class="battery-outlook">If load stays constant, without additional charging: '+esc(this._date(now+runtime*3600000,{weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}))+'</div>':"");
    const battery=this._panel("battery","Battery storage",scaleUnit(n("capacity"),"kWh",0),`
      <div class="battery-ring">${ring(n("soc"),0,100,"var(--green)",scaleUnit(n("soc"),"%",0),"State of charge")}</div>
      <div class="metrics2">${metric("Usable",n("usable"),"kWh",1,"green")}${metric("Headroom",n("headroom"),"kWh",1)}</div>
      ${battSub}${pair("Temperature",scaleUnit(n("battery_temp"),"°C",1))}`);
    const minute=this._mins(now),tar=str(this._v("tariff")),tarLabel=tar===EMPTY?EMPTY:tar.replace(/_/g," ").replace(/^./,c=>c.toUpperCase());
    const tariff=this._panel("tariff","Globird tariff","Local time",`
      <div class="tariff-main"><b class="${tar==="peak"?"red":tar==="offpeak"||tar==="off_peak"?"green":"orange"}">${esc(tarLabel)}</b><span>${num(n("rate"))===null?EMPTY:`$${fmt(n("rate"),3)}<small>/kWh</small>`}</span></div>
      <div class="tariff-timeline" aria-label="Off-peak noon to 3 pm; peak 4 pm to 11 pm"><i style="width:50%;background:var(--orange)"></i><i style="width:12.5%;background:var(--green)"></i><i style="width:4.1667%;background:var(--orange)"></i><i style="width:29.1667%;background:var(--red)"></i><i style="width:4.1666%;background:var(--orange)"></i>${minute===null?"":`<span class="marker" style="left:${clamp(minute/1440*100,0,100)}%"></span>`}</div>
      <div class="tick-labels"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div>
      <div class="tariff-foot">12–15 free allowance · 16–23 peak</div>
      <div class="metrics2">${metric("Free remaining",n("free_remaining"),"kWh",1,"green")}${metric("Next change",n("tariff_minutes"),"min",0)}</div>
      ${pair("Export rate",n("export_rate")===null?EMPTY:`$${fmt(n("export_rate"),3)} / kWh`)}
      ${pair("Super export",this._v("super_export")==="on"?"Enabled":this._v("super_export")==="off"?"Disabled":EMPTY)}`);
    let chart='<div class="empty">Loading recorded power statistics…</div>';
    if(this._history)chart=powerChart(this._history.series,this._history.start,this._history.end,t=>this._hour(t),this._chartSizes?.power,this._base);
    else if(this._historyError)chart='<div class="empty">Recorded power statistics unavailable</div>';
    else if(this._config.history===false)chart='<div class="empty">Power history disabled</div>';
    const power=this._panel("power-chart","Power trend","Last 12 h · 5-min mean · kW",`
      <div class="chart-key"><span class="key" style="--key:var(--orange)">Solar</span><span class="key" style="--key:var(--txt)">Home</span><span class="key" style="--key:var(--cyan)">Grid (+ import)</span><span class="key" style="--key:var(--green)">Battery (+ discharge)</span></div>
      <div class="plot-wrap" data-chart-size="power">${chart}</div>
      <div class="muted">${this._historyError?(this._history?"Last recorded data shown; refresh failed.":"Recorded data could not be loaded."):this._history?"Positive: import / discharge. Negative: export / charge.":"Waiting for Recorder statistics."}</div>`);
    const net=n("cost_net"),generated=n("solar_daily"),remaining=n("forecast_remaining"),total=(generated!==null&&remaining!==null&&generated>=0&&remaining>=0)?generated+remaining:null;
    const today=this._panel("energy-today","Today's energy","Since midnight",`
      <div class="metrics2">${metric("Generated",n("solar_daily"),"kWh",1,"orange")}${metric("Consumed",n("house_daily"),"kWh",1)}${metric("Grid import",n("import_daily"),"kWh",1,"cyan")}${metric("Grid export",n("export_daily"),"kWh",1,"green")}</div>
      <div class="cost"><div><span class="label">Estimated net cost</span><div class="muted">${net===null?"Before ZeroHero": "After estimated ZeroHero"}</div></div><b>${money(net===null?n("cost_before"):net)}</b></div>
      <div class="forecast-visual"><div class="bar-label"><span>Solar outlook</span><b>${scaleUnit(n("forecast_today"),"kWh",1)} today</b></div><div class="track" aria-label="Actual generation plus forecast remaining">${total!==null&&total>0?'<div class="fill" style="width:'+clamp(generated/total*100,0,100)+'%;background:var(--orange)"></div>':""}</div><div class="forecast-labels"><span>Remaining <b>${scaleUnit(remaining,"kWh",1)}</b></span><span>Tomorrow <b>${scaleUnit(n("forecast_tomorrow"),"kWh",1)}</b></span></div></div>`);
    return flow+battery+tariff+power+today;
  }
  _attr(k,a){const s=this._state(k);return s&&str(s.state)!==EMPTY?s.attributes?.[a]:undefined;}
  _list(k,a){const v=this._attr(k,a);return Array.isArray(v)?v:[];}
  _m(label,k,dec=0,cls=""){return metric(label,this._n(k),this._unit(k),dec,cls);}
  _txtMetric(label,k){return '<div class="metric"><span class="label">'+esc(label)+'</span><b>'+this._text(k)+'</b></div>';}
  _gridMetrics(...items){return '<div class="metrics2">'+items.join("")+'</div>';}
  _row(time,main,sub,end){return '<div class="list-row"><div class="time">'+esc(time)+'</div><div><b>'+esc(main)+'</b><div class="muted">'+esc(sub||"")+'</div></div><div class="end">'+esc(end||"")+'</div></div>';}
  _rows(rows,empty){return '<div class="list">'+(rows.length?rows.join(""):'<div class="empty">'+esc(empty)+'</div>')+'</div>';}
  _noticeState(id){return typeof id==="string"?this._hass?.states?.[id]:undefined;}
  _noticeValid(s){return !!s&&str(s.state)!==EMPTY;}
  _notificationIds(config){
    const n=config?.notifications||{};
    return [n.bin_day,...Object.values(n.bom_warnings||{}),...(Array.isArray(n.alerts)?n.alerts.map(a=>a?.entity):[])].filter(id=>typeof id==="string"&&id.includes("."));
  }
  _warnings(){
    const shared=this._config.notifications?.bom_warnings;
    const entries=shared&&typeof shared==="object"&&!Array.isArray(shared)?Object.entries(shared):Object.entries(this._config.entities||{}).filter(([k])=>k.startsWith("warning_")).map(([k,id])=>[k.slice(8).replaceAll("_"," ").replace(/^./,x=>x.toUpperCase()),id]);
    const active=entries.filter(([,id])=>this._noticeState(id)?.state==="on").map(([label])=>label);
    const known=entries.filter(([,id])=>["on","off"].includes(this._noticeState(id)?.state)).length,keys=entries.map(([label])=>label);
    return {keys,active,known,label:active.length?active.length+" BOM warning"+(active.length===1?"":"s")+" active":known&&known===keys.length?"No active monitored BOM warnings":"Warning coverage incomplete"};
  }
  _weatherHazards(){
    const w=this._warnings(),offline=this._hass?.connected===false,cls=w.active.length?"active":offline||w.known!==w.keys.length||!w.keys.length?"incomplete":"";
    const strikeTs=dateMs(this._v("strike")),last=Number.isFinite(strikeTs)?this._date(strikeTs,{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"}):EMPTY;
    const h=this._n("station_strikes_hour"),three=this._n("station_strikes_three");
    const warningValue=w.active.length?w.active.length+(offline?" last reported ":" active ")+(w.active.length===1?"warning":"warnings"):offline?"Data offline":w.known&&w.known===w.keys.length?"No active warnings":"Coverage incomplete";
    const names=w.active.length?w.active.join(" · "):offline?"Last reported values only":w.known&&w.known===w.keys.length?"No active monitored BOM warnings":"Not all warning sensors are reporting";
    const tile=(label,value,extra="")=>'<div class="lightning-tile '+extra+'"><div class="label">'+esc(label)+'</div><b>'+value+'</b></div>';
    return '<section class="panel weather-hazards" aria-label="BOM warnings and lightning"><div class="weather-warning '+cls+'">'+icon(w.active.length?"mdi:weather-lightning":cls==="incomplete"?"mdi:alert-circle-outline":"mdi:shield-check-outline")+'<div class="warning-copy"><div class="warning-caption">BOM warnings <span>'+w.known+'/'+w.keys.length+'</span><a href="https://www.bom.gov.au/" target="_blank" rel="noopener noreferrer" title="Official Bureau of Meteorology">BOM ↗</a></div><div class="warning-value">'+esc(warningValue)+'</div><div class="warning-names" title="'+esc(names)+'">'+esc(names)+'</div></div></div><div class="lightning-tiles" aria-label="Weather station lightning">'+tile("Lightning · 1h",'<span class="'+(h>0?"orange":"")+'">'+fmt(h,0)+'</span>')+tile("Lightning · 3h",'<span class="'+(three>0?"orange":"")+'">'+fmt(three,0)+'</span>')+tile("Last local strike",'<span class="lightning-time">'+esc(last)+'</span>',"lightning-last")+tile("Last strike distance",scaleUnit(this._n("strike_distance"),this._unit("strike_distance","km"),1),"lightning-distance")+'</div></section>';
  }
  _dayDelta(target,now){
    if(!Number.isFinite(target))return null;
    const d=this._day(target),t=this._day(now);
    if(!/^\d{4}-\d{2}-\d{2}$/.test(d)||!/^\d{4}-\d{2}-\d{2}$/.test(t))return null;
    const days=Math.round((Date.parse(d+"T00:00:00Z")-Date.parse(t+"T00:00:00Z"))/86400000);
    return days>=0?days:null;
  }
  _binDay(now){
    const s=this._noticeState(this._config.notifications?.bin_day),valid=this._noticeValid(s),a=valid?(s.attributes||{}):{};
    const dayNumber=v=>{const n=num(v);return n!==null&&n>=0?Math.floor(n):null;};
    // The timestamp is authoritative for the overall date, with the existing
    // helper's days attribute used when no parseable timestamp is present.
    const date=valid?dateMs(s.state):NaN,fromDate=this._dayDelta(date,now);
    const parsedDate=Number.isFinite(date);
    const days=valid?(parsedDate?fromDate:dayNumber(a.days)):null;
    const types=[
      {label:"General waste",cls:"bin-general",icon:"mdi:trash-can-outline",days:dayNumber(a.general_waste_days??a.general_days??days)},
      {label:"Recycling",cls:"bin-recycle",icon:"mdi:recycle",days:dayNumber(a.recycling_days)},
      {label:"Green waste",cls:"bin-green",icon:"mdi:leaf",days:dayNumber(a.greenwaste_days)}
    ];
    const label=n=>n===null?EMPTY:n===0?"Today":n===1?"Tomorrow":"In "+n+" days";
    const dateLabel=days!==null&&Number.isFinite(date)?this._date(date,{weekday:"short",day:"numeric",month:"short"}):"";
    const short=days!==null?label(days):valid&&!parsedDate&&typeof a.display==="string"&&str(a.display)!==EMPTY?a.display:"Unavailable";
    return {days,short,dateLabel,types,valid,label};
  }
  _notices(now){
    const options=this._config.notifications||{},w=this._warnings(),items=[];
    let missing=w.keys.length-w.known;
    if(w.active.length)items.push({label:w.active.length+" BOM warning"+(w.active.length===1?"":"s"),detail:w.active.join(" · "),icon:"mdi:weather-lightning",severity:"critical"});
    for(const a of Array.isArray(options.alerts)?options.alerts:[]){
      if(!a||typeof a.entity!=="string"||typeof a.label!=="string")continue;
      const s=this._noticeState(a.entity),v=s?.state,n=num(v),when=a.when||"on";
      const valid=when==="positive"?n!==null&&n>=0:["on","off"].includes(v);
      const err=a.monitor_error?s?.attributes?.error:null,hasError=!!err&&str(err)!==EMPTY;
      if(!valid)missing++;
      if(!(when==="positive"?valid&&n>0:valid&&v==="on")&&!hasError)continue;
      const label=a.show_count&&valid&&n>0?n+" "+a.label:a.label;
      items.push({label,detail:hasError?"Monitoring error reported":"",icon:typeof a.icon==="string"?a.icon:"mdi:bell-outline",severity:["critical","warning","info"].includes(a.severity)?a.severity:"info"});
    }
    const rank={critical:0,warning:1,info:2};
    items.sort((a,b)=>rank[a.severity]-rank[b.severity]);
    return {w,bin:this._binDay(now),items,missing};
  }
  _noticeFooter(now,status){
    const {bin,items,missing}=this._notices(now),priority=items[0],offline=this._hass?.connected===false;
    const binIcons=bin.types.filter(t=>t.days!==null&&t.days===bin.days).map(t=>'<ha-icon class="bin-icon '+t.cls+'" icon="'+esc(t.icon)+'" title="'+esc(t.label)+'"></ha-icon>').join("");
    const binChip='<span class="notice-chip bin-chip '+(bin.days!==null&&bin.days<=1?"bin-soon":"")+'">'+icon("mdi:truck-cargo-container")+"<span class=\"notice-label\">Bins · "+esc(bin.short)+'</span><span class="bin-icons">'+binIcons+'</span></span>';
    const alertChip=priority?'<span class="notice-chip '+priority.severity+'">'+icon(priority.icon)+'<span class="notice-label long-notice">'+esc(priority.label)+'</span><span class="notice-label short-notice">'+esc(priority.severity==="critical"?"Alert":"Notice")+'</span><span class="notice-count">'+(items.length>1?"+"+(items.length-1):"")+'</span></span>':offline||missing?'<span class="notice-chip warning">'+icon("mdi:alert-circle-outline")+'<span class="notice-label long-notice">Limited alert data</span><span class="notice-label short-notice">Limited</span></span>':'<span class="notice-ok">No active alerts</span>';
    const summary=(offline?"Disconnected; last reported data. ":"")+'Bin day: '+bin.short+'. '+(items.length?items.length+" active notification categories. "+priority.label+".":offline||missing?"Alert coverage incomplete.":"No active configured alerts.");
    return '<i class="dot '+(status==="Connected"?"":"off")+'" title="'+esc(status)+'" aria-label="'+esc(status)+'"></i>'+(offline?'<span class="connection-message">Offline</span>':"")+'<button class="notice-button" data-action="notices" aria-label="'+esc(summary+" View notifications")+'" title="'+esc(summary)+'" aria-haspopup="dialog">'+(priority&&priority.severity!=="info"?alertChip+binChip:binChip+alertChip)+'</button>';
  }
  _noticeContent(now){
    const {bin,items,missing,w}=this._notices(now),offline=this._hass?.connected===false;
    const binDate=bin.dateLabel?'<div class="notice-meta">Next collection: '+esc(bin.dateLabel)+'</div>':"";
    const bins=bin.types.map(t=>'<div class="notice-bin-cell"><ha-icon icon="'+esc(t.icon)+'" class="'+t.cls+'"></ha-icon><div><span class="muted">'+esc(t.label)+'</span><strong>'+esc(bin.label(t.days))+'</strong></div></div>').join("");
    const rows=items.length?items.map(a=>'<div class="notice-dialog-row '+a.severity+'">'+icon(a.icon)+'<div><b>'+esc(a.label)+'</b>'+(a.detail?'<div class="small">'+esc(a.detail)+'</div>':"")+'</div></div>').join(""):'<div class="muted">'+(offline||missing?"No active alerts returned; coverage is incomplete.":"No active configured alerts.")+'</div>';
    return (offline?'<div class="notice-chip critical">Disconnected · last reported values</div>':"")+'<h3>Bin day</h3><div class="notice-bin-list">'+bins+'</div>'+binDate+'<h3>Active notifications</h3>'+rows+'<div class="notice-meta">BOM coverage: '+w.known+'/'+w.keys.length+' monitored warning sensors'+(missing?' · '+missing+' configured sources not reporting':'')+'.</div><a class="notice-link" href="https://www.bom.gov.au/" target="_blank" rel="noopener noreferrer">Official BOM warnings ↗</a>';
  }
  _refreshNotices(now){
    const dlg=this.noticeDialog;
    if(!dlg?.open)return;
    const html=this._noticeContent(now),body=dlg.querySelector(".notice-dialog-body");
    if(body&&html!==this._noticeHtml){this._noticeHtml=html;body.innerHTML=html;}
  }
  _openNotices(){
    const dlg=this.noticeDialog;
    if(!dlg||dlg.open)return;
    try{if(typeof dlg.showModal==="function")dlg.showModal();else dlg.setAttribute("open","");}catch{dlg.setAttribute("open","");}
    this._refreshNotices(Date.now());this._armRotation();this._armSport();
  }
  _closeNotices(){
    const dlg=this.noticeDialog;
    if(!dlg?.open)return;
    if(typeof dlg.close==="function")dlg.close();else{dlg.removeAttribute("open");this._armRotation();this._armSport();}
  }
  _storms(){
    const warning=this._warnings();
    const durations=[[5,"5 min"],[10,"10 min"],[20,"20 min"],[30,"30 min"],[60,"1 hr"],[120,"2 hr"],[360,"6 hr"],[720,"12 hr"],[1440,"24 hr"]];
    const cell=k=>{let f=this._attr(k,"frequency");f=typeof f==="string"?f.replace("1 EY / 63.2% AEP","1 EY").replace("1 in 100 AEP / 1% AEP","1% AEP"):"";return '<div class="ifd-cell"><b>'+fmt(this._n(k),1)+'</b><small>'+esc(f)+'</small></div>';};
    return this._panel("ifd","Rainfall intensity","mm/h · Tamworth IFD",'<div class="ifd-table">'+["Duration","Now","Event max","Week max","Year max"].map(x=>'<div class="ifd-cell ifd-head">'+x+'</div>').join("")+durations.map(([d,label])=>'<div class="ifd-cell"><b>'+label+'</b></div>'+["intensity","event_max","weekly_max","yearly_max"].map(p=>cell(p+"_"+d)).join("")).join("")+'</div><div class="muted">Frequency is supplied by your IFD integration; no missing values are estimated.</div>')+
      this._panel("storm-info","Lightning & storms","Local station / model",this._gridMetrics(this._m("Rain today","rain_today",1,"cyan"),this._m("Current rain rate","rain_rate",1,"cyan"),this._m("Local strikes · 1h","station_strikes_hour"),this._m("Local strikes · 3h","station_strikes_three"))+pair("Last strike",Number.isFinite(dateMs(this._v("strike")))?esc(this._date(dateMs(this._v("strike")),{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})):EMPTY)+pair("Last strike distance",scaleUnit(this._n("strike_distance"),this._unit("strike_distance","km"),1))+pair("Model storm distance",scaleUnit(this._n("storm_distance"),this._unit("storm_distance","km"),1))+pair("Model direction",this._text("storm_direction"))+(!this._compact?pair("Forecast-area strikes · 1h / 3h",fmt(this._n("lightning_hour"),0)+" / "+fmt(this._n("lightning_three"),0)):""))+
      this._panel("warnings","Weather warnings",warning.known+"/"+warning.keys.length+" monitored",'<div class="hero-number '+(warning.active.length?"red":"")+'">'+(warning.active.length?warning.active.length:warning.known===warning.keys.length&&warning.known?"0":EMPTY)+'</div><div class="muted">'+esc(warning.label)+'</div><div class="issue-list">'+warning.active.slice(0,8).map(label=>pill(esc(label),"red")).join("")+'</div>'+pair("BOM fire danger",this._text("fire")));
  }
  _fuelPanel(){
    const stations=[["fuel_eg","EG Ampol Tamworth"],["fuel_foodary","Ampol Foodary Tamworth"],["fuel_orana","Ampol Foodary Orana"]].map(([key,name])=>{const v=this._n(key);return {name,v:v!==null&&v>0?v:null};}).sort((a,b)=>(a.v??Infinity)-(b.v??Infinity));
    const count=stations.filter(x=>x.v!==null).length,min=stations[0].v;
    return this._panel("third fuel-panel","Tamworth U95",count+"/3 selected · ¢/L",'<div class="fuel-list">'+stations.map((r,i)=>'<div class="fuel-row '+(r.v!==null&&r.v===min?"good-price":"")+'"><div><div class="station" title="'+esc(r.name)+'">'+esc(r.name)+'</div>'+(i===0&&min!==null?'<span class="label green">Lowest reported</span>':"")+'</div><b class="'+(r.v!==null&&r.v===min?"green":"")+'">'+scaleUnit(r.v,"¢/L",1)+'</b></div>').join("")+'</div>');
  }
  _damReading(key,now){
    const v=this._n(key),archive=this._state(key+"_archive"),usable=x=>x!==null&&x>=0;
    if(usable(v))return {v,source:"WaterNSW live feed",archived:false};
    if(!archive||str(archive.state)===EMPTY)return {v:null,source:"No storage reading",archived:false};
    const rows=Object.entries(archive.attributes||{}).filter(([k])=>/^\d{4}-\d{2}-\d{2}(?:$|T| )/.test(k)||/^\d{1,2}\/\d{1,2}\/\d{4}$/.test(k)).map(([k,value])=>{
      const date=/^\d{1,2}\/\d{1,2}\/\d{4}$/.test(k)?k.split("/").reverse().map((x,i)=>i?x.padStart(2,"0"):x).join("-"):k;
      return {t:dateMs(date),date:date.slice(0,10),v:num(value)};
    }).filter(r=>Number.isFinite(r.t)&&r.date<=this._day(now)&&usable(r.v)).sort((a,b)=>b.t-a.t);
    if(rows.length){const r=rows[0];return {v:r.v,archived:true,source:"Archive · "+this._date(Date.parse(r.date+"T12:00:00Z"),{day:"numeric",month:"short",year:"numeric"})};}
    const av=num(archive.state);
    return usable(av)?{v:av,archived:true,source:"Archive · date unavailable"}:{v:null,source:"No storage reading",archived:false};
  }
  _contextHome(now){
    const {items,bin,missing}=this._notices(now),sp=this._speakers().find(r=>r.s?.state==="playing"),live=Object.keys(this._config.entities).filter(k=>k.startsWith("live_team_")).map(k=>this._state(k)).find(s=>s?.state==="IN");
    let cls="",ic="mdi:home-outline",head="Home & local status",detail="No active configured alerts",target="notices";
    if(this._hass?.connected===false){cls="red";ic="mdi:lan-disconnect";head="Disconnected";detail="Last reported data only";}
    else if(items[0]?.severity==="critical"||items[0]?.severity==="warning"){const a=items[0];cls=a.severity==="critical"?"red":"orange";ic=a.icon;head=a.label;detail=a.detail||"View notifications below";}
    else if(bin.days!==null&&bin.days<=1){cls="orange";ic="mdi:trash-can-outline";head="Bin collection "+bin.short.toLowerCase();detail=bin.types.filter(t=>t.days===bin.days).map(t=>t.label).join(" · ")||"Check bin types";}
    else if(live){target=this._navOrder().includes("sport")?"sport":"notices";const a=live.attributes||{};cls="green";ic="mdi:trophy-outline";head="Live sport";detail=[str(a.team_name),str(a.opponent_name)].join(" v ")+(num(a.team_score)!==null&&num(a.opponent_score)!==null?" · "+fmt(a.team_score)+" : "+fmt(a.opponent_score):"");}
    else if(sp){target=this._navOrder().includes("sonos")?"sonos":"notices";cls="cyan";ic="mdi:speaker";head=sp.label+" · Playing";detail=mediaText(sp.s.attributes?.media_channel)||mediaText(sp.s.attributes?.media_title)||mediaText(sp.s.attributes?.source)||"Audio playing";}
    else if(items[0]){cls="cyan";ic=items[0].icon;head=items[0].label;detail=items[0].detail||"View notifications below";}
    else if(missing){cls="orange";head="Limited alert data";detail="Not all monitored sources reporting";}
    else {cls="green";ic="mdi:check-circle-outline";head="No active alerts";}
    return '<button class="context-alert '+cls+'" data-home-action="'+target+'" aria-label="'+esc(head+" · "+detail+(target==="notices"?" · View notifications":" · Open "+target))+'">'+icon(ic)+'<div><b title="'+esc(head)+'">'+esc(head)+'</b><span class="label" title="'+esc(detail)+'">'+esc(detail)+'</span>'+(items.length>1?'<span class="priority-more">'+(items.length-1)+' other notification '+(items.length===2?"category":"categories")+'</span>':"")+'</div></button>'+this._gridMetrics(this._m("Traffic incidents","traffic"),this._m("Integration issues","issues"))+pair("RFS alerts",fmt(this._n("fire"),0));
  }
  _home(now=Date.now()){
    const n=k=>this._n(k),sun=this._v("sun"),up=sun==="above_horizon",known=up||sun==="below_horizon",pct=n("daylight_remaining");
    const event=(key,attr,label,ic)=>{const t=dateMs(this._attr("sun",attr)),v=this._v(key);return '<div class="sun-event">'+icon(ic)+'<div><span class="label">'+label+'</span><b>'+esc(Number.isFinite(t)?this._hour(t):str(v))+'</b><small>'+esc(Number.isFinite(t)?this._date(t,{weekday:"short",day:"numeric",month:"short"}):"")+'</small></div></div>';};
    const zone=(label,tz)=>{const dt=new Date(now),f=opts=>new Intl.DateTimeFormat("en-AU",{timeZone:tz,...opts}).format(dt);return '<div class="world-clock"><div><span class="label">'+label+'</span><small>'+esc(f({weekday:"short",day:"numeric",month:"short",timeZoneName:"short"}))+'</small></div><b>'+esc(f({hour:"2-digit",minute:"2-digit",hourCycle:"h23"}))+'</b></div>';};
    const daylight=str(this._attr("daylight","today_hms"));
    return this._panel("third home-outside","Outside","WeatherFlow",'<div class="home-hero">'+icon(weatherIcon(this._v("condition")))+'<div><div class="hero-number">'+scaleUnit(n("temperature"),"°C",1)+'</div><span class="muted">'+esc(labelCondition(this._v("condition")))+'</span></div></div>'+this._gridMetrics(this._m("Feels like","feels",1),this._m("Humidity","humidity",0),this._m("Wind","wind",0),this._m("Rain today","rain",1,"cyan"))+pair("Today max / min",scaleUnit(n("temp_max"),"°",1)+" / "+scaleUnit(n("temp_min"),"°",1)))+
      this._panel("third home-sun","Sun & daylight",known?pill(up?"Daylight":"Night",up?"orange":"purple"):"",'<div class="sun-events">'+event("sunrise","next_rising","Next sunrise","mdi:weather-sunset-up")+event("sunset","next_setting","Next sunset","mdi:weather-sunset-down")+'</div><div class="sun-progress"><div class="bar-label"><span>Daylight remaining</span><strong>'+this._text("daylight_time")+'</strong></div><div class="track"><div class="fill" style="width:'+(pct===null?0:clamp(pct,0,100))+'%;background:linear-gradient(90deg,var(--orange),#ffd36c)"></div></div></div>'+pair("Today's daylight",esc(daylight)))+
      this._panel("third world-panel","World clocks","Local date & time",zone("London","Europe/London")+zone("New York","America/New_York"))+
      this._panel("third home-energy","Energy","GoodWe",'<div class="home-energy-main"><div class="battery-ring">'+ring(n("soc"),0,100,"var(--green)",scaleUnit(n("soc"),"%",0),"Battery")+'</div><div class="home-energy-readings">'+pair("Solar",watts(n("solar")))+pair("House",watts(n("house")))+pair("Grid import",watts(n("grid_import")))+pair("Grid export",watts(n("grid_export")) )+'</div></div>')+
      this._panel("third home-transport","Transport","Next reported service",'<div class="transport-item">'+icon("mdi:bus")+'<div><span class="label">Brisbane St → White St</span><b>'+scaleUnit(n("bus"),"min",0)+'</b></div></div><div class="transport-item">'+icon("mdi:train")+'<div><span class="label">Tamworth → Sydney</span><b>'+(Number.isFinite(dateMs(this._v("train")))?esc(this._date(dateMs(this._v("train")),{weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})):EMPTY)+'</b></div></div>')+
      this._panel("third home-local","Home & local status","Priority",this._contextHome(now))+
      this._fuelPanel()+this._homeAircraft();
  }
  _homeAircraft(){
    const a=this._state("nearest"),legacy=this._state("plane_detail"),attrs=a?.attributes||{},d=legacy?.attributes||{},valid=v=>str(v)!==EMPTY&&!["no aircraft","no aircraft nearby","no plane","n/a"].includes(String(v).trim().toLowerCase()),has=valid(a?.state);
    const clean=v=>str(v)===EMPTY?"":String(v).trim();
    const hex=v=>clean(v).toLowerCase(),callsign=v=>clean(v).replace(/\s/g,"").toUpperCase();
    const h=hex(attrs.hex||attrs.icao),dh=hex(d.hex||d.icao||d.aircraft_hex);
    const same=has&&valid(legacy?.state)&&((h&&dh)?h===dh:/^[A-Z0-9]{3,9}$/.test(callsign(a.state))&&callsign(a.state)===callsign(legacy.state));
    if(!has){
      const age=Date.now()-dateMs(legacy?.last_updated);
      if(!valid(a?.state)&&str(a?.state)===EMPTY&&valid(legacy?.state)&&Number.isFinite(age)&&age>=0&&age<15*60000){
        return this._panel("third aircraft-panel home-aircraft","Nearest aircraft","Legacy report",'<div class="aircraft-head">'+icon("mdi:airplane")+'<div><b>'+esc(legacy.state)+'</b><div class="muted">'+esc(str(d.aircraft_operator))+'</div><div class="muted">'+esc([d.aircraft_rego,d.aircraft].filter(x=>valid(x)).join(" · "))+'</div></div></div><div class="aircraft-route">'+esc(str(d.origin_airport_code||d.origin_airport))+' '+icon("mdi:arrow-right")+' '+esc(str(d.destination_airport_code||d.destination_airport))+'</div><div class="muted">Updated '+esc(this._hour(dateMs(legacy.last_updated)))+' · ADS-B distances unavailable</div>');
      }
      return this._panel("third aircraft-panel home-aircraft","Nearest aircraft","Local ADS-B",'<div class="empty">'+icon("mdi:airplane-off")+' No nearest aircraft reported</div>');
    }
    const choose=(...v)=>v.find(x=>clean(x))||"";
    const name=choose(same?d.aircraft_operator:null,attrs.operator,attrs.owner),model=choose(same?d.aircraft:null,attrs.aircraft_type,attrs.icao_type),reg=choose(attrs.registration,same?d.aircraft_rego:null);
    const origin=same?choose(d.origin_airport_code,d.origin_airport):"",dest=same?choose(d.destination_airport_code,d.destination_airport):"";
    const airline=same?clean(d.aircraft_operator_icao).toUpperCase():"";
    const logo=/^[A-Z0-9]{2,3}$/.test(airline)?"https://content.airhex.com/content/logos/airlines_"+airline+"_90_90_f.png?proportions=keep":"";
    return this._panel("third aircraft-panel home-aircraft","Nearest aircraft","Local ADS-B",'<div class="aircraft-head">'+this._logo(logo,a.state,"aircraft-logo",icon("mdi:airplane"))+'<div><b>'+esc(a.state)+'</b><div class="muted">'+esc(name||"Operator unavailable")+'</div><div class="muted">'+esc([reg,model].filter(Boolean).join(" · ")||"Aircraft details unavailable")+'</div></div></div>'+(origin||dest?'<div class="aircraft-route" title="'+esc([d.origin_airport,d.destination_airport].filter(Boolean).join(" → "))+'">'+esc(origin||EMPTY)+' '+icon("mdi:arrow-right")+' '+esc(dest||EMPTY)+'</div><div class="aircraft-route-names">'+esc(str(d.origin_airport))+' → '+esc(str(d.destination_airport))+'</div>':"")+'<div class="aircraft-readings">'+this._m("Distance","nearest_distance",1,"cyan")+this._m("Altitude","nearest_altitude",0)+this._m("Speed","nearest_speed",0)+metric("Bearing "+(this._n("nearest_bearing")===null?"":cardinal(this._n("nearest_bearing"))),this._n("nearest_bearing"),"°",0)+'</div>');
  }
  _flightRows(kind,now){
    const arrival=kind==="arrival",key=arrival?"arrivals":"departures",leg=arrival?"A":"D",next=arrival?"next_arrival":"next_departure",items=[];
    const ts=v=>{if(v==null||v===0||v==="")return NaN;const numeric=num(v);return numeric!==null?(numeric>0?dateMs(numeric):NaN):dateMs(v);};
    if(this._v("fids")===this._day(now))for(const f of this._list("fids","flights").slice(0,80)){if(!f||f.leg!==leg)continue;items.push({time:ts(f.estimated||f.scheduled),number:f.flight_number,route:f.location,status:f.status||"Scheduled",rank:0});}
    if(str(this._v(next))!==EMPTY)items.push({time:ts(this._attr(next,"estimated")||this._attr(next,"scheduled")),number:this._v(next),route:this._attr(next,arrival?"origin":"destination"),status:"Scheduled",rank:1});
    for(const f of this._list(key,"flights").slice(0,80)){if(!f)continue;const status=String(f.status_text||f.status||"");if(/cancel|divert|landed|arrived|departed/i.test(status)||Number.isFinite(ts(f["time_actual_"+kind])))continue;items.push({time:ts(f["time_estimated_"+kind]||f["time_scheduled_"+kind]),number:f.flight_number||f.callsign,route:f.airport_city||f.airport_name||f.airport_code_iata,status:status||"Scheduled",rank:2});}
    const seen=[];return items.filter(f=>Number.isFinite(f.time)&&f.time>=now&&str(f.number)!==EMPTY&&!/cancel|divert|landed|arrived|departed/i.test(f.status)).sort((a,b)=>b.rank-a.rank||a.time-b.time).filter(f=>{const id=String(f.number).replace(/[^a-z0-9]/gi,"").toUpperCase();if(seen.some(x=>x.id===id&&Math.abs(x.time-f.time)<10800000))return false;seen.push({id,time:f.time});return true;}).sort((a,b)=>a.time-b.time).slice(0,this._compact?3:4).map(f=>this._row(this._day(f.time)===this._day(now)?this._hour(f.time):this._date(f.time,{weekday:"short",hour:"2-digit",minute:"2-digit"}),f.number,str(f.route),f.status));
  }
  _aircraftPanel(full=true){
    const n=k=>this._n(k),bearing=n("nearest_bearing"),distance=n("nearest_distance"),alt=n("nearest_altitude"),hasNearest=str(this._v("nearest"))!==EMPTY,known=hasNearest&&bearing!==null&&distance!==null&&distance>=0,angle=(bearing??0)*Math.PI/180,rad=distance===null?0:clamp(distance/Math.max(10,Math.ceil(distance/10)*10),0,1)*39;
    const radar='<svg viewBox="0 0 100 100" role="img" aria-label="Nearest aircraft bearing and relative distance"><circle cx="50" cy="50" r="40" fill="rgba(88,200,233,.035)" stroke="var(--line)"/><circle cx="50" cy="50" r="20" fill="none" stroke="var(--line)" stroke-dasharray="2 3"/><path d="M50 10V90 M10 50H90" stroke="var(--line)" stroke-width="1"/><circle cx="50" cy="50" r="3" fill="var(--muted)"/><g font-size="8" text-anchor="middle" fill="var(--muted)"><text x="50" y="8">N</text><text x="96" y="53">E</text><text x="50" y="98">S</text><text x="4" y="53">W</text></g>'+(known?'<line x1="50" y1="50" x2="'+(50+rad*Math.sin(angle))+'" y2="'+(50-rad*Math.cos(angle))+'" stroke="var(--cyan)" stroke-dasharray="3 3"/><circle cx="'+(50+rad*Math.sin(angle))+'" cy="'+(50-rad*Math.cos(angle))+'" r="3.5" fill="var(--cyan)"/>':"")+'</svg>';
    return this._panel("third aircraft-panel",full?"Aircraft tracking":"Nearest aircraft","Local ADS-B",'<div class="aircraft-radar">'+radar+'<div class="nearest-details"><span class="label">Nearest aircraft</span><b>'+(hasNearest?this._text("nearest"):"No aircraft reported")+'</b>'+pair("Distance",scaleUnit(hasNearest?distance:null,this._unit("nearest_distance","km"),1))+pair("Bearing",!hasNearest||bearing===null?EMPTY:esc(cardinal(bearing)+" · "+fmt(bearing,0)+"°"))+pair("Altitude",scaleUnit(hasNearest?alt:null,this._unit("nearest_altitude","m"),0))+'</div></div>'+(full?'<div class="aircraft-counts">'+this._m("Tracked","aircraft")+this._m("Nearby","nearby")+this._m("Overhead","overhead")+'</div>':""));
  }
  _local(now){
    const n=k=>this._n(k),f=k=>fmt(this._attr("fire",k),0);
    const airport=this._panel("airport-weather","Airport observations","BoM · Tamworth Airport",'<div class="airport-body"><div class="airport-hero">'+icon("mdi:airport")+'<div class="hero-number cyan">'+scaleUnit(n("airport_temp"),"°C",1)+'</div><div class="muted">Feels like '+scaleUnit(n("airport_feels"),"°C",1)+'</div>'+pair("Reported min / max",scaleUnit(n("airport_min"),"°",1)+" / "+scaleUnit(n("airport_max"),"°",1))+'</div><div class="airport-metrics">'+this._m("Humidity","airport_humidity",0)+this._m("Dew point","airport_dew",1)+this._m("Wind · "+str(this._v("airport_dir")),"airport_wind_kmh",0)+this._m("Gust","airport_gust",0)+this._m("Rain since 9am","airport_rain",1,"cyan")+this._m("QNH · BoM","airport_qnh",1)+'</div></div>'+pair("Aviation reports",(str(this._v("metar"))===EMPTY?"METAR unavailable":"METAR available")+" · "+(str(this._v("taf"))===EMPTY?"TAF unavailable":"TAF available")));
    return airport+this._panel("local-summary","Local conditions","Tamworth",this._gridMetrics(this._m("Hospital waiting","hospital"),this._m("Air quality","aqi"),this._m("Traffic incidents","traffic"),this._m("RFS alerts","fire"))+pair("Fire danger",this._text("danger")))+
    this._panel("local-storage","Regional water storage","WaterNSW",["chaffey","keepit","splitrock"].map(k=>{const r=this._damReading(k,now);return '<div class="dam-row"><div class="bar-label"><strong>'+esc(k==="splitrock"?"Split Rock":k[0].toUpperCase()+k.slice(1))+'</strong><b class="'+(r.archived?"orange":"")+'">'+scaleUnit(r.v,"%",1)+'</b></div><div class="track"><div class="fill" style="background:'+(r.archived?"var(--orange)":"var(--cyan)")+';width:'+(r.v===null?0:clamp(r.v,0,100))+'%"></div></div><span class="dam-source">'+esc(r.source)+'</span></div>';}).join(""))+
    this._panel("third","Arrivals","Tamworth Airport",this._rows(this._flightRows("arrival",now),"No upcoming arrivals returned"))+
    this._panel("third","Departures","Tamworth Airport",this._rows(this._flightRows("departure",now),"No upcoming departures returned"))+
    this._aircraftPanel(true)+this._fuelPanel();
  }
  _infraTrend(k,label,colour,min,max){
    const data=this._infraHistory,ps=data?.series?.[k]||[],good=ps.filter(p=>num(p.v)!==null),avg=good.length?good.reduce((a,p)=>a+p.v,0)/good.length:null;
    const graph=sparkline(ps,this._chartSizes?.["infra_"+k],this._base,colour,{start:data?.start,end:data?.end,gap:11*60000,min,max,label:label+" recorded five-minute means over six hours"});
    return '<div class="infra-trend"><div class="infra-trend-label"><span>'+esc(label)+'</span><b title="'+(this._infraError?"Last recorded mean; refresh failed":"Mean of recorded samples")+'">'+(avg===null?EMPTY:fmt(avg,1)+" "+esc(this._unit(k)))+'</b></div>'+(graph?'<div class="infra-spark" data-chart-size="infra_'+k+'">'+graph+'</div>':'<div class="infra-no-history">'+(this._config.history===false?"History off":this._infraError?"History unavailable":data?"Not recorded":"Loading history")+'</div>')+'</div>';
  }
  _infrastructure(now=Date.now()){
    const n=k=>this._n(k), val=(k,d=0)=>scaleUnit(n(k),this._unit(k),d), stamp=k=>{const t=dateMs(this._v(k));return Number.isFinite(t)?esc(this._date(t,{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"})):EMPTY;};
    const state=(k)=>{const x=this._v(k),status=str(this._v(k.replace(/_online$/,"_status")));return x==="on"||status.toLowerCase()==="online"||status.toLowerCase()==="running"?pill("Online","green"):x==="off"||status.toLowerCase()==="offline"?pill("Offline","red"):pill(status===EMPTY?"Status unavailable":esc(status));};
    const node=(k,label,ip="")=>this._panel("third infra-host",label,(ip?esc(ip):state(k+"_online"))+(this._infraError&&this._infraHistory?" · history stale":""),'<div class="summary-line">'+state(k+"_online")+pill(this._text(k+"_version"))+pill("Updates "+fmt(n(k+"_updates"),0))+'</div><div class="host-rings">'+["cpu","memory","disk"].map((x,i)=>{const v=n(k+"_"+x),colour=v===null?"var(--track)":v>=90?"var(--red)":v>=75?"var(--orange)":i===0?"var(--cyan)":i===1?"var(--purple)":"var(--green)";return ring(v,0,100,colour,scaleUnit(v,"%",0),["CPU","Memory","Disk"][i]);}).join("")+'</div><div class="host-extra">'+pair("VMs / LXCs",fmt(n(k+"_vms"),0)+" / "+fmt(n(k+"_ct"),0))+pair("Disk free",val(k+"_free",0))+pair("IO delay",val(k+"_io",1))+pair("Load · 1m",val(k+"_load",2))+pair("Failed tasks",val(k+"_failed"))+pair("Swap",val(k+"_swap",0))+'</div><div class="infra-trends">'+this._infraTrend(k+"_cpu","CPU · 6h mean","var(--cyan)",0,100)+this._infraTrend(k+"_memory","Memory · 6h mean","var(--purple)",0,100)+'</div>');
    const raw=this._attr("issues","items"),issues=Array.isArray(raw)?raw:typeof raw==="string"?raw.split(","):[];
    const tunnel=(k,label)=>{const status=str(this._v(k)),healthy=status.toLowerCase()==="healthy";return pair(label,'<span class="'+(healthy?"green":status===EMPTY?"":"orange")+'">'+esc(status)+'</span>');};
    const volume=(k,label)=>{const v=n(k);return '<div class="storage-row"><div class="bar-label"><span>'+label+'</span><b>'+scaleUnit(v,"%",0)+'</b></div><div class="track"><div class="fill" style="width:'+(v===null?0:clamp(v,0,100))+'%;background:'+(v>=90?"var(--red)":v>=75?"var(--orange)":"var(--cyan)")+'"></div></div></div>';};
    return this._panel("third","Home Assistant",this._text("ha_version"),'<div class="status-hero '+(n("issues")===0?"green":n("issues")>0?"red":"")+'">'+icon(n("issues")===0?"mdi:check-circle-outline":"mdi:alert-circle-outline")+'<div><b>'+fmt(n("issues"),0)+'</b><span class="label">Integrations reporting issues</span></div></div><div class="issue-list">'+issues.slice(0,5).map(x=>pill(esc(str(x).replaceAll("_"," ")),"red")).join("")+(issues.length>5?pill("+"+(issues.length-5)+" more"):"")+'</div>'+this._gridMetrics(this._m("Integrations","ha_integrations"),this._m("Updates","ha_updates"),this._m("Database","ha_db"),metric("Uptime",n("ha_uptime"),"h",0))+pair("Last successful backup",stamp("backup")))+
      node("pvenuc","Proxmox · pvenuc2","192.168.1.150")+node("pvetbsh","Proxmox · pveTBSH")+
      this._panel("third","Network","UniFi",'<div class="network-hero">'+icon("mdi:router-network")+'<div><span class="label">Active WAN</span><strong>'+this._text("wan")+'</strong></div></div><div class="network-speed">'+this._m("Speed test ↓","speed_down",0,"cyan")+this._m("Speed test ↑","speed_up",0,"green")+'</div>'+this._gridMetrics(this._m("Live download","wan_down",0,"cyan"),this._m("Live upload","wan_up",0,"green"))+pair("Main / IoT Wi-Fi clients",fmt(n("wifi"),0)+" / "+fmt(n("iot"),0))+pair("Speed test ping",val("speed_ping",1)))+
      this._panel("third infra-internet","Internet","Starlink",'<div class="network-hero">'+icon("mdi:satellite-variant")+'<div><span class="label">Latency</span><strong>'+val("starlink",1)+'</strong></div></div>'+this._gridMetrics(this._m("Download today","download",2,"cyan"),this._m("Upload today","upload",2,"green"),this._m("Uptime","starlink_uptime",1),this._m("Packet loss","starlink_loss",1))+pair("Speed test ping",val("speed_ping",1))+'<div class="infra-trends">'+this._infraTrend("starlink","Latency · 6h mean","var(--cyan)")+'</div>')+
      this._panel("third","Storage & remote access","TheCube2 · Cloudflare",volume("nas_1","Volume 1")+volume("nas_2","Volume 2")+volume("nas_4","Volume 4")+tunnel("tunnel_ha","Home Assistant")+tunnel("tunnel_lab","Homelab"));
  }
  _media(){
    const n=k=>this._n(k),v=(k,d=0)=>scaleUnit(n(k),this._unit(k),d);
    const hero=(ic,label,value)=>'<div class="media-hero">'+icon(ic)+'<div><span class="label">'+esc(label)+'</span><strong>'+value+'</strong></div></div>';
    const connectivity=k=>this._v(k)==="on"?pill("Connected","green"):this._v(k)==="off"?pill("Disconnected","red"):pill("Connection unknown");
    const arr=(k,label,count,ic)=>this._panel("third",label,connectivity(k+"_online"),hero(ic,count,v(k+"_count"))+this._gridMetrics(this._m("Queue",k+"_queue"),this._m("Wanted",k+"_wanted"),this._m("Missing",k+"_missing"),this._m("Health warnings",k+"_warnings"))+pair("Library free",v(k+"_disk",1))+pair("Version",this._text(k+"_version")));
    return arr("sonarr","Sonarr","Series","mdi:television-classic")+arr("radarr","Radarr","Movies","mdi:movie-open-outline")+
      this._panel("third","Plex","Playback",hero("mdi:plex","Active streams",v("plex_streams"))+this._gridMetrics(this._m("Direct play","plex_direct"),this._m("Transcodes","plex_transcodes"),this._m("Direct stream","plex_direct_stream"),this._m("Bandwidth","plex_bandwidth",1))+pair("Server",this._text("plex_online")))+
      this._panel("third","qBittorrent",this._text("q_status"),hero("mdi:download-network","Download",v("q_down",1))+this._gridMetrics(this._m("Upload","q_up",1),this._m("Active","q_active"),this._m("Completed","q_completed"),this._m("Errors","q_errors"))+pair("Connection",this._text("q_connection")))+
      this._panel("third","SABnzbd",this._text("sab_status"),hero("mdi:download","Download",v("sab_speed",1))+this._gridMetrics(this._m("Queue","sab_queue"),this._m("Remaining","sab_left",1),this._m("Today","sab_today",1),this._m("This month","sab_month",1))+pair("Disk free",v("sab_disk",1)))+
      this._panel("third","JDownloader",connectivity("jd_online"),hero("mdi:cloud-download","Download",v("jd_speed",1))+this._gridMetrics(this._m("Online clients","jd_clients"),this._m("Indexers","prowlarr_count"),this._m("Indexer errors","prowlarr_errors"))+pair("Status",this._text("jd_status"))+pair("Prowlarr",connectivity("prowlarr_online")));
  }
  _sport(now){
    this._sportPageCounts={};
    const included=new Set((Array.isArray(this._config.calendar_include)?this._config.calendar_include:[]).map(calendarId).filter(Boolean));
    const excluded=new Set([...DEFAULT_SPORT_EXCLUSIONS,...(Array.isArray(this._config.calendar_exclude)?this._config.calendar_exclude:[]).map(calendarId)]);
    const seen=new Set(),today=this._day(now),tomorrow=new Date(Date.parse(today+"T00:00:00Z")+86400000).toISOString().slice(0,10);
    const source=this._state("planner"),sourceAvailable=!!source&&str(source.state)!==EMPTY;
    const dateOnly=v=>typeof v==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(v);
    const events=(sourceAvailable?this._list("planner","scheduled_events"):[]).filter(r=>r&&typeof r==="object"&&!excluded.has(calendarId(r.calendar))&&(!included.size||included.has(calendarId(r.calendar)))).map(r=>({...r,t:dateMs(r.start),e:dateMs(r.end),allDay:dateOnly(r.start),day:dateOnly(r.start)?r.start:this._day(dateMs(r.start))})).filter(r=>Number.isFinite(r.t)&&(r.allDay?(dateOnly(r.end)?r.end>today:r.day>=today):(Number.isFinite(r.e)?r.e>now:r.t>=now))).sort((a,b)=>a.day.localeCompare(b.day)||a.t-b.t).filter(r=>{const key=String(r.summary).toLowerCase().trim()+r.t;if(seen.has(key))return false;seen.add(key);return true;});
    const renderEvents=(key,label,filter)=>{
      const all=events.filter(filter),p=this._sportSlice(key,all,this._distance?2:this._compact?3:4);
      const rows=p.items.map(r=>{const date=r.allDay?this._date(Date.parse(r.day+"T12:00:00Z"),{weekday:"short",day:"numeric",month:"short"}):this._date(r.t,{weekday:"short",day:"numeric",month:"short",...(this._day(r.t).slice(0,4)!==today.slice(0,4)?{year:"numeric"}:{})});return '<div class="fixture-row"><div class="fixture-head"><span class="fixture-time">'+esc(r.allDay?"All day":r.t<now?"In progress":this._hour(r.t))+'</span><span>'+esc(date)+'</span></div><div class="fixture-title" title="'+esc(str(r.summary))+'">'+esc(str(r.summary))+'</div><div class="fixture-venue" title="'+esc(str(r.location))+'">'+icon("mdi:map-marker-outline")+' '+esc(str(r.location)===EMPTY?"Venue unavailable":str(r.location))+'</div></div>';});
      return this._panel("third",label,all.length+" events"+(p.hint?" · "+p.hint:""),rows.length?'<div class="fixture-list '+(rows.length===1?"single":"many")+'">'+rows.join("")+'</div>':this._rows([],sourceAvailable?"No matching events":"Planner unavailable"));
    };
    const days=clamp(Number(this._config.recent_results_days)||30,1,365);
    const keys=Object.keys(this._config.entities).filter(k=>k.startsWith("team_"));
    const aliases={teamtracker_sydneyswans:"sports_radar_afl_swans",teamtracker_newcastleknights:"sports_radar_nrl_knights",teamtracker_newenglandpatriots:"sports_radar_nfl_nepatriots",teamtracker_newyorkyankees:"sports_radar_mlb_nyyankees",teamtracker_nswwaratahs:"sports_radar_rugby_waratahs"};
    const teams=[],seenTeam=new Set();
    const text=(...a)=>a.map(str).find(v=>v!==EMPTY)||EMPTY;
    const valid=(s)=>{const t=dateMs(s?.attributes?.date);return s?.state==="IN"||s?.state==="PRE"&&Number.isFinite(t)&&t>=now||s?.state==="POST"&&Number.isFinite(t)&&t<=now&&now-t<=days*86400000;};
    // Radar takes priority for the same match; a valid live legacy reading beats a non-live Radar reading.
    for(const k of keys.sort((a,b)=>Number(this._config.entities[b].includes("sports_radar"))-Number(this._config.entities[a].includes("sports_radar")))){
      const s=this._state(k);if(!valid(s))continue;
      const a=s.attributes||{},t=dateMs(a.date),preferred=aliases[this._config.entities[k].split(".")[1]];
      if(preferred){const p=this._hass.states["sensor."+preferred];if(valid(p)&&p.state===s.state&&Number.isFinite(t)&&Math.abs(dateMs(p.attributes?.date)-t)<21600000)continue;}
      const name=text(a.team_name,a.team_long_name,a.team_abbr,a.friendly_name),opp=text(a.opponent_name,a.opponent_long_name,a.opponent_abbr);
      const key=[name.toLowerCase(),opp.toLowerCase()].sort().join("|")+"|"+(Number.isFinite(t)?this._day(t):"live");
      if(seenTeam.has(key))continue;seenTeam.add(key);
      const venue=[str(a.venue),str(a.location)].filter((v,i,all)=>v!==EMPTY&&all.indexOf(v)===i).join(" · ");
      teams.push({s:s.state,name,opp,t,score:num(a.team_score)!==null&&num(a.opponent_score)!==null?fmt(a.team_score)+" : "+fmt(a.opponent_score):EMPTY,clock:text(a.clock),venue,league:text(a.league_name,a.league),teamLogo:a.team_logo,oppLogo:a.opponent_logo});
    }
    const live=teams.filter(x=>x.s==="IN").sort((a,b)=>a.t-b.t),upcoming=teams.filter(x=>x.s==="PRE").sort((a,b)=>a.t-b.t),featuredPage=this._sportSlice("feature",live.length?live:upcoming.slice(0,1),1),feature=featuredPage.items[0];
    const featureBody=feature?'<div class="feature-match"><div class="feature-date '+(feature.s==="IN"?"green":"cyan")+'">'+esc(feature.s==="IN"?"LIVE · "+feature.clock:this._date(feature.t,{weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}))+'</div><div class="feature-teams"><div class="feature-team">'+this._logo(feature.teamLogo,feature.name)+'<b>'+esc(feature.name)+'</b></div><div class="feature-score">'+(feature.s==="IN"?esc(feature.score):"v")+'</div><div class="feature-team">'+this._logo(feature.oppLogo,feature.opp)+'<b>'+esc(feature.opp)+'</b></div></div><div class="feature-venue">'+icon("mdi:map-marker-outline")+' '+esc(feature.venue||"Venue unavailable")+'</div>'+(feature.league!==EMPTY?'<div class="muted">'+esc(feature.league)+'</div>':"")+'</div>':'<div class="empty">No live or upcoming team games returned</div>';
    const games=(state)=>{
      const all=state==="PRE"?[...live.filter(x=>x!==feature),...upcoming.filter(x=>x!==feature)]:teams.filter(x=>x.s===state).sort((a,b)=>b.t-a.t);
      const page=this._sportSlice(state,all,this._distance?2:this._compact?2:3),rows=page.items;
      const hint=all.length+(state==="POST"?" results · "+days+"d":" games")+(page.hint?" · "+page.hint:"");
      const panel=body=>this._panel("third matches",state==="POST"?"Recent results":"Other games",hint,body);
      if(!rows.length)return panel('<div class="empty">'+(state==="IN"?"No live games":state==="PRE"?"No other games returned":"No dated results in the last "+days+" days")+'</div>');
      return panel('<div class="match-list '+(rows.length===1?'single':'many')+'">'+rows.map(x=>{
        const date=Number.isFinite(x.t)?this._date(x.t,state==="POST"?{day:"numeric",month:"short",year:"numeric"}:{weekday:"short",day:"numeric",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}):"Date unavailable";
        const team=(name,logo)=>'<div class="match-team">'+this._logo(logo,name)+'<span title="'+esc(name)+'">'+esc(name)+'</span></div>';
        return '<div class="match-row"><div class="match-date"><span>'+esc(x.s==="IN"?"LIVE · "+x.clock:date)+'</span>'+(x.league!==EMPTY?'<small>'+esc(x.league)+'</small>':"")+'</div><div class="match-body"><div class="match-teams">'+team(x.name,x.teamLogo)+team(x.opp,x.oppLogo)+'</div><div class="match-score '+(x.s==="IN"?"green":"")+'">'+(x.s==="PRE"?icon("mdi:calendar-clock"):esc(x.score))+'</div></div>'+(x.s==="PRE"?'<div class="match-venue" title="'+esc(x.venue||"Venue unavailable")+'">'+icon("mdi:map-marker-outline")+'<span>'+esc(x.venue||"Venue unavailable")+'</span></div>':"")+'</div>';
      }).join("")+'</div>');
    };
    return this._panel("third matches",feature?.s==="IN"?"Live now":"Next match",live.length?live.length+" live"+(featuredPage.hint?" · "+featuredPage.hint:""):"My teams",featureBody)+games("PRE")+games("POST")+renderEvents("today","Today",r=>r.day<=today)+renderEvents("tomorrow","Tomorrow",r=>r.day===tomorrow)+renderEvents("later","Coming up",r=>r.day>tomorrow);
  }
  _clock(now=Date.now()){
    const hhmm=this._hour(now),[h,m]=hhmm.split(":").map(Number),style=this._pref("clock_style","words");
    this._lastClockMinute=hhmm;
    const words=["twelve","one","two","three","four","five","six","seven","eight","nine","ten","eleven"],ones=["zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"];
    const amount=n=>n<20?ones[n]:n===20?"twenty":"twenty-"+ones[n-20];
    let phrase=m===0?words[h%12]+" o’clock":m===15?"quarter past "+words[h%12]:m===30?"half past "+words[h%12]:m===45?"quarter to "+words[(h+1)%12]:m<30?amount(m)+(m===1?" minute":" minutes")+" past "+words[h%12]:amount(60-m)+(m===59?" minute":" minutes")+" to "+words[(h+1)%12];
    if(m===0&&(h===0||h===12))phrase=h===0?"midnight":"noon";
    const marks=Array.from({length:12},(_,i)=>'<line x1="100" y1="12" x2="100" y2="'+(i%3===0?26:20)+'" transform="rotate('+i*30+' 100 100)" stroke="var(--muted)" stroke-width="'+(i%3===0?3:1.4)+'"/>').join("");
    const face='<svg class="analogue-face" viewBox="0 0 200 200" role="img" aria-label="'+esc(hhmm)+'"><circle cx="100" cy="100" r="96" fill="var(--surface)" stroke="var(--line)"/>'+marks+'<g fill="var(--muted)" text-anchor="middle" font-size="12"><text x="100" y="40">12</text><text x="164" y="104">3</text><text x="100" y="169">6</text><text x="36" y="104">9</text></g><path d="M100 100V52" stroke="var(--txt)" stroke-width="7" stroke-linecap="round" transform="rotate('+((h%12)*30+m*.5)+' 100 100)"/><path d="M100 100V32" stroke="var(--cyan)" stroke-width="4" stroke-linecap="round" transform="rotate('+m*6+' 100 100)"/><circle cx="100" cy="100" r="5" fill="var(--cyan)"/></svg>';
    const time=style==="words"?'<div class="word-clock"><span>IT’S</span><strong>'+esc(phrase)+'</strong><small>'+esc(hhmm)+' · '+(h<12?"AM":"PM")+'</small></div>':style==="analogue"?face:style==="split"?'<div class="split-clock"><span>'+String(h).padStart(2,"0")+'</span><span>'+String(m).padStart(2,"0")+'</span></div>':'<div class="clock-time">'+esc(hhmm)+'</div>';
    return '<div class="clock-display clock-'+style+'">'+time+'<div class="clock-date">'+esc(this._date(now,{weekday:"long",day:"numeric",month:"long",year:"numeric"}))+'</div><div class="clock-choices">'+["words","digital","analogue","split"].map(k=>'<button data-clock-style="'+k+'" aria-pressed="'+(k===style)+'">'+k[0].toUpperCase()+k.slice(1)+'</button>').join("")+'</div></div>';
  }
  _health(now=Date.now()){
    const n=k=>this._n(k), value=(k,d=0)=>scaleUnit(n(k),this._unit(k),d);
    const hours=k=>{const v=n(k),u=this._unit(k);return v===null||v<0?null:u==="s"?v/3600:u==="min"?v/60:u==="h"?v:null;};
    const duration=h=>{if(num(h)===null||h<0)return EMPTY;const m=Math.round(h*60);return Math.floor(m/60)+"<small>h</small> "+String(m%60).padStart(2,"0")+"<small>m</small>";};
    const timestamp=(k)=>{const s=this._state(k),r=dateMs(s?.attributes?.recorded_at),u=dateMs(s?.last_updated);return Number.isFinite(r)?{t:r,label:"Recorded"}:Number.isFinite(u)?{t:u,label:"HA update"}:null;};
    const stamp=k=>{const x=timestamp(k);if(!x||n(k)===null)return "Time unavailable";return x.label+" "+this._date(x.t,{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});};
    const stat=(label,k,d=0,cls="")=>metric(label,n(k),this._unit(k),d,cls);
    const stageConfig=[["Deep","whoop_deep","var(--purple)"],["Light","whoop_light","var(--cyan)"],["REM","whoop_rem","#7c90ff"],["Awake","whoop_awake","var(--muted)"]];
    const withingsStages=[["Deep","deep","var(--purple)"],["Light","light","var(--cyan)"],["REM","rem","#7c90ff"],["Awake","withings_awake","var(--muted)"]];
    // Keep all stage values from the same provider, and do not infer a missing stage as zero.
    const ready=cfg=>cfg.slice(0,3).every(([,k])=>hours(k)!==null);
    const stages=ready(stageConfig)?stageConfig:ready(withingsStages)?withingsStages:null,stageSource=stages===stageConfig?"WHOOP":stages===withingsStages?"Withings":"";
    const asleep=stages?stages.slice(0,3).reduce((a,[,k])=>a+hours(k),0):null,awake=stages?hours(stages[3][1]):null;
    const sum=asleep===null?null:asleep+(awake??0);
    const d=asleep!==null?duration(asleep):duration(hours("sleep_duration"));
    const breakdown=stages&&sum>0?'<div class="sleep-stack" aria-label="'+esc(stageSource+" reported sleep stage durations")+'">'+stages.map(([label,k,c])=>hours(k)===null?"":'<span style="flex:'+hours(k)+';background:'+c+'" title="'+esc(label+" · "+fmt(hours(k),2)+" h")+'"></span>').join("")+'</div><div class="sleep-stage-list">'+stages.map(([label,k,c])=>'<div><i style="background:'+c+'"></i><span>'+label+'</span><b>'+duration(hours(k))+'</b><span class="stage-share">'+(hours(k)===null?EMPTY:fmt(hours(k)/sum*100,0)+"% of reported time")+'</span></div>').join("")+'</div>':'<div class="empty sleep-missing">Sleep stages unavailable</div>';
    const activity=(ic,label,val,unit,colour)=>'<div class="activity-line"><span class="activity-icon '+colour+'">'+icon(ic)+'</span><div><span class="label">'+esc(label)+'</span><b>'+val+(unit?'<small> '+esc(unit)+'</small>':"")+'</b></div></div>';
    const data=this._healthHistory||{},today=Date.parse(this._day(now)+"T00:00:00Z")||Math.floor(now/86400000)*86400000;
    // Calendar-day slots stop the chart joining over missing recording days.
    const points=(key,days)=>{const byDay=new Map((data[key]||[]).map(p=>[this._day(p.t),p.v]));return Array.from({length:days},(_,i)=>{const day=new Date(today-(days-i)*86400000).toISOString().slice(0,10);return {day,v:byDay.get(day)??null};});};
    const recovery=points("recovery",7),sleep=points("sleep_performance",7),recValues=points("recovery",30).map(p=>num(p.v)).filter(v=>v!==null),recAvg=recValues.length?recValues.reduce((a,v)=>a+v,0)/recValues.length:null;
    const recNow=n("recovery"),recDelta=recAvg===null||recNow===null?null:recNow-recAvg;
    const baseline='<div class="recovery-baseline"><span>30d mean '+(recAvg===null?EMPTY:fmt(recAvg,0)+"%")+' · '+recValues.length+'/30 days</span><b title="Current score minus personal 30-day mean">'+(recDelta===null?EMPTY:(recDelta>0?"+":"")+fmt(recDelta,0)+" pp")+'</b></div>';
    const history=()=>{
      const valid=[...recovery,...sleep].some(p=>num(p.v)!==null);
      if(!valid)return '<div class="empty">'+(this._healthHistoryError?"Recorded health statistics unavailable":this._config.history===false?"History disabled":this._healthHistory?"No recorded daily statistics in this period":"Loading recorded health statistics…")+'</div>';
      const {w,h,font}=chartDimensions(this._chartSizes?.healthHistory,this._base,440,144);
      const l=Math.min(w*.22,font*3.1),r=font*.8,t=Math.min(h*.2,font),b=Math.min(h*.32,font*2.1),pw=w-l-r,ph=h-t-b,x=i=>l+pw*(i+.5)/7,y=v=>t+ph*(1-clamp(v,0,100)/100),bw=Math.min(pw/7*.62,font*5.5);
      const grid=[0,25,50,75,100].map(v=>'<line x1="'+l+'" x2="'+(w-r)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="var(--line)" stroke-dasharray="3 4"/><text x="'+(l-5)+'" y="'+(y(v)+font*.32)+'" text-anchor="end" fill="var(--muted)">'+v+'</text>').join("");
      const bars=sleep.map((p,i)=>num(p.v)===null?"":'<rect x="'+(x(i)-bw/2)+'" y="'+y(p.v)+'" width="'+bw+'" height="'+(y(0)-y(p.v))+'" rx="3" fill="var(--purple)" opacity=".55"/>').join("");
      const line=pathSegments(recovery.map((p,i)=>({t:i,v:p.v})),x,y,1.01);
      const dots=recovery.map((p,i)=>num(p.v)===null?"":'<circle cx="'+x(i)+'" cy="'+y(p.v)+'" r="'+font*.29+'" stroke="var(--surface)" stroke-width="'+font*.12+'" fill="var(--green)"/>').join("");
      const labels=recovery.map((p,i)=>'<text x="'+x(i)+'" y="'+(h-font*.65)+'" text-anchor="middle" fill="var(--muted)">'+esc(new Intl.DateTimeFormat("en-AU",{timeZone:"UTC",weekday:"short",day:"numeric"}).format(new Date(p.day+"T00:00:00Z")))+'</text>').join("");
      return '<svg class="plot health-plot" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Seven completed days of daily mean WHOOP recovery and sleep performance"><g font-size="'+font+'">'+grid+bars+'<path d="'+line+'" fill="none" stroke="var(--green)" stroke-width="'+font*.24+'" stroke-linejoin="round"/>'+dots+labels+'</g></svg>';
    };
    const trend=(key,label,dec,colour)=>{
      const ps=points(key,30),vals=ps.map(p=>p.v).filter(v=>num(v)!==null),avg=vals.length?vals.reduce((a,v)=>a+v,0)/vals.length:null;
      const min=vals.length?Math.min(...vals):0,max=vals.length?Math.max(...vals):1,span=Math.max(max-min,1);
      const {w,h,font}=chartDimensions(this._chartSizes?.[key],this._base,180,52),pad=Math.min(h*.22,font*.55);
      const x=i=>pad+i/29*(w-2*pad),y=v=>pad+(max-v+(span-(max-min))/2)/span*(h-2*pad);
      const path=pathSegments(ps.map((p,i)=>({t:i,v:p.v})),x,y,1.01),averageRule=avg===null?"":'<line x1="'+pad+'" x2="'+(w-pad)+'" y1="'+y(avg)+'" y2="'+y(avg)+'" stroke="var(--muted)" stroke-dasharray="3 4" opacity=".6"/>';
      return '<div class="health-trend"><div class="trend-label"><span>'+esc(label)+'</span><b>'+value(key,dec)+'</b></div>'+(vals.length?'<div class="health-spark-wrap" data-chart-size="'+key+'"><svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+esc(label)+" daily mean, last 30 completed days"+'">'+averageRule+'<path d="'+path+'" fill="none" stroke="'+colour+'" stroke-width="'+font*.2+'" stroke-linejoin="round"/>'+ps.map((p,i)=>num(p.v)===null?"":'<circle cx="'+x(i)+'" cy="'+y(p.v)+'" r="'+font*.12+'" fill="'+colour+'"/>').join("")+'</svg></div>':'<div class="trend-empty">'+(this._healthHistory?"No recorded daily means":this._healthHistoryError?"History unavailable":"Awaiting history")+'</div>')+'<div class="trend-meta"><span>30d mean '+scaleUnit(avg,this._unit(key),dec)+'</span><span>'+vals.length+'/30 days</span></div></div>';
    };
    const latest=(key)=>'<div class="reading-time" title="'+esc(stamp(key))+'">'+esc(stamp(key))+'</div>';
    const weightPoints=points("weight",90).map((p,i)=>({t:i,v:p.v})),observed=weightPoints.filter(p=>num(p.v)!==null);
    const weightGraph=sparkline(observed,this._chartSizes?.weight,this._base,"var(--purple)",{start:0,end:89,gap:7,label:"Body mass, daily means over 90 completed days"});
    const weightTrend='<div class="health-trend weight-trend"><div class="trend-label"><span>Body mass · Apple Health</span><b>'+value("weight",1)+'</b></div>'+(weightGraph?'<div class="health-spark-wrap" data-chart-size="weight">'+weightGraph+'</div>':'<div class="trend-empty">'+(this._healthHistory?"No 90-day recorded means":this._healthHistoryError?"History unavailable":"Awaiting history")+'</div>')+'<div class="trend-meta"><span>90d · '+observed.length+' recorded days</span><span title="'+esc(stamp("weight"))+'">'+esc(stamp("weight"))+'</span></div></div>';
    const totalDays=recovery.filter(p=>p.v!==null).length, sleepDays=sleep.filter(p=>p.v!==null).length;
    return this._panel("health-recovery","Recovery","WHOOP",'<div class="recovery-hero">'+ring(n("recovery"),0,100,"var(--cyan)",scaleUnit(n("recovery"),"%",0),"Recovery")+'<div class="recovery-readings">'+stat("HRV","hrv",0,"cyan")+stat("Resting HR","rhr",0)+stat("Respiratory rate","respiratory",1)+'</div></div>'+baseline+latest("recovery")+pair("Strain",value("strain",1)))+
      this._panel("health-sleep","Sleep",stageSource||"Latest reported",'<div class="sleep-hero"><div><div class="sleep-total">'+d+'</div><div class="label">'+esc(asleep!==null?stageSource+" sleep stage total":"Apple Health sleep duration")+'</div></div><span class="sleep-moon">'+icon("mdi:weather-night")+'</span></div>'+breakdown+'<div class="sleep-scores">'+stat("WHOOP performance","sleep_performance",0,"purple")+stat("Withings score","withings",0)+'</div>'+latest(stages?stages[0][1]:"sleep_duration"))+
      this._panel("health-activity","Activity","Apple Health · latest",'<div class="activity-stack">'+activity("mdi:shoe-print","Steps",fmt(n("steps"),0),"","cyan")+activity("mdi:run","Exercise",fmt(n("exercise"),0),this._unit("exercise"),"green")+activity("mdi:human-handsup","Stand time",duration(hours("stand")),"","orange")+'</div><div class="activity-secondary">'+metric("Distance",n("distance")===null?null:this._unit("distance")==="m"?n("distance")/1000:n("distance"),this._unit("distance")==="m"?"km":this._unit("distance"),2)+stat("Flights climbed","flights",0)+'</div>'+latest("steps"))+
      this._panel("health-history","Recovery & sleep history","7 completed days · daily means",'<div class="chart-key"><span class="key" style="--key:var(--green)">Recovery (%)</span><span class="key" style="--key:var(--purple)">Sleep performance (%)</span></div><div class="health-chart-wrap" data-chart-size="healthHistory">'+history()+'</div><div class="muted">Recorded days: recovery '+totalDays+'/7 · sleep '+sleepDays+'/7'+(this._healthHistoryError&&this._healthHistory?" · refresh failed":"")+'</div>')+
      this._panel("health-trends","Health trends","Daily means",trend("rhr","Resting heart rate",0,"var(--cyan)")+trend("hrv","HRV",0,"var(--green)")+weightTrend);
  }
  async _fetchHealthHistory(){
    if(!this.isConnected||document.hidden||this._config?.panel!=="health"||this._private()||this._config.history===false||!this._hass?.callWS||this._hass.connected===false||this._healthPending)return;
    const now=Date.now();if(now-(this._lastHealthFetch||0)<900000)return;
    const keys=["recovery","sleep_performance","hrv","rhr","weight"],ids=keys.map(k=>this._config.entities[k]).filter(v=>typeof v==="string");
    if(!ids.length)return;
    const generation=this._generation,key="health:daily:"+(this._userKey||"anonymous")+":"+this._tz()+":"+ids.join("|");this._lastHealthFetch=now;this._healthPending=true;
    let cached=historyCache.get(key);
    if(!cached||now-cached.at>=900000){
      // One bounded daily-statistics request for five sensors; no raw state history.
      const start=now-92*86400000,end=now,hass=this._hass;
      cached={at:now,promise:Promise.resolve().then(()=>hass.callWS({type:"recorder/statistics_during_period",start_time:new Date(start).toISOString(),end_time:new Date(end).toISOString(),statistic_ids:ids,period:"day",types:["mean"]})).then(data=>({data}),()=>({error:true}))};
      historyCache.set(key,cached);if(historyCache.size>8)historyCache.delete(historyCache.keys().next().value);
    }
    try{
      const result=await cached.promise;
      if(generation!==this._generation||!this.isConnected||this._private())return;
      if(result.error)throw new Error("Recorder unavailable");
      this._healthHistory=Object.fromEntries(keys.map(k=>[k,(Array.isArray(result.data?.[this._config.entities[k]])?result.data[this._config.entities[k]]:[]).map(r=>({t:dateMs(r.start),v:num(r.mean)})).filter(p=>Number.isFinite(p.t))]));
      this._healthHistoryError=false;
    }catch(err){if(generation===this._generation)this._healthHistoryError=true;}
    finally{if(generation===this._generation){this._healthPending=false;this._update(true);}}
  }
  _speakers(){return Object.entries(this._config.entities).filter(([k,id])=>k.startsWith("speaker_")&&typeof id==="string"&&id.startsWith("media_player.")).map(([k,id])=>({k,id,s:this._state(k),label:k==="speaker_bedroom"?"Bedroom":k==="speaker_office"?"Office":k.slice(8).replaceAll("_"," ")}));}
  _speaker(){const speakers=this._speakers();return speakers.find(r=>r.id===this._selectedSpeaker)||speakers.find(r=>this._available(r)&&r.s.state==="playing")||speakers.find(r=>this._available(r)&&["paused","on"].includes(r.s.state))||speakers.find(r=>this._available(r))||speakers[0];}
  _available(r){return !!r?.s&&!["unavailable","unknown"].includes(r.s.state)&&this._hass?.connected!==false;}
  _supports(r,b){const f=num(r?.s?.attributes?.supported_features);return this._available(r)&&(f===null||((f&b)!==0));}
  _favorites(){const raw=this._attr("favorites","items");return raw&&typeof raw==="object"&&!Array.isArray(raw)?Object.entries(raw).filter(([id,label])=>typeof label==="string"&&label.trim()).sort((a,b)=>a[1].localeCompare(b[1])):[];}
  _favLayout(){
    const measured=this._chartSizes?.favorites;
    if(!measured)return this._tiny?{cols:3,rows:2}:this._portrait?{cols:5,rows:2}:{cols:4,rows:this._compact?2:3};
    const {w,h}=measured,base=this._base||13,gap=base*.5,target=clamp(base*9,85,175);
    // Prefer readable square tiles, but fill wide panels with additional columns.
    const rows=clamp(Math.round((h+gap)/(target+gap)),1,4);
    const side=(h-(rows-1)*gap)/rows;
    const cols=clamp(Math.round((w+gap)/(Math.min(target*1.5,side)+gap)),1,8);
    return {cols,rows};
  }
  _logo(url,name,cls="team-logo",fallback=""){
    const safe=typeof url==="string"&&(/^\/(?!\/)/.test(url)||/^https:\/\//i.test(url));
    return '<span class="logo-shell '+cls+'"><span class="logo-fallback">'+(fallback||esc(String(name).split(/\s+/).map(x=>x[0]||"").join("").slice(0,3).toUpperCase()))+'</span>'+(safe?'<img data-fallback alt="" src="'+esc(url)+'" decoding="async" loading="lazy">':"")+'</span>';
  }
  _sonos(){
    const speakers=this._speakers(),r=this._speaker(),a=r?.s?.attributes||{},available=this._available(r);
    const validImage=typeof a.entity_picture==="string"&&(/^\/(?!\/)/.test(a.entity_picture)||/^https:\/\//i.test(a.entity_picture));
    const ctrl=(act,ic,label,enabled,primary=false,id=r?.id)=>'<button class="control '+(primary?"primary":"")+'" data-sonos="'+act+'" data-id="'+esc(id||"")+'" aria-label="'+esc(label)+'" title="'+esc(label)+'" '+(enabled&&!this._busy?"":"disabled")+'>'+icon(ic)+'</button>';
    const dur=num(a.media_duration),pos=num(a.media_position),updated=dateMs(a.media_position_updated_at);
    const progress=dur>0&&pos!==null?clamp(pos+(r?.s?.state==="playing"&&Number.isFinite(updated)?Math.max(0,(Date.now()-updated)/1000):0),0,dur):null;
    const seconds=n=>n===null?EMPTY:Math.floor(n/60)+":"+String(Math.floor(n%60)).padStart(2,"0");
    const favorites=this._favorites(),{cols,rows}=this._favLayout(),size=cols*rows,pages=Math.max(1,Math.ceil(favorites.length/size));this._favPage=clamp(this._favPage||0,0,pages-1);
    const logos=new Map(Object.entries(this._config.favorite_logos||{}).filter(([k,v])=>typeof v==="string"&&v.startsWith("/local/radioicons/")).map(([k,v])=>[stationKey(k),v]));
    const playing=r?.s?.state==="playing"&&available?favorites.find(([id])=>a.media_content_id===id)||favorites.find(([,label])=>[a.media_channel,a.source,a.media_title].map(stationKey).filter(Boolean).includes(stationKey(label))):null;
    const playingId=playing?.[0];
    const trackTitle=mediaText(a.media_title)||mediaText(a.media_channel)||playing?.[1]||mediaText(a.source)||(available?labelCondition(r.s.state):"Player unavailable");
    const details=[a.media_channel,a.media_artist,a.media_album_name,a.source].map(mediaText).filter((x,i,all)=>x&&stationKey(x)!==stationKey(trackTitle)&&all.findIndex(v=>stationKey(v)===stationKey(x))===i).slice(0,3);
    const sources=Array.isArray(a.source_list)?a.source_list.filter(x=>typeof x==="string").slice(0,100):[],grouped=Array.isArray(a.group_members)?a.group_members:[];
    const favButtons=favorites.slice(this._favPage*size,(this._favPage+1)*size).map(([id,label])=>'<button class="favorite-button'+(id===playingId?' playing-favorite':"")+'" data-sonos="favorite" data-id="'+esc(r?.id||"")+'" data-favorite="'+esc(id)+'" aria-label="'+esc((id===playingId?"Now playing: ":"Play ")+label+" on "+(r?.label||"selected room"))+'" title="'+esc(label)+'" '+(available&&!this._busy?"":"disabled")+'>'+(id===playingId?'<span class="playing-marker" aria-hidden="true">'+icon("mdi:play")+'</span>':"")+this._logo(logos.get(stationKey(label)),label,"station-logo",icon("mdi:radio"))+'<span class="station-label">'+esc(label)+'</span></button>').join("");
    const nav=(act,ic,label,disabled)=>'<button class="control page-control" data-sonos="'+act+'" aria-label="'+label+'" '+(disabled?"disabled":"")+'>'+icon(ic)+'</button>';
    const roomRows=speakers.slice(0,2).map(x=>{const a=x.s?.attributes||{},v=num(a.volume_level),muted=a.is_volume_muted===true;return '<div class="room-row '+(x.id===r?.id?"chosen":"")+'"><button class="room-select" data-sonos="select" data-id="'+esc(x.id)+'" aria-pressed="'+(x.id===r?.id)+'">'+icon("mdi:speaker")+'<span><b>'+esc(x.label)+'</b><small>'+esc(labelCondition(x.s?.state))+'</small></span></button><div class="volume">'+ctrl("mute",muted?"mdi:volume-off":"mdi:volume-high",muted?"Unmute":"Mute",this._supports(x,8),false,x.id)+'<input type="range" min="0" max="100" step="1" data-volume="'+esc(x.id)+'" aria-label="'+esc(x.label)+' volume" value="'+(v!==null?Math.round(clamp(v,0,1)*100):0)+'" '+(v!==null&&this._supports(x,4)&&!this._busy?"":"disabled")+'><output>'+(v===null?EMPTY:Math.round(v*100)+"%")+'</output></div></div>';}).join("");
    return this._panel("now-playing","Now playing",esc(r?.label||"No room"),'<div class="playing-layout"><div class="album">'+icon("mdi:music-note")+((validImage||playing&&logos.has(stationKey(playing[1])))?'<img data-fallback alt="" src="'+esc(validImage?a.entity_picture:logos.get(stationKey(playing[1])))+'">':"")+'</div><div class="track-details"><span class="pill '+(r?.s?.state==="playing"?"green":"")+'">'+esc(available?labelCondition(r.s.state):"Unavailable")+'</span><div class="track-title">'+esc(trackTitle)+'</div>'+details.map(x=>'<div class="track-artist">'+esc(x)+'</div>').join("")+(progress!==null?'<div class="track"><div class="fill" style="background:var(--cyan);width:'+100*progress/dur+'%"></div></div><div class="bar-label"><span>'+seconds(progress)+'</span><span>'+seconds(dur)+'</span></div>':"")+'<div class="controls">'+ctrl("previous","mdi:skip-previous","Previous track",this._supports(r,16))+ctrl("play",r?.s?.state==="playing"?"mdi:pause":"mdi:play","Play or pause",this._supports(r,16385),true)+ctrl("next","mdi:skip-next","Next track",this._supports(r,32))+ctrl("info","mdi:dots-horizontal","More info",!!r)+'</div></div></div>')+
    this._panel("sonos-sources","Favourites",esc(r?.label||"No room")+' · '+favorites.length, favorites.length?'<div class="favorite-shell" data-chart-size="favorites"><div class="favorite-grid" style="--fav-cols:'+cols+';--fav-rows:'+rows+'">'+favButtons+'</div></div><div class="favorite-footer">'+nav("fav-prev","mdi:chevron-left","Previous favourites page",this._favPage===0)+'<span>Page '+(this._favPage+1)+' of '+pages+'</span>'+nav("fav-next","mdi:chevron-right","Next favourites page",this._favPage>=pages-1)+'</div>':'<div class="empty">No Sonos favourites returned</div>')+
    this._panel("room-panel","Room controls",'<button class="control auto-room '+(!this._selectedSpeaker?"active":"")+'" data-sonos="auto" aria-pressed="'+(!this._selectedSpeaker)+'">Auto</button>', '<div class="room-rows">'+roomRows+'</div><div class="source-field"><select class="action-select" aria-label="Select source" data-sonos-select="source" '+(available&&sources.length&&!this._busy?"":"disabled")+'><option value="">Choose source…</option>'+sources.map(x=>'<option value="'+esc(x)+'">'+esc(x)+'</option>').join("")+'</select></div><div class="controls">'+(speakers.filter(o=>o.id!==r?.id&&this._available(o)&&!grouped.includes(o.id)).slice(0,1).map(o=>'<button class="control" data-sonos="join" data-id="'+esc(r.id)+'" data-other="'+esc(o.id)+'" '+(this._supports(r,524288)&&!this._busy?"":"disabled")+'>'+icon("mdi:speaker-multiple")+' Group '+esc(o.label)+'</button>').join(""))+(grouped.length>1?'<button class="control" data-sonos="unjoin" data-id="'+esc(r.id)+'" '+(!this._busy&&this._supports(r,524288)?"":"disabled")+'>'+icon("mdi:speaker-off")+' Ungroup</button>':"")+'</div><div class="status-message" role="status">'+esc(this._serviceMessage||(!this._selectedSpeaker?"Auto follows a playing room.":"Controlling "+(r?.label||"selected room")))+'</div>');
  }
  async _sonosService(service,id,extra={}){
    if(this._busy||!this._available(this._speakers().find(r=>r.id===id)))return;
    this._busy=true;this._serviceMessage="Sending command…";this._update(true);
    try{if(typeof this._hass.callService!=="function")throw new Error("Service unavailable");await this._hass.callService("media_player",service,{entity_id:id,...extra});this._serviceMessage="Command sent. Waiting for player state.";}catch(e){this._serviceMessage="Command failed: "+String(e?.message||"Unknown error").slice(0,100);}finally{this._busy=false;this._update(true);}
  }
  _bodyClick(e){
    const homeAction=e.target.closest?.("[data-home-action]")?.dataset?.homeAction;
    if(homeAction){if(["sport","sonos"].includes(homeAction)&&this._navOrder().includes(homeAction))this._navigate(homeAction);else this._openNotices();return;}
    const b=e.target.closest("button[data-mode], button[data-sonos], button[data-sport], button[data-clock-style]");if(!b)return;
    if(b.dataset.clockStyle){this._prefs={...(this._prefs||{}),clock_style:b.dataset.clockStyle};this._storePrefs();this._update(true);return;}
    if(b.dataset.sport){if(b.dataset.sport==="auto")this._sportAuto=!this._sportAuto;else this._sportPage=(this._sportPage||0)+(b.dataset.sport==="next"?1:-1);this._update(true);this._armSport();return;}
    if(b.dataset.mode){this._weatherMode=b.dataset.mode;this._update(true);this._armRotation();return;}
    const act=b.dataset.sonos;
    if(act==="fav-prev"||act==="fav-next"){const {cols,rows}=this._favLayout(),pages=Math.max(1,Math.ceil(this._favorites().length/(cols*rows)));this._favPage=clamp((this._favPage||0)+(act==="fav-next"?1:-1),0,pages-1);this._update(true);return;}
    if(act==="auto"){this._selectedSpeaker=null;this._update(true);return;}
    const id=b.dataset.id,r=this._speakers().find(x=>x.id===id);if(!r)return;
    if(act==="favorite"&&this._available(r)&&this._favorites().some(([f])=>f===b.dataset.favorite)&&!this._busy){this._selectedSpeaker=id;this._sonosService("play_media",id,{media_content_id:b.dataset.favorite,media_content_type:"favorite_item_id"});return;}
    if(act==="select"){this._selectedSpeaker=id;this._update(true);return;}
    if(act==="info"){this.dispatchEvent(new CustomEvent("hass-more-info",{bubbles:true,composed:true,detail:{entityId:id}}));return;}
    if(act==="play"&&this._supports(r,16385))this._sonosService("media_play_pause",id);
    if(act==="previous"&&this._supports(r,16))this._sonosService("media_previous_track",id);
    if(act==="next"&&this._supports(r,32))this._sonosService("media_next_track",id);
    if(act==="mute"&&this._supports(r,8))this._sonosService("volume_mute",id,{is_volume_muted:!r.s.attributes?.is_volume_muted});
    if(act==="join"&&this._supports(r,524288)&&this._available(this._speakers().find(x=>x.id===b.dataset.other))&&confirm("Group these Sonos rooms? Playback in the joining room may change."))this._sonosService("join",id,{group_members:[b.dataset.other]});
    if(act==="unjoin"&&this._supports(r,524288)&&confirm("Remove this room from its Sonos group?"))this._sonosService("unjoin",id);
  }
  _bodyChange(e){
    const t=e.target,r=this._speaker();if(t.matches("input[data-volume]")){const room=this._speakers().find(x=>x.id===t.dataset.volume);if(this._supports(room,4))this._sonosService("volume_set",room.id,{volume_level:clamp(Number(t.value)/100,0,1)});t.blur();this._update(true);return;}
    if(!t.matches("select[data-sonos-select]"))return;
    const v=t.value,act=t.dataset.sonosSelect;
    if(act==="room"&&this._speakers().some(x=>x.id===v))this._selectedSpeaker=v;
    if(act==="favorite"&&v&&r&&Object.hasOwn(this._attr("favorites","items")||{},v))this._sonosService("play_media",r.id,{media_content_id:v,media_content_type:"favorite_item_id"});
    if(act==="source"&&v&&r&&Array.isArray(r.s?.attributes?.source_list)&&r.s.attributes.source_list.includes(v))this._sonosService("select_source",r.id,{source:v});
    t.blur();this._update(true);
  }
  async _fetchInfraHistory(){
    if(!this.isConnected||document.hidden||this._config?.panel!=="infrastructure"||this._config.history===false||!this._hass?.callWS||this._hass.connected===false||this._infraPending)return;
    const now=Date.now();
    const keys=["pvenuc_cpu","pvenuc_memory","pvetbsh_cpu","pvetbsh_memory","starlink"],mapping=Object.fromEntries(keys.map(k=>[k,this._entityId(k)]).filter(([,id])=>typeof id==="string"));
    const ids=[...new Set(Object.values(mapping))],sig=ids.join("|");
    if(!ids.length||this._infraSignature===sig&&now-(this._lastInfraFetch||0)<600000)return;
    this._infraSignature=sig;this._lastInfraFetch=now;this._infraPending=true;
    const generation=this._generation,hass=this._hass,cacheKey="infra:"+(this._userKey||"anonymous")+":"+sig;
    let cached=historyCache.get(cacheKey);
    if(!cached||now-cached.at>=600000){
      const start=now-6*3600000,end=now;
      cached={at:now,start,end,promise:Promise.resolve().then(()=>hass.callWS({type:"recorder/statistics_during_period",start_time:new Date(start).toISOString(),end_time:new Date(end).toISOString(),statistic_ids:ids,period:"5minute",types:["mean"]})).then(data=>({data}),()=>({error:true}))};
      historyCache.set(cacheKey,cached);if(historyCache.size>8)historyCache.delete(historyCache.keys().next().value);
    }
    try{
      const result=await cached.promise;if(generation!==this._generation||!this.isConnected)return;
      if(result.error)throw new Error("Recorder unavailable");
      const series=Object.fromEntries(Object.entries(mapping).map(([k,id])=>[k,(Array.isArray(result.data?.[id])?result.data[id]:[]).map(r=>({t:dateMs(r.start),v:num(r.mean)})).filter(p=>Number.isFinite(p.t)&&p.t>=cached.start-300000&&p.t<=cached.end).sort((a,b)=>a.t-b.t)]));
      this._infraHistory={start:cached.start,end:cached.end,series};this._infraError=false;
    }catch(e){if(generation===this._generation)this._infraError=true;}
    finally{if(generation===this._generation){this._infraPending=false;this._update(true);}}
  }
  async _fetchHistory(){
    if(!this._navOrder().includes(this._config?.panel))return;
    if(this._config?.panel==="health")return this._fetchHealthHistory();
    if(this._config?.panel==="infrastructure")return this._fetchInfraHistory();
    if(!this.isConnected||document.hidden||this._config?.panel!=="solar"||this._config.history===false||!this._hass?.callWS||this._hass.connected===false||this._inflight)return;
    if(Date.now()-this._lastHistory<300000)return;
    this._lastHistory=Date.now();this._inflight=true;
    const generation=this._generation,hass=this._hass;
    const keys=["solar","house","grid_import","grid_export","charge","discharge"];
    const ids=keys.map(k=>this._config.entities[k]).filter(v=>typeof v==="string");
    if(!ids.length){this._inflight=false;this._historyError=true;return;}
    const key=(this._userKey||"anonymous")+"|"+ids.join("|");
    const now=Date.now();
    let cached=historyCache.get(key);
    if(!cached||now-cached.at>=300000){
      const end=now,start=end-12*3600000;
      cached={at:now,start,end,promise:Promise.resolve().then(()=>hass.callWS({type:"recorder/statistics_during_period",start_time:new Date(start).toISOString(),end_time:new Date(end).toISOString(),statistic_ids:ids,period:"5minute",types:["mean"]})).then(data=>({data}),()=>({error:true}))};
      historyCache.set(key,cached);
      if(historyCache.size>8)historyCache.delete(historyCache.keys().next().value);
    }
    this._lastHistory=cached.at;
    try{
      const result=await cached.promise;
      if(generation!==this._generation||!this.isConnected)return;
      if(result.error)throw new Error("Recorder request failed");
      const {data}=result,{start,end}=cached;
      const values=k=>{
        const e=this._config.entities[k];
        const rows=Array.isArray(data?.[e])?data[e]:[];
        const factor=this._unit(k,"W")==="kW"?1:0.001;
        return rows.map(r=>({t:dateMs(r.start),v:num(r.mean)===null?null:r.mean*factor})).filter(p=>Number.isFinite(p.t)&&p.t>=start-300000&&p.t<=end).sort((a,b)=>a.t-b.t);
      };
      const net=(positive,negative)=>{
        const p=new Map(values(positive).map(a=>[a.t,a.v])),m=new Map(values(negative).map(a=>[a.t,a.v]));
        return [...new Set([...p.keys(),...m.keys()])].sort((a,b)=>a-b).map(t=>({t,v:num(p.get(t))!==null&&num(m.get(t))!==null?p.get(t)-m.get(t):null}));
      };
      this._history={start,end,series:[
        {color:"var(--orange)",points:values("solar")},
        {color:"var(--txt)",points:values("house")},
        {color:"var(--cyan)",points:net("grid_import","grid_export")},
        {color:"var(--green)",points:net("discharge","charge")}
      ]};
      this._historyError=false;
    }catch(err){if(generation===this._generation)this._historyError=true;}
    finally{this._inflight=false;if(generation===this._generation)this._update(true);}
  }
  _navigate(panel,replace=false){
    if(!this._navOrder().includes(panel)||panel===this._config?.panel)return;
    const path=this._config.base_path.replace(/\/$/,"")+"/"+panel+location.search;
    window.history[replace?"replaceState":"pushState"](null,"",path);
    window.dispatchEvent(new CustomEvent("location-changed",{detail:{replace}}));
  }
  _click(event){
    const link=event.target.closest("a[data-panel]");
    if(link&&!event.metaKey&&!event.ctrlKey&&!event.shiftKey&&!event.altKey){event.preventDefault();this._navigate(link.dataset.panel);return;}
    const b=event.target.closest("button[data-action]");if(!b)return;
    if(b.dataset.action==="sonos"){this._navigate("sonos");return;}
    if(b.dataset.action==="notices"){this._openNotices();return;}
    if(b.dataset.action==="settings"){this._openSettings();return;}
    if(b.dataset.action==="prev"||b.dataset.action==="next"){this._navigate((()=>{const order=this._navOrder();return order[(order.indexOf(this._config.panel)+(b.dataset.action==="prev"?-1:1)+order.length)%order.length];})());return;}
    if(b.dataset.action==="rotate"){this._rotate=!this._rotate;try{if(this._userKey)sessionStorage.setItem(this._storageKey("rotate"),String(this._rotate))}catch{}this._syncRotate();this._armRotation();}
    if(b.dataset.action==="fullscreen"){const p=document.fullscreenElement?document.exitFullscreen?.():document.documentElement.requestFullscreen?.();p?.catch(()=>{});}
  }
  _syncRotate(){const button=this.footer.querySelector('[data-action="rotate"]');if(button){button.setAttribute("aria-pressed",String(this._rotate));button.classList.toggle("active",this._rotate);}}
  _armRotation(){
    clearTimeout(this._rotationTimer);
    if(!this._rotate||!this._rotationPool().includes(this._config?.panel)||!this.isConnected||document.hidden||this.noticeDialog?.open||this.settingsDialog?.open||this._config?.allow_rotation===false||(this._config.panel==="weather"&&this._weatherMode==="storms"))return;
    this._rotationTimer=setTimeout(()=>{
      if(!this.isConnected||document.hidden)return;
      const order=this._rotationOrder(Date.now());
      const next=order[(order.indexOf(this._config.panel)+1)%order.length];
      // A single-panel window keeps the same card mounted; an empty
      // window stays paused but still checks the next schedule boundary.
      if(!next||next===this._config.panel)this._armRotation();
      else this._navigate(next,true);
    },this._rotationDelay(Date.now()));
  }
}
if(!customElements.get("tbsh-display-panel"))customElements.define("tbsh-display-panel",TBSHDisplayPanel);
window.customCards=window.customCards||[];
if(!window.customCards.some(c=>c.type==="tbsh-display-panel"))window.customCards.push({type:"tbsh-display-panel",name:"TBSH Display Panel",description:"Fixed-screen information and Sonos control panels"});
