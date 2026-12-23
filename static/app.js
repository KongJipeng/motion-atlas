"use strict";
const $ = id => document.getElementById(id);
const modes = [...document.querySelectorAll("[data-mode]")];
let socket, sources, clip, state, offset = 0, total = 0, requestId = 0;
let debounce, noticeTimer, seekTimer, dragging = false;
const count = value => value.toLocaleString("en-US");
function stamp(seconds, ms = false) {
  const t = Math.round(seconds * 1000);
  const pad = n => String(n).padStart(2, "0");
  return pad(Math.floor(t / 60000)) + ":" + pad(Math.floor(t / 1000) % 60)
    + (ms ? "." + String(t % 1000).padStart(3, "0") : "");
}
function notice(text) {
  $("notice").dataset.message = text;
  $("notice").textContent = t(text);
  $("notice").hidden = false;
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => $("notice").hidden = true, 4500);
}
function send(op, value, variant) {
  if (socket.readyState !== WebSocket.OPEN) return notice("正在重新连接");
  socket.send(JSON.stringify({op, value, variant}));
}
const supportLabels = {keep:"常规平地",exclude:"依赖环境",review:"待复核"};
const filtersBySource = new Map();
let support = "", listState = "loading";
function screeningLabel(source, status) {
  return (source === "N2" ? t("原片") + " · " : "") + t(supportLabels[status]);
}
function filterLabels() {
  const reviewCount = sources["BONES-SEED"]?.screening?.review;
  $("reviewLink").textContent = "BONES-SEED " + t("待复核") + " · " + count(reviewCount || 0);
  const short = {keep:"Flat", exclude:"Assisted", review:"Review"};
  for (const button of $("support").children) {
    const key = button.dataset.support;
    button.title = t(supportLabels[key] || "全部");
    button.firstChild.data = language === "en" && key ? short[key] : button.title;
  }
  $("category").firstElementChild.textContent = t("全部类别");
}
function resultLabels() {
  if (listState !== "ready") {
    $("hits").textContent = t(listState === "loading" ? "读取索引中" : "动作索引读取失败");
    return;
  }
  const prefix = support ? screeningLabel($("source").value, support) + " · " : "";
  const unit = language === "en" ? (total === 1 ? " motion" : " motions") : " 个动作";
  $("hits").textContent = prefix + count(total) + unit;
  if (!total) $("list").firstElementChild.textContent = t("没有匹配的动作");
  for (const row of $("list").querySelectorAll("button")) {
    row.title = row.dataset.label + (row.hasAttribute("data-mirrored") ? " · " + t("镜像") : "");
  }
}
function selectSupport(value) {
  support = value;
  for (const button of $("support").children) {
    button.setAttribute("aria-pressed", String(button.dataset.support === value));
  }
}
function selectSource(preset = new URLSearchParams()) {
  const id = $("source").value, source = sources[id];
  const reviewCount = sources["BONES-SEED"]?.screening?.review;
  $("reviewLink").hidden = !!source.screening || !reviewCount;
  $("support").hidden = !source.screening;
  $("support").replaceChildren();
  if (source.screening) {
    for (const [key, label] of Object.entries({"": "全部", ...supportLabels})) {
      const button = document.createElement("button");
      button.dataset.support = key;
      button.textContent = label;
      const number = document.createElement("small");
      number.textContent = count(key ? source.screening[key] || 0 : source.size);
      button.append(number);
      button.onclick = () => { selectSupport(key); applyFilters(); };
      $("support").append(button);
    }
  }
  const requested = preset.get("support");
  selectSupport(source.screening && Object.hasOwn(supportLabels, requested) ? requested : "");
  $("category").replaceChildren(new Option("全部类别", ""),
    ...source.categories.map(s => new Option(s, s)));
  if (source.categories.includes(preset.get("category"))) $("category").value = preset.get("category");
  $("mirror").hidden = !["N2", "BONES-SEED"].includes(id);
  $("mirror").value = !$("mirror").hidden && ["yes","no"].includes(preset.get("mirror")) ? preset.get("mirror") : "";
  $("query").value = preset.get("q") || "";
  filterLabels();
  applyFilters(true);
}
function applyFilters(reveal = false) {
  clearTimeout(debounce);
  offset = 0;
  const source = $("source").value;
  const params = new URLSearchParams({source, support, mirror:$("mirror").value,
    category:$("category").value, q:$("query").value});
  filtersBySource.set(source, params);
  search(reveal);
  const url = new URL(location.href);
  url.search = url.search.replaceAll("&amp;", "&");
  for (const [key,value] of params) {
    if (!value || (key === "source" && source === "BONES-SEED" && support)) url.searchParams.delete(key);
    else url.searchParams.set(key,value);
  }
  if (url.href !== location.href) history.replaceState(null,"",url);
}
function queryPattern(query) {
  const terms = query.slice(0, 120).trim().split(/\s+/).filter(Boolean).sort((a,b) => b.length - a.length);
  const literals = terms.map(term => term.replace(/[.*+?^$(){}|[\]\\]/g, "\\$&"));
  return terms.length ? new RegExp("(" + literals.join("|") + ")", "i") : null;
}
function renderName(element, name, pattern) {
  const parts = pattern ? name.split(pattern) : [name];
  parts.forEach((part, index) => {
    const target = index % 2 ? element.appendChild(document.createElement("mark")) : element;
    for (const word of part.split(/(?<=_)/)) {
      target.append(word);
      if (word.endsWith("_")) target.append(document.createElement("wbr"));
    }
  });
}
async function search(reveal = false) {
  const id = ++requestId;
  const args = new URLSearchParams(filtersBySource.get($("source").value));
  args.set("offset",offset);
  $("list").replaceChildren();
  listState = "loading";
  resultLabels();
  $("prev").disabled = $("next").disabled = true;
  try {
    const response = await fetch("/api/clips?" + args);
    const data = await response.json();
    if (requestId !== id) return;
    total = data.total;
    $("page").textContent = (total ? offset / 60 + 1 : 0) + " / " + count(Math.ceil(total / 60));
    $("prev").disabled = !offset;
    $("next").disabled = offset + 60 >= total;
    const list = $("list");
    if (!total) list.append(document.createElement("p"));
    const pattern = queryPattern(args.get("q"));
    for (const a of data.items) {
      const button = document.createElement("button");
      button.dataset.id = a.id;
      button.dataset.source = args.get("source");
      button.innerHTML = '<svg><use href="#' + (a.robot ? a.human ? "pair" : "robot" : "human") + '"/></svg><span></span><small></small>';
      const text = ($("source").value === "N2" ? a.start + "s · " : "") + a.name;
      renderName(button.querySelector("span"), text, pattern);
      button.querySelector("small").textContent = stamp(a.seconds);
      button.dataset.label = text + " · " + a.category;
      button.toggleAttribute("data-mirrored", a.mirrored);
      button.onclick = () => {
        if (!state.busy) send("load", a.id, a.id===clip.id ? clip.variant : "gmr");
        document.body.classList.remove("open");
      };
      list.append(button);
    }
    listState = "ready";
    resultLabels();
    list.scrollTop = 0;
    highlight(reveal);
  } catch {
    if (requestId === id) {
      listState = "error";
      resultLabels();
    }
  }
}
function highlight(reveal) {
  for (const button of $("list").children) {
    const active = Number(button.dataset.id) === clip.id;
    button.classList.toggle("active", active);
    if (reveal && active) {
      const list = $("list");
      list.scrollTop = button.offsetTop - list.offsetTop + (button.offsetHeight - list.clientHeight) / 2;
    }
  }
}
$("source").onchange = () => selectSource(filtersBySource.get($("source").value));
$("reviewLink").onclick = () => {
  $("source").value = "BONES-SEED";
  selectSource(new URLSearchParams({support:"review"}));
};
$("query").oninput = () => {
  clearTimeout(debounce);
  debounce = setTimeout(applyFilters, 130);
};
$("category").onchange = $("mirror").onchange = () => applyFilters();
$("prev").onclick = () => { offset -= 60; search(); };
$("next").onclick = () => { offset += 60; search(); };
$("menu").onclick = () => document.body.classList.add("open");
$("shade").onclick = $("exitMenu").onclick = () => document.body.classList.remove("open");

function plot() {
  if (!clip) return;
  const canvas = $("graph"), ctx = canvas.getContext("2d");
  const w = canvas.clientWidth, h = canvas.clientHeight;
  canvas.width = w * devicePixelRatio;
  canvas.height = h * devicePixelRatio;
  ctx.scale(devicePixelRatio, devicePixelRatio);
  const curves = [];
  if (state.mode !== "robot") curves.push([clip.humanZ, "#089b90"]);
  if (state.mode !== "human") curves.push([clip.robotZ, "#586da9"]);
  const all = curves.flatMap(c => c[0]), lo = Math.min(...all) - .05, hi = Math.max(...all) + .05;
  ctx.fillStyle = "#dbe5e9";
  for (let i = 1; i < 8; i++) ctx.fillRect(w*i/8, 0, 1, h);
  for (const [z, color] of curves) {
    ctx.beginPath();
    z.forEach((v,i) => ctx.lineTo(i*w/(z.length - 1), h-3-(h-6)*(v-lo)/(hi-lo)));
    ctx.lineWidth = 1.55;
    ctx.strokeStyle = color;
    ctx.stroke();
    ctx.lineTo(w,h); ctx.lineTo(0,h);
    ctx.fillStyle = color + "13";
    ctx.fill();
  }
}
new ResizeObserver(plot).observe($("graph"));
function showFrame(f) {
  const ratio = f / (clip.frames-1);
  $("cursor").style.left = ratio * 100 + "%";
  $("seek").value = f;
  if (document.activeElement !== $("frame")) $("frame").value = f;
  $("time").textContent = stamp(f / clip.fps, true);
  if (state.humanHeight != null) $("hz").textContent = state.humanHeight.toFixed(3);
  if (state.robotHeight != null) $("rz").textContent = state.robotHeight.toFixed(3);
}
function clipLabels() {
  $("frames").textContent = count(clip.frames) + (language === "en" ? " frames" : " 帧");
  $("tag").hidden=!clip.screening;
  if(clip.screening) {
    $("tag").dataset.status=clip.screening.status;
    $("tag").textContent = screeningLabel(clip.source, clip.screening.status);
    $("tag").title = t(clip.screening.reason);
  }
}
function showClip() {
  clipLabels();
  $("name").textContent = $("name").title = clip.name;
  $("activeSource").textContent = sources[clip.source].label;
  $("fps").textContent = clip.fps + " Hz";
  $("variant").hidden = !clip.alternate;
  $("variant").value = clip.variant;
  $("kind").textContent = clip.kind === "G1" ? "Unitree G1" : "Noetix N2";
  $("seek").max = $("frame").max = $("max").textContent = clip.frames-1;
  $("duration").textContent = stamp(clip.seconds,true);
  $("height").innerHTML = '<span id="hz" class="human"></span><span id="rz" class="robot"></span>';
  $("ticks").replaceChildren();
  for (let i=0; i<=8; i++) {
    const tick = document.createElement("span");
    const t = (clip.frames-1)*i/8/clip.fps;
    tick.textContent = clip.seconds < 15 ? t.toFixed(1)+"s" : stamp(t);
    $("ticks").append(tick);
  }
  for (const button of modes) {
    button.disabled = button.dataset.mode !== "robot" && !clip.human ||
      button.dataset.mode !== "human" && !clip.robot;
  }
  highlight(false);
}
function refresh() {
  $("busy").hidden = !state.busy;
  const segment = $("interval"), mark = $("mark");
  const percent = frame => frame * 100 / (clip.frames - 1) + "%";
  segment.hidden = state.a == null;
  if (!segment.hidden) {
    segment.style.left = percent(state.a);
    segment.style.width = percent((state.b ?? state.a) - state.a);
  }
  mark.classList.toggle("active", state.a != null);
  mark.textContent = state.a == null ? "A–B" : t(state.b == null ? "设终点" : "清除");
  if (state.a == null) mark.title = t("标记区间起点 (B)");
  else if (state.b == null) mark.title = language === "en"
    ? "Start at frame " + state.a + ". Pick another frame to end or this one to cancel."
    : "起点为第 " + state.a + " 帧，选择另一帧设为终点，原帧点击可取消";
  else mark.title = language === "en"
    ? "Clear loop from frame " + state.a + " to " + state.b + " (B)"
    : "清除区间 " + state.a + " – " + state.b + " 帧 (B)";
  $("center").classList.toggle("active",state.center);
  $("gridBtn").classList.toggle("active",state.grid);
  $("loopBtn").classList.toggle("active",state.loop);
  $("playBtn").querySelector("use").setAttribute("href",state.playing ? "#pause" : "#play");
  $("speed").value = state.speed+"×";
  $("view").value = state.view;
  $("humanTag").hidden = $("hz").hidden = state.mode === "robot";
  $("robotTag").hidden = $("rz").hidden = state.mode === "human";
  for (const button of modes) button.classList.toggle("active",button.dataset.mode===state.mode);
  $("status").querySelector("span").textContent = t($("status").classList.contains("off")
    ? "正在重连" : state.center ? "根节点居中" : "保留位移");
}
$("language").onclick = () => {
  language = language === "en" ? "zh" : "en";
  const url = new URL(location.href);
  url.searchParams.set("lang", language);
  history.replaceState(null, "", url);
  try { localStorage.setItem(languageKey, language); } catch {}
  translatePage();
  if (!$("notice").hidden) $("notice").textContent = t($("notice").dataset.message);
  if (sources) filterLabels();
  resultLabels();
  if (clip) {
    clipLabels();
    refresh();
  } else if ($("status").classList.contains("off")) {
    $("status").querySelector("span").textContent = t("正在重连");
  }
};
function connect() {
  socket = new WebSocket("ws://"+location.host+"/control");
  socket.onmessage = e => {
    const data = JSON.parse(e.data);
    if (data.error) return notice(data.error);
    $("status").classList.remove("off");
    const last = state;
    state = data;
    if (state.sources) sources = state.sources;
    if (state.clip) {
      clip = state.clip;
      showClip();
      if (state.sources) {
        $("source").replaceChildren(...Object.entries(sources).map(([k,v])=>new Option(v.label + " · " + count(v.size), k)));
        const preset = new URLSearchParams(location.search.replaceAll("&amp;", "&"));
        if (!preset.has("source") && !preset.has("support") && state.filters) {
          for (const [key,value] of Object.entries(state.filters)) preset.set(key,value);
        }
        const fallback = preset.has("support") && sources["BONES-SEED"] ? "BONES-SEED" : clip.source;
        $("source").value = Object.hasOwn(sources,preset.get("source")) ? preset.get("source") : fallback;
        selectSource(preset);
      }
    }
    if (state.clip || state.mode !== last?.mode) plot();
    if (state.clip || ["a","b","busy","center","grid","loop","mode","speed","view","playing"].some(k=>state[k]!==last?.[k])) refresh();
    if (!dragging) showFrame(state.frame);
  };
  socket.onclose = () => {
    $("status").classList.add("off");
    $("status").querySelector("span").textContent = t("正在重连");
    setTimeout(connect,1000);
  };
}
for (const button of modes) button.onclick = () => send("mode",button.dataset.mode);
$("variant").onchange = () => send("load", clip.id, $("variant").value);
$("view").onchange = () => send("view",$("view").value);
$("resetView").onclick = () => send("view",state.view);
$("center").onclick = () => send("center",!state.center);
$("gridBtn").onclick = () => send("grid",!state.grid);
$("mark").onclick = () => send("mark");
$("loopBtn").onclick = () => send("loop",!state.loop);
$("playBtn").onclick = () => send("play",!state.playing);
$("speed").onchange = () => send("speed",parseFloat($("speed").value));
$("back").onclick = () => send("seek",state.frame-1);
$("forward").onclick = () => send("seek",state.frame+1);
$("frame").onchange = () => {
  const n = Math.min(clip.frames-1,Math.max(0,Math.round(Number($("frame").value))));
  $("frame").value = n;
  send("seek",n);
};
$("frame").onkeydown = e => { if(e.key==="Enter") $("frame").blur(); };
$("seek").oninput = e => {
  const f = Number(e.target.value);
  dragging = true;
  showFrame(f);
  if (!seekTimer) seekTimer = setTimeout(() => {
    send("seek",Number($("seek").value));
    seekTimer = null;
  },40);
};
$("seek").onchange = () => {
  dragging = false;
  clearTimeout(seekTimer);
  seekTimer = null;
  send("seek",Number($("seek").value));
};
$("tag").onclick = $("details").onclick = () => {
  const paths = $("paths");
  paths.replaceChildren();
  for (const [label,v] of [["动作",clip.name],["类别",clip.category],
      [clip.source==="N2"?"原片筛选结果（未独立评估 N2 窗口）":"平地训练筛选",clip.screening && (t(supportLabels[clip.screening.status])+" · "+t(clip.screening.reason))],
      ["G1 轨迹 · 各项最长连续时段",t(clip.screening?.timing)],
      ["原始动作标注",clip.screening?.evidence],
      ["人体 BVH",clip.bvh],[clip.kind,clip.path],
      ["原片起点",clip.source==="N2" ? clip.start+" s" : ""],
      ["帧率",clip.source==="SONIC" ? t("按 50 Hz 播放（索引未标注）") : clip.fps+" Hz"],
      ["快捷键",t("空格 播放或暂停　← / → 逐帧　B 标记区间　R 重置视角")]]) {
    if (!v) continue;
    const title=document.createElement("div"),value=document.createElement("code");
    title.textContent=t(label);
    value.textContent=v;
    paths.append(title,value);
  }
  $("infoBox").showModal();
};
function keys(e) {
  if (!state || e.altKey || e.ctrlKey || e.metaKey || $("infoBox").open ||
      ["SELECT","TEXTAREA"].includes(e.target.tagName) ||
      (e.target.tagName==="INPUT" && e.target.type!=="range")) return;
  const action = {Space:"playBtn", ArrowLeft:"back", ArrowRight:"forward", KeyR:"resetView", KeyB:"mark"}[e.code];
  if (action) {
    e.preventDefault();
    e.stopPropagation();
    if (!e.repeat || e.code.startsWith("Arrow")) $(action).click();
  }
}
document.addEventListener("keydown", keys, true);
$("scene").onload = () => {
  const doc = $("scene").contentDocument;
  const style = doc.createElement("style");
  style.textContent = '[data-testid="floating-panel"], .mantine-Paper-root:has(.mantine-ScrollArea-root), #webgl-software-rendering {display:none!important}';
  doc.head.append(style);
  doc.addEventListener("keydown",keys,true);
};
$("scene").src="/scene";
connect();
