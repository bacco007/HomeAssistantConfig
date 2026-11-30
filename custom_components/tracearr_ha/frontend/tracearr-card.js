/* Tracearr HA Lovelace cards 0.1.21 - no external frontend dependencies. */
(() => {
  "use strict";
  if (customElements.get("tracearr-streams-card")) return;

  const DEFAULTS = {
    mode: "list", carousel_visible: 1, carousel_autoplay: false,
    carousel_interval: 7, carousel_transition: "slide", carousel_transition_speed: 600,
    carousel_hide_scrollbar: true, carousel_show_arrows: true, carousel_mouse_drag: true,
    carousel_pause_on_hover: false, compact: false, show_title: true, show_counter: true,
    show_transcodes: false, show_transcode_icons: true, show_poster: true, poster_size: 100, show_avatar: true,
    show_progress: true, show_end_time: false, show_quality: true, show_device: true, show_server: true,
    show_bitrate: false, show_health: true, show_codecs: false, show_year: true, show_remaining: true,
    show_paused: true, hide_empty: false, empty_mode: "message", empty_message: "Aucune lecture en cours",
    sort: "recent", filter_transcode: "all",
    show_header: true, header_show_streams: true, header_show_bandwidth: false,
    header_show_direct: false, header_show_paused: false,
    header_show_video: false, header_show_audio: false, header_show_both: false,
    header_show_transcodes_total: false, header_show_server_counts: false,
    header_entity_badges: [], header_metric_settings: {},
    header_badge_order: "streams,bandwidth,direct,paused,video,audio,both,transcodes_total,server_counts",
    header_positive_only: false, header_blink_positive: false,
    header_blink_seconds: 2, header_show_names: true,
    header_zero_color_mode: "normal", header_zero_custom_color: "#576574",
    stream_surface: "soft", stream_blur: 26, stream_overlay: 72,
    stream_accent_style: "rounded", stream_accent_width: 4,
    selection: "recent",
    font_size: 14, accent_color_mode: "theme", accent_custom_color: "#00BCD4",
    // Independent movie / TV fields, with a rearrangeable visual order.
    movie_show_title: true, movie_show_year: true, movie_field_order: "title,year",
    series_show_title: true, series_show_episode_title: true,
    series_show_season_episode: true, series_show_season: true, series_show_episode_number: true,
    series_show_year: true,
    series_episode_style: "short", series_field_order: "series,season,episode_number,episode,year",
    bitrate_scope: "both", network_locations: "",
    footer_field_order: "health,server,device,quality,bitrate,codecs",
    // Header metric pills may have a separate palette from stream badges.
    header_badge_color_mode: "inherit", header_badge_custom_color: "#00BCD4",
    aliases: "", avatars: "",
  };
  const E = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[ch]);
  const fmtTime = (ms) => {
    if (!Number.isFinite(ms) || ms < 0) return "—";
    const s = Math.floor(ms / 1000);
    return s >= 3600 ? `${Math.floor(s / 3600)}:${String(Math.floor(s % 3600 / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}` :
      `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  };
  // Calculate the displayed seconds as a *pair*, never by independently
  // rounding elapsed and remaining milliseconds. This guarantees that both
  // clocks change on the same tick and add up to the displayed duration.
  const playbackSeconds = (progressMs, durationMs) => {
    const duration = Math.max(0, Number(durationMs) || 0);
    const progress = Math.max(0, Math.min(duration || Infinity, Number(progressMs) || 0));
    const total = Math.ceil(duration / 1000);
    const elapsed = Math.min(total, Math.floor(progress / 1000));
    return {elapsed, remaining: Math.max(0, total - elapsed), total};
  };
  const formattedSeconds = seconds => fmtTime(seconds * 1000);
  const timeOfDay = (epochMs) => new Intl.DateTimeFormat("fr-FR", {
    hour: "2-digit", minute: "2-digit", hour12: false,
  }).format(new Date(epochMs));
  const estimatedEnd = (clock, now, wallNow) => clock && clock.state === "playing" && clock.duration > 0
    ? timeOfDay(wallNow + Math.max(0, clock.duration - Math.min(clock.duration, now))) : "";
  const isMusicTrack = s => s.media_type === "track";
  const transcodeMode = (s) => {
    if (isMusicTrack(s)) {
      if (s.audio_decision === "transcode") return "audio";
      return !s.is_transcode && ["copy", "directplay"].includes(s.audio_decision) ? "direct" : "unknown";
    }
    if (s.video_decision === "transcode" && s.audio_decision === "transcode") return "both";
    if (s.video_decision === "transcode") return "video";
    if (s.audio_decision === "transcode") return "audio";
    if (s.is_transcode) return "unknown";
    if (["copy", "directplay"].includes(s.video_decision) || ["copy", "directplay"].includes(s.audio_decision)) return "direct";
    return "unknown";
  };
  const isTranscoding = (s, mode=transcodeMode(s)) =>
    s.is_transcode || mode === "video" || mode === "audio" || mode === "both";
  const identityText = value => typeof value === "string" && value.trim() ? value : "";
  const playbackIdentity = s => ({
    type:identityText(s.media_type), server:identityText(s.server_id),
    key:identityText(s.rating_key), canonical:identityText(s.media_id),
    started:identityText(s.started_at),
  });
  function sameMusicMedia(old, next) {
    const differs = key => old[key] && next[key] && old[key] !== next[key];
    if (differs("type") || differs("server") || differs("key")) return false;
    if (old.server && next.server && old.key && next.key) return true;
    return old.canonical && next.canonical ? old.canonical === next.canonical : null;
  }
  function musicPlaybackChanged(old, next) {
    return sameMusicMedia(old,next) === false ||
      !!(old.started && next.started && old.started !== next.started);
  }
  const MOVIE_FIELDS = Object.freeze(["title", "year"]);
  const SERIES_FIELDS = Object.freeze(["series", "season", "episode_number", "episode", "year"]);
  const MUSIC_FIELDS = Object.freeze(["title","artist","album","year","track_number","disc_number"]);
  const MUSIC_BADGES = Object.freeze(["audio_format","audio_codec","sample_rate","channels","audio_bitrate","container"]);
  const MUSIC_BADGE_ORDER = Object.freeze([...MUSIC_BADGES,"bitrate"]);
  const MEDIA_TYPES = Object.freeze(["movie","episode","track","other"]);
  const HEADER_TRANSCODE_FIELDS = Object.freeze(["header_show_video","header_show_audio","header_show_both","header_show_transcodes_total"]);
  const legacyTranscodes = config => config.show_transcodes && !HEADER_TRANSCODE_FIELDS.some(key=>key in config);
  const MEDIA_TYPE_LABELS = {
    movie:["Films","Movies"], episode:["Séries","TV shows"], track:["Musique","Music"], other:["Autres médias","Other media"],
  };
  const MUSIC_FIELD_LABELS = {
    title:["Titre du morceau","Track title"], artist:["Artiste","Artist"], album:["Album","Album"],
    year:["Année","Year"], track_number:["Numéro de piste","Track number"], disc_number:["Numéro de disque","Disc number"],
  };
  const mediaCategory = ({media_type}) => MEDIA_TYPES.includes(media_type) ? media_type : "other";
  const selectedMediaTypes = c => c.filter_media_types ?? MEDIA_TYPES;
  const musicFieldVisible = (c,key) => c.music_field_visibility?.[key] ?? !key.endsWith("_number");
  const musicBadgeVisible = (c,key) => c.music_badge_visibility?.[key] ?? !["audio_bitrate","container"].includes(key);
  const usablePosition = value => Number.isFinite(value) && value >= 0;
  const musicTimeShape = stream => !isMusicTrack(stream) ? undefined : !usablePosition(stream.progress_ms) ? false :
    stream.duration_ms > 0 ? true : stream.progress_ms;
  const MEDIA_LABELS = Object.freeze({
    title: "Titre du film", series: "Titre de la série", season: "Saison",
    episode_number: "Numéro d’épisode", episode: "Nom de l’épisode", year: "Année",
  });
  const FOOTER_FIELDS = Object.freeze(["health", "server", "device", "quality", "bitrate", "codecs"]);
  const HEADER_FIELDS = Object.freeze(["streams", "bandwidth", "direct", "paused", "video", "audio", "both", "transcodes_total", "server_counts"]);
  const HEADER_LABELS = Object.freeze({
    streams:"Nombre de flux",bandwidth:"Débit total",direct:"Lectures directes",
    paused:"Lectures en pause",video:"Transcode vidéo seul",audio:"Transcode audio seul",
    both:"Transcode vidéo + audio",transcodes_total:"Total des transcodages",server_counts:"Flux par serveur",
  });
  const HEADER_ICONS = Object.freeze({
    streams:"mdi:play-circle-outline",bandwidth:"mdi:speedometer",direct:"mdi:check-circle-outline",
    paused:"mdi:pause-circle-outline",video:"mdi:filmstrip",audio:"mdi:music-note",
    both:"mdi:movie-music",transcodes_total:"mdi:swap-horizontal",server_counts:"mdi:server",
  });
  const badgeAlign = value => ["left","center","right"].includes(value) ? value : "auto";
  function normalizedOrder(order, allowed) {
    const values = String(order || "").split(",").map(v => v.trim());
    return [...new Set([...values.filter(v => allowed.includes(v)), ...allowed])];
  }
  const SERVER_ACCENTS = Object.freeze({ plex: "#E5A00D", jellyfin: "#AA5CC3", emby: "#52B54B" });
  const TRANSITION_EFFECTS = ["slide", "fade", "zoom", "flip", "none"];
  const clamp = (value, min, max, fallback) => {
    const number = Number(value);
    return Number.isFinite(number) ? Math.max(min, Math.min(max, number)) : fallback;
  };
  const codecState = (decision) => decision === "transcode" ? "transcode" :
    ["directplay", "copy"].includes(decision) ? "direct" : "unknown";
  // Original inline pictograms: a movie clapperboard/play button and a
  // speaker with sound waves, using simple geometric paths (no Flaticon assets).
  const badgeIcon = (kind) => kind === "video" ?
    `<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.8" y="8.5" width="18.4" height="12.3" rx="1.8"/><path d="M3.8 8.5 2.6 5.9a1.5 1.5 0 0 1 1-2L18.9 1.7a1.4 1.4 0 0 1 1.6 1.1l.4 2.3-17.1 3.4ZM8.3 3.2l3.1 4.1m2.2-4.8 3.2 4.1"/><path d="m9.5 11.8 5.7 3-5.7 3.1v-6.1Z" fill="currentColor" stroke="none"/></svg>` :
    `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h4.2L12.8 4v16l-5.6-5H3V9Z"/><path d="M16.1 8.1c1.9 2 1.9 5.8 0 7.8m2.7-10.7c3.3 3.7 3.3 10 0 13.7"/></svg>`;
  const optionalColor = value => typeof value === "string" && /^#[0-9a-fA-F]{6}$/.test(value) ? value : undefined;
  const validColor = (value) => /^#[0-9a-fA-F]{6}$/.test(String(value || "")) ? value : "#00BCD4";
  // Centralized palette: progress, metric pills and per-stream badges share the
  // same choice. Contrast uses WCAG relative luminance (black or white).
  const readRgb = (value) => {
    const raw = String(value || "").trim();
    const hex = raw.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
    if (hex) {
      const v = hex[1].length === 3 ? [...hex[1]].map(x => x + x).join("") : hex[1];
      return [0, 2, 4].map(i => parseInt(v.slice(i, i + 2), 16));
    }
    const rgb = raw.match(/^rgba?\(\s*(\d+(?:\.\d+)?)\s*[,\s]+(\d+(?:\.\d+)?)\s*[,\s]+(\d+(?:\.\d+)?)/i);
    return rgb ? rgb.slice(1, 4).map(v => clamp(v, 0, 255, 0)) : null;
  };
  const contrastColor = (background) => {
    const rgb = readRgb(background) || [0, 188, 212];
    const linear = rgb.map(n => { const v = n / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    const luminance = linear[0] * 0.2126 + linear[1] * 0.7152 + linear[2] * 0.0722;
    return luminance > 0.179 ? "#000000" : "#FFFFFF";
  };

  // Public /streams and full SSE events share this vocabulary. Do not read
  // library metadata or infer premium variants from their base codecs.
  const TECH_STYLES = ["classic","premium","cinema","minimal","technical"];
  const harmonized = c => c.badge_harmonization === true;
  function badgeStyle(c,family) {
    if (!harmonized(c)) return family === "technical" ? c.technical_badge_style : "";
    const styles = c.badge_styles;
    const common = TECH_STYLES.includes(styles?.common) ? styles.common : "premium";
    return styles?.mode === "independent" && TECH_STYLES.includes(styles[family]) ? styles[family] : common;
  }
  const conversionArrow = `<svg class="tech-conversion" viewBox="0 0 40 26" aria-hidden="true" focusable="false"><path d="M2 14 L15 4 L12 14 L25 8 L25 3 L36 11 L25 20 L25 15 L7 22 L10 12 Z" fill="currentColor"/></svg>`;
  function confirmedConversion(s,key) {
    if (key === "container") return isTranscoding(s) && s.transcode_info?.containerDecision === "transcode";
    const group = TECH_GROUPS[key] || "audio";
    return (group === "video" || group === "audio") && s[`${group}_decision`] === "transcode";
  }
  const TECH_GROUPS = {
    resolution:"video", hdr:"video", video_codec:"video",
    audio_format:"audio", audio_codec:"audio", channels:"audio",
    container:"general", bitrate:"general",
  };
  const TECH_FIELDS = Object.keys(TECH_GROUPS);
  const TECH_LABELS = {
    resolution:["Résolution","Resolution"], hdr:["Plage dynamique (HDR / SDR)","Dynamic range (HDR / SDR)"],
    video_codec:["Codec vidéo","Video codec"], audio_format:["Format audio","Audio format"],
    audio_codec:["Codec audio","Audio codec"], channels:["Canaux audio","Audio channels"],
    container:["Conteneur","Container"], bitrate:["Débit du flux","Stream bitrate"],
  };
  const MUSIC_TECH_LABELS = {
    sample_rate:["Fréquence d’échantillonnage","Sample rate"],
    audio_bitrate:["Débit audio","Audio bitrate"],
  };
  const techGroup = key => TECH_GROUPS[key] || "audio";
  const TECH_STYLE_LABELS = [
    ["Classique","Classic"],["Premium","Premium"],["Cinéma","Cinema"],
    ["Minimaliste","Minimalist"],["Technique","Technical"],
  ];
  const techEnglish = hass => !!hass?.language && !/^fr(?:[-_]|$)/i.test(hass.language);
  const TECH_FOOTER_FIELDS = ["quality","codecs","bitrate"];
  const TECH_COLORS = {
    gold:"#dcab40", blue:"#5991e8", gray:"#8894a3", purple:"#a779e8",
    orange:"#e88d43", cyan:"#43b7dc", green:"#46be93", teal:"#3bb8ad",
  };
  const TECH_FORMATS = new Map();
  const TECH_ALIASES = new Map();
  function techFormat(category, id, short, name, color="gray", aliases=[], description) {
    const format = {id, short, name, category, color:TECH_COLORS[color], description};
    TECH_FORMATS.set(id,format);
    for (const alias of [id, short, ...aliases]) TECH_ALIASES.set(`${category}:${alias.toLowerCase()}`,format);
  }
  techFormat("resolution","8k","8K","8K Ultra HD","gold",["4320p"]);
  techFormat("resolution","4k","4K","4K Ultra HD","gold",["2160p","uhd"]);
  techFormat("resolution","1440p","1440p","Quad HD","blue",["qhd"]);
  techFormat("resolution","1080p","1080p","Full HD","blue",["fhd","2k"]);
  techFormat("resolution","720p","720p","HD","gray",["hd"]);
  techFormat("resolution","480p","480p","480p");
  techFormat("resolution","sd","SD",["Définition standard","Standard definition"]);
  techFormat("hdr","dv","DV","Dolby Vision","purple",["dolby vision","dovi"],"Dolby Vision");
  techFormat("hdr","hdr10plus","HDR10+","HDR10+","orange",[],["HDR dynamique","Dynamic HDR"]);
  techFormat("hdr","hdr10","HDR10","HDR10","orange",[],["HDR statique","Static HDR"]);
  techFormat("hdr","hdr","HDR",["HDR (type non précisé)","HDR (type unspecified)"],"orange",[],["Type non précisé","Type unspecified"]);
  techFormat("hdr","hlg","HLG","Hybrid Log-Gamma","orange");
  techFormat("hdr","sdr","SDR","Standard Dynamic Range","gray",[],["Plage standard","Standard range"]);
  techFormat("video_codec","h264","H.264","H.264 / AVC","gray",["avc","avc1","x264","h.264 (avc)"],"AVC");
  techFormat("video_codec","hevc","HEVC","H.265 / HEVC","teal",["h265","h.265","x265","hev1","hvc1","h.265 (hevc)"],"H.265");
  techFormat("video_codec","av1","AV1","AOMedia Video 1","teal",["av01"],"AOMedia");
  techFormat("video_codec","vp9","VP9","VP9","teal");
  techFormat("video_codec","vp8","VP8","VP8");
  techFormat("video_codec","mpeg2","MPEG-2","MPEG-2 Video","gray",["mpeg2video"]);
  techFormat("video_codec","mpeg4","MPEG-4","MPEG-4 Part 2");
  techFormat("video_codec","mpeg1","MPEG-1","MPEG-1 Video");
  techFormat("video_codec","vc1","VC-1","VC-1");
  techFormat("audio_format","atmos","ATMOS","Dolby Atmos","purple",["dolby atmos"],"Dolby");
  techFormat("audio_format","dtsx","DTS:X","DTS:X","cyan",["dts-x","dts:x ma","dts:x profile 2"],["Audio immersif","Immersive audio"]);
  const lossless = ["Sans perte","Lossless"];
  const channelDescription = ["Canaux","Channels"];
  techFormat("audio_codec","truehd","TRUEHD","Dolby TrueHD","green",["dolby truehd"],lossless);
  techFormat("audio_codec","eac3","E-AC-3","Dolby Digital Plus","gray",["eac-3","e-ac-3","dd+","dolby digital plus"],"Dolby Digital+");
  techFormat("audio_codec","ac3","AC-3","Dolby Digital","gray",["ac-3","dolby digital"],"Dolby Digital");
  techFormat("audio_codec","dts","DTS","DTS Digital Surround","cyan",["dca"]);
  techFormat("audio_codec","dtshd","DTS-HD","DTS-HD","cyan",["dts-hd"]);
  techFormat("audio_codec","dtshd_ma","DTS-HD MA","DTS-HD Master Audio","cyan",["dca-ma","dts-hd master audio","dts-hd-ma","dtshd-ma"],lossless);
  techFormat("audio_codec","dtshd_hra","DTS-HD HRA","DTS-HD High Resolution Audio","cyan",["dts-hd high resolution audio"]);
  techFormat("audio_codec","flac","FLAC","Free Lossless Audio Codec","green",[],lossless);
  techFormat("audio_codec","alac","ALAC","Apple Lossless Audio Codec","green",[],lossless);
  techFormat("audio_codec","pcm","PCM","Pulse-Code Modulation","green",["lpcm","pcm_s16le","pcm_s24le","pcm_s32le"]);
  techFormat("audio_codec","aac","AAC","Advanced Audio Coding");
  techFormat("audio_codec","opus","OPUS","Opus");
  techFormat("audio_codec","mp3","MP3","MPEG Audio Layer III");
  techFormat("audio_codec","vorbis","VORBIS","Vorbis");
  techFormat("channels","mono","MONO","Mono","gray",["1.0"]);
  techFormat("channels","stereo","2.0",["Stéréo","Stereo"],"gray",["stéréo"],["Stéréo","Stereo"]);
  techFormat("channels","5.1","5.1",["Surround 5.1","5.1 surround"],"gray",[],channelDescription);
  techFormat("channels","7.1","7.1",["Surround 7.1","7.1 surround"],"gray",[],channelDescription);
  techFormat("container","mkv","MKV","Matroska","gray",["matroska"],"Matroska");
  techFormat("container","mp4","MP4","MPEG-4 Part 14","gray",[],"MPEG-4");
  techFormat("container","mpegts","MPEG-TS","MPEG Transport Stream","gray",["ts"]);
  techFormat("container","webm","WEBM","WebM");
  techFormat("container","avi","AVI","Audio Video Interleave");
  techFormat("container","mov","MOV","QuickTime File Format");
  techFormat("container","m2ts","M2TS","MPEG-2 Transport Stream");
  techFormat("container","flv","FLV","Flash Video");

  const techText = value => typeof value === "string" && !/^(?:\*|—|-|n\/a|unknown|null)$/i.test(value.trim()) ? value.trim() : "";
  const techLookup = (category,value) => TECH_ALIASES.get(`${category}:${techText(value).toLowerCase()}`);
  function techValue(category, raw, extra="") {
    const text = techText(raw);
    if (!text) return null;
    const format = techLookup(category,text);
    return {...(format || {short:text, name:text}), extra};
  }
  const techCount = n => Number.isSafeInteger(n) && n > 0 ? n : 0;
  function techResolution(label, width, height) {
    const w = techCount(width), h = techCount(height);
    // Match Tracearr's dimension tiers, including cropped widescreen.
    const tier = w >= 6400 || h >= 4000 ? "8K" : w >= 3800 || h >= 2000 ? "4K" :
      w >= 2500 || h >= 1400 ? "1440p" : w >= 1800 || h >= 1000 ? "1080p" :
      w >= 1200 || h >= 700 ? "720p" : w >= 700 || h >= 400 ? "480p" : w || h ? "SD" : "";
    return techValue("resolution",techText(label) || tier,w && h ? `${w} × ${h}` : "");
  }
  function techChannels(display, count, layout) {
    const n = techCount(count);
    // A real layout takes precedence. Otherwise use the same channel-count
    // convention as Tracearr (5.1/7.1 are conventional labels, not measured layouts).
    const explicit = techText(layout);
    const named = techLookup("channels",explicit) || /^\d+\.\d+(?:\.\d+)?$/.test(explicit);
    const label = named ? explicit : techText(display) ||
      ({1:"Mono",2:"Stereo",6:"5.1",8:"7.1"}[n] || (n ? `${n} ch` : explicit));
    return techValue("channels",label,explicit && explicit.toLowerCase() !== label.toLowerCase() ? explicit : "");
  }
  function normalizeTechnical(result) {
    if (!TECH_STYLES.includes(result.technical_badge_style)) result.technical_badge_style = "classic";
    if (result.technical_badge_layout !== "separate") result.technical_badge_layout = "compact";
    if (!["destination","source_to_destination"].includes(result.technical_transcode_mode)) delete result.technical_transcode_mode;
    if (typeof result.technical_badge_colors !== "boolean") delete result.technical_badge_colors;
    const visibility = Object.fromEntries(TECH_FIELDS.filter(key => key !== "bitrate" &&
      typeof result.technical_badge_visibility?.[key] === "boolean").map(key => [key,result.technical_badge_visibility[key]]));
    const colors = Object.fromEntries([...TECH_FORMATS.keys()].flatMap(key => {
      const value = optionalColor(result.technical_badge_custom_colors?.[key]);
      return value ? [[key,value.toLowerCase()]] : [];
    }));
    delete result.technical_badge_visibility;
    if (Object.keys(visibility).length) result.technical_badge_visibility = visibility;
    delete result.technical_badge_custom_colors;
    if (Object.keys(colors).length) result.technical_badge_custom_colors = colors;
    if (typeof result.technical_badge_order === "string" &&
        result.technical_badge_order.split(",").some(key => TECH_FIELDS.includes(key.trim())))
      result.technical_badge_order = normalizedOrder(result.technical_badge_order,TECH_FIELDS).join(",");
    else delete result.technical_badge_order;
  }
  const legacyTechnical = c => !harmonized(c) && c.technical_badge_style === "classic" && c.technical_badge_layout !== "separate" &&
    !c.technical_transcode_mode && !c.technical_badge_visibility && !c.technical_badge_order && !strictAudio(c,"video");
  function techVisible(c,key) {
    return c.technical_badge_visibility?.[key] ?? (key === "resolution" ? c.show_quality :
      key === "video_codec" || key === "audio_codec" ? c.show_codecs :
      key === "bitrate" ? c.show_bitrate : badgeStyle(c,"technical") !== "classic");
  }
  const sameTech = (a,b) => (a.id || a.short.toLowerCase()) === (b.id || b.short.toLowerCase());
  const audioKeys = ["audio_format","audio_codec"];
  const strictAudio = (c,scope) => c.audio_separation?.[scope] === true;
  function separatedAudio(source, output, visible, {converting,compare,legacyDestination=false}) {
    const sameLabel=(a,b)=>a&&b&&(sameTech(a,b)||a.short.toLowerCase()===b.short.toLowerCase());
    let {format,codec}=source;
    if (!visible("audio_format")) format=null;
    if (!visible("audio_codec")) codec=null;
    const result={};
    const show=(key,value,before=null,sourceOnly=false,sourceLabel=false)=>{
      if (value) result[key]={key,value,before,sourceOnly,sourceLabel};
    };
    if (!converting) {
      const directFormat=visible("audio_format") && (format||output.format);
      const directCodec=visible("audio_codec") && (codec||output.codec);
      show("audio_format",directFormat);
      if (!sameLabel(directFormat,directCodec)) show("audio_codec",directCodec);
      return result;
    }

    const formatOut=visible("audio_format") && output.format;
    const codecOut=visible("audio_codec") && !sameLabel(formatOut,output.codec) && output.codec;
    if (formatOut) show("audio_format",formatOut,compare && format && !sameTech(format,formatOut) ? format : null);
    // When both categories converge on one codec, compare it with the
    // source codec if available. Keep a distinct source format visible
    // in comparison mode without repeating the destination codec.
    const formatOwnsCodec=compare && !formatOut && format && output.codec && (!codecOut || !codec);
    if (formatOwnsCodec) show("audio_format",output.codec,compare ? format : null);
    else if (!formatOut && (compare||legacyDestination)) {
      const sharedOutput=!!codecOut;
      show("audio_format",format,null,!sharedOutput,sharedOutput);
    }
    if (codecOut && !formatOwnsCodec) show("audio_codec",codecOut,compare && codec && !sameTech(codec,codecOut) ? codec : null);
    else if (!codecOut && (compare||legacyDestination)) show("audio_codec",codec,null,true);
    return result;
  }
  function audioMeasurement(value, unit, en) {
    if (!Number.isFinite(value) || value <= 0 || value > Number.MAX_SAFE_INTEGER) return null;
    const label = new Intl.NumberFormat(en ? "en" : "fr",{maximumFractionDigits:3,useGrouping:false})
      .format(unit === "Hz" && value >= 1000 ? value / 1000 : value);
    const text = `${label} ${unit === "Hz" && value >= 1000 ? "kHz" : unit}`;
    return {short:text,name:text};
  }
  function musicTechnicalValues(s,c,bitrate,en) {
    const visible = key => musicBadgeVisible(c,key);
    const compare = c.technical_transcode_mode !== "destination";
    const confirmed = s.audio_decision === "transcode";
    const converting = confirmed || (!!s.is_transcode && codecState(s.audio_decision) !== "direct");
    // Plex's audio-only sessions can put output measurements in source_*.
    // No public output sample rate or dedicated output bitrate is reliable here.
    const uncertainSource = converting && s.server_type === "plex";
    const details = uncertainSource ? null : s.source_audio_details;
    const info = s.transcode_info;
    const rawSource = techText(s.source_audio_codec) || s.source_audio_codec_display;
    const rawOutput = techText(s.stream_audio_codec) || s.stream_audio_codec_display;
    const audio = (raw, format) => ({
      format:format || techLookup("audio_format",raw),
      codec:techLookup("audio_format",raw) ? null : techValue("audio_codec",raw),
    });
    const profile = techLookup("audio_format",details?.profile);
    const source = audio(rawSource,details?.atmos === true ? techLookup("audio_format","Atmos") : profile);
    const output = audio(rawOutput);
    const directOutput = {...output};
    // Adapters can repeat the source codec/format when no output was reported.
    if (output.codec && source.codec && sameTech(output.codec,source.codec)) output.codec = null;
    if (output.format && source.format && sameTech(output.format,source.format)) output.format = null;
    const strict = strictAudio(c,"music") ? separatedAudio(source,converting ? (confirmed ? output : {}) : directOutput,
      visible,{converting,compare}) : null;
    const pickAudio = ({format,codec}, key) => {
      if (key === "audio_codec") return codec;
      if (!format || !codec || !visible("audio_codec") || sameTech(format,codec)) return format || codec;
      return {...format,secondary:codec.short,extra:codec.short};
    };
    const sourceValues = {
      sample_rate:audioMeasurement(details?.sampleRate,"Hz",en),
      channels:uncertainSource ? null : techChannels(s.audio_channels_display,s.source_audio_channels,details?.channelLayout),
      audio_bitrate:audioMeasurement(details?.bitrate,"kb/s",en),
      container:uncertainSource ? null : techValue("container",info?.sourceContainer),
    };
    const outputValues = {
      channels:confirmed ? techChannels(null,s.stream_audio_details?.channels) : null,
      container:techValue("container",info?.streamContainer),
    };
    const order = normalizedOrder(c.music_badge_order,MUSIC_BADGE_ORDER);
    return order.flatMap(key => {
      if (key === "bitrate") return bitrate === null ? [] : [{key,value:{short:`${(bitrate/1000).toFixed(1)} Mb/s`,name:TECH_LABELS.bitrate}}];
      if (strict && audioKeys.includes(key)) return strict[key] ? [strict[key]] : [];
      if (!visible(key) || (key === "audio_codec" && visible("audio_format"))) return [];
      const codec = key === "audio_format" || key === "audio_codec";
      const before = codec ? pickAudio(source,key) : sourceValues[key];
      const after = codec ? (confirmed ? pickAudio(output,key) : null) : outputValues[key];
      const changed = converting || (key === "container" && !!after);
      if (!changed) {
        const value = before || (codec ? pickAudio(audio(rawOutput),key) : after);
        return value ? [{key,value}] : [];
      }
      if (!after) return compare && before ? [{key,value:before,sourceOnly:true}] : [];
      return [{key,value:after,before:compare && before && !sameTech(before,after) ? before : null}];
    });
  }
  function technicalValues(s,c,bitrate) {
    const sourceAudio = s.source_audio_details;
    const streamAudio = s.stream_audio_details;
    const streamVideo = s.stream_video_details;
    const info = s.transcode_info;
    const sourceAudioCodec = techText(s.source_audio_codec) || s.source_audio_codec_display;
    const streamAudioCodec = techText(s.stream_audio_codec) || s.stream_audio_codec_display;
    const videoCodec = techValue("video_codec",techText(s.stream_video_codec) || s.stream_video_codec_display);
    const codecOnly = raw => techLookup("audio_format",raw) ? null : raw;
    const audioCodec = techValue("audio_codec",codecOnly(streamAudioCodec));
    const profile = techText(sourceAudio?.profile);
    const explicitAudioFormat = [profile,sourceAudioCodec].find(raw => techLookup("audio_format",raw));
    const source = {
      resolution:techResolution(s.resolution,s.source_video_width,s.source_video_height),
      hdr:techValue("hdr",s.source_video_details?.dynamicRange),
      video_codec:techValue("video_codec",techText(s.source_video_codec) || s.source_video_codec_display,s.source_video_details?.profile),
      audio_format:techValue("audio_format",sourceAudio?.atmos === true ? "Atmos" : explicitAudioFormat),
      audio_codec:techValue("audio_codec",codecOnly(sourceAudioCodec),profile && !explicitAudioFormat ? profile : ""),
      channels:techChannels(s.audio_channels_display,s.source_audio_channels,sourceAudio?.channelLayout),
      container:techValue("container",info?.sourceContainer),
    };
    // Plex and Jellyfin/Emby can publish source codec as stream codec when
    // output is missing. An equal codec during a transcode is ambiguous.
    const confirmedCodec = (before,after) => after && (!before || !sameTech(before,after)) ? after : null;
    const streamAudioFormat = techLookup("audio_format",streamAudioCodec);
    const output = {
      resolution:techResolution(null,streamVideo?.width,streamVideo?.height),
      video_codec:confirmedCodec(source.video_codec,videoCodec),
      audio_codec:confirmedCodec(source.audio_codec,audioCodec),
      audio_format:confirmedCodec(source.audio_format,streamAudioFormat),
      channels:techChannels(null,streamAudio?.channels),
      container:techValue("container",info?.streamContainer),
      // Output HDR is copied or assumed by the supported adapters; there is
      // no independent output HDR or Atmos/DTS:X flag in this contract.
    };
    const anyTranscode = isTranscoding(s);
    const compare = c.technical_transcode_mode === "source_to_destination";
    const changed = key => {
      const group = TECH_GROUPS[key];
      return group === "general" ? anyTranscode || info?.containerDecision === "transcode" || !!output.container :
        codecState(s[`${group}_decision`]) !== "direct" && anyTranscode;
    };
    const showAudioFormat = techVisible(c,"audio_format");
    const showAudioCodec = techVisible(c,"audio_codec");
    const audioChanged = changed("audio_format");
    const strictCodec=techValue("audio_codec",codecOnly(sourceAudioCodec),profile && !explicitAudioFormat ? profile : "");
    const strict = strictAudio(c,"video") ? separatedAudio({format:source.audio_format,codec:strictCodec},
      audioChanged ? {format:output.audio_format,codec:confirmedCodec(strictCodec,audioCodec)} : {format:streamAudioFormat,codec:audioCodec},
      key=>techVisible(c,key),{converting:audioChanged,compare,legacyDestination:!c.technical_transcode_mode}) : null;
    const preferredAudio = (format,codec) => {
      if (!format || !codec || !showAudioCodec || sameTech(format,codec)) return format || codec;
      return {...format,secondary:codec.short,extra:[codec.short,codec.extra].filter(Boolean).join(" · ")};
    };
    const sourceFormat = source.audio_format || (!audioChanged ? streamAudioFormat : null);
    const sourceCodec = source.audio_codec || (!audioChanged ? audioCodec : null);
    // Select independently on each side, after applying the same confidence
    // rules as the other categories. The format slot owns the combined badge.
    const audioBefore = preferredAudio(sourceFormat,sourceCodec);
    const audioAfter = preferredAudio(output.audio_format,output.audio_codec);
    const legacyFormat = source.audio_format || (!anyTranscode ? streamAudioFormat : null);
    const legacyCodec = audioCodec || source.audio_codec;
    const order = c.technical_badge_order ? c.technical_badge_order.split(",") : TECH_FIELDS;
    return order.flatMap(key => {
      if (strict && audioKeys.includes(key)) return strict[key] ? [strict[key]] : [];
      if (!techVisible(c,key)) return [];
      if (key === "bitrate") return bitrate === null ? [] :
        [{key, value:{short:`${(bitrate/1000).toFixed(1)} Mb/s`,name:["Débit du flux","Stream bitrate"]}}];
      const before = source[key];
      if (!c.technical_transcode_mode) {
        // Preserve source resolution and the old stream codec preference.
        if (key === "audio_codec" && showAudioFormat && !legacyFormat) return [];
        const value = key === "audio_format" ? legacyFormat || legacyCodec :
          key === "audio_codec" ? legacyCodec : (key === "video_codec" ? videoCodec : null) || before;
        return value ? [{key,value}] : [];
      }
      if (key === "audio_codec" && showAudioFormat) return [];
      const from = key === "audio_format" ? audioBefore : before;
      if (!changed(key)) {
        const value = from || (key === "video_codec" ? videoCodec : key === "audio_codec" ? audioCodec : output[key]);
        return value ? [{key,value}] : [];
      }
      const after = key === "audio_format" ? audioAfter : output[key];
      if (!after) return compare && from ? [{key,value:from,sourceOnly:true}] : [];
      return [{key,value:after,before:compare && from && !sameTech(from,after) ? from : null}];
    });
  }
  const technicalStyle = `
    .technical { --tech-surface:#f3f5f8; --tech-ink:#141c28; }
    @media (prefers-color-scheme:dark) { :host(:not([data-tech-light])) .technical {
      --tech-surface:#252e3b; --tech-ink:#f6f8fc; } }
    :host([data-tech-dark]) .technical,.surface-blur .technical {
      --tech-surface:#252e3b; --tech-ink:#f6f8fc; }
    .technical,.tech-row { display:flex; flex-wrap:wrap; align-items:center; gap:.35em; min-width:0; max-width:100%; }
    .technical { flex:0 1 100%; }
    .technical[data-layout="separate"] .tech-row { flex:0 1 100%; }
    :is(.tech-badge,.tech-swatch) { --tech-color:#8894a3; box-sizing:border-box; display:inline-flex; flex-wrap:wrap;
      align-items:center; gap:.14em .37em; min-width:0; max-width:100%; overflow-wrap:anywhere;
      padding:.24em .55em; border:1px solid transparent; border-radius:.48em; line-height:1.2;
      font-weight:700; background:var(--tech-surface); color:var(--tech-ink); }
    .tech-badge.tech-comparison { padding:0; border:0; }
    .tech-part { display:inline-grid; min-width:0; max-width:100%; }
    .tech-detail { font-size:.84em; font-weight:500; }
    .tech-premium :is(.tech-badge:not(.tech-comparison),.tech-swatch) { background:color-mix(in srgb,var(--tech-color) 14%,var(--tech-surface));
      border-color:var(--tech-color); color:color-mix(in srgb,var(--tech-color) 23%,var(--tech-ink)); }
    .tech-cinema :is(.tech-badge:not(.tech-comparison),.tech-swatch) { background:var(--tech-color); color:var(--tech-contrast,#000);
      border-radius:.28em; padding-inline:.58em; }
    .tech-minimal :is(.tech-badge:not(.tech-comparison),.tech-swatch) { border-inline-start:.22em solid var(--tech-color); border-radius:.2em; }
    .tech-technical,.tech-technical .tech-row,.tech-technical .tech-comparison { align-items:stretch; }
    .tech-technical .tech-comparison > [aria-hidden] { align-self:center; }
    .tech-technical :is(.tech-badge:not(.tech-comparison),.tech-swatch) { border-color:color-mix(in srgb,var(--tech-color) 55%,var(--tech-surface));
      border-radius:.32em; }
    .tech-technical .tech-part strong { color:color-mix(in srgb,var(--tech-color) 23%,var(--tech-ink)); }
    .tech-classic :is(.tech-badge,.tech-swatch) { border-radius:7px; font-weight:600; }
    .tech-harmonized { --tech-surface:var(--card-background-color,#f3f5f8); --tech-ink:var(--primary-text-color,#141c28); }
    .tech-harmonized :is(.tech-badge,.tech-swatch):not(.tech-comparison) { border-radius:.42em; }
    .tech-harmonized.tech-classic :is(.tech-badge,.tech-swatch) { border-color:color-mix(in srgb,var(--tech-color) 45%,transparent); }
    .tech-badge.tech-modern-pair { display:inline-grid; grid-template-columns:minmax(0,auto) auto minmax(0,auto);
      align-items:center; gap:.25em; vertical-align:middle; }
    .tech-conversion { width:1.28em; height:auto; align-self:center; color:#a34e10; }
    :host([data-tech-dark]) .tech-conversion,.surface-blur .tech-conversion { color:#efa54a; }
    @media (prefers-color-scheme:dark) { :host(:not([data-tech-light])) .tech-conversion { color:#efa54a; } }
    .stream-indicator.tech-status { display:inline-flex; width:auto; height:auto; padding:2px 3px; color:var(--tech-color); }
    .stream-indicator.tech-status svg { width:15px; height:15px; }
    .tech-status:not(.tech-cinema *) { color:var(--tech-status-ink,var(--tech-color)); }
    :where(.tech-classic,.tech-minimal,.tech-technical) .tech-status.direct { --tech-status-ink:#087a47; }
    :where(.tech-classic,.tech-minimal,.tech-technical) .tech-status.transcode { --tech-status-ink:#a34e10; }
    :where(.tech-classic,.tech-minimal,.tech-technical) .tech-status.unknown { --tech-status-ink:#626262; }
    :host([data-tech-dark]) .tech-status,.surface-blur .tech-status { --tech-status-ink:var(--tech-color); }
    @media (prefers-color-scheme:dark) {
      :host(:not([data-tech-light])) .tech-status { --tech-status-ink:var(--tech-color); }
    }
    .metric.metric-style { padding:0; background:none; }
    .metric-style>.tech-harmonized { display:inline-flex; min-width:0; max-width:100%; }
    .metric-style .tech-badge { font-size:inherit; gap:4px; }
    .root[data-stale] .metric.metric-style:not([data-badge^="entity:"]) { background:none; }
    .root[data-stale] .metric-style:not([data-badge^="entity:"]) .tech-badge {
      color:var(--primary-text-color,#fff); background:color-mix(in srgb,currentColor 14%,transparent); border-color:transparent;
    }
  `;
  function familyBadge(style,content,color,text,status="") {
    return `<span class="tech-harmonized tech-${style}"><span class="tech-badge${status?` stream-indicator tech-status ${status}`:""}" style="--tech-color:${color};--tech-contrast:${text}">${content}</span></span>`;
  }
  function indicatorBadge(style,kind,state) {
    const color = {direct:"#12bb70",transcode:"#ff9900",unknown:"#929292"}[state];
    return familyBadge(style,badgeIcon(kind),color,contrastColor(color),state);
  }
  function renderTechnical(s,c,bitrate,en=false) {
    const music = isMusicTrack(s);
    if (!music && legacyTechnical(c)) {
      const video = s.stream_video_codec_display;
      return {
        quality:c.show_quality && s.resolution ? `<span class="chip">${E(s.resolution)}</span>` : "",
        bitrate:bitrate !== null ? `<span class="chip">${E((bitrate/1000).toFixed(1))} Mb/s</span>` : "",
        codecs:c.show_codecs && (video || s.stream_audio_codec_display) ?
          `<span>${E([video,s.stream_audio_codec_display].filter(Boolean).join(" / "))}</span>` : "",
      };
    }
    const values = music ? musicTechnicalValues(s,c,bitrate,en) : technicalValues(s,c,bitrate);
    if (!values.length) return {};
    const pick = text => Array.isArray(text) ? text[Number(en)] : text;
    const mode = badgeStyle(c,"technical");
    const paint = item => {
      const {key,value,before,sourceOnly,sourceLabel} = item;
      const paintColor = format => {
        const color = mode !== "classic" && c.technical_badge_colors !== false && format.id ?
          c.technical_badge_custom_colors?.[format.id] || format.color : TECH_COLORS.gray;
        return `style="--tech-color:${color};--tech-contrast:${contrastColor(color)}"`;
      };
      const detail = format => techText(format.extra);
      const full = format => `${pick(format.name)}${detail(format) ? ` (${detail(format)})` : ""}`;
      const label = `${pick(TECH_LABELS[key] || MUSIC_TECH_LABELS[key])} : ${before ? `${full(before)} → ` : ""}${full(value)}${sourceOnly ?
        (en ? " (source; output unknown)" : " (source ; destination inconnue)") : sourceLabel ? " (source)" : ""}`;
      const part = format => {
        // Prefer a short, known codec label over long adapter profile text.
        // The full profile remains in the accessible label and tooltip.
        const codec = format.category === "audio_codec" || format.category === "video_codec";
        const measured = !codec || !c.technical_transcode_mode;
        const subtitle = mode === "technical" && (format.secondary || (measured && detail(format)) ||
          (music && format.description === lossless ? "" : pick(format.description)));
        return `<span class="tech-part"><strong>${E(format.short)}</strong>${
          subtitle ? `<span class="tech-detail">${E(subtitle)}</span>` : ""}</span>`;
      };
      const swatch = format => `<span class="tech-swatch" ${paintColor(format)}>${part(format)}</span>`;
      const modern = before && harmonized(c) && c.technical_transcode_mode === "source_to_destination";
      const separator = modern && confirmedConversion(s,key) ? conversionArrow : `<span aria-hidden="true">→</span>`;
      return `<span class="tech-badge${before ? " tech-comparison" : ""}${modern ? " tech-modern-pair" : ""}" data-tech="${key}" role="img" aria-label="${E(label)}" title="${E(label)}"${
        before ? "" : ` ${paintColor(value)}`}>` +
        `${before ? `${swatch(before)}${separator}${swatch(value)}` : part(value)}</span>`;
    };
    const rows = c.technical_badge_layout === "separate" ? [...new Set(values.map(item => techGroup(item.key)))].map(group =>
      `<div class="tech-row" data-tech-group="${group}">${values.filter(item => techGroup(item.key) === group).map(paint).join("")}</div>`).join("") :
      values.map(paint).join("");
    return {technical:`<div class="technical tech-${mode}${harmonized(c)?" tech-harmonized":""}" data-layout="${c.technical_badge_layout}">${rows}</div>`};
  }
  function metaMarkup(metaByKey, order) {
    const footer = normalizedOrder(order,FOOTER_FIELDS);
    let inserted = false;
    const parts = footer.flatMap(key => {
      if (metaByKey.technical && TECH_FOOTER_FIELDS.includes(key)) {
        if (inserted) return [];
        inserted = true;
        return [{key:"technical",html:metaByKey.technical}];
      }
      return metaByKey[key] ? [{key,html:metaByKey[key]}] : [];
    });
    return parts.length ? `<div class="meta">${parts.map(({key,html},i) =>
      (i && key !== "technical" && parts[i-1].key !== "technical" ? '<span aria-hidden="true">·</span>' : "") + html).join("")}</div>` : "";
  }
  const posterFallback = music => music ?
    `<div class="poster empty music-placeholder" role="img" aria-label="Pochette indisponible">${badgeIcon("audio")}</div>` :
    '<div class="poster empty">▣</div>';
  const posterImage = (url, music) => `<img class="poster" data-kind="poster" src="${E(url)}" alt="${music ? "Pochette" : "Affiche"}" loading="eager" decoding="async">`;
  function musicFields(stream,c,en) {
    const fields = {
      title:techText(stream.media_title), artist:techText(stream.artist_name),
      album:techText(stream.album_name), year:techCount(stream.year) && stream.year <= 9999 ? String(stream.year) : "",
      track_number:techCount(stream.track_number) ? `${en ? "Track" : "Piste"} ${stream.track_number}` : "",
      disc_number:techCount(stream.disc_number) ? `${en ? "Disc" : "Disque"} ${stream.disc_number}` : "",
    };
    return normalizedOrder(c.music_field_order,MUSIC_FIELDS)
      .filter(key => fields[key] && musicFieldVisible(c,key))
      .map(key => ({key,text:fields[key]}));
  }
  function musicMarkup(fields) {
    if (!fields.length) return "";
    // Preserve the usual hierarchy but fill only the lines that have content.
    const [primary,...rest] = fields;
    const lines = [];
    const standalone = ({key}) => key === "title" || key === "artist";
    for (const field of rest) {
      const line = lines.at(-1);
      if (line && !standalone(line[0]) && !standalone(field)) line.push(field);
      else lines.push([field]);
    }
    return `<div class="title" title="${E(primary.text)}">${E(primary.text)}</div>` + lines.map(line =>
      `<div class="subtitle ${line[0].key === "artist" ? "music-artist" : "music-album"}">${
        line.map(({text})=>E(text)).join(" · ")}</div>`).join("");
  }
  function syncTechTheme(el, hass) {
    el.toggleAttribute?.("data-tech-dark",hass?.themes?.darkMode === true);
    el.toggleAttribute?.("data-tech-light",hass?.themes?.darkMode === false);
  }
  function themeAccent(el) {
    // Use the theme's true RGB value for legible foreground contrast.
    try {
      if (typeof getComputedStyle !== "function") return "#00BCD4";
      const raw = getComputedStyle(el).getPropertyValue("--accent-color").trim() ||
        getComputedStyle(document.documentElement).getPropertyValue("--accent-color").trim();
      if (readRgb(raw)) return raw;
      const helper = document.createElement("span");
      helper.style.color = raw || "#00BCD4";
      (el.shadowRoot || el).appendChild(helper);
      const resolved = getComputedStyle(helper).color;
      helper.remove();
      if (readRgb(resolved)) return resolved;
    } catch (_) { /* detached element or browser without computed styles */ }
    return "#00BCD4";
  }
  function streamPalette(el, mode, customColor, serverType) {
    const raw = mode === "server" ? SERVER_ACCENTS[String(serverType||"").toLowerCase()] :
      mode === "custom" ? validColor(customColor) : null;
    return {bg:raw || "var(--accent-color,#00BCD4)",text:contrastColor(raw || themeAccent(el))};
  }
  function headerPalette(el,c,row,positive,serverType) {
    const localZero=row?.zero_color_mode==="custom";
    if (!positive && (localZero || c.header_zero_color_mode==="custom"))
      return streamPalette(el,"custom",localZero?row.zero_custom_color:c.header_zero_custom_color);
    if (row?.normal_custom_color) return streamPalette(el,"custom",row.normal_custom_color);
    const mode=c.header_badge_color_mode||"inherit";
    return mode==="inherit" ? streamPalette(el,c.accent_color_mode,c.accent_custom_color,serverType) :
      streamPalette(el,mode,c.header_badge_custom_color,serverType);
  }
  const asMapping = (input) => {
    if (input && typeof input === "object") return input;
    const result = {};
    for (const line of String(input || "").split(/\r?\n/)) {
      const at = line.indexOf("=");
      if (at > 0 && line.slice(at + 1).trim()) result[line.slice(0, at).trim()] = line.slice(at + 1).trim();
    }
    return result;
  };
  const safeImage = (url) => {
    if (!url || typeof url !== "string") return "";
    try {
      const parsed = new URL(url);
      return ["http:", "https:"].includes(parsed.protocol) ? url : "";
    } catch { return ""; }
  };
  const style = `
    :host { display:block; width:100%; height:100%; min-width:0; box-sizing:border-box;
      color:var(--primary-text-color,#fff); container-type:inline-size; --tr-font-size:14px; }
    /* Home Assistant owns the real card surface, radius, border and shadow. */
    ha-card { border-radius:var(--ha-card-border-radius,16px); overflow:hidden;
      color:var(--primary-text-color,#fff); height:100%; min-height:0; box-sizing:border-box; }
    .root { padding:14px; min-width:0; height:100%; box-sizing:border-box;
      overflow-y:auto; overflow-x:hidden; scrollbar-width:thin; }
    /* Keep the native card border inside the one-row minimum. Wrapped content
       may grow naturally; a fixed Lovelace height retains the root scroller. */
    :host([data-sections]) ha-card:has(> .header-only > .head) {
      display:flex; flex-direction:column; min-height:var(--ha-section-grid-row-height,56px); }
    :host([data-sections]) .root.header-only:has(> .head) {
      display:flex; flex:1 1 auto; flex-direction:column; justify-content:safe center;
      height:auto; padding-block:6px; }
    :host([data-sections]) .header-only > .head { flex:none; margin-block-end:0; }
    :host([data-sections]) .header-only .head:not(.no-title) .head-metrics { flex-basis:auto; width:auto; }
    .availability-status:not(:empty) { margin:0 0 10px; padding:6px 9px; border-radius:7px;
      background:#fff1db; color:#843900; border-inline-start:3px solid #cc6800;
      font-size:calc(var(--tr-font-size)*.88); font-weight:700; overflow-wrap:anywhere; }
    .head { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px;
      margin:0 0 12px; color:var(--primary-text-color,#fff); }
    .head h3 { flex:0 1 auto; margin:0; font-size:calc(var(--tr-font-size)*1.24); font-weight:700;
      color:var(--primary-text-color,#fff); overflow-wrap:anywhere; }
    /* Pack the populated groups at their natural widths before centering.
       A group wider than the row wraps its own badges within the row. */
    .head-metrics { display:flex; flex:1 1 320px; width:0; flex-wrap:wrap;
      align-items:center; gap:5px 10px; min-width:0; }
    .head-group { display:flex; flex:0 0 auto; width:max-content; max-width:100%;
      flex-wrap:wrap; align-items:center; gap:5px; }
    .head-group.align-left { justify-content:flex-start; }
    .head-group.align-center { justify-content:center; margin-inline:auto; }
    .head-group.align-right { justify-content:flex-end; margin-inline-start:auto; }
    .head-metrics.center-last > .align-center { order:1; }
    .head.no-title .head-metrics { width:100%; }
    .metric { display:inline-flex; align-items:center; gap:4px; padding:4px 9px; border-radius:20px;
      font-size:calc(var(--tr-font-size)*.80); font-weight:600; background:var(--pill-bg);
      color:var(--pill-text); box-sizing:border-box; min-width:0; max-width:100%; }
    .root[data-stale] .metric:not([data-badge^="entity:"]) {
      color:var(--primary-text-color,#fff); background:color-mix(in srgb,currentColor 14%,transparent); }
    .metric-text { min-width:0; overflow-wrap:anywhere; }
    .metric ha-icon { --mdc-icon-size:16px; flex:none; width:16px; height:16px; display:inline-flex; }
    .metric.blink-positive { animation:tracearr-badge-pulse var(--badge-blink,2s) ease-in-out infinite; }
    @keyframes tracearr-badge-pulse { 0%,100% { opacity:1; } 50% { opacity:.22; } }
    .streams { display:flex; flex-direction:column; gap:10px; }
    .streams.carousel { overflow-x:auto; flex-direction:row; scroll-snap-type:x mandatory;
      scrollbar-width:none; -ms-overflow-style:none; scroll-behavior:auto; padding-bottom:0;
      overscroll-behavior-x:contain; cursor:grab; touch-action:pan-x pan-y; }
    .streams.carousel::-webkit-scrollbar { display:none; width:0; height:0; }
    .streams.carousel.is-dragging { cursor:grabbing; scroll-snap-type:none!important; user-select:none; }
    .streams.carousel.is-dragging * { user-select:none; pointer-events:none; }
    .carousel .stream { flex:0 0 calc((100% - (var(--carousel-visible,1) - 1)*10px)/var(--carousel-visible,1)); scroll-snap-align:start; min-width:0; }
    .stream { position:relative; isolation:isolate; overflow:hidden;
      display:flex; align-items:center; gap:12px; min-width:0; min-height:116px;
      padding:12px; box-sizing:border-box; border-radius:12px; background:color-mix(in srgb,
      var(--primary-text-color,#fff) 4%,transparent); border:1px solid var(--divider-color,rgba(255,255,255,.12));
      color:var(--primary-text-color,#fff); }
    /* The inner edge follows the stream's rounded border instead of sitting
       outside the card. The old straight edge remains optional. */
    .stream::before { content:""; position:absolute; left:0; top:0; bottom:0;
      box-sizing:border-box; width:calc(var(--tr-edge-width,4px) + 10px);
      border-left:var(--tr-edge-width,4px) solid var(--stream-accent,var(--accent-color,#00BCD4));
      border-radius:11px 0 0 11px; z-index:3; pointer-events:none; }
    .stream.accent-straight::before { width:var(--tr-edge-width,4px); border-left:0;
      border-radius:0; background:var(--stream-accent,var(--accent-color,#00BCD4)); }
    .stream.accent-none::before { display:none; }
    .root.flat-streams .stream { background:transparent; }
    /* Blurred poster used purely as decoration; readable information stays
       above the dark overlay. Missing posters keep the ordinary dark surface. */
    .stream.surface-blur { background:#191a1d; }
    .stream-backdrop { position:absolute; inset:0; z-index:0;
      overflow:hidden; border-radius:inherit; pointer-events:none; }
    .stream-backdrop .backdrop-image { position:absolute; inset:0;
      width:100%; height:100%; display:block; object-fit:cover; object-position:center;
      filter:blur(var(--tr-stream-blur,26px)) saturate(1.18);
      transform:scale(1.25); }
    .stream-backdrop::after { content:""; position:absolute; inset:0;
      background:rgba(7,8,12,var(--tr-stream-overlay,.72)); }
    .stream > .poster-wrap, .stream > .info { position:relative; z-index:1; }
    .stream > .media-flags { z-index:2; }
    .poster-wrap { position:relative; width:var(--tr-poster-width,73px); height:var(--tr-poster-height,109px); flex:0 0 var(--tr-poster-width,73px); align-self:center;
      border-radius:7px; overflow:hidden; background:rgba(100,100,100,.15); }
    .poster { width:100%; height:100%; display:block; object-fit:cover; }
    .poster.empty { display:grid; place-items:center; font-size:calc(var(--tr-font-size)*1.8); }
    .poster-paused { position:absolute; inset:0; display:flex; justify-content:center; align-items:center;
      background:rgba(0,0,0,.48); }
    .pause-symbol { display:flex; gap:5px; align-items:center; justify-content:center; }
    .pause-symbol::before,.pause-symbol::after { content:""; display:block; background:#fff; border:1px solid rgba(0,0,0,.3);
      border-radius:2px; width:6px; height:24px; box-shadow:0 0 5px rgba(0,0,0,.45); }
    .info { min-width:0; flex:1; display:flex; flex-direction:column; gap:5px; align-self:stretch;
      color:var(--primary-text-color,#fff); }
    .user { display:flex; align-items:center; gap:6px; padding-right:54px;
      font-size:calc(var(--tr-font-size)*.92); color:inherit; }
    .avatar { width:23px; height:23px; border-radius:50%; object-fit:cover; background:rgba(100,100,100,.25); }
    .fallback-avatar { display:grid; place-items:center; font-size:calc(var(--tr-font-size)*.78); font-weight:bold; }
    .title { font-weight:700; font-size:calc(var(--tr-font-size)*1.12);
      white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
    .subtitle { font-size:calc(var(--tr-font-size)*.9); white-space:normal; overflow-wrap:anywhere; }
    .music-artist { font-weight:600; }
    .music-album { opacity:.85; }
    .poster.music-placeholder { color:var(--stream-accent); background:rgba(100,100,100,.14); }
    .music-placeholder svg { width:44%; height:44%; fill:none; stroke:currentColor; stroke-width:1.4;
      stroke-linecap:round; stroke-linejoin:round; }
    .media-flags { display:flex; position:absolute; right:12px; top:12px; align-items:center; gap:8px; z-index:1; }
    .stream-indicator { width:19px; height:19px; display:inline-flex; align-items:center;
      justify-content:center; color:#a3a3a3; }
    .stream-indicator svg { width:100%; height:100%; fill:none; stroke:currentColor;
      stroke-width:1.7; stroke-linecap:round; stroke-linejoin:round; }
    .stream-indicator.direct { color:#12bb70; }
    .stream-indicator.transcode { color:#ff9900; }
    .progress { margin-top:auto; width:100%; height:6px; border-radius:7px; overflow:hidden;
      background:color-mix(in srgb,var(--shared-accent) 24%,transparent); }
    .fill { display:block; height:100%; background:var(--shared-accent);
      border-radius:7px; transition:width .3s linear; }
    .root[data-stale] .progress { background:color-mix(in srgb,currentColor 14%,transparent); }
    .root[data-stale] .fill { background:#808080; transition:none; }
    .times { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:5px 8px;
      font-size:calc(var(--tr-font-size)*.82); font-variant-numeric:tabular-nums; }
    /* Read elapsed / remaining as one unit; status or predicted end stays at the right. */
    .time-left { display:inline-flex; align-items:baseline; gap:4px; white-space:nowrap; }
    .time-separator { opacity:.8; }
    .time-end,.time-paused,.time-status { margin-left:auto; white-space:nowrap; text-align:right; }
    .time-end { opacity:.9; }
    .time-status { display:flex; flex-wrap:wrap; justify-content:flex-end; gap:5px 8px; }
    .time-status > * { margin-left:0; }
    @container (max-width:360px) { .time-left { white-space:normal; } }
    .time-paused { color:#ff9900; font-weight:700; }
    /* Footer information wraps freely; the poster remains vertically centered beside it. */
    .meta { display:flex; align-items:center; flex-wrap:wrap; gap:5px;
      margin-top:5px; padding-top:7px; border-top:1px solid var(--divider-color,rgba(255,255,255,.12));
      font-size:calc(var(--tr-font-size)*.80); }
    .chip { display:inline-flex; align-items:center; padding:3px 7px; border-radius:7px;
      background:var(--pill-bg); color:var(--pill-text); font-weight:600; }
    .chip.warn { background:color-mix(in srgb,#ff9900 14%,transparent); color:#ff9900; }
    .empty-message { text-align:center; padding:18px 8px;
      font-size:var(--tr-font-size); }
    .carousel-nav { display:flex; justify-content:center; align-items:center; gap:12px;
      margin-top:8px; font-size:calc(var(--tr-font-size)*.85); }
    button.nav { border:1px solid var(--divider-color,rgba(255,255,255,.18));
      background:transparent; color:var(--primary-text-color,#fff);
      border-radius:8px; padding:6px 11px; cursor:pointer; font-size:calc(var(--tr-font-size)*.95); }
    button.nav:focus-visible,.streams.carousel:focus-visible { outline:2px solid var(--focus-color,#00bcd4); outline-offset:2px; }
    .compact .stream { min-height:78px; padding:8px; gap:8px; }
    .compact .poster-wrap { width:var(--tr-compact-poster-width,48px); flex-basis:var(--tr-compact-poster-width,48px); height:var(--tr-compact-poster-height,72px); }
    .poster-wrap.music-cover,.compact .poster-wrap.music-cover { height:auto; aspect-ratio:1 / 1; }
    .music-cover > .poster { position:absolute; inset:0; object-position:center; }
    .compact .user { font-size:calc(var(--tr-font-size)*.83); }
    .compact .info { gap:3px; }
    .compact .media-flags { top:8px; right:8px; }
    @container (max-width:520px) { .carousel .stream { flex-basis:100%!important; } }
    @media (prefers-reduced-motion:reduce) { .fill { transition:none; } .metric.blink-positive { animation:none; } }
  `;

  function normalizeConfig(config) {
    const result = {...DEFAULTS, ...config};
    const selection = result.filter_media_types;
    delete result.filter_media_types;
    if (Array.isArray(selection)) {
      const known = MEDIA_TYPES.filter(type => selection.includes(type));
      if (!selection.length || known.length || config.filter_media_types_explicit === true) result.filter_media_types = known;
    }
    for (const [kind,allowed] of [["field",MUSIC_FIELDS],["badge",MUSIC_BADGES]]) {
      const order = `music_${kind}_order`, visibility = `music_${kind}_visibility`;
      if (typeof result[order] === "string") {
        const ordered = kind === "badge" && result[order].split(",").some(key=>key.trim()==="bitrate") ? MUSIC_BADGE_ORDER : allowed;
        result[order] = normalizedOrder(result[order],ordered).join(",");
      }
      else delete result[order];
      const source = result[visibility];
      const values = Object.fromEntries(allowed.filter(key => typeof source?.[key] === "boolean")
        .map(key => [key,source[key]]));
      if (Object.keys(values).length) result[visibility] = values;
      else delete result[visibility];
    }
    // The old grid layout is replaced by the full-width list. Native Sections
    // owns sizing; retired internal sizing controls are never persisted again.
    if (!['list', 'carousel'].includes(result.mode)) result.mode = 'list';
    for (const key of ['columns','grid_columns','grid_rows','height']) delete result[key];
    // Pre-0.1.4 dashboards continue to behave the same until users change them.
    if (!("header_show_streams" in config)) result.header_show_streams = config.show_counter ?? true;
    if (legacyTranscodes(config)) for (const key of HEADER_TRANSCODE_FIELDS) result[key]=true;
    if (!("accent_color_mode" in config) && config.progress_color_mode) result.accent_color_mode = config.progress_color_mode;
    if (!("accent_custom_color" in config) && config.progress_custom_color) result.accent_custom_color = config.progress_custom_color;
    // A single pre-0.1.6 show_year switch controlled both movie and episode years.
    if (!("movie_show_year" in config) && "show_year" in config) result.movie_show_year = !!config.show_year;
    if (!("series_show_year" in config) && "show_year" in config) result.series_show_year = !!config.show_year;
    // Preserve existing dashboards: the old single switch controlled both numbers.
    if (!("series_show_season" in config) && "series_show_season_episode" in config)
      result.series_show_season = !!config.series_show_season_episode;
    if (!("series_show_episode_number" in config) && "series_show_season_episode" in config)
      result.series_show_episode_number = !!config.series_show_season_episode;
    result.movie_field_order = normalizedOrder(result.movie_field_order, MOVIE_FIELDS).join(",");
    result.footer_field_order = normalizedOrder(result.footer_field_order, FOOTER_FIELDS).join(",");
    normalizeTechnical(result);
    // Place the newly separated episode number after season in old saved orders.
    const oldOrder = String(result.series_field_order || "").split(",").map(x => x.trim());
    if (!oldOrder.includes("episode_number")) {
      const seasonIndex = oldOrder.indexOf("season");
      oldOrder.splice(seasonIndex < 0 ? oldOrder.length : seasonIndex + 1, 0, "episode_number");
    }
    result.series_field_order = normalizedOrder(oldOrder.join(","), SERIES_FIELDS).join(",");
    if (!("empty_mode" in config) && config.hide_empty) result.empty_mode = "hide";
    if (!["message", "header_only", "hide"].includes(result.empty_mode)) result.empty_mode = "message";
    if (!["both", "local", "remote"].includes(result.bitrate_scope)) result.bitrate_scope = "both";
    result.poster_size = Math.round(clamp(result.poster_size, 50, 200, 100));
    if (!["soft","transparent","blur"].includes(result.stream_surface)) result.stream_surface = "soft";
    if (!["rounded","straight","none"].includes(result.stream_accent_style)) result.stream_accent_style = "rounded";
    result.stream_blur = Math.round(clamp(result.stream_blur,0,50,26));
    result.stream_overlay = Math.round(clamp(result.stream_overlay,25,95,72));
    result.stream_accent_width = Math.round(clamp(result.stream_accent_width,2,8,4));
    result.header_blink_seconds = clamp(result.header_blink_seconds, .5, 20, 2);
    // Per-statistic appearance inherits legacy global settings until changed.
    const rawMetrics = result.header_metric_settings && typeof result.header_metric_settings === "object" &&
      !Array.isArray(result.header_metric_settings) ? result.header_metric_settings : {};
    result.header_metric_settings = {};
    for (const key of HEADER_FIELDS) {
      const row = rawMetrics[key];
      if (!row || typeof row !== "object" || Array.isArray(row)) continue;
      result.header_metric_settings[key] = {
        align:badgeAlign(row.align),
        show_name:typeof row.show_name === "boolean" ? row.show_name : undefined,
        show_icon:!!row.show_icon,
        only_positive:!!row.only_positive,
        blink_positive:!!row.blink_positive,
        blink_seconds:row.blink_seconds == null ? undefined : clamp(row.blink_seconds,.5,20,2),
        normal_custom_color:optionalColor(row.normal_custom_color),
        zero_color_mode:row.zero_color_mode === "custom" ? "custom" : "inherit",
        zero_custom_color:validColor(row.zero_custom_color || "#576574"),
        label:String(row.label || "").slice(0,100),
        icon:/^(mdi|hass):[a-z0-9-]+$/.test(String(row.icon || "")) ? row.icon : "",
      };
    }
    result.header_entity_badges = Array.isArray(result.header_entity_badges) ? result.header_entity_badges.slice(0, 20)
      .filter(row => row && typeof row === "object" && typeof row.entity === "string")
      .map((row,i) => ({...row, id: String(row.id || `legacy-${i}`), entity:row.entity, label:String(row.label || ""),
        show_name: typeof row.show_name === "boolean" ? row.show_name : undefined,
        show_icon: !!row.show_icon,
        align:badgeAlign(row.align),
        only_positive: !!row.only_positive, blink_positive: !!row.blink_positive,
        blink_seconds: row.blink_seconds ? clamp(row.blink_seconds,.5,20,2) : undefined,
        normal_custom_color: optionalColor(row.normal_custom_color),
        zero_color_mode: row.zero_color_mode === "custom" ? "custom" : "inherit",
        zero_custom_color: validColor(row.zero_custom_color || "#576574"),
      })) : [];
    result.header_badge_order = normalizedOrder(result.header_badge_order,
      [...HEADER_FIELDS, ...result.header_entity_badges.map(row => `entity:${row.id}`)]).join(",");
    return result;
  }

  class BaseTracearrCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({mode: "open"});
      // Capture image events inside the shadow root; <img> errors do not bubble.
      this.shadowRoot.addEventListener?.("error", event => this._onArtworkError(event), true);
      this.shadowRoot.addEventListener?.("load", event => this._onArtworkLoad(event), true);
      this._config = normalizeConfig({});
      this._hass = null;
      this._techEnglish = false;
      this._payload = {entries: []};
      this._subscription = null;
      this._images = new Map();
      this._artworkSources = new Map();
      this._imageRetryTimers = new Map();
      this._imageAttempts = new Map();
      this._positions = new Map();
      this._tick = null;
      this._carouselTimer = null;
      this._carouselDelay = null;
      this._carouselFrame = null;
      this._carouselEffects = new Set();
      this._carouselAnimating = false;
      this._carouselIndex = 0;
      this._renderFingerprint = null;
      this._liveFingerprints = new Map();
      this._headerMarkup = "";
      this._headerResize = null;
      this._headerFrame = null;
      this._entryId = null;
      this._staleStreams = null;
    }
    static getStubConfig() {
      return {...DEFAULTS,badge_harmonization:true,badge_styles:{common:"premium"},technical_transcode_mode:"source_to_destination",
        audio_separation:{video:true,music:true}};
    }
    static getConfigElement() { return document.createElement("tracearr-card-editor"); }
    setConfig(config) {
      if (!config || !["list", "grid", "carousel", undefined].includes(config.mode)) throw Error("Invalid Tracearr layout");
      const next = normalizeConfig(config), previous = this._config;
      const filterChanged = previous.mode === "carousel" && next.mode === "carousel" && previous.entry_id === next.entry_id &&
        selectedMediaTypes(previous).join(",") !== selectedMediaTypes(next).join(",");
      this._config = next;
      this._renderFingerprint = null;
      this._liveFingerprints.clear();
      if (!filterChanged) this._carouselIndex = 0;
      this._stopCarouselAnimation();
      if (this.isConnected) this.render();
    }
    set hass(hass) {
      this._hass = hass;
      syncTechTheme(this,hass);
      const en = techEnglish(hass);
      if (en !== this._techEnglish) {
        this._techEnglish = en;
        if (this.isConnected && (!legacyTechnical(this._config) ||
            this._entryData()?.streams?.some(isMusicTrack))) this.render();
      }
      if (!this.isConnected) return;
      if (this._subscription?.connection !== (hass?.connection || undefined)) this._subscribe(hass?.connection);
      // Entity badges read the current HA state, independent of Tracearr SSE.
      // Updating only the header prevents unrelated sensor changes from resetting
      // the carousel animation, scroll position or playback clocks.
      if (this._config.header_entity_badges?.length && this._renderFingerprint !== null &&
          this.shadowRoot?.querySelector("ha-card")) this._refreshHeader(this._streams(this._displayEntry(this._entryData())));
    }
    connectedCallback() {
      this.render();
      if (this._hass?.connection) this._subscribe(this._hass.connection);
    }
    disconnectedCallback() {
      this._unsubscribe();
      this._stopHeaderLayout();
      clearInterval(this._tick);
      clearInterval(this._carouselTimer);
      this._stopCarouselAnimation();
      this._tick = null;
      this._carouselTimer = null;
      this._carouselDelay = null;
      this._resetStreamState();
      this._entryId = null;
      this._payload = {entries: []};
      this._renderFingerprint = null;
      this._headerMarkup = "";
      this._carouselIndex = 0;
      this.shadowRoot.innerHTML = "";
    }
    _resetStreamState() {
      this._staleStreams = null;
      this._positions.clear();
      this._liveFingerprints.clear();
      this._images.clear();
      this._artworkSources.clear();
      this._imageAttempts.clear();
      for (const timer of this._imageRetryTimers.values()) clearTimeout(timer);
      this._imageRetryTimers.clear();
    }
    _disposeSubscription(unsubscribe) {
      try { Promise.resolve(unsubscribe()).catch(() => {}); }
      catch (_) { /* The connection may already be closed. */ }
    }
    _unsubscribe() {
      const previous = this._subscription;
      this._subscription = null;
      if (previous?.unsubscribe) this._disposeSubscription(previous.unsubscribe);
    }
    _subscribe(connection) {
      const hadSource = this._subscription !== null;
      this._unsubscribe();
      if (hadSource) {
        this._payload = {entries: []};
        this.render();
      }
      if (!connection) return;
      // The same HA connection can be reused after a detach/attach. Identify
      // the subscription itself so callbacks from the old mount stay inert.
      const subscription = this._subscription = {connection};
      connection.subscribeMessage((data) => {
        if (this._subscription !== subscription || !this.isConnected) return;
        this._payload = data || {entries: []};
        this.render();
      }, {type: "tracearr_ha/subscribe"}).then((unsubscribe) => {
        if (this._subscription !== subscription) this._disposeSubscription(unsubscribe);
        else subscription.unsubscribe = unsubscribe;
      }).catch(() => {
        if (this._subscription !== subscription) return;
        this._payload = {entries: []};
        this.render();
      });
    }
    getCardSize() { return this._config.mode === "list" ? 5 : 4; }
    set layout(value) { this.toggleAttribute("data-sections",value === "grid"); }
    getGridOptions() {
      // Sections merges its saved grid_options over these static defaults.
      // Intrinsic sizing reacts to stream updates without re-querying this API.
      return {columns:12, min_columns:3, max_columns:12,
        rows:"auto", min_rows:1, max_rows:30};
    }
    _setTimers(streams, stale=false) {
      const running = !stale && this.isConnected && streams.some(s => s.state === "playing" &&
        Number(s.duration_ms) > 0 && (isMusicTrack(s) ? this._config.show_progress && usablePosition(s.progress_ms) :
          this._config.show_progress || this._config.show_end_time));
      if (running && this._tick === null) this._tick = setInterval(() => this._updateProgress(), 250);
      else if (!running && this._tick !== null) {
        clearInterval(this._tick);
        this._tick = null;
      }
      this._armCarouselAutoplay(false, streams.length);
    }
    _armCarouselAutoplay(restart=false, count) {
      const c = this._config;
      const enabled = this.isConnected && c.mode === "carousel" && c.carousel_autoplay &&
        (count ?? this.shadowRoot.querySelector(".streams.carousel")?.querySelectorAll(".stream").length ?? 0) > 1;
      const delay = enabled ? clamp(c.carousel_interval, 3, 120, 7) * 1000 : null;
      if (!restart && delay === this._carouselDelay) return;
      clearInterval(this._carouselTimer);
      this._carouselTimer = null;
      this._carouselDelay = delay;
      if (delay === null) return;
      this._carouselTimer = setInterval(() => {
        if (!this.isConnected || (this._config.carousel_pause_on_hover && this.matches(":hover")) || document.hidden || window.matchMedia("(prefers-reduced-motion:reduce)").matches) return;
        this._scroll(1, true);
      }, delay);
    }
    _entryData() {
      const all = this._payload?.entries || [];
      return all.find(e => e.id === this._config.entry_id) || all[0] || null;
    }
    _streamsStale(entry) {
      return entry?.streams_stale ?? (entry?.connected === false && entry?.sse_connected === false);
    }
    _displayEntry(entry) {
      return this._staleStreams === null ? entry : {...entry, streams:this._staleStreams};
    }
    _availabilityText(entry, stale) {
      return stale ? `Tracearr indisponible — données non actualisées${entry?.name ? ` · ${entry.name}` : ""}` : "";
    }
    _refreshAvailability(entry, stale) {
      const root = this.shadowRoot.querySelector(".root");
      const status = root?.querySelector(".availability-status");
      if (!status) return;
      root.toggleAttribute("data-stale",stale);
      const text = this._availabilityText(entry,stale);
      if (status.textContent !== text) status.textContent = text;
    }
    _mapping(entry, field) { return {...asMapping(entry?.[field]), ...asMapping(this._config[field])}; }
    _key(s) { return `${s.server_type}:${s.username}`; }
    _name(entry, s) {
      const map = this._mapping(entry, "aliases");
      return map[`${s.server_id}:${s.username}`] || map[this._key(s)] || map[`${s.server_name}:${s.username}`] || map[s.username] || s.username || "Inconnu";
    }
    _avatar(entry, s) {
      const map = this._mapping(entry, "avatars");
      return safeImage(map[`${s.server_id}:${s.username}`] || map[this._key(s)] || map[s.username]) || "";
    }
    _streams(entry) {
      let streams = [...(entry?.streams || [])];
      if (this._config.filter_media_types) streams = streams.filter(s => this._config.filter_media_types.includes(mediaCategory(s)));
      if (!this._config.show_paused) streams = streams.filter(s => s.state === "playing");
      // An explicit individual-card target takes priority over stale generic
      // filters saved by an older dashboard configuration.
      const targeted = this._individual && ["stream", "account", "server"].includes(this._config.selection);
      if (!targeted && this._config.filter_server) streams = streams.filter(s => s.server_id === this._config.filter_server || s.server_name === this._config.filter_server);
      if (!targeted && this._config.filter_user) {
        const desired = String(this._config.filter_user).toLocaleLowerCase();
        streams = streams.filter(s => [s.username, this._name(entry,s)].some(n => String(n||"").toLocaleLowerCase() === desired));
      }
      if (this._config.filter_transcode && this._config.filter_transcode !== "all") streams = streams.filter(s => transcodeMode(s) === this._config.filter_transcode);
      const sort = this._config.sort;
      if (sort === "user") streams.sort((a,b) => this._name(entry,a).localeCompare(this._name(entry,b)));
      else if (sort === "server") streams.sort((a,b) => a.server_name.localeCompare(b.server_name));
      else streams.sort((a,b) => String(b.started_at).localeCompare(String(a.started_at)));
      if (this._individual) {
        const selection=this._config.selection;
        if (selection === "stream")
          streams = streams.filter(s => !!this._config.stream_id && String(s.id) === String(this._config.stream_id));
        else if (selection === "account")
          streams = streams.filter(s => !!this._config.selected_account && `${s.server_id}:${s.username}` === this._config.selected_account);
        else if (selection === "server")
          streams = streams.filter(s => !!this._config.selected_server && s.server_id === this._config.selected_server);
        return streams.slice(0, 1);
      }
      return streams;
    }
    _artworkPath(entry, stream, kind) {
      const path = `/api/tracearr_ha/image/${encodeURIComponent(entry.id)}/${encodeURIComponent(stream.id)}/${kind}`;
      const revision = stream.poster_revision;
      return kind === "poster" && isMusicTrack(stream) && typeof revision === "string" && /^[a-f0-9]{64}$/.test(revision) ?
        `${path}?rev=${revision}` : path;
    }
    _pruneArtwork(entry, streams) {
      const sources = new Map();
      for (const stream of streams) {
        const poster = (this._config.show_poster || this._config.stream_surface === "blur") && stream.poster_url;
        const avatar = this._config.show_avatar && (this._avatar(entry,stream) || stream.user_avatar_url);
        if (poster) sources.set(this._artworkPath(entry,stream,"poster"), poster);
        if (avatar) sources.set(this._artworkPath(entry,stream,"avatar"), avatar);
      }
      for (const [path, source] of this._artworkSources) {
        if (sources.get(path) === source) continue;
        this._images.delete(path);
        this._imageAttempts.delete(path);
        clearTimeout(this._imageRetryTimers.get(path));
        this._imageRetryTimers.delete(path);
      }
      this._artworkSources = sources;
    }
    _image(entry,s,kind) {
      const direct = kind === "avatar" ? this._avatar(entry,s) : "";
      if (direct) return direct;
      const raw = kind === "poster" ? s.poster_url : s.user_avatar_url;
      if (!raw) return "";
      // Keep external URLs direct: the HA proxy must never fetch arbitrary hosts.
      if (typeof raw === "string" && /^https?:\/\//i.test(raw) && !raw.includes("/api/v1/images/proxy")) return safeImage(raw);
      if (!entry?.id || !s?.id) return "";
      const path = this._artworkPath(entry,s,kind);
      const cached = this._images.get(path);
      if (cached?.raw === raw && cached.expires > Date.now()) return cached.url || "";
      if ((cached?.pending && cached.raw === raw) || this._imageRetryTimers.has(path)) return "";
      if (this.isConnected && this._hass?.connection) {
        // A signature arriving after the initial render must update the image
        // directly: unchanged SSE fingerprints otherwise leave placeholders forever.
        const request = {pending:true,raw};
        this._images.set(path,request);
        this._hass.connection.sendMessagePromise({type:"auth/sign_path", path, expires:600})
          .then(result => {
            if (this._images.get(path) !== request) return;
            if (typeof result?.path !== "string" || !result.path.startsWith("/")) throw Error("Invalid signed image path");
            this._images.set(path,{url:result.path,raw,expires:Date.now()+540000});
            this._applyArtwork(s.id,kind,result.path);
          })
          .catch(() => {
            if (this._images.get(path) !== request) return;
            this._images.delete(path);
            this._scheduleImageRetry(entry,s,kind);
          });
      }
      return "";
    }
    _applyArtwork(sessionId,kind,url) {
      if (!url || !this.shadowRoot) return;
      // Replace only the relevant image, never the carousel/stream container.
      for (const card of this.shadowRoot.querySelectorAll(".stream")) {
        if (card.dataset.session !== String(sessionId)) continue;
        const target = kind === "poster" ? card.querySelector(".poster-wrap .poster") :
          card.querySelector(".user .avatar");
        if (target && !(target.tagName === "IMG" && target.getAttribute("src") === url)) {
          target.outerHTML = kind === "poster" ? posterImage(url,!!target.closest?.(".music-cover")) :
            `<img class="avatar" data-kind="avatar" src="${E(url)}" alt="" loading="eager" decoding="async">`;
        }
        // Signed artwork may arrive after the backdrop was initially rendered.
        // Update its image in place, preserving the live carousel DOM and index.
        if (kind === "poster") {
          const backdrop = card.querySelector(".stream-backdrop .backdrop-image, .stream-backdrop .backdrop-empty");
          if (backdrop && !(backdrop.tagName === "IMG" && backdrop.getAttribute("src") === url)) {
            const track = this._config.show_poster ? "" : ' data-kind="poster"';
            backdrop.outerHTML = `<img class="backdrop-image"${track} src="${E(url)}" alt="" decoding="async">`;
          }
        }
      }
    }
    _scheduleImageRetry(entry,stream,kind) {
      if (!entry?.id || !stream?.id || !this.isConnected) return;
      const path = this._artworkPath(entry,stream,kind);
      if (this._imageRetryTimers.has(path)) return;
      const count = (this._imageAttempts.get(path) || 0) + 1;
      if (count > 3) return;
      this._imageAttempts.set(path,count);
      const delay = [2000,5000,15000][count-1];
      const timer = setTimeout(() => {
        this._imageRetryTimers.delete(path);
        if (!this.isConnected) return;
        const currentEntry = this._displayEntry(this._entryData());
        const current = currentEntry?.id === entry.id &&
          this._streams(currentEntry).find(item => String(item.id) === String(stream.id));
        if (!current || !(kind === "poster" ? (this._config.show_poster || this._config.stream_surface === "blur") : this._config.show_avatar)) return;
        if (this._artworkPath(currentEntry,current,kind) !== path) return;
        this._images.delete(path);
        const url = this._image(currentEntry,current,kind);
        if (url) this._applyArtwork(stream.id,kind,url);
      },delay);
      this._imageRetryTimers.set(path,timer);
    }
    _onArtworkError(event) {
      const img = event.target;
      const kind = img?.getAttribute?.("data-kind");
      if (kind !== "poster" && kind !== "avatar") return;
      const sessionId = img.closest?.(".stream")?.dataset?.session;
      const entry = this._displayEntry(this._entryData());
      const stream = entry?.streams?.find(s => String(s.id) === sessionId);
      if (!stream) return;
      const path = this._artworkPath(entry,stream,kind);
      const cached = this._images.get(path);
      // Ignore errors from an older URL if a newer signature already exists.
      if (cached?.url && cached.url !== img.getAttribute("src")) return;
      if (kind === "poster" && isMusicTrack(stream) && img.getAttribute("src") !== (cached?.url || stream.poster_url)) return;
      const isBackdrop = !!img.classList?.contains?.("backdrop-image");
      const fallback = kind === "poster" ?
        (isBackdrop ? '<div class="backdrop-empty"></div>' : posterFallback(isMusicTrack(stream))) :
        `<span class="avatar fallback-avatar">${E(this._name(entry,stream).slice(0,1).toUpperCase())}</span>`;
      // A failed foreground image must not leave a broken blurred image behind.
      const background = !isBackdrop && kind === "poster" ?
        img.closest?.(".stream")?.querySelector?.(".stream-backdrop .backdrop-image") : null;
      if (background) background.outerHTML = '<div class="backdrop-empty"></div>';
      img.outerHTML = fallback;
      this._images.delete(path);
      this._scheduleImageRetry(entry,stream,kind);
    }
    _onArtworkLoad(event) {
      const img = event.target;
      const kind = img?.getAttribute?.("data-kind");
      if (kind !== "poster" && kind !== "avatar") return;
      const sessionId = img.closest?.(".stream")?.dataset?.session;
      const entry = this._displayEntry(this._entryData());
      const stream = entry?.streams?.find(s => String(s.id) === sessionId);
      if (!stream) return;
      const path = this._artworkPath(entry,stream,kind);
      if (kind === "poster" && isMusicTrack(stream) &&
          img.getAttribute("src") !== (this._images.get(path)?.url || stream.poster_url)) return;
      this._imageAttempts.delete(path);
      const timer = this._imageRetryTimers.get(path);
      if (timer !== undefined) clearTimeout(timer);
      this._imageRetryTimers.delete(path);
    }
    _palette(serverType) {
      return streamPalette(this,this._config.accent_color_mode,this._config.accent_custom_color,serverType);
    }
    _mediaFields(stream) {
      const c = this._config;
      if (isMusicTrack(stream)) return musicFields(stream,c,this._techEnglish);
      const episode = stream.media_type === "episode";
      if (!episode) {
        const fields = {
          title: c.movie_show_title && stream.media_title ? stream.media_title : "",
          year: c.movie_show_year && stream.year != null ? String(stream.year) : "",
        };
        return normalizedOrder(c.movie_field_order, MOVIE_FIELDS)
          .map(key => ({key, text:fields[key]})).filter(item => item.text);
      }
      const season = stream.season_number;
      const episodeNum = stream.episode_number;
      const long = c.series_episode_style === "long";
      const fields = {
        series: c.series_show_title && stream.show_title ? stream.show_title : "",
        season: c.series_show_season && season != null ?
          (long ? `Saison ${season}` : `S${String(season).padStart(2,"0")}`) : "",
        episode_number: c.series_show_episode_number && episodeNum != null ?
          (long ? `Épisode ${episodeNum}` : `E${String(episodeNum).padStart(2,"0")}`) : "",
        episode: c.series_show_episode_title && stream.media_title ? stream.media_title : "",
        year: c.series_show_year && stream.year != null ? String(stream.year) : "",
      };
      return normalizedOrder(c.series_field_order, SERIES_FIELDS)
        .map(key => ({key, text:fields[key]})).filter(item => item.text);
    }
    _mediaMarkup(stream) {
      const fields = this._mediaFields(stream);
      if (!fields.length) return "";
      if (isMusicTrack(stream)) return musicMarkup(fields);
      const parts = [];
      for (const field of fields) {
        // Join S01 + E02 only when adjacent, preserving the user's field order.
        if (stream.media_type === "episode" && this._config.series_episode_style !== "long" &&
            field.key === "episode_number" && parts.length && parts.at(-1).key === "season") {
          parts[parts.length-1] = {key:"season_episode", text:parts.at(-1).text + field.text};
        } else parts.push(field);
      }
      return `<div class="title" title="${E(parts[0].text)}">${E(parts[0].text)}</div>` +
        (parts.length > 1 ? `<div class="subtitle">${parts.slice(1).map(field=>E(field.text)).join(" · ")}</div>` : "");
    }
    // Tracearr v2 has no local/WAN flag or client IP in /streams.
    // Users can explicitly map stable server-account and client-device names.
    _networkScope(stream) {
      const direct = String(stream.network_type || stream.network || "").toLowerCase();
      // Global device rules live in the integration options; individual cards
      // can override them without changing the settings of other dashboards.
      const globalMapping = asMapping(this._entryData()?.network_locations);
      const cardMapping = asMapping(this._config.network_locations);
      const candidates = [
        stream.device && stream.server_id && `${stream.server_id}:device:${stream.device}`,
        stream.player && stream.server_id && `${stream.server_id}:player:${stream.player}`,
        stream.server_id && stream.username && `${stream.server_id}:${stream.username}`,
        // Server-wide defaults beat generic device rules, but never override
        // an explicitly server-scoped device or user exception.
        stream.server_id && `server:${stream.server_id}`,
        stream.device && `device:${stream.device}`,
        stream.player && `player:${stream.player}`,
        stream.username && `${stream.server_type}:${stream.username}`,
        stream.username && `${stream.server_name}:${stream.username}`,
        stream.username,
      ].filter(Boolean);
      // A card exception takes precedence even if the global rule uses a more
      // specific server-scoped key than the card's unscoped device name.
      const location = candidates.map(key => cardMapping[key]).find(Boolean)
        || candidates.map(key => globalMapping[key]).find(Boolean) || direct;
      const value = String(location).trim().toLowerCase();
      if (["local", "lan", "interne"].includes(value)) return "local";
      if (["remote", "wan", "distant", "externe"].includes(value)) return "remote";
      return "unknown";
    }
    _includeBitrate(stream) {
      const scope = this._config.bitrate_scope || "both";
      return scope === "both" || this._networkScope(stream) === scope;
    }
    _scopedBitrate(stream) {
      const bitrate = stream.bitrate;
      return this._includeBitrate(stream) && Number.isFinite(bitrate) && bitrate >= 0 ? bitrate : null;
    }
    _streamSummary(streams) {
      const sums = {total:streams.length, direct:0, video:0, audio:0, both:0,
        transcodes:0, unknown:0, paused:0, bandwidth:0, byServer:new Map()};
      for (const s of streams) {
        const kind = transcodeMode(s);
        sums[kind]++;
        if (isTranscoding(s,kind)) sums.transcodes++;
        if (s.state === "paused") sums.paused++;
        sums.bandwidth += Math.max(0, Number(this._scopedBitrate(s)) || 0);
        const id = s.server_id || `${s.server_type}:${s.server_name}`;
        const row = sums.byServer.get(id) || {name:s.server_name || s.server_type || "Serveur",type:s.server_type,count:0};
        row.count++;
        sums.byServer.set(id,row);
      }
      return sums;
    }
    _header(streams) {
      const c = this._config;
      if (!c.show_header) return "";
      const summary = this._streamSummary(streams);
      const metrics = new Map();
      // Every Tracearr statistic and HA entity can override the common style
      // and choose its own horizontal position without changing badge order.
      const add = (key, enabled, name, display, value, colorType=null, custom=null, identity=key) => {
        if (!enabled) return;
        if (!key.startsWith("entity:")) custom = c.header_metric_settings?.[key] || {};
        const count = Number(value);
        const positive = Number.isFinite(count) && count > 0;
        const hideZero = c.header_positive_only || !!custom?.only_positive;
        if (hideZero && !positive) return;
        const blinking = positive && (c.header_blink_positive || !!custom?.blink_positive);
        const duration = clamp(custom?.blink_seconds ?? c.header_blink_seconds,.5,20,2);
        const palette=headerPalette(this,c,custom,positive,colorType);
        const showName = custom?.show_name ?? c.header_show_names;
        const displayName = String(custom?.label || "").trim() || name;
        const safeIcon = String(custom?.icon || HEADER_ICONS[key] || "");
        const iconMarkup = custom?.show_icon && /^(mdi|hass):[a-z0-9-]+$/.test(safeIcon) ?
          `<ha-icon icon="${E(safeIcon)}" aria-hidden="true"></ha-icon>` : "";
        const output = `${showName && displayName ? `${E(displayName)} : ` : ""}${E(display)}`;
        const style = badgeStyle(c,"header");
        const content = `${iconMarkup}<span class="metric-text">${output}</span>`;
        const markup = `<span class="metric${blinking ? " blink-positive" : ""}${style?" metric-style":""}" data-badge="${E(identity)}" style="--pill-bg:${palette.bg};--pill-text:${palette.text};--badge-blink:${duration}s" title="${E(displayName || display)}">${style ? familyBadge(style,content,palette.bg,palette.text) : content}</span>`;
        const position = badgeAlign(custom?.align);
        const align = position === "auto" ? (c.show_title ? "right" : "left") : position;
        metrics.set(key, [...(metrics.get(key) || []), {align,markup}]);
      };
      // Preserve the existing stream-count format "2 flux" when names are on.
      const streamSettings = c.header_metric_settings?.streams;
      const streamLabel = String(streamSettings?.label || "").trim();
      const showStreamName = streamSettings?.show_name ?? c.header_show_names;
      add("streams", c.header_show_streams, streamLabel,
        streamLabel ? String(summary.total) : (showStreamName ? `${summary.total} flux` : String(summary.total)), summary.total);
      const bandwidthTitle = c.bitrate_scope === "local" ? "Débit local" :
        c.bitrate_scope === "remote" ? "Débit distant" : "Débit";
      add("bandwidth", c.header_show_bandwidth, bandwidthTitle, `${(summary.bandwidth/1000).toFixed(1)} Mb/s`, summary.bandwidth);
      add("direct", c.header_show_direct, "Direct", summary.direct, summary.direct);
      add("paused", c.header_show_paused, "Pause", summary.paused, summary.paused);
      add("video", c.header_show_video, "Vidéo", summary.video, summary.video);
      add("audio", c.header_show_audio, "Audio", summary.audio, summary.audio);
      add("both", c.header_show_both, "Vidéo + audio", summary.both, summary.both);
      add("transcodes_total", c.header_show_transcodes_total, "Transcodes", summary.transcodes, summary.transcodes);
      if (c.header_show_server_counts) {
        for (const [id,server] of summary.byServer) add("server_counts",true,server.name,server.count,server.count,server.type,null,
          `server:${id}`);
      }
      // Custom badges consume the entity's current state, unit and icon.
      for (const [index,row] of (c.header_entity_badges || []).entries()) {
        const id = String(row.entity || "");
        if (!/^[a-z_]+\.[a-z0-9_]+$/.test(id)) continue;
        const state = this._hass?.states?.[id];
        const name = String(row.label || state?.attributes?.friendly_name || id);
        const value = state?.state == null ? "Indisponible" : String(state.state);
        const unit = state?.attributes?.unit_of_measurement;
        const units = unit && !["unknown", "unavailable"].includes(value) ? ` ${unit}` : "";
        const domain = id.split(".")[0];
        const fallback = ({counter:"mdi:counter", sensor:"mdi:gauge", binary_sensor:"mdi:check-circle-outline",
          input_number:"mdi:numeric", number:"mdi:numeric", light:"mdi:lightbulb", switch:"mdi:toggle-switch"})[domain] || "mdi:information-outline";
        add(`entity:${row.id}`, true, name, `${value}${units}`, value, null, {...row,icon:state?.attributes?.icon || fallback},
          `entity:${index}:${row.id}:${id}`);
      }
      const title = c.show_title ? `<h3>${E(c.title || "Lectures en cours")}</h3>` : "";
      const order = normalizedOrder(c.header_badge_order,
        [...HEADER_FIELDS, ...(c.header_entity_badges || []).map(row => `entity:${row.id}`)]);
      const orderedMetrics = order.flatMap(key => metrics.get(key) || []);
      if (!title && !orderedMetrics.length) return "";
      const groups = {left:[],center:[],right:[]};
      for (const badge of orderedMetrics) groups[badge.align].push(badge.markup);
      const populated = ["left","center","right"].filter(position => groups[position].length);
      // A center group alone is already centered by flex. With neighbors,
      // correct its position once the browser has laid out the flex rows.
      const layout = populated.length > 1 && populated.includes("center") ? " with-center" : "";
      const badgeMarkup = orderedMetrics.length ?
        `<div class="head-metrics${layout}">${populated.map(position =>
          `<div class="head-group align-${position}">${groups[position].join("")}</div>`).join("")}</div>` : "";
      return `<header class="head${title ? "" : " no-title"}">${title}${badgeMarkup}</header>`;
    }
    // API samples may be slightly older than the local playback time. Keep a
    // monotonic client-side clock for ordinary SSE updates; only snap when the
    // *difference between two API samples* is evidence of a real seek.
    _now() { return performance.now(); }
    _positionAt(clock, now=this._now()) {
      if (!clock) return 0;
      const delta = !clock.stale && clock.state === "playing" ? Math.max(0, now - clock.at) : 0;
      return clock.duration > 0 ? Math.min(clock.duration, clock.progress + delta) : clock.progress + delta;
    }
    _syncPosition(stream, now=this._now(), stale=false) {
      const id = stream.id;
      const duration = Math.max(0, Number(stream.duration_ms) || 0);
      const source = Math.max(0, Math.min(duration || Infinity, Number(stream.progress_ms) || 0));
      const state = stream.state === "playing" ? "playing" : "paused";
      // Session IDs can be reused; do not preserve an old film's clock.
      const media = [stream.started_at || "", stream.media_id || stream.rating_key || stream.media_title || ""].join("|");
      const identity = playbackIdentity(stream);
      const old = this._positions.get(id);
      const music = isMusicTrack(stream) || old?.identity?.type === "track";
      const previous = old?.identity || {};
      const changed = old && (music ? musicPlaybackChanged(previous,identity) : old.media !== media);
      // Compare only the evidence in this sample. Then retain compatible
      // evidence independently of whether the time anchor must be replaced.
      if (old && music && !changed) {
        for (const key of Object.keys(identity)) identity[key] ||= previous[key];
      }
      if (!old || changed || (!stale && (old.stale ||
          (!music && old.duration && duration && Math.abs(old.duration-duration) > 10000)))) {
        const fresh = {progress:source, at:now, duration, state, media, identity, stale,
          lastRaw:source, lastRawAt:now, lastRendered:source};
        this._positions.set(id, fresh);
        return fresh;
      }
      if (stale) {
        // Freeze the number the viewer actually saw, not an extrapolation
        // since the last paint or a partial sample from an unconfirmed SSE.
        old.progress = old.lastRendered;
        old.stale = true;
        return old;
      }
      const predicted = this._positionAt(old, now);
      const sinceRaw = Math.max(0, now - old.lastRawAt);
      const sampleDelta = source - old.lastRaw;
      // Rewinds greater than 4 seconds or a jump > 8 seconds beyond the
      // elapsed time since the previous distinct source sample indicate seeks.
      // Ordinary delayed/stale samples never force a backward jump.
      const seek = sampleDelta < -4000 || sampleDelta > sinceRaw + 8000;
      let position = seek ? source : predicted;
      if (!seek && source !== old.lastRaw) {
        // Gentle drift correction: at most 200ms per new API sample, so a 2s
        // sample cadence can never create a visible 2s leap or rewind.
        const error = source - predicted;
        position += Math.max(-200, Math.min(200, error * 0.12));
      }
      if (!seek && state === "paused") {
        // Paused streams must not drift or be nudged by delayed progress packets;
        // a deliberate seek is the only reason to change a paused position.
        position = old.state === "playing" ? Math.max(predicted, old.lastRendered) :
          Math.max(old.progress, old.lastRendered);
      }
      if (!seek) position = Math.max(position, old.lastRendered);
      old.progress = duration > 0 ? Math.min(duration, position) : position;
      old.at = now;
      old.duration = duration;
      old.state = state;
      old.identity = identity;
      if (seek) old.lastRendered = old.progress;
      else if (music && duration > 0) old.lastRendered = Math.min(old.lastRendered,duration);
      if (source !== old.lastRaw) {
        old.lastRaw = source;
        old.lastRawAt = now;
      }
      return old;
    }
    _streamCard(entry,s) {
      const c = this._config;
      const music = isMusicTrack(s);
      const blurred = c.stream_surface === "blur";
      const poster = c.show_poster || blurred ? this._image(entry,s,"poster") : "";
      const avatar = c.show_avatar ? this._image(entry,s,"avatar") : "";
      const name = this._name(entry,s);
      const mediaMarkup = this._mediaMarkup(s);
      const stale = this._streamsStale(entry);
      const clock = this._syncPosition(s, undefined, stale);
      const displayPosition = Math.max(clock.lastRendered, this._positionAt(clock));
      const ratio = clock.duration > 0 ? 100 * Math.min(1, displayPosition / clock.duration) : 0;
      const timePair = playbackSeconds(displayPosition, clock.duration);
      const paused = s.state === "paused";
      const showTimes = music ? c.show_progress && usablePosition(s.progress_ms) : c.show_progress || c.show_end_time;
      const showBar = c.show_progress && (!music || (showTimes && clock.duration > 0));
      const elapsed = music && !clock.duration ? fmtTime(s.progress_ms) : formattedSeconds(timePair.elapsed);
      const pauseLabel = paused ? `<span class="time-paused">En pause</span>` : "";
      const endLabel = !music && c.show_end_time && clock.duration > 0 ?
        (stale ? `<span class="time-end">Non actualisé</span>` : clock.state === "playing" ?
          `<span class="time-end" data-id="${E(s.id)}">Fin à ${E(estimatedEnd(clock,displayPosition,Date.now()))}</span>` : "") : "";
      const rightTime = pauseLabel && endLabel ? `<span class="time-status">${pauseLabel}${endLabel}</span>` : pauseLabel || endLabel;
      const metaByKey = {};
      if (c.show_health && entry?.servers?.find(server => server.server_id === s.server_id)?.status === "down") metaByKey.health = (`<span class="chip warn">Serveur hors ligne</span>`);
      if (c.show_server) metaByKey.server = `<span>${E(s.server_name || s.server_type || "")}</span>`;
      if (c.show_device && (s.device || s.player)) metaByKey.device = `<span>${E(s.device || s.player)}</span>`;
      // The separate video/audio icons take the place of the old text badge.
      const bitrate = c.show_bitrate ? this._scopedBitrate(s) : null;
      Object.assign(metaByKey,renderTechnical(s,c,bitrate,this._techEnglish));
      const accent = SERVER_ACCENTS[String(s.server_type || "").toLowerCase()] || "var(--tr-accent)";
      const palette = this._palette(s.server_type);
      const sharedStyle = `--shared-accent:${palette.bg};--pill-bg:${palette.bg};--pill-text:${palette.text};--tr-stream-blur:${clamp(c.stream_blur,0,50,26)}px;--tr-stream-overlay:${clamp(c.stream_overlay,25,95,72)/100};--tr-edge-width:${clamp(c.stream_accent_width,2,8,4)}px`;
      const edgeMode = ["rounded","straight","none"].includes(c.stream_accent_style) ? c.stream_accent_style : "rounded";
      // Use the existing poster URL (no external backdrop requests).
      const backdropMarkup = blurred ? `<div class="stream-backdrop" aria-hidden="true">${poster ?
        `<img class="backdrop-image"${c.show_poster ? "" : ' data-kind="poster"'} src="${E(poster)}" alt="" decoding="async">` :
        '<div class="backdrop-empty"></div>'}</div>` : "";
      const indicators = c.show_transcode_icons ? `<div class="media-flags" aria-label="${music ? "État du flux audio" : "État du flux audio et vidéo"}">${(music ? ["audio"] : ["video","audio"]).map(kind => {
        const decision = kind === "video" ? s.video_decision : s.audio_decision;
        const state = codecState(decision);
        const tip = `${kind === "video" ? "Vidéo" : "Audio"} : ${state === "transcode" ? "Transcodage" : state === "direct" ? "Lecture directe" : "Inconnu"}`;
        const style = badgeStyle(c,"indicator");
        return style ? `<span role="img" aria-label="${E(tip)}" title="${E(tip)}">${indicatorBadge(style,kind,state)}</span>` :
          `<span class="stream-indicator ${state}" role="img" aria-label="${E(tip)}" title="${E(tip)}">${badgeIcon(kind)}</span>`;
      }).join("")}</div>` : "";
      const posterMarkup = c.show_poster ? `<div class="poster-wrap${music ? " music-cover" : ""}">${poster ? posterImage(poster,music) : posterFallback(music)}${paused ? `<span class="poster-paused" aria-label="Lecture en pause"><span class="pause-symbol" aria-hidden="true"></span></span>` : ""}</div>` : "";
      return `<article class="stream accent-${edgeMode}${blurred ? " surface-blur" : ""}" data-session="${E(s.id)}" style="--stream-accent:${accent};${sharedStyle}">
        ${backdropMarkup}
        ${posterMarkup}
        ${indicators}
        <div class="info">
          ${c.show_avatar ? `<div class="user">${avatar ? `<img class="avatar" data-kind="avatar" src="${E(avatar)}" alt="" loading="eager" decoding="async">` : `<span class="avatar fallback-avatar">${E(name.slice(0,1).toUpperCase())}</span>`}<span>${E(name)}</span></div>` : `<div class="user">${E(name)}</div>`}
          ${mediaMarkup}
          ${showBar ? `<div class="progress"><span class="fill" data-id="${E(s.id)}" style="width:${ratio.toFixed(2)}%"></span></div>` : ""}
          ${showTimes || paused ? `<div class="times">${showTimes ? `<span class="time-left"><span class="time-current" data-id="${E(s.id)}">${elapsed}</span>${c.show_remaining && showBar ? `<span class="time-separator">/</span><span class="time-remaining" data-id="${E(s.id)}">-${formattedSeconds(timePair.remaining)}</span>` : ""}</span>` : ""}${rightTime}</div>` : ""}
          ${metaMarkup(metaByKey,c.footer_field_order)}
        </div>
      </article>`;
    }
    _updateProgress() {
      if (!this.shadowRoot || !this.isConnected) return;
      // Capture one monotonic tick shared by the bar, elapsed, remaining and
      // end-time estimate. All visible seconds derive from the same integer.
      const now = this._now();
      const wallNow = Date.now();
      this.shadowRoot.querySelectorAll(".time-current[data-id]").forEach(currentNode => {
        const id = currentNode.dataset.id;
        const item = this._positions.get(id);
        if (!item || !item.duration) return;
        const current = Math.max(item.lastRendered, this._positionAt(item,now));
        item.lastRendered = Math.min(item.duration, current);
        const pair = playbackSeconds(item.lastRendered,item.duration);
        const selectorId = CSS.escape(id);
        const fillNode = this.shadowRoot.querySelector(`.fill[data-id="${selectorId}"]`);
        if (fillNode) fillNode.style.width = `${(100*item.lastRendered/item.duration).toFixed(2)}%`;
        const left = formattedSeconds(pair.elapsed);
        if (currentNode.textContent !== left) currentNode.textContent = left;
        const remainingNode = this.shadowRoot.querySelector(`.time-remaining[data-id="${selectorId}"]`);
        if (remainingNode) {
          const right = `-${formattedSeconds(pair.remaining)}`;
          if (remainingNode.textContent !== right) remainingNode.textContent = right;
        }
        const endNode = this.shadowRoot.querySelector(`.time-end[data-id="${selectorId}"]`);
        if (endNode) {
          const end = estimatedEnd(item,item.lastRendered,wallNow);
          const label = end ? `Fin à ${end}` : "";
          if (endNode.textContent !== label) endNode.textContent = label;
        }
      });
    }
    _stopCarouselAnimation() {
      if (this._carouselFrame !== null) cancelAnimationFrame(this._carouselFrame);
      this._carouselFrame = null;
      this._carouselAnimating = false;
      for (const animation of this._carouselEffects) animation.cancel();
      this._carouselEffects.clear();
      const el = this.shadowRoot?.querySelector(".streams.carousel");
      if (el) el.style.scrollSnapType = "";
    }
    _carouselVisibleCount(el, cards) {
      // Container queries may force a single stream on small dashboard cards.
      // Use the actual rendered size instead of blindly trusting the editor value.
      const configured = clamp(this._config.carousel_visible, 1, 4, 1);
      const first = cards?.[0];
      const width = first?.getBoundingClientRect?.().width;
      if (!el?.clientWidth || !Number.isFinite(width) || width <= 0) return configured;
      const gap = 10;
      return clamp(Math.floor((el.clientWidth + gap + 1) / (width + gap)), 1, 4, 1);
    }
    _carouselMaxIndex(count, el, cards) {
      const visible = this._carouselVisibleCount(el, cards);
      return Math.max(0, count - visible);
    }
    _goToCarouselIndex(el, cards, index) {
      const first = cards[0];
      const target = cards[index];
      if (!first || !target) return;
      const left = target.offsetLeft - first.offsetLeft;
      this._stopCarouselAnimation();
      const duration = clamp(this._config.carousel_transition_speed, 100, 3000, 600);
      const chosen = this._config.carousel_transition;
      const effect = TRANSITION_EFFECTS.includes(chosen) ? chosen : "slide";
      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (effect !== "slide" || reducedMotion) {
        // Different effects switch pages directly, then animate the incoming cards.
        // This also works with multiple visible streams (unlike stacked slides).
        el.scrollLeft = left;
        if (!reducedMotion && effect !== "none") {
          const frames = {
            fade: [{opacity: 0}, {opacity: 1}],
            zoom: [{opacity: 0.3, transform: "scale(.86)"}, {opacity: 1, transform: "scale(1)"}],
            flip: [{opacity: 0.4, transform: "perspective(900px) rotateY(-75deg)"}, {opacity: 1, transform: "perspective(900px) rotateY(0deg)"}],
          }[effect];
          if (frames) {
            cards.slice(index, index + this._carouselVisibleCount(el, cards)).forEach(card => {
              const animation = card.animate?.(frames, {duration, easing: "ease-in-out"});
              if (!animation) return;
              this._carouselEffects.add(animation);
              const release = () => this._carouselEffects.delete(animation);
              animation.addEventListener("finish", release, {once:true});
              animation.addEventListener("cancel", release, {once:true});
            });
          }
        }
        return;
      }
      if (Math.abs(el.scrollLeft - left) < 1) return;
      const from = el.scrollLeft;
      const start = performance.now();
      el.style.scrollSnapType = "none";
      this._carouselAnimating = true;
      const step = (now) => {
        if (!this.isConnected) { this._stopCarouselAnimation(); return; }
        const progress = Math.min(1, Math.max(0, (now - start) / duration));
        const eased = progress < 0.5 ? 4 * progress ** 3 : 1 - ((-2 * progress + 2) ** 3) / 2;
        el.scrollLeft = from + (left - from) * eased;
        if (progress < 1) this._carouselFrame = requestAnimationFrame(step);
        else {
          el.scrollLeft = left;
          this._carouselFrame = null;
          this._carouselAnimating = false;
          el.style.scrollSnapType = "";
        }
      };
      this._carouselFrame = requestAnimationFrame(step);
    }
    _enableMouseDrag(el, cards) {
      if (!this._config.carousel_mouse_drag || !el) return;
      let startX = 0, scrollAtStart = 0, dragging = false;
      el.addEventListener("pointerdown", (event) => {
        if (event.pointerType !== "mouse" || event.button !== 0 || !cards.length) return;
        startX = event.clientX;
        scrollAtStart = el.scrollLeft;
        dragging = true;
        this._stopCarouselAnimation();
        el.classList.add("is-dragging");
        el.setPointerCapture?.(event.pointerId);
      });
      el.addEventListener("pointermove", (event) => {
        if (!dragging) return;
        const delta = event.clientX - startX;
        el.scrollLeft = scrollAtStart - delta;
        if (Math.abs(delta) > 5) event.preventDefault();
      });
      const end = (event) => {
        if (!dragging) return;
        dragging = false;
        el.classList.remove("is-dragging");
        if (el.hasPointerCapture?.(event.pointerId)) el.releasePointerCapture(event.pointerId);
        const first = cards[0];
        if (!first) return;
        const visibleMax = this._carouselMaxIndex(cards.length, el, cards);
        const nearest = cards.reduce((best, card, index) => {
          if (index > visibleMax) return best;
          const distance = Math.abs(el.scrollLeft - (card.offsetLeft - first.offsetLeft));
          return distance < best.distance ? {index, distance} : best;
        }, {index:0, distance:Infinity}).index;
        this._carouselIndex = nearest;
        this._goToCarouselIndex(el, cards, nearest);
        this._armCarouselAutoplay(true);
      };
      el.addEventListener("pointerup", end);
      el.addEventListener("pointercancel", end);
    }
    _scroll(direction, fromAutoplay=false) {
      // Never cut an animation short if the configured interval fires while a
      // previous transition is still running.
      if (fromAutoplay && this._carouselAnimating) return;
      const el = this.shadowRoot.querySelector(".streams.carousel");
      if (!el) return;
      const cards = [...el.querySelectorAll(".stream")];
      const max = this._carouselMaxIndex(cards.length, el, cards);
      if (max < 1) return;
      const next = this._carouselIndex + (direction > 0 ? 1 : -1);
      this._carouselIndex = next > max ? 0 : next < 0 ? max : next;
      this._goToCarouselIndex(el, cards, this._carouselIndex);
      if (!fromAutoplay) this._armCarouselAutoplay(true);
    }

    _liveSnapshot(stream, entry) {
      const {progress_ms, ...rest} = stream;
      return JSON.stringify({rest,musicTime:musicTimeShape(stream),
          health:entry?.servers?.find(x => x.server_id === stream.server_id)?.status,
         showBitrate:this._config.show_bitrate && this._scopedBitrate(stream) !== null,
         stale:this._streamsStale(entry), technicalEnglish:(isMusicTrack(stream) || !legacyTechnical(this._config)) && this._techEnglish});
    }
    _refreshHeader(streams) {
      const header = this._header(streams);
      if (header === this._headerMarkup) return;
      const oldHeader = this.shadowRoot.querySelector(".head");
      let layoutChanged = true;
      if (oldHeader && header) {
        const template = document.createElement("template");
        template.innerHTML = header;
        layoutChanged = this._patchHeader(oldHeader, template.content.firstElementChild);
      } else if (oldHeader && !header) oldHeader.remove();
      else if (header) {
        const status = this.shadowRoot.querySelector(".availability-status");
        if (status) status.insertAdjacentHTML("afterend", header);
        else this.shadowRoot.querySelector(".root")?.insertAdjacentHTML("afterbegin", header);
      }
      this._headerMarkup = header;
      if (layoutChanged) this._observeHeaderLayout();
    }
    _patchHeader(current, next) {
      const title = current.querySelector("h3"), nextTitle = next.querySelector("h3");
      current.className = next.className;
      if (!nextTitle) title?.remove();
      else if (!title) current.prepend(nextTitle);
      else if (title.textContent !== nextTitle.textContent) title.textContent = nextTitle.textContent;

      const metrics = current.querySelector(".head-metrics"), nextMetrics = next.querySelector(".head-metrics");
      if (!nextMetrics || !metrics) {
        metrics?.remove();
        if (nextMetrics) current.append(nextMetrics);
        return metrics !== nextMetrics;
      }
      const before = [...metrics.children], after = [...nextMetrics.children];
      const stillUsed = new Set(after.map(group => group.className));
      const existing = new Map(before.map(group => [group.className,group]));
      before.filter(group => !stillUsed.has(group.className)).forEach(group => group.remove());
      let sibling = metrics.firstElementChild;
      for (const nextGroup of after) {
        const group = existing.get(nextGroup.className);
        if (!group) metrics.insertBefore(nextGroup,sibling);
        else {
          this._patchBadgeGroup(group,nextGroup);
          sibling = group.nextElementSibling;
        }
      }
      if (before.map(group => group.className).join() === after.map(group => group.className).join()) return false;
      metrics.className = nextMetrics.className;
      const center = metrics.querySelector(".align-center");
      if (center) center.style.translate = "";
      return true;
    }
    _patchBadgeGroup(group, nextGroup) {
      const key = node => node.dataset.badge;
      const next = [...nextGroup.children];
      const keys = new Set(next.map(key));
      const existing = new Map();
      for (const node of [...group.children]) {
        if (keys.has(key(node))) existing.set(key(node),node);
        else node.remove();
      }
      let sibling = group.firstElementChild;
      for (const fresh of next) {
        const badge = existing.get(key(fresh));
        if (!badge) {
          group.insertBefore(fresh,sibling);
          continue;
        }
        if (badge.className !== fresh.className) badge.className = fresh.className;
        if (badge.style.cssText !== fresh.style.cssText) badge.style.cssText = fresh.style.cssText;
        if (badge.title !== fresh.title) badge.title = fresh.title;
        if (badge.innerHTML !== fresh.innerHTML) badge.innerHTML = fresh.innerHTML;
        if (badge !== sibling) {
          // Server counts can be reordered when sessions change. A plain DOM
          // reinsert restarts CSS animation on engines without moveBefore.
          if (typeof group.moveBefore === "function") group.moveBefore(badge,sibling);
          else {
            const phase = badge.getAnimations?.()[0]?.currentTime;
            group.insertBefore(badge,sibling);
            const pulse = badge.getAnimations?.()[0];
            if (pulse && phase != null) pulse.currentTime = phase;
          }
        }
        sibling = badge.nextElementSibling;
      }
    }
    _stopHeaderLayout() {
      this._headerResize?.disconnect();
      this._headerResize = null;
      if (this._headerFrame !== null) cancelAnimationFrame(this._headerFrame);
      this._headerFrame = null;
    }
    _observeHeaderLayout() {
      this._stopHeaderLayout();
      if (!this.isConnected || typeof ResizeObserver !== "function") return;
      const metrics = this.shadowRoot.querySelector(".head-metrics.with-center");
      if (!metrics) return;
      const center = metrics.querySelector(".align-center");
      const left = metrics.querySelector(".align-left");
      const right = metrics.querySelector(".align-right");
      const update = () => {
        const row = metrics.getBoundingClientRect(), box = center.getBoundingClientRect();
        const style = getComputedStyle(metrics);
        const gap = parseFloat(style.columnGap);
        const start = left?.getBoundingClientRect(), end = right?.getBoundingClientRect();
        // If neither side fits alongside the center, keep the sides together
        // when possible instead of using three rows. This depends only on
        // intrinsic widths, so changing the order cannot change the decision.
        const fits = (a,b) => a.width + b.width + gap <= row.width + 0.01;
        const centerLast = !!(start && end && fits(start,end) && !fits(start,box) && !fits(end,box));
        if (this._headerFrame !== null) cancelAnimationFrame(this._headerFrame);
        this._headerFrame = null;
        if (metrics.classList.contains("center-last") !== centerLast) {
          // Repacking may change the observed height; don't do it during
          // observer delivery. The new row order only needs flex alignment.
          this._headerFrame = requestAnimationFrame(() => {
            this._headerFrame = null;
            metrics.classList.toggle("center-last", centerLast);
            center.style.translate = "";
            update(); // Position may change even if all observed sizes are unchanged.
          });
          return;
        }
        const onRow = rect => rect && rect.top < box.bottom && rect.bottom > box.top ? rect : null;
        const [l,r] = (style.direction === "rtl" ? [end,start] : [start,end]).map(onRow);
        const min = l ? l.right + gap : row.left;
        const max = (r ? r.left - gap : row.right) - box.width;
        const ideal = row.left + (row.width - box.width) / 2;
        const previous = parseFloat(center.style.translate) || 0;
        // Translation leaves flex sizing and wrapping alone, so it cannot
        // retrigger the observer. Clamp only against neighbors on this row.
        const delta = Math.max(min, Math.min(ideal, max)) - box.left;
        if (Math.abs(delta) > 0.01) center.style.translate = `${previous + delta}px`;
      };
      this._headerResize = new ResizeObserver(update);
      for (const node of [metrics, center, left, right]) if (node) this._headerResize.observe(node);
    }
    _updateCarouselLive(entry, streams) {
      const carousel = this.shadowRoot.querySelector(".streams.carousel");
      if (!carousel) return;
      // Keep the carousel element and its scroll animation untouched for routine
      // SSE updates (state, bitrate, codec, server health, posters, etc.).
      this._refreshHeader(streams);
      const cards = [...carousel.querySelectorAll(".stream")];
      for (let index=0; index<streams.length; index++) {
        const stream = streams[index];
        const signature = this._liveSnapshot(stream,entry);
        if (this._liveFingerprints.get(stream.id) === signature) continue;
        const card = cards[index];
        if (!card || card.dataset.session !== String(stream.id)) continue;
        const template = document.createElement("template");
        template.innerHTML = this._streamCard(entry,stream);
        const fresh = template.content?.firstElementChild;
        if (fresh) {
          card.innerHTML = fresh.innerHTML;
          card.style.cssText = fresh.style.cssText;
          this._liveFingerprints.set(stream.id,signature);
        }
      }
    }

    render() {
      let entry = this._entryData();
      const c = this._config;
      if (!this.shadowRoot) return;
      const stale = this._streamsStale(entry);
      const entryId = entry?.id ?? null;
      if (this._entryId !== entryId) {
        this._resetStreamState();
        this._entryId = entryId;
        this._renderFingerprint = null;
      }
      // An unconfirmed reconnect can deliver deltas, not a complete list.
      // Keep the last known panels until a reliable snapshot can replace them.
      this._staleStreams = stale ? this._staleStreams ?? [...(entry.streams || [])] : null;
      entry = this._displayEntry(entry);
      const streams = this._streams(entry);
      this._pruneArtwork(entry, streams);
      // Keep a stable carousel shell while live SSE properties change. The
      // original full DOM rebuild used to teleport the slider without any
      // transition whenever pause/bitrate/health/codec updates arrived.
      const fingerprint = JSON.stringify({
        config: c,
        streams: c.mode === "carousel" ? streams.map(s => s.id) : streams.map(stream => {
          const {progress_ms, ...rest} = stream;
          return isMusicTrack(stream) ? [rest,musicTimeShape(stream)] : rest;
        }),
        stats: c.mode === "carousel" ? undefined : entry?.stats,
        servers: c.mode === "carousel" ? undefined : entry?.servers,
        // Option-only WS snapshots can change the scoped bitrate without changing
        // the streams. In carousel mode, invalidate only the affected panels.
        bitrateIncluded: c.mode !== "carousel" && (c.show_bitrate || (c.show_header && c.header_show_bandwidth)) ?
          streams.map(s => this._scopedBitrate(s) !== null) : undefined,
        aliases: entry?.aliases,
        avatars: entry?.avatars,
        stale: c.mode === "carousel" && streams.length ? undefined : stale,
        technicalEnglish:c.mode !== "carousel" && (!legacyTechnical(c) || streams.some(isMusicTrack)) && this._techEnglish,
      });
      // Refresh each stream's clock even if the rest of the card is unchanged.
      // Crucially, do NOT reset its anchor on every incoming SSE progress event.
      const now = this._now();
      // Keep a previously displayed session's clock even while filtered out
      // (in particular during a hidden pause), but drop it on actual stop.
      const active = new Map((entry?.streams || []).map(stream => [stream.id,stream]));
      const visibleIds = new Set(streams.map(stream => stream.id));
      for (const id of this._positions.keys()) {
        if (!active.has(id)) this._positions.delete(id);
        else if (!visibleIds.has(id)) this._syncPosition(active.get(id), now, stale);
      }
      for (const stream of streams) this._syncPosition(stream, now, stale);
      this._setTimers(streams, stale);
      if (fingerprint === this._renderFingerprint && this.shadowRoot.querySelector("ha-card")) {
        if (c.mode === "carousel") this._updateCarouselLive(entry, streams);
        this._refreshAvailability(entry, stale);
        this._updateProgress();
        return;
      }
      this._renderFingerprint = fingerprint;
      const carousel = this.shadowRoot.querySelector(".streams.carousel");
      const oldScroll = carousel?.scrollLeft || 0;
      const previousAnchor = carousel?.querySelectorAll(".stream")?.[this._carouselIndex]?.dataset?.session;
      this._stopCarouselAnimation();
      if (!stale && c.empty_mode === "hide" && !streams.length) {
        this.shadowRoot.innerHTML = `<style>${style}</style>`;
        this._headerMarkup = "";
        this._liveFingerprints.clear();
        this._observeHeaderLayout();
        this.style.display="none";
        return;
      }
      this.style.display="";
      this._liveFingerprints = new Map(c.mode === "carousel" ? streams.map(s => [s.id, this._liveSnapshot(s,entry)]) : []);
      const visible = clamp(c.carousel_visible, 1, 4, 1);
      const posterScale = clamp(c.poster_size, 50, 200, 100) / 100;
      const posterVars = `--tr-poster-width:${Math.round(73 * posterScale)}px;--tr-poster-height:${Math.round(109 * posterScale)}px;--tr-compact-poster-width:${Math.round(48 * posterScale)}px;--tr-compact-poster-height:${Math.round(72 * posterScale)}px`;
      const items = streams.map(s => this._streamCard(entry,s)).join("");
      // Always conceal the native scrollbar; navigation remains via buttons,
      // touch swipe, optional mouse drag and keyboard arrow keys.
      const classes = `streams ${E(c.mode)}`;
      const emptyText = String(c.empty_message ?? "Aucune lecture en cours");
      const body = !streams.length && (stale || c.empty_mode === "header_only") ? "" :
        `<div class="${classes}" ${c.mode === "carousel" ? `tabindex="0" role="region" aria-label="Lectures en carrousel"` : ""} style="--carousel-visible:${visible}">${items || `<div class="empty-message">${E(emptyText)}</div>`}</div>`;
      const nav = c.mode === "carousel" && c.carousel_show_arrows && streams.length > 1 ? `<div class="carousel-nav"><button class="nav" data-step="-1" aria-label="Précédent">❮</button><span>${streams.length} lectures</span><button class="nav" data-step="1" aria-label="Suivant">❯</button></div>` : "";
      const shell = this.shadowRoot.querySelector("ha-card");
      const root = shell?.querySelector?.(".root");
      const shellStyle = `--tr-font-size:${clamp(c.font_size,10,28,14)}px;${posterVars}`;
      const rootClasses = `root ${c.compact?"compact":""} ${c.stream_surface === "transparent" ? "flat-streams" : ""}${!body && !stale ? " header-only" : ""}`;
      if (root) {
        // The body can still be rebuilt independently of the header. Keeping
        // the latter attached preserves CSS animation phases across snapshots.
        if (shell.getAttribute("style") !== shellStyle) shell.setAttribute("style",shellStyle);
        if (root.className !== rootClasses) root.className = rootClasses;
        this._refreshHeader(streams);
        root.querySelector(".streams")?.remove();
        root.querySelector(".carousel-nav")?.remove();
        root.insertAdjacentHTML("beforeend",body + nav);
      } else {
        this._headerMarkup = this._header(streams);
        const status = this._availabilityText(entry,stale);
        this.shadowRoot.innerHTML = `<style>${style}${technicalStyle}</style><ha-card style="${shellStyle}"><div class="${rootClasses}"${stale ? " data-stale" : ""}><div class="availability-status" role="status">${E(status)}</div>${this._headerMarkup}${body}${nav}</div></ha-card>`;
        this._observeHeaderLayout();
      }
      this._refreshAvailability(entry, stale);
      const newCarousel = this.shadowRoot.querySelector(".streams.carousel");
      if (newCarousel) {
        const cards = [...newCarousel.querySelectorAll(".stream")];
        if (previousAnchor) {
          const anchored = streams.findIndex(s => s.id === previousAnchor);
          if (anchored >= 0) this._carouselIndex = anchored;
        }
        this._carouselIndex = Math.min(this._carouselIndex, this._carouselMaxIndex(cards.length, newCarousel, cards));
        if (cards.length) {
          newCarousel.scrollLeft = cards[this._carouselIndex].offsetLeft - cards[0].offsetLeft;
        } else newCarousel.scrollLeft = oldScroll;
        this._enableMouseDrag(newCarousel, cards);
        newCarousel.addEventListener("keydown", (event) => {
          if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
            event.preventDefault();
            this._scroll(event.key === "ArrowRight" ? 1 : -1);
          }
        });
        // A touch swipe is manual navigation too: give the user the entire
        // interval before automatically advancing again.
        newCarousel.addEventListener("touchend", () => this._armCarouselAutoplay(true), {passive:true});
        newCarousel.addEventListener("scroll", () => {
          if (this._carouselAnimating || !cards.length) return;
          const step = cards.length > 1 ? cards[1].offsetLeft - cards[0].offsetLeft : 0;
          if (step > 0) this._carouselIndex = Math.min(this._carouselMaxIndex(cards.length, newCarousel, cards), Math.max(0, Math.round(newCarousel.scrollLeft / step)));
        }, {passive:true});
      } else this._carouselIndex = 0;
      this.shadowRoot.querySelectorAll("button[data-step]").forEach(btn => btn.addEventListener("click", () => this._scroll(Number(btn.dataset.step))));
      this._updateProgress();
    }

  }
  class TracearrStreamsCard extends BaseTracearrCard { get _individual() { return false; } }
  class TracearrStreamCard extends BaseTracearrCard { get _individual() { return true; } }

  /*
   * Settings icon — https://lucide.dev/icons/settings
   * ISC License
   * Copyright (c) 2026 Lucide Icons and Contributors
   *
   * Permission to use, copy, modify, and/or distribute this software for any
   * purpose with or without fee is hereby granted, provided that the above
   * copyright notice and this permission notice appear in all copies.
   *
   * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
   * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
   * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
   * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
   * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
   * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
   * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
   */
  const settingsIcon = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.671 4.136a2.34 2.34 0 0 1 4.659 0 2.34 2.34 0 0 0 3.319 1.915 2.34 2.34 0 0 1 2.33 4.033 2.34 2.34 0 0 0 0 3.831 2.34 2.34 0 0 1-2.33 4.033 2.34 2.34 0 0 0-3.319 1.915 2.34 2.34 0 0 1-4.659 0 2.34 2.34 0 0 0-3.32-1.915 2.34 2.34 0 0 1-2.33-4.033 2.34 2.34 0 0 0 0-3.831A2.34 2.34 0 0 1 6.35 6.051a2.34 2.34 0 0 0 3.319-1.915"/><circle cx="12" cy="12" r="3"/></svg>`;

  const editorStyle = `
    :host { display:block; font:inherit; container-type:inline-size; }
    .editor,.editor-panel { display:grid; gap:10px; min-width:0; overflow-wrap:anywhere; }
    .editor { padding:8px 0; color:var(--primary-text-color); --action-size:34px; --layout-size:36px; }
    .editor h2,.editor h3,.editor p { margin:0; }
    .editor h2 { font-size:1.35em; } .editor h3 { font-size:1em; }
    .editor button { font:inherit; color:inherit; background:var(--secondary-background-color,transparent);
      border:1px solid var(--divider-color,#8885); border-radius:8px; cursor:pointer; min-height:38px; }
    .editor button:disabled,.editor button[aria-disabled=true] { opacity:.55; cursor:default; }
    .editor :focus-visible { outline:2px solid var(--accent-color,#0097a7); outline-offset:2px; }
    .editor fieldset { min-inline-size:0; border:0; padding:0; margin:0; } .editor legend { font-weight:600; }
    .editor-menu,.style-options,.layout-options { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
    .editor-menu button,.style-options button { text-align:start; padding:8px; min-width:0; }
    .editor-menu small { display:block; }
    .editor-back { justify-self:start; padding:4px 12px; }
    .layout-choice { display:flex; align-items:stretch; gap:6px; min-width:0; }
    .layout-option { flex:1; min-width:0; min-height:var(--layout-size); box-sizing:border-box;
      border:1px solid var(--divider-color,#8885); border-radius:8px; padding:3px 6px; }
    .layout-option input { margin:0; }
    .layout-option:has(:checked),.mode-option:has(:checked),.style-options [aria-pressed=true],.editor [data-tab][aria-pressed=true] {
      border-color:var(--accent-color,#0097a7); background:color-mix(in srgb,var(--accent-color,#0097a7) 12%,transparent); }
    .layout-art { display:grid; width:20px; color:var(--accent-color,#0097a7); gap:2px; text-align:center; flex:none; }
    .layout-art i { border:1px solid currentColor; border-radius:2px; height:4px; }
    .layout-art.carousel i { height:8px; } .layout-art b { line-height:8px; }
    .editor button.icon-action { box-sizing:border-box; display:grid; place-items:center; flex:none; padding:0;
      inline-size:var(--action-size); block-size:var(--action-size); min-inline-size:0; min-block-size:0; border-radius:7px; }
    .editor button.layout-gear { --action-size:var(--layout-size); align-self:center; }
    .icon-action svg { display:block; width:17px; height:17px; fill:none; stroke:currentColor; stroke-width:1.5; }
    .icon-action.gear svg { width:var(--gear-size,20px); height:var(--gear-size,20px);
      stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }
    .icon-action[aria-expanded=true],.icon-action:not(:disabled):not([aria-disabled=true]):hover {
      background:color-mix(in srgb,var(--accent-color,#0097a7) 15%,var(--card-background-color,transparent));
      border-color:var(--accent-color,#0097a7); }
    .editor-tabs,.samples { display:flex; flex-wrap:wrap; gap:6px; }
    .editor-tabs button { flex:1 1 auto; padding:4px 8px; }
    .mode-option { display:flex; align-items:flex-start; gap:8px; border:1px solid var(--divider-color,#8885); border-radius:8px; padding:7px; }
    .mode-option>span { display:grid; gap:4px; min-width:0; }
    .samples { align-items:center; } .samples .technical { flex:0 1 auto; }
    .editor-pill { display:inline-block; border-radius:20px; padding:4px 9px; background:var(--pill-bg); color:var(--pill-text); }
    .editor-note { border-inline-start:3px solid var(--accent-color,#0097a7); padding-inline-start:8px; }
    @container (max-width:420px) { .layout-options { grid-template-columns:minmax(0,1fr); } }
    @container (max-width:340px) { .editor-menu,.layout-options,.style-options,.columns { grid-template-columns:minmax(0,1fr)!important; } }
    @media (any-pointer:coarse), (max-width:600px) {
      .editor { --action-size:44px; --layout-size:44px; --gear-size:22px; }
    }
    @container (max-width:380px) {
      .editor { --action-size:44px; --layout-size:44px; }
    }
    details { border:1px solid var(--divider-color,#8885); border-radius:10px; overflow:hidden; }
    summary { cursor:pointer; padding:12px; font-size:14px; font-weight:700; background:var(--secondary-background-color,transparent); }
    details[open] summary { border-bottom:1px solid var(--divider-color,#8885); }
    .section-body { padding:12px; display:grid; gap:11px; }
    label { display:grid; gap:5px; font-size:13px; color:var(--primary-text-color); }
    select,input[type=text],input[type=number],textarea { padding:9px; font:inherit; width:100%; min-width:0; box-sizing:border-box;
      color:var(--primary-text-color); background:var(--card-background-color); border:1px solid var(--divider-color,#777); border-radius:7px; }
    .color-row { display:grid; grid-template-columns:var(--action-size) minmax(0,1fr); align-items:center; gap:8px; }
    .color-field { display:grid; gap:5px; font-size:13px; }
    .color-swatch { position:relative; display:block; box-sizing:border-box; inline-size:100%; aspect-ratio:1;
      border:1px solid var(--divider-color,#888); border-radius:7px; background:var(--swatch);
      box-shadow:inset 0 0 0 1px #fff6, inset 0 0 0 2px #0004; }
    .color-swatch:has(:focus-visible) { outline:2px solid var(--accent-color,#0097a7); outline-offset:2px; }
    .color-swatch input { position:absolute; inset:0; width:100%; height:100%; margin:0; opacity:0; cursor:pointer; }
    .check { display:flex; align-items:center; gap:8px; } .check input { accent-color:var(--accent-color); flex-shrink:0; }
    .columns { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:9px; }
    textarea { min-height:64px; resize:vertical; } small { font-size:11px; color:var(--secondary-text-color); }
    .group-label { font-weight:700; font-size:13px; padding-top:5px; }
    .order-list { display:grid; gap:3px; }
    .order-row { display:flex; align-items:center; gap:5px;
      border:1px solid var(--divider-color,#7775); border-radius:7px; padding:2px 4px 2px 5px; font-size:13px; }
    .order-row>label,.order-row>.row-label { flex:1; min-width:0; }
    .order-row .check { gap:5px; min-block-size:var(--action-size); }
    .order-row .check input { margin:0 2px; }
    .order-row.drag-over { outline:2px dashed var(--accent-color,#0097a7); }
    .order-grip { cursor:grab; padding:3px; }
    .move-controls { display:flex; gap:4px; flex:none; align-items:center; }
    section.editor-panel + section.editor-panel { border-block-start:1px solid var(--divider-color,#8885); padding-block-start:12px; margin-block-start:3px; }
    .badge-row { display:grid; gap:8px; padding:10px; }
    details.subpanel { background:var(--card-background-color); border-radius:8px; }
    details.subpanel summary { padding:10px; font-weight:600; font-size:13px;
      background:transparent; }
    details.subpanel .section-body { gap:9px; }
    .group-label { margin-top:3px; }
    .badge-row ha-entity-picker { display:block; width:100%; }
    .badge-row ha-entity-picker:not(:defined) { display:none; }
    .badge-row ha-entity-picker:defined + input { display:none; }
    .tech-preview,.music-field-preview { min-width:0; padding:10px; border-radius:7px;
      background:var(--secondary-background-color,transparent); font-size:.86em; }
    .tech-preview .meta { display:flex; flex-wrap:wrap; align-items:center; gap:5px; }
    .tech-preview .chip { padding:3px 7px; border-radius:7px; background:var(--pill-bg); color:var(--pill-text); font-weight:600; }
    .music-field-preview .title { font-weight:700; }
    .music-field-preview .subtitle { margin-top:4px; font-size:.9em; overflow-wrap:anywhere; }
    .music-field-preview .music-artist { font-weight:600; }
    .music-field-preview .music-album { opacity:.85; }
    .range-row { display:flex; gap:12px; align-items:center; }
    .range-row input[type=range] { flex:1; min-width:0; accent-color:var(--accent-color); }
    .range-row output { min-width:50px; text-align:right; font-variant-numeric:tabular-nums; }
  `;
  class TracearrCardEditor extends HTMLElement {
    constructor() {
      super(); this.attachShadow({mode:"open"}); this._config=normalizeConfig({});
      this._raw={}; this._payload={entries:[]}; this._page="home";
      this._metadata="movie"; this._details="video"; this._styleFamily="technical";
      this._openSubdetails=new Set(); this._orders=new Map();
    }
    setConfig(config) {
      if (this._hasConfig && (config===this._raw || JSON.stringify(config)===JSON.stringify(this._raw))) return;
      this._hasConfig=true;
      this._captureOpenSections();
      if (this._raw.type !== config.type) this._page="home";
      this._raw={...config};
      this._config=normalizeConfig(this._raw);
      this._redraw();
    }
    _t(fr,en) { return techEnglish(this._hass) ? en : fr; }
    _redraw(focus=this._focusSelector(), preserveDraft=false) {
      const active=this.shadowRoot.activeElement;
      const draft=preserveDraft&&["text","textarea","number"].includes(active?.type)&&active.value!==active.defaultValue ?
        {value:active.value,start:active.selectionStart,end:active.selectionEnd,direction:active.selectionDirection}:null;
      // Removing a focused input can dispatch change synchronously. That is
      // not a user commit, particularly when hass or an async GET redraws.
      this._rendering=true;
      try { this.render(); } finally { this._rendering=false; }
      for (const selector of [focus].flat()) {
        const target=selector && this.shadowRoot.querySelector(selector);
        if (!target) continue;
        if (draft) {
          target.value=draft.value;
          // A programmatically restored input does not generate a native
          // change on blur unless the user types again after the redraw.
          let changed=false;
          target.addEventListener("change",()=>{changed=true;},{once:true});
          target.addEventListener("blur",()=>{
            if (!this._rendering && !changed && target.value!==target.defaultValue)
              target.dispatchEvent(new Event("change",{bubbles:true}));
          },{once:true});
        }
        target.focus();
        if (draft?.start!=null) target.setSelectionRange(draft.start,draft.end,draft.direction);
        break;
      }
    }
    _focusSelector() {
      const el=this.shadowRoot.activeElement;
      if (!el) return "";
      const attrs=[...el.attributes].filter(a=>a.name.startsWith("data-")&&
        !(a.name==="data-map-index"&&el.hasAttribute("data-map-key")));
      return attrs.length ? el.localName+attrs.map(a=>`[${a.name}="${CSS.escape(a.value)}"]`).join("")+
        (el.type==="radio" ? `[value="${CSS.escape(el.value)}"]` : "") : el.id ? `#${CSS.escape(el.id)}` : "";
    }
    _edit(patch,focus,redraw=true) {
      if (this._rendering) return;
      this._captureOpenSections();
      this._raw={...this._raw,...patch};
      this._config=normalizeConfig(this._raw);
      if (redraw) this._redraw(focus);
      this._emit();
    }
    set hass(hass) {
      const languageChanged = techEnglish(hass) !== techEnglish(this._hass);
      this._hass=hass;
      syncTechTheme(this,hass);
      if (languageChanged) { this._captureOpenSections(); this._redraw(undefined,true); }
      this.shadowRoot?.querySelectorAll("ha-entity-picker[data-badge-index]").forEach(p => { p.hass = hass; });
      const connection=hass?.connection;
      if (this._connection !== connection) {
        this._connection=connection;
        connection?.sendMessagePromise({type:"tracearr_ha/get"}).then(r=>{
          if (this._connection!==connection) return;
          this._payload=r;this._captureOpenSections();this._redraw(undefined,true);
        }).catch(()=>{});
      }
    }
    _captureOpenSections() {
      const subdetails=this.shadowRoot.querySelectorAll("details[data-subdetail]");
      for (const d of subdetails) this._openSubdetails[d.open?"add":"delete"](d.dataset.subdetail);
    }
    _subgroup(key,title,contents) {
      return `<details class="subpanel" data-subdetail="${E(key)}" ${this._openSubdetails.has(key)?"open":""}><summary>${E(title)}</summary><div class="section-body">${contents}</div></details>`;
    }
    _option(value,text) { return `<option value="${E(value)}">${E(text)}</option>`; }
    _select(name,label,options) {
      return `<label>${E(label)}<select data-field="${E(name)}">${options.map(([v,l])=>this._option(v,l)).join("")}</select></label>`;
    }
    _toggle(name,label) {
      return `<label class="check"><input type="checkbox" data-field="${E(name)}" ${this._config[name]?"checked":""}>${E(label)}</label>`;
    }
    _checks(fields) { return `<div class="columns">${fields.map(([key,label])=>this._toggle(key,label)).join("")}</div>`; }
    _number(name,label,min,max) {
      return `<label>${E(label)}<input type="number" min="${min}" max="${max}" step="${Number.isInteger(min) ? 1 : .5}" data-field="${E(name)}" value="${E(this._config[name])}"></label>`;
    }
    _range(name,label,min,max,unit) {
      const value = Math.round(clamp(this._config[name],min,max,min));
      return `<label>${E(label)}<span class="range-row"><input type="range" min="${min}" max="${max}" step="1" data-field="${E(name)}" value="${value}"><output data-range-output="${E(name)}">${value} ${E(unit)}</output></span></label>`;
    }
    _orderEditor(configKey, fields, labels=MEDIA_LABELS, rowLabel, en=false, afterRow=()=> "") {
      const order = normalizedOrder(this._config[configKey], fields);
      this._orders.set(configKey,fields);
      return `<div class="order-list">${order.map((field,index) => {
        const label = labels[field] || field;
        const moves=[-1,1].map(direction=>{
          const name=`${direction<0?(en?"Move up:":"Monter"):(en?"Move down:":"Descendre")} ${label}`;
          return `<button type="button" class="icon-action" data-order="${E(configKey)}" data-index="${index}" data-direction="${direction}"
            ${!order[index+direction]?"disabled":""} aria-label="${E(name)}" title="${E(name)}"><svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="${direction<0?"M12 19V5m-6 6 6-6 6 6":"M12 5v14m-6-6 6 6 6-6"}"/></svg></button>`;
        }).join("");
        return `<div class="order-row" data-list="${E(configKey)}" data-row-index="${index}"><span class="order-grip" draggable="true" aria-hidden="true">⠿</span>${rowLabel ? rowLabel(field,label) : `<span class="row-label">${E(label)}</span>`}<div class="move-controls">${moves}</div></div>${afterRow(field,label)}`;
      }).join("")}</div>`;
    }
    _headerOrderEditor() {
      const custom = this._config.header_entity_badges || [];
      const options = [...HEADER_FIELDS, ...custom.map(row => `entity:${row.id}`)];
      const labels = Object.fromEntries(HEADER_FIELDS.map((key,i)=>[key,this._t(HEADER_LABELS[key],
        ["Stream count","Total bitrate","Direct plays","Paused streams","Video-only transcodes","Audio-only transcodes","Video and audio transcodes","Total transcodes","Streams per server"][i])]));
      custom.forEach(row => { labels[`entity:${row.id}`] = `${this._t("Entité","Entity")} : ${row.label || row.entity || this._t("Sans nom","Unnamed")}`; });
      const list=this._orderEditor("header_badge_order",options,labels,(key,label)=>{
        const name=this._t(`Personnaliser — ${label}`,`Customize — ${label}`);
        const open=key===this._badgeDetail;
        return `<div class="row-label">${key.startsWith("entity:") ? E(label) : this._toggle(`header_show_${key}`,label)}</div>`+
          this._gear(`data-badge-detail="${E(key)}" aria-expanded="${open}" ${open?'aria-controls="badge-options"':""}`,name);
      },techEnglish(this._hass),(key,label)=>key===this._badgeDetail?
        this._badgeOptions(key,custom.findIndex(row=>`entity:${row.id}`===key),label):"");
      return list+`<button type="button" data-badge-add ${this._entityRows().length>=20?"disabled":""}>${this._t("Ajouter un badge Home Assistant","Add a Home Assistant badge")}</button>`;
    }
    _gear(attr,label,layout=false) {
      return `<button type="button" class="gear icon-action${layout?" layout-gear":""}" ${attr} title="${E(label)}" aria-label="${E(label)}">${settingsIcon}</button>`;
    }
    _emit() {
      this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this._raw},bubbles:true,composed:true}));
    }
    _alignmentSelect(current,attr) {
      return `<label>${this._t("Alignement","Alignment")}<select ${attr}>${[
        ["auto",this._t("Automatique (selon le titre)","Automatic (depends on title)")],["left",this._t("Gauche","Left")],
        ["center",this._t("Centre","Center")],["right",this._t("Droite","Right")]
      ].map(([v,l])=>`<option value="${v}" ${badgeAlign(current)===v?"selected":""}>${E(l)}</option>`).join("")}</select></label>`;
    }
    _colorInput(label,color,attr) {
      const value=E(validColor(color));
      return `<div class="color-field"><span>${E(label)} — HEX</span><span class="color-row">
        <span class="color-swatch" style="--swatch:${value}"><input type="color" ${attr} aria-label="${E(label)}" value="${value}"></span>
        <input type="text" ${attr} data-hex aria-label="${E(label)} — HEX" pattern="#[0-9a-fA-F]{6}" value="${value}"></span></div>`;
    }
    _previewDetails(info,c) {
      if (this._page!=="details") return info;
      return {...info,server:c.show_server?`<span>Plex</span>`:"",
        device:c.show_device?`<span>Apple TV</span>`:"",
        health:c.show_health?`<span class="chip">${this._t("Serveur hors ligne","Server offline")}</span>`:""};
    }
    _technicalPreview() {
      const c = this._config;
      const en = techEnglish(this._hass);
      const palette = legacyTechnical(c) ? streamPalette(this,c.accent_color_mode,c.accent_custom_color,"plex") : null;
      const example = {resolution:"4K", source_video_width:3840, source_video_height:2160,
        source_video_details:{dynamicRange:"HDR10+"}, source_video_codec:"HEVC",
        source_audio_codec:"eac3", source_audio_details:{atmos:true}, source_audio_channels:8,
        transcode_info:{sourceContainer:"mkv",streamContainer:"mp4"}, is_transcode:true,
        video_decision:"transcode", audio_decision:"transcode", stream_audio_details:{channels:2},
        stream_video_codec:"h264", stream_video_codec_display:"H.264", stream_audio_codec:"aac", stream_audio_codec_display:"AAC",
        stream_video_details:{width:1920,height:1080}};
      return `<div class="tech-preview${c.stream_surface === "blur" ? " surface-blur" : ""}" data-preview="video"${palette ? ` style="--pill-bg:${palette.bg};--pill-text:${palette.text}"` : ""}>${
        metaMarkup(this._previewDetails(renderTechnical(example,c,c.show_bitrate ? 4200 : null,en),c),c.footer_field_order) ||
        `<small>${en ? "No visible technical information" : "Aucune information technique visible"}</small>`}</div>`;
    }
    _musicPreview(kind) {
      const c = this._config, en = techEnglish(this._hass);
      const example = {
        media_type:"track",server_type:"jellyfin",media_title:"Signal de minuit",artist_name:"Studio Sillage",
        album_name:"Atlas nocturne",year:2024,track_number:3,disc_number:1,is_transcode:true,
        audio_decision:"transcode",source_audio_codec:"FLAC",stream_audio_codec:"AAC",source_audio_channels:2,
        source_audio_details:{sampleRate:44100,bitrate:902},stream_audio_details:{channels:2},
        transcode_info:{sourceContainer:"FLAC",streamContainer:"MPEGTS"},
      };
      const fields = kind === "fields";
      const contents = fields ? musicMarkup(musicFields(example,c,en)) :
        metaMarkup(this._previewDetails(renderTechnical(example,c,c.show_bitrate ? 196 : null,en),c),c.footer_field_order);
      return `<div data-preview="${fields ? "music-fields" : "music"}" class="${
        fields ? "music-field-preview" : `tech-preview${c.stream_surface === "blur" ? " surface-blur" : ""}`}">${
        contents || `<small>${en ? "No visible information" : "Aucune information visible"}</small>`}</div>`;
    }
    _musicControls(kind) {
      const fields = kind === "field", en = techEnglish(this._hass);
      const list = fields ? MUSIC_FIELDS : MUSIC_BADGE_ORDER;
      const labels = fields ? MUSIC_FIELD_LABELS : {...TECH_LABELS,...MUSIC_TECH_LABELS,audio_bitrate:["Débit audio détaillé","Detailed audio bitrate"]};
      const visibility = fields ? musicFieldVisible : musicBadgeVisible;
      const order = this._orderEditor(`music_${kind}_order`,list,
        Object.fromEntries(list.map(key => [key,labels[key][Number(en)]])),
        (key,label) => key==="bitrate" ? this._toggle("show_bitrate",label) :
          `<label class="check"><input type="checkbox" data-music-${kind}="${key}" ${
            visibility(this._config,key) ? "checked" : ""}>${E(label)}</label>`,en);
      const help = fields ? (en ?
        "The first visible value becomes the title line. Tracearr may report the album artist." :
        "La première valeur visible devient la ligne principale. Tracearr peut fournir l’artiste de l’album.") : (en ?
        "Detailed audio bitrate (kb/s) is separate from stream bitrate (Mb/s)." :
        "Le débit audio détaillé (kb/s) est distinct du débit du flux (Mb/s).");
      const caption = fields ? (en ? "Preview — example track" : "Aperçu — morceau fictif") :
        (en ? "Preview — FLAC to AAC example" : "Aperçu — exemple FLAC → AAC");
      return `<small>${help}</small>${fields?"":this._audioHelp("music")}${order}<div class="group-label">${caption}</div>${
        this._musicPreview(fields ? "fields" : "badges")}`;
    }
    _mediaFilterEditor() {
      const en = techEnglish(this._hass), selected = selectedMediaTypes(this._config);
      return this._section(en ? "Media types" : "Types de médias",
        `<div class="columns">${MEDIA_TYPES.map(type => `<label class="check"><input type="checkbox" data-media-type="${type}" ${
          selected.includes(type) ? "checked" : ""}>${MEDIA_TYPE_LABELS[type][Number(en)]}</label>`).join("")}</div>
        <small>${en ? "All types are shown by default. Uncheck all to show no sessions." :
          "Tous les types sont affichés par défaut. Décochez tout pour n’afficher aucune lecture."}</small>`);
    }
    _technicalOrder() {
      const c = this._config, en = techEnglish(this._hass);
      const labels = Object.fromEntries(TECH_FIELDS.map(key => [key,TECH_LABELS[key][Number(en)]]));
      return this._section(this._t("Badges vidéo et audio","Video and audio badges"),
        this._audioHelp("video")+
        this._orderEditor("technical_badge_order",TECH_FIELDS,labels,
        (key,label) => `<label class="check"><input type="checkbox" ${
          key === "bitrate" ? 'data-field="show_bitrate"' : `data-tech-visible="${key}"`} ${
          techVisible(c,key) ? "checked" : ""}>${E(label)}</label>`,en));
    }
    _audioHelp(scope) {
      const t=this._t.bind(this);
      return `<small>${t("Format audio : format spécifique (Atmos, DTS:X). Codec audio : OPUS, AAC, FLAC, etc. Le conteneur est indépendant, même si son nom est identique.",
        "Audio format: a specific format (Atmos, DTS:X). Audio codec: OPUS, AAC, FLAC, etc. The container is independent, even if it has the same name.")}</small>`+
        (!strictAudio(this._config,scope)?`<small class="editor-note">${t(
          "Affichage historique : Format audio peut encore afficher le codec. Modifier l’une des deux cases active leur séparation pour ce groupe de médias uniquement.",
          "Historical display: Audio format may still show the codec. Changing either checkbox separates the two for this media group only.")}</small>`:"");
    }
    _audioPatch(patch,scope) {
      return strictAudio(this._config,scope)?patch:{...patch,audio_separation:{...this._raw.audio_separation,[scope]:true}};
    }
    _technicalEditor() {
      const c=this._config, en=techEnglish(this._hass), t=this._t.bind(this);
      const selected=TECH_FORMATS.get(this._format)||TECH_FORMATS.get("4k");
      const formatChoices=[...TECH_FORMATS.values()].map(format=>{
        const full=Array.isArray(format.name)?format.name[Number(en)]:format.name;
        return `<option value="${format.id}" ${selected===format?"selected":""}>${E(TECH_LABELS[format.category][Number(en)])} · ${E(format.short)} — ${E(full)}</option>`;
      }).join("");
      const colorEditor = badgeStyle(c,"technical") === "classic" ? "" :
        `<label class="check"><input type="checkbox" data-field="technical_badge_colors" ${c.technical_badge_colors !== false ? "checked" : ""}>${t("Couleurs par format","Format colors")}</label>` +
        (c.technical_badge_colors === false ? "" : this._subgroup("technical-colors",t("Couleurs avancées","Advanced colors"),
          `<label>${t("Format à personnaliser","Format to customize")}<select data-tech-format>${formatChoices}</select></label>`+
          this._colorInput(t("Couleur particulière","Custom color"),c.technical_badge_custom_colors?.[selected.id]||selected.color,`data-tech-color="${selected.id}"`)+
          `<div class="samples"><button type="button" data-tech-reset="${selected.id}" ${c.technical_badge_custom_colors?.[selected.id]?"":"disabled"}>${t("Réinitialiser ce format","Reset this format")}</button>`+
          `<button type="button" data-tech-reset="all" ${c.technical_badge_custom_colors?"":"disabled"}>${t("Réinitialiser toutes les couleurs","Reset all colors")}</button></div>`));
      const independent=c.badge_styles?.mode==="independent", family=this._styleFamily;
      const chosen=badgeStyle(c,harmonized(c)&&independent?family:"technical");
      const sample={resolution:"4K",source_video_width:3840,source_video_height:2160,source_audio_codec:"eac3",source_audio_details:{atmos:true},
        video_decision:"transcode",audio_decision:"transcode",stream_video_details:{width:1920,height:1080},stream_audio_codec:"aac"};
      const technicalExample=(style,mode)=>Object.values(renderTechnical(sample,{
        ...c,technical_badge_style:style,badge_styles:{common:style},technical_badge_visibility:{resolution:true,audio_format:true,hdr:false,channels:false,
          video_codec:false,audio_codec:false,container:false},technical_badge_layout:"compact",technical_transcode_mode:mode
      },null,en)).join("");
      const swatches=TECH_STYLES.map((style,i)=>`<button type="button" data-style="${style}" aria-pressed="${chosen===style}">
        ${E(TECH_STYLE_LABELS[i][Number(en)])}<span class="samples">${
          harmonized(c)&&(!independent||family==="header")?familyBadge(style,"3","#00828e","#fff"):""}${
          !harmonized(c)||!independent||family==="technical"?technicalExample(style,undefined):""}${
          harmonized(c)&&(!independent||family==="indicator")?indicatorBadge(style,"audio","transcode"):""}</span></button>`).join("");
      const modes=[["destination",t("Destination uniquement","Destination only"),t("Caractéristiques de sortie disponibles.","Available output details.")],
        ["source_to_destination",t("Source → destination","Source → destination"),t("Transformations connues ; source seule si la sortie manque.","Known transformations; source alone when output is unknown.")]];
      return this._section(t("Styles et disposition","Styles and layout"),this._toggle("badge_harmonization",t("Harmoniser les trois familles de badges","Harmonize all three badge families"))+
        (harmonized(c)?`<label>${t("Application des styles","Style application")}<select data-style-mode><option value="common">${t("Style commun","Shared style")}</option><option value="independent" ${independent?"selected":""}>${t("Par famille","By family")}</option></select></label>`+
          (independent?this._tabs("styleFamily",[["header",t("En-tête","Header")],["technical",t("Techniques","Technical")],["indicator",t("Indicateurs","Indicators")]],family):""):"")+
        `<div class="style-options">${swatches}</div>`+
         this._select("technical_badge_layout",t("Disposition des badges techniques","Technical badge layout"),[["compact",t("Compacte","Compact")],["separate",t("Séparée","Separate")]]))+
        this._section(t("Présentation du transcodage","Transcode display"),modes.map(([key,title,desc])=>`<label class="mode-option">
          <input type="radio" name="transcode" data-field="technical_transcode_mode" value="${key}" ${key===c.technical_transcode_mode?"checked":""} aria-label="${E(title)}" aria-describedby="mode-${key}">
          <span><strong>${E(title)}</strong><small id="mode-${key}">${E(desc)}</small><span class="samples" aria-hidden="true">${technicalExample(badgeStyle(c,"technical"),key)}</span></span></label>`).join("")+
          (!c.technical_transcode_mode?`<small class="editor-note">${t("La présentation actuelle est conservée jusqu’au choix d’un nouveau mode.","The current presentation is preserved until you choose a new mode.")}</small>`:""))+
         (colorEditor?this._section(t("Couleurs techniques","Technical colors"),colorEditor):"")+
         this._technicalPreview();
    }
    _footerOrderFields() {
      if (this._details!=="music" && legacyTechnical(this._config)) return FOOTER_FIELDS;
      const anchor = normalizedOrder(this._config.footer_field_order,FOOTER_FIELDS).find(key => TECH_FOOTER_FIELDS.includes(key));
      return FOOTER_FIELDS.filter(key => !TECH_FOOTER_FIELDS.includes(key) || key === anchor);
    }
    _badgeOptions(key,index,label) {
      const c=this._config,t=this._t.bind(this), entity=index>=0;
      const row=(entity?c.header_entity_badges[index]:c.header_metric_settings[key])||{};
      const attr=field=>entity?`data-badge-setting="${field}" data-badge-index="${index}"`:`data-metric-setting="${field}" data-metric-key="${E(key)}"`;
      const input=(title,field,value,type="text",extra="")=>`<label>${E(title)}<input type="${type}" ${attr(field)} value="${E(value)}" ${extra}></label>`;
      const check=(title,field)=>`<label class="check"><input type="checkbox" ${attr(field)} ${row[field]?"checked":""}>${E(title)}</label>`;
      const select=(title,field,choices,current)=>`<label>${E(title)}<select ${attr(field)}>${choices.map(([v,l])=>
        `<option value="${v}" ${current===v?"selected":""}>${E(l)}</option>`).join("")}</select></label>`;
      const inherit=t("Réglage commun","Shared setting"), custom=t("Couleur particulière","Custom color");
      const colorChoices=[["inherit",inherit],["custom",custom]];
      const style=badgeStyle(c,"header");
      const preview=[["3",t("Positif","Positive")],["0",t("Zéro","Zero")],["−1",t("Négatif","Negative")],["off",t("Texte","Text")]].map(([value,name],i)=>{
        const positive=i===0;
        const palette=headerPalette(this,c,row,positive,key==="server_counts"?"plex":null);
        const sample=(!positive&&(c.header_positive_only||row.only_positive)) ? t("Masqué","Hidden") :
          style?familyBadge(style,E(value),palette.bg,palette.text):`<span class="editor-pill" style="--pill-bg:${palette.bg};--pill-text:${palette.text}">${E(value)}</span>`;
        return `<span><small>${E(name)}</small><br>${sample}</span>`;
      }).join("");
      return `<div class="section-body badge-row" id="badge-options" tabindex="-1"><h3>${E(label)}</h3>`+
        (entity?`<label>${t("Entité Home Assistant","Home Assistant entity")}<ha-entity-picker data-badge-index="${index}" aria-label="${t("Choisir une entité","Choose an entity")}"></ha-entity-picker>`+
          `<input type="text" data-entity-fallback="${index}" value="${E(row.entity||"")}" placeholder="sensor.example"></label>`:"")+
        input(t("Nom personnalisé (facultatif)","Custom name (optional)"),"label",row.label||"")+
        this._alignmentSelect(row.align,attr("align"))+
        select(t("Visibilité du nom","Name visibility"),"show_name",[["inherit",inherit],["yes",t("Afficher","Show")],["no",t("Masquer","Hide")]],
          row.show_name===undefined?"inherit":row.show_name?"yes":"no")+
        check(t("Afficher l’icône","Show icon"),"show_icon")+
        (!entity&&row.show_icon?input(t("Icône MDI (facultative)","MDI icon (optional)"),"icon",row.icon||"","text",`placeholder="${E(HEADER_ICONS[key])}"`):"")+
        check(t("Masquer si non positif","Hide when non-positive"),"only_positive")+
        check(t("Clignoter si positif","Blink when positive"),"blink_positive")+
        (row.blink_positive||c.header_blink_positive||row.blink_seconds!==undefined?
          input(t("Période en secondes (vide = héritée)","Period in seconds (empty = inherited)"),"blink_seconds",row.blink_seconds??"","number",`min="0.5" max="20" step="0.5" placeholder="${c.header_blink_seconds}"`):"")+
        select(t("Couleur normale","Normal color"),"normal_mode",colorChoices,row.normal_custom_color?"custom":"inherit")+
        (row.normal_custom_color?this._colorInput(t("Couleur normale personnalisée","Custom normal color"),row.normal_custom_color,attr("normal_custom_color")):"")+
        select(t("Couleur des valeurs non positives","Color for non-positive values"),"zero_color_mode",colorChoices,row.zero_color_mode||"inherit")+
        (row.zero_color_mode==="custom"?this._colorInput(t("Couleur personnalisée à zéro","Custom zero color"),row.zero_custom_color,attr("zero_custom_color")):"")+
        `<div class="samples">${preview}</div>`+
        (entity?`<button type="button" data-badge-remove="${index}">${t("Supprimer le badge","Remove badge")}</button>`:"")+`</div>`;
    }
    _section(title,body) { return `<section class="editor-panel"><h3>${E(title)}</h3>${body}</section>`; }
    _tabs(group,values,current) {
      return `<div class="editor-tabs">${values.map(([key,label])=>`<button type="button" data-tab="${group}" data-value="${key}" aria-pressed="${key===current}">${E(label)}</button>`).join("")}</div>`;
    }
    _text(key,label,area=false,placeholder="") {
      const value=this._config[key];
      if (area&&value&&typeof value==="object"&&!Array.isArray(value)) return this._mappingEditor(key,label,value);
      const text=value??"";
      return `<label>${E(label)}${area?`<textarea data-field="${key}" placeholder="${E(placeholder)}">\n${E(text)}</textarea>`:
        `<input type="text" data-field="${key}" value="${E(text)}" placeholder="${E(placeholder)}">`}</label>`;
    }
    _mappingEditor(field,label,mapping) {
      const t=this._t.bind(this);
      return `<fieldset class="editor-panel" data-mapping="${field}"><legend>${E(label)}</legend>${Object.entries(mapping).map(([key,value],i)=>
        `<div class="editor-panel" data-mapping-row="${i}"><div class="columns">
          <label>${t("Clé","Key")}<textarea rows="1" data-map-field="${field}" data-map-index="${i}" data-map-part="key">\n${E(key)}</textarea></label>
          <label>${t("Valeur","Value")}<textarea rows="1" data-map-field="${field}" data-map-index="${i}" data-map-part="value">\n${E(value)}</textarea></label>
        </div><button type="button" data-map-remove="${field}" data-map-index="${i}">${t("Supprimer cette entrée","Remove this entry")}</button></div>`).join("")}
        <button type="button" data-map-add="${field}">${t("Ajouter une entrée","Add an entry")}</button></fieldset>`;
    }
    _bindMappings() {
      for (const group of this.shadowRoot.querySelectorAll("[data-mapping]")) {
        const field=group.dataset.mapping;
        const keys=Object.keys(this._raw[field]);
        for (const row of group.querySelectorAll("[data-mapping-row]")) {
          let key=keys[Number(row.dataset.mappingRow)];
          const keyInput=row.querySelector('[data-map-part="key"]'), valueInput=row.querySelector('[data-map-part="value"]');
          const markKey=()=>{ keyInput.dataset.mapKey=valueInput.dataset.mapKey=JSON.stringify(key); };
          markKey();
          keyInput.addEventListener("input",()=>keyInput.setCustomValidity(""));
          keyInput.addEventListener("change",()=>{
            if (this._rendering || keyInput.value===keyInput.defaultValue) return;
            const next=keyInput.value, entries=Object.entries(this._raw[field]);
            if (next!==key&&Object.hasOwn(this._raw[field],next)) {
              keyInput.setCustomValidity(this._t("Cette clé existe déjà.","This key already exists."));
              keyInput.reportValidity();
              return;
            }
            this._edit({[field]:Object.fromEntries(entries.map(([k,v])=>[k===key?next:k,v]))},undefined,false);
            key=next;
            markKey();
            keyInput.defaultValue=next;
          });
          valueInput.addEventListener("change",()=>{
            if (this._rendering || valueInput.value===valueInput.defaultValue) return;
            this._edit({[field]:{...this._raw[field],[key]:valueInput.value}},undefined,false);
            valueInput.defaultValue=valueInput.value;
          });
          row.querySelector("[data-map-remove]").addEventListener("click",()=>{
            const next={...this._raw[field]}; delete next[key];
            this._edit({[field]:next},`[data-map-add="${field}"]`);
          });
        }
        group.querySelector("[data-map-add]").addEventListener("click",()=>{
          const mapping=this._raw[field], label=this._t("Nouvelle clé","New key");
          let key=label, suffix=1;
          while (Object.hasOwn(mapping,key)) key=`${label} ${++suffix}`;
          const next={...mapping,[key]:""};
          this._edit({[field]:next},`[data-map-field="${field}"][data-map-index="${Object.keys(next).indexOf(key)}"][data-map-part="key"]`);
        });
      }
    }
    _sourceFields(individual) {
      const c=this._config,t=this._t.bind(this);
      const entries=this._payload.entries||[];
      const selected=entries.find(e=>e.id===c.entry_id)||entries[0];
      const servers=[...new Map((selected?.servers||[]).map(s=>[s.server_id,[s.server_id,s.server_name]])).values()];
      const users=[...new Set((selected?.streams||[]).map(s=>s.username).filter(Boolean))].sort();
      const streams=selected?.streams||[];
      const accounts=[...new Map(streams.filter(s=>s.username && s.server_id).map(s=>
        [`${s.server_id}:${s.username}`,[`${s.server_id}:${s.username}`,`${s.server_name||s.server_type} · ${s.username}`]])).values()];
      const sessionChoices=[...streams.map(s=>[s.id,`${s.server_name||s.server_type} · ${s.username} — ${s.show_title ? s.show_title + ' / ' : ''}${s.media_title}`])];
      // Keep stored targets selectable even after the session has ended.
      const saved=(choices,key)=>c[key]!=null&&c[key]!==""&&!choices.some(([id])=>String(id)===String(c[key])) ?
        [...choices,[c[key],`${c[key]} · ${t("mémorisé, indisponible","saved, unavailable")}`]] : choices;
      const targets={
        account:["selected_account",t("Compte utilisateur","User account"),accounts,t("Suit les futures lectures du compte sélectionné.","Follows future streams from the selected account.")],
        server:["selected_server",t("Serveur multimédia","Media server"),servers,t("Affiche une lecture de ce serveur selon les filtres et le tri.","Shows a stream from this server using the filters and sort order.")],
        stream:["stream_id",t("Session précise","Specific session"),sessionChoices,t("Suit uniquement cette session, sans remplacement si elle se termine ou est exclue.","Follows only this session, without replacement if it ends or is excluded.")],
      };
      const target=individual&&Object.hasOwn(targets,c.selection)?targets[c.selection]:null;
      const selection=individual?this._select("selection",t("Quelle lecture afficher ?","Which stream to display?"),[
        ["recent",t("Choisir automatiquement une lecture","Choose a stream automatically")],["account",t("Suivre un compte utilisateur","Follow a user account")],
        ["server",t("Suivre un serveur multimédia","Follow a media server")],["stream",t("Afficher une session précise","Show a specific session")]])+
        (target?this._select(target[0],target[1],[["",t("Choisir…","Choose…")],...saved(target[2],target[0])]):"")+
        `<small>${target?.[3]||t("Choisit une lecture selon les filtres et le tri configurés.","Uses the configured filters and sort order.")}</small>`:"";
      const instance=entries.length>1||c.entry_id?this._select("entry_id",t("Instance Tracearr","Tracearr instance"),[["",t("Automatique","Automatic")],
        ...saved(entries.map(e=>[e.id,e.name]),"entry_id")])+`<small>${t("Une installation Tracearr peut gérer plusieurs serveurs Plex, Jellyfin ou Emby. Automatique utilise la première instance.",
          "A Tracearr installation can manage several Plex, Jellyfin or Emby servers. Automatic uses the first instance.")}</small>`:"";
      const filters=(target?`<small>${t("La cible explicite prime sur les filtres serveur et utilisateur, qui restent mémorisés.","The explicit target overrides server and user filters, which remain saved.")}</small>`:
        this._select("filter_server",t("Filtrer par serveur","Filter by server"),[["",t("Tous les serveurs","All servers")],...saved(servers,"filter_server")])+
        this._select("filter_user",t("Filtrer par utilisateur","Filter by user"),[["",t("Tous les utilisateurs","All users")],...saved(users.map(u=>[u,u]),"filter_user")]))+
        this._select("filter_transcode",t("Direct ou transcodé","Direct play or transcode"),[["all",t("Tous","All")],["direct","Direct"],["video",t("Vidéo seule","Video only")],
          ["audio",t("Audio seul","Audio only")],["both",t("Vidéo et audio","Video and audio")],["unknown",t("Inconnu","Unknown")]])+
        this._select("sort",t("Ordre des lectures","Stream sort order"),[["recent",t("Plus récente d’abord","Newest first")],["user",t("Utilisateur","User")],["server",t("Serveur","Server")]]);
      return {selection,instance,filters};
    }
    _layoutEditor() {
      const t=this._t.bind(this), active=this._config.mode==="carousel";
      const hint=t("Sélectionnez Carrousel pour ouvrir ses réglages.","Select Carousel to open its settings.");
      return `<fieldset><legend>${t("Disposition de la carte","Card layout")}</legend><div class="layout-options">${[
        ["list",t("Liste","List")],["carousel",t("Carrousel","Carousel")]
      ].map(([mode,label])=>`<div class="layout-choice"><label class="layout-option check"><input type="radio" name="layout" data-field="mode" value="${mode}" ${this._config.mode===mode?"checked":""}>
        <span class="layout-art ${mode}" aria-hidden="true"><i></i>${mode==="list"?"<i></i><i></i>":"<b>‹ · ›</b>"}</span><span class="layout-name">${label}</span></label>${mode==="carousel"?
        this._gear(`data-page="carousel" ${active?"":'aria-disabled="true" aria-describedby="carousel-inactive"'}`,t("Configuration du carrousel","Carousel settings"),true):""}</div>`).join("")}</div>
        ${active?"":`<small id="carousel-inactive">${hint}</small>`}</fieldset>`;
    }
    _metadataEditor() {
      const c=this._config,t=this._t.bind(this),en=techEnglish(this._hass);
      const choices=[["movie",t("Films","Movies")],["episode",t("Séries","TV shows")],["track",t("Musique","Music")]];
      const tabs=this._tabs("metadata",choices,this._metadata);
      const excluded=selectedMediaTypes(c).includes(this._metadata)?"":`<small class="editor-note">${t("Ce média est exclu du filtre actuel ; ses réglages restent modifiables.","This media type is excluded by the current filter; it can still be configured.")}</small>`;
      if (this._metadata==="track") return tabs+excluded+this._musicControls("field");
      const series=this._metadata==="episode", fields=series?SERIES_FIELDS:MOVIE_FIELDS;
      const keys=series?["series_show_title","series_show_season","series_show_episode_number","series_show_episode_title","series_show_year"]:
        ["movie_show_title","movie_show_year"];
      const english=series?["Show title","Season","Episode number","Episode title","Year reported by Tracearr"]:["Movie title","Year"];
      const labels=Object.fromEntries(fields.map((key,i)=>[key,t(MEDIA_LABELS[key],english[i])]));
      return tabs+excluded+this._orderEditor(series?"series_field_order":"movie_field_order",fields,labels,
        (key,label)=>this._toggle(keys[fields.indexOf(key)],label),en)+
        (series&&(c.series_show_season||c.series_show_episode_number)?this._section(t("Présentation des épisodes","Episode display"),
          this._select("series_episode_style",t("Format de saison et épisode","Season and episode format"),
          [["short","S01E02"],["long",t("Saison 1 · Épisode 2","Season 1 · Episode 2")]])):"")+
        (series?"":`<small>${t("Le titre et l’année servent aussi de repli aux autres médias.","Title and year are also the fallback for other media.")}</small>`);
    }
    _detailsEditor() {
      const c=this._config,t=this._t.bind(this), en=techEnglish(this._hass);
      const fields=this._footerOrderFields(), separate=fields===FOOTER_FIELDS;
      const labels={health:t("Alerte serveur hors ligne","Server offline warning"),server:t("Serveur","Server"),device:t("Appareil / lecteur","Device / player"),
        quality:t("Résolution","Resolution"),bitrate:t("Débit du flux","Stream bitrate"),codecs:"Codecs"};
      if (!separate) labels[fields.find(key=>TECH_FOOTER_FIELDS.includes(key))]=t("Bloc de badges techniques","Technical badge block");
      const keys={health:"show_health",server:"show_server",device:"show_device",quality:"show_quality",bitrate:"show_bitrate",codecs:"show_codecs"};
      return this._tabs("details",[["video",t("Films et séries","Movies and TV")],["music",t("Musique","Music")]],this._details)+
        this._section(t("Informations et position","Information and placement"),
          `<small>${separate?t("En Classique historique, résolution, débit et codecs se placent séparément.","Historical Classic places resolution, bitrate and codecs separately."):
            t("Placez le bloc entier ici ; réglez l’ordre de son contenu plus bas.","Place the whole block here; order its contents below.")}</small>`+
          this._orderEditor("footer_field_order",fields,labels,(key,label)=>separate||!TECH_FOOTER_FIELDS.includes(key)?this._toggle(keys[key],label):`<span class="row-label">${E(label)}</span>`,en))+
        (this._details==="music"?this._section(t("Badges techniques musicaux","Music technical badges"),this._musicControls("badge")):
          (separate?this._section(t("Format et codec audio","Audio format and codec"),
            `<small>${t("La présentation Classique historique affiche résolution, débit et codecs à des positions séparées. Les réunir dans le bloc Films et séries permet de régler le format et le codec séparément.",
              "Historical Classic places resolution, bitrate and codecs separately. Grouping them in the Movies and TV badge block lets you configure format and codec separately.")}</small>
            <button type="button" data-separate-audio>${t("Séparer le format et le codec","Separate format and codec")}</button>`):this._technicalOrder())+this._technicalPreview())+
        `<small>${t("Débit du flux : visibilité commune (Mb/s). Débit audio détaillé : mesure de la piste (kb/s). Débit total de l’en-tête : somme des débits concernés.",
          "Stream bitrate: shared visibility (Mbps). Detailed audio bitrate: track measurement (kb/s). Total header bitrate: sum of applicable streams.")}</small>`;
    }
    _pageBody(individual) {
      const c=this._config,t=this._t.bind(this);
      const opt=(key,fr,en,values)=>this._select(key,t(fr,en),values.map(([v,f,e])=>[v,t(f,e)]));
      const check=(key,fr,en)=>this._toggle(key,t(fr,en));
      const color=(key,fr,en)=>this._colorInput(t(fr,en),c[key],`data-field="${key}"`);
      switch(this._page) {
        case "home":{
          const {selection,instance}=this._sourceFields(individual);
          return this._section(t("Configuration essentielle","Essential settings"),
            (individual?selection:this._layoutEditor())+this._mediaFilterEditor()+check("show_paused","Inclure les lectures en pause","Include paused streams")+
            check("show_header","Afficher l’en-tête","Show header")+(c.show_header?check("show_title","Afficher le titre","Show title")+
              (c.show_title?this._text("title",t("Titre personnalisé","Custom title"),false,t("Lectures en cours","Now playing")):""):"")+
            opt("empty_mode","En l’absence de lecture","When nothing is playing",[["message","Afficher un message","Show a message"],["header_only","En-tête uniquement","Header only"],["hide","Masquer la carte","Hide the card"]])+
            (c.empty_mode==="message"?this._text("empty_message",t("Message sans lecture","Empty message")):"")+instance);
        }
        case "filters":return this._sourceFields(individual).filters;
        case "appearance":return check("show_poster","Afficher les affiches et pochettes","Show posters and covers")+
          (c.show_poster?this._number("poster_size",t("Taille des illustrations (%)","Artwork size (%)"),50,200):"")+
          this._number("font_size",t("Taille du texte (px)","Text size (px)"),10,28)+
          opt("stream_surface","Fond des lectures","Stream surface",[["soft","Simple","Subtle"],["transparent","Transparent","Transparent"],["blur","Affiche floutée (cinéma)","Blurred artwork (cinema)"]])+
          (c.stream_surface==="blur"?this._range("stream_blur",t("Intensité du flou","Blur intensity"),0,50,"px")+
            this._range("stream_overlay",t("Assombrissement","Dimming"),25,95,"%"):"")+
          opt("stream_accent_style","Forme du liseré","Accent strip shape",[["rounded","Arrondie","Rounded"],["straight","Droite","Straight"],["none","Masqué","Hidden"]])+
          (c.stream_accent_style!=="none"?this._range("stream_accent_width",t("Épaisseur du liseré","Accent strip width"),2,8,"px"):"")+
          opt("accent_color_mode","Palette générale","General palette",[["theme","Thème Home Assistant","Home Assistant theme"],["server","Serveur","Server"],["custom","Personnalisée","Custom"]])+
          (c.accent_color_mode==="custom"?color("accent_custom_color","Couleur générale","General accent color"):"")+
          `<small>${t("Les dimensions de la carte se règlent dans Mise en page de Home Assistant.","Card dimensions are set in Home Assistant’s Layout tab.")}</small>`;
        case "header":return (!c.show_header?`<small class="editor-note">${t("L’en-tête est masqué, mais peut être configuré.","The header is hidden but can still be configured.")}</small>`:"")+
          this._section(t("Badges et ordre","Badges and order"),this._headerOrderEditor())+
          this._section(t("Réglages communs","Shared settings"),check("header_show_names","Afficher les noms","Show names")+
            check("header_positive_only","N’afficher que les valeurs positives","Show positive values only")+
            check("header_blink_positive","Clignoter si positif","Blink when positive")+
            this._number("header_blink_seconds",t("Période par défaut (s)","Default period (s)"),.5,20)+
            opt("header_badge_color_mode","Couleur normale du bandeau","Normal header color",[["inherit","Palette générale","General palette"],["theme","Thème","Theme"],["server","Serveur","Server"],["custom","Particulière","Custom"]])+
            (c.header_badge_color_mode==="custom"?color("header_badge_custom_color","Couleur normale","Normal color"):"")+
            opt("header_zero_color_mode","Couleur des valeurs non positives","Color for non-positive values",[["normal","Palette normale","Normal palette"],["custom","Particulière","Custom"]])+
            (c.header_zero_color_mode==="custom"?color("header_zero_custom_color","Couleur à zéro","Zero color"):"")+
            `<small>${t("Zéro, nombres négatifs et texte non numérique sont non positifs. Masquage et clignotement : la règle commune OU celle du badge s’applique.",
              "Zero, negative numbers and non-numeric text are non-positive. Hiding and blinking apply if either the shared or the badge rule is on.")}</small>`);
        case "viewer":return this._section(t("Identité du lecteur","Viewer identity"),check("show_avatar","Afficher l’avatar","Show avatar")+
          this._text("aliases",t("Alias propres à cette carte","Card-specific aliases"),true,"plex:alice=Alice")+
          (c.show_avatar?this._text("avatars",t("Avatars personnalisés (URL HTTPS)","Custom avatars (HTTPS URL)"),true):""))+
          this._section(t("Progression et indicateurs","Progress and indicators"),check("show_progress","Afficher la progression","Show progress")+(c.show_progress?check("show_remaining","Afficher le temps restant","Show remaining time"):"")+
          check("show_end_time","Afficher l’heure de fin (vidéo)","Show estimated end time (video)")+
          check("show_transcode_icons","Indicateurs direct / transcodage","Direct play / transcode indicators"));
        case "metadata":return this._metadataEditor();
        case "details":return this._detailsEditor();
        case "styles":return this._technicalEditor();
        case "network":return this._section(t("Périmètre","Scope"),opt("bitrate_scope","Périmètre du débit (panneaux et en-tête)","Bitrate scope (panels and header)",[
          ["both","Tous les débits","All bitrates"],["local","Local uniquement","Local only"],["remote","Distant uniquement","Remote only"]]))+
          (c.bitrate_scope!=="both"?this._section(t("Exceptions","Overrides"),this._text("network_locations",t("Exceptions pour cette carte","Card overrides"),true,"plex:alice=remote\ndevice:Apple TV=local")+
            `<small>${t("Les exceptions priment sur les règles de l’intégration. Sans correspondance, le débit n’est pas compté en mode local ou distant.",
              "Card overrides take precedence over integration rules. Unclassified streams do not contribute to local or remote bitrate.")}</small>`):"");
        case "carousel":return this._number("carousel_visible",t("Nombre de lectures visibles","Visible stream count"),1,4)+
          check("carousel_autoplay","Défilement automatique","Autoplay")+
          (c.carousel_autoplay?this._number("carousel_interval",t("Intervalle de défilement (s)","Autoplay interval (s)"),3,120)+
            check("carousel_pause_on_hover","Pause au survol","Pause on hover"):"")+
          check("carousel_show_arrows","Flèches de navigation","Navigation arrows")+check("carousel_mouse_drag","Glissement à la souris","Mouse drag")+
          opt("carousel_transition","Transition","Transition",[["slide","Glissement","Slide"],["fade","Fondu","Fade"],["zoom","Zoom","Zoom"],["flip","Retournement 3D","3D flip"],["none","Sans animation","No animation"]])+
          (c.carousel_transition!=="none"?this._number("carousel_transition_speed",t("Durée de l’animation (ms)","Animation duration (ms)"),100,3000):"");
      }
    }
    render() {
      const c=this._config,t=this._t.bind(this),individual=c.type==="custom:tracearr-stream-card";
      if (this._page==="carousel"&&(individual||c.mode!=="carousel")) this._page="home";
      this._orders.clear();
      const pages={
        filters:[t("Lectures et filtres","Streams and filters"),t("Serveur, utilisateur et tri","Server, user and sorting")],
        appearance:[t("Apparence","Appearance"),t("Illustrations, fond et taille","Artwork, surface and sizing")],
        header:[t("En-tête","Header"),t("Statistiques et entités HA","Stats and HA entities")],
        viewer:[t("Lecteur et progression","Viewer and progress"),t("Identité, avatar, temps et indicateurs","Identity, avatar, timing and indicators")],
        metadata:[t("Titres et métadonnées","Titles and metadata"),t("Films, séries et musique","Movies, TV and music")],
        details:[t("Détails du flux","Stream details"),t("Serveur, appareil, résolution, codecs et débits","Server, device, resolution, codecs and bitrates")],
        styles:[t("Styles des badges","Badge styles"),t("Les trois familles","All three badge families")],
        network:[t("Réseau","Network"),t("Périmètre et exceptions","Scope and overrides")],
      };
      const home=this._page==="home";
      const title=home?t("Configurer la carte","Configure card"):this._page==="carousel"?t("Configuration du carrousel","Carousel settings"):pages[this._page][0];
      const menu=home?this._section(t("Réglages détaillés","Detailed settings"),`<nav class="editor-menu" aria-label="${t("Catégories","Categories")}">${
        Object.entries(pages).map(([id,[label,desc]])=>`<button type="button" data-page="${id}"><strong>${E(label)}</strong><small>${E(desc)}</small></button>`).join("")}</nav>`):"";
      this.shadowRoot.innerHTML=`<style>${editorStyle}${technicalStyle}</style><div class="editor" data-section="${this._page}">
        ${home?"":`<button type="button" data-page="home" class="editor-back">${t("← Accueil","← Home")}</button>`}
        <h2 id="editor-title" tabindex="-1">${E(title)}</h2>${this._pageBody(individual)}${menu}</div>`;
      this.shadowRoot.querySelectorAll("[data-field]").forEach(el => {
        const name=el.dataset.field;
        if (el.tagName==="SELECT") el.value=String(c[name]??"");
        el.addEventListener("change",()=>{
          if (this._rendering || el.type==="radio"&&!el.checked) return;
          if (el.hasAttribute("data-hex")&&!optionalColor(el.value)) { el.reportValidity(); return; }
          if (el.type==="number"&&(!el.value||!el.checkValidity())) { el.reportValidity(); return; }
          const value=el.type==="checkbox" ? el.checked :
            (el.type==="number" || el.type==="range") ? Number(el.value) : el.value;
          // A blur-driven change must not replace the next click's target.
          const redraw=!(["text","number","range","textarea","color"].includes(el.type));
          const patch={[name]:value};
          // Introducing the first modern key disables the legacy all-on
          // fallback. Materialize only the other effective values then.
          if (HEADER_TRANSCODE_FIELDS.includes(name)&&legacyTranscodes(this._raw))
            for (const key of HEADER_TRANSCODE_FIELDS) if (key!==name) patch[key]=this._config[key];
          if (!redraw) el.defaultValue=el.value;
          this._edit(patch,undefined,redraw);
          if (el.closest(".color-row")) this._updateLocalSamples(el,value);
        });
        if (el.type === "range") el.addEventListener("input", () => {
          const output = this.shadowRoot.querySelector(`[data-range-output="${name}"]`);
          if (output) output.textContent = `${el.value} ${name === "stream_overlay" ? "%" : "px"}`;
        });
      });
      this.shadowRoot.querySelectorAll(".color-row input").forEach(input=>{
        input.addEventListener("input",()=>{
          const value=optionalColor(input.value);
          if (value) input.closest(".color-row").querySelector(".color-swatch").style.setProperty("--swatch",value);
        });
        input.addEventListener("blur",()=>{
          if (!optionalColor(input.value))
            input.closest(".color-row").querySelector(".color-swatch").style.setProperty("--swatch",input.defaultValue);
        });
      });
      this._bindMappings();
      this.shadowRoot.querySelectorAll("[data-page]").forEach(button=>button.addEventListener("click",()=>{
        if (button.getAttribute("aria-disabled")==="true") return;
        const previous=this._page, page=button.dataset.page;
        this._captureOpenSections(); this._page=page;
        this._redraw(page==="home"?`[data-page="${previous}"]`:"#editor-title");
      }));
      this.shadowRoot.querySelectorAll("[data-tab]").forEach(button=>button.addEventListener("click",()=>{
        this._captureOpenSections();
        this[`_${button.dataset.tab}`]=button.dataset.value;
        this._redraw();
      }));
      this.shadowRoot.querySelectorAll("[data-badge-detail]").forEach(button=>button.addEventListener("click",()=>{
        this._badgeDetail=this._badgeDetail===button.dataset.badgeDetail?null:button.dataset.badgeDetail;
        this._redraw();
      }));
      this.shadowRoot.querySelector("[data-style-mode]")?.addEventListener("change",event=>{
        this._edit({badge_styles:{...this._raw.badge_styles,mode:event.target.value}});
      });
      this.shadowRoot.querySelector("[data-tech-format]")?.addEventListener("change",event=>{
        this._format=event.target.value;
        this._captureOpenSections();
        this._redraw();
      });
      this.shadowRoot.querySelectorAll("[data-style]").forEach(button=>button.addEventListener("click",()=>{
        const value=button.dataset.style;
        const family=c.badge_styles?.mode==="independent"?this._styleFamily:"common";
        this._edit(harmonized(c)?{badge_styles:{...this._raw.badge_styles,[family]:value}}:{technical_badge_style:value});
      }));
      this.shadowRoot.querySelectorAll("[data-tech-visible]").forEach(input=>input.addEventListener("change",()=>{
        const key=input.dataset.techVisible;
        const patch={technical_badge_visibility:{...this._raw.technical_badge_visibility,[key]:input.checked}};
        this._edit(audioKeys.includes(key)?this._audioPatch(patch,"video"):patch);
      }));
      this.shadowRoot.querySelector("[data-separate-audio]")?.addEventListener("click",()=>{
        this._edit(this._audioPatch({},"video"),'[data-tech-visible="audio_format"]');
      });
      this.shadowRoot.querySelectorAll("[data-media-type]").forEach(input => input.addEventListener("change",() => {
        const type = input.dataset.mediaType;
        const raw=this._raw.filter_media_types;
        let next=Array.isArray(raw)?raw:[];
        // An absent/invalid filter, including a historical unknown-only list,
        // effectively starts with all types selected.
        if (!this._config.filter_media_types) next=[...next,...MEDIA_TYPES];
        next=input.checked?(next.includes(type)?next:[...next,type]):next.filter(value=>value!==type);
        const patch={filter_media_types:next};
        // Keep unknown values without confusing an explicit empty selection
        // with the old unknown-only YAML fallback.
        if (next.length&&!MEDIA_TYPES.some(key=>next.includes(key))) patch.filter_media_types_explicit=true;
        this._edit(patch);
      }));
      for (const kind of ["field","badge"]) {
        const attr = `data-music-${kind}`, setting = `music_${kind}_visibility`;
        this.shadowRoot.querySelectorAll(`[${attr}]`).forEach(input => input.addEventListener("change",() => {
          const key = input.getAttribute(attr);
          const patch={[setting]:{...this._raw[setting],[key]:input.checked}};
          this._edit(kind==="badge"&&audioKeys.includes(key)?this._audioPatch(patch,"music"):patch);
        }));
      }
      this.shadowRoot.querySelectorAll("[data-tech-color]").forEach(input => {
        const key = input.dataset.techColor;
        input.addEventListener("change",() => {
          if (this._rendering) return;
          const color = optionalColor(input.value);
          if (!color) { input.reportValidity(); return; }
          input.defaultValue=input.value;
          this._edit({technical_badge_custom_colors:{...this._raw.technical_badge_custom_colors,[key]:color}},undefined,false);
          this._updateLocalSamples(input,color);
        });
      });
      this.shadowRoot.querySelectorAll("[data-tech-reset]").forEach(btn => btn.addEventListener("click",() => {
        const key = btn.dataset.techReset;
        const colors={...this._raw.technical_badge_custom_colors};
        if (key==="all") for (const id of TECH_FORMATS.keys()) delete colors[id];
        else delete colors[key];
        this._edit({technical_badge_custom_colors:colors},key==="all"?'[data-subdetail="technical-colors"] > summary':`[data-tech-color="${key}"]`);
      }));
      // HA's native searchable entity picker; each badge can display any domain.
      this.shadowRoot.querySelectorAll("ha-entity-picker[data-badge-index]").forEach(picker => {
        const index=Number(picker.dataset.badgeIndex);
        picker.hass=this._hass;
        picker.value=c.header_entity_badges?.[index]?.entity || "";
        picker.addEventListener("value-changed", event => {
          event.stopPropagation();
          const value=String(event.detail?.value||"");
          if (value!==this._config.header_entity_badges[index]?.entity) this._editEntity(index,row=>({...row,entity:value}));
        });
      });
      this.shadowRoot.querySelectorAll("[data-entity-fallback]").forEach(input=>input.addEventListener("change",()=>{
        if (this._rendering) return;
        input.defaultValue=input.value;
        this._editEntity(Number(input.dataset.entityFallback),row=>({...row,entity:input.value.trim()}),false);
      }));
      this.shadowRoot.querySelectorAll("[data-metric-setting],[data-badge-setting]").forEach(input => {
        const metric = input.dataset.metricSetting !== undefined;
        const field = metric ? input.dataset.metricSetting : input.dataset.badgeSetting;
        input.addEventListener("change", () => {
          if (this._rendering) return;
          if (input.hasAttribute("data-hex")&&!optionalColor(input.value)) { input.reportValidity(); return; }
          const value=input.type==="checkbox"?input.checked:input.value;
          const redraw=!["text","number","color"].includes(input.type);
          if (!redraw) input.defaultValue=input.value;
          const update = row => {
            const next = {...row};
            if (field==="normal_mode") {
              if (value==="inherit") delete next.normal_custom_color;
              else next.normal_custom_color="#00BCD4";
            } else if (field==="show_name") {
              if (value==="inherit") delete next.show_name;
              else next.show_name=value==="yes";
            } else if (field==="blink_seconds") {
              if (value==="") delete next.blink_seconds;
              else next.blink_seconds=clamp(value,.5,20,2);
            }
            else next[field] = value;
            return next;
          };
          if (metric) {
            const key = input.dataset.metricKey;
            if (!HEADER_FIELDS.includes(key)) return;
            const settings = {...this._raw.header_metric_settings};
            settings[key] = update(settings[key]);
            this._edit({header_metric_settings:settings},undefined,redraw);
          } else this._editEntity(Number(input.dataset.badgeIndex),update,redraw);
          if (input.closest(".color-row")) this._updateLocalSamples(input,value);
        });
      });
      this.shadowRoot.querySelector("button[data-badge-add]")?.addEventListener("click", () => {
        const rows=this._entityRows();
        if (rows.length>=20) return;
        const id = `badge-${Date.now()}-${rows.length}`;
        this._badgeDetail=`entity:${id}`;
        this._edit({
          header_entity_badges:[...rows,{id,entity:"",label:""}],
          header_badge_order: `${this._raw.header_badge_order||this._config.header_badge_order},entity:${id}`},`[data-badge-detail="${this._badgeDetail}"]`);
      });
      this.shadowRoot.querySelectorAll("button[data-badge-remove]").forEach(btn => {
        btn.addEventListener("click", () => {
          const index=Number(btn.dataset.badgeRemove);
          const rows=this._entityRows();
          const indices=this._entityIndices(rows);
          const id=this._config.header_entity_badges[index]?.id;
          this._badgeDetail=null;
          // Legacy IDs are positional; keep the other visible identities when removing a row.
          for (const [i,rawIndex] of indices.entries()) if (!rows[rawIndex].id) rows[rawIndex]={...rows[rawIndex],id:this._config.header_entity_badges[i].id};
          rows.splice(indices[index],1);
          this._edit({header_entity_badges:rows,
            header_badge_order:String(this._raw.header_badge_order||this._config.header_badge_order).split(",").filter(key=>key.trim()!==`entity:${id}`).join(",")}, "[data-badge-add]");
        });
      });
      this.shadowRoot.querySelectorAll("button[data-order]").forEach(btn => btn.addEventListener("click", () => {
        this._move(btn.dataset.order,Number(btn.dataset.index),Number(btn.dataset.index)+Number(btn.dataset.direction));
      }));
      this.shadowRoot.querySelectorAll(".order-row").forEach(row=>{
        row.querySelector(".order-grip")?.addEventListener("dragstart",event=>{
          this._drag=row.dataset;
          event.dataTransfer.effectAllowed="move"; event.dataTransfer.setData("text/plain",row.dataset.rowIndex);
        });
        row.addEventListener("dragover",event=>{
          if (this._drag?.list!==row.dataset.list) return;
          event.preventDefault(); row.classList.add("drag-over");
        });
        row.addEventListener("dragleave",()=>row.classList.remove("drag-over"));
        row.addEventListener("dragend",()=>{ this._drag=null; });
        row.addEventListener("drop",event=>{
          row.classList.remove("drag-over");
          if (this._drag?.list!==row.dataset.list) return;
          event.preventDefault();
          const from=Number(this._drag.rowIndex); this._drag=null;
          this._move(row.dataset.list,from,Number(row.dataset.rowIndex));
        });
      });
    }
    _entityRows() { return Array.isArray(this._raw.header_entity_badges)?[...this._raw.header_entity_badges]:[]; }
    _entityIndices(rows) {
      return rows.slice(0,20).flatMap((row,i)=>row&&typeof row==="object"&&typeof row.entity==="string"?[i]:[]);
    }
    _updateLocalSamples(input,value) {
      const pair=input.closest(".color-row");
      if (pair) {
        pair.querySelector(".color-swatch").style.setProperty("--swatch",value);
        for (const field of pair.querySelectorAll("input")) {
          if (field!==input) field.value=value;
          field.defaultValue=field.value;
        }
      }
      if (input.dataset.techColor) {
        for (const key of [input.dataset.techColor,"all"]) {
          const button=this.shadowRoot.querySelector(`[data-tech-reset="${key}"]`);
          if (button) button.disabled=false;
        }
      }
      const video=this.shadowRoot.querySelector('[data-preview="video"]');
      if (video) video.outerHTML=this._technicalPreview();
      const options=this.shadowRoot.querySelector("#badge-options .samples");
      if (options) {
        const id=this._badgeDetail, index=this._config.header_entity_badges.findIndex(row=>`entity:${row.id}`===id);
        const template=document.createElement("template");
        template.innerHTML=this._badgeOptions(id,index,"");
        options.replaceWith(template.content.querySelector(".samples"));
      }
    }
    _editEntity(index,update,redraw=true) {
      const rows=this._entityRows(), rawIndex=this._entityIndices(rows)[index];
      if (rawIndex===undefined) return;
      rows[rawIndex]=update(rows[rawIndex]);
      this._edit({header_entity_badges:rows},undefined,redraw);
    }
    _move(key,from,to) {
      const allowed=this._orders.get(key);
      if (!allowed||from===to) return;
      const order=normalizedOrder(this._config[key],allowed);
      if (!order[from]||!order[to]) return;
      order.splice(to,0,order.splice(from,1)[0]);
      let saved=order;
      const fields=key==="footer_field_order"?FOOTER_FIELDS:allowed;
      if (key==="footer_field_order"&&allowed!==FOOTER_FIELDS) {
        // Keep the other historical slots behind the chosen block anchor.
        const anchor=allowed.find(field=>TECH_FOOTER_FIELDS.includes(field));
        let index=0;
        saved=normalizedOrder(this._config[key],FOOTER_FIELDS).map(field=>allowed.includes(field)?order[index++]:field);
        const earlier=saved.slice(0,saved.indexOf(anchor)).filter(field=>!allowed.includes(field));
        saved=saved.filter(field=>!earlier.includes(field));
        saved.splice(saved.indexOf(anchor)+1,0,...earlier);
      }
      const unknown=String(this._raw[key]||"").split(",").map(s=>s.trim()).filter(s=>s&&!fields.includes(s));
      const row=`[data-order="${key}"][data-index="${to}"]:not(:disabled)`;
      this._edit({[key]:[...saved,...unknown].join(",")},[`${row}[data-direction="${to>from?1:-1}"]`,row]);
    }
  }
  customElements.define("tracearr-streams-card",TracearrStreamsCard);
  customElements.define("tracearr-stream-card",TracearrStreamCard);
  customElements.define("tracearr-card-editor",TracearrCardEditor);
  window.customCards=window.customCards||[];
  for (const [type,name,description] of [
    ["tracearr-streams-card","Tracearr – Lectures en cours","Liste ou carrousel des flux Plex, Jellyfin et Emby"],
    ["tracearr-stream-card","Tracearr – Lecture individuelle","Un seul flux Tracearr, à afficher séparément"],
  ]) if (!window.customCards.some(card=>card.type===type)) window.customCards.push({type,name,description,preview:false});
})();
