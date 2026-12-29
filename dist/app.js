const { episodes, projects } = catalog;
const projectMap = new Map(projects.map((p) => [p.path, p]));
const current = episodes.findIndex((e) => e.projects?.length);
const featured = episodes[current];
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const displayName = (p) => p.name || p.path.split("/")[1];
const hasVideo = (e) => !!(e.youtube || e.bilibili);
const $ = (s) => document.querySelector(s),
  main = $("main"),
  dialog = $("dialog"),
  body = $("#body");
const art = document.createElement("button");
art.innerHTML = '<img width="176" height="97" alt=""><span aria-hidden="true"></span>';
const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
let paused = motion.matches;
function updateCat() {
  const label = paused
    ? t("Play pixel cat animation", "播放像素猫动画")
    : t("Pause pixel cat animation", "暂停像素猫动画");
  art.className = paused ? "mascot paused" : "mascot";
  art.title = label;
  art.setAttribute("aria-label", label);
  art.firstChild.src = paused ? "cat.png" : "cat.gif";
  art.lastChild.textContent = paused ? "▶" : "Ⅱ";
}
art.onclick = () => {
  paused = !paused;
  updateCat();
};
motion.addEventListener("change", () => {
  paused = motion.matches;
  updateCat();
});
let zh = false,
  list = false,
  saved = new Set(),
  limit = 12;
try {
  zh = localStorage.lang
    ? localStorage.lang === "zh"
    : /^zh/i.test(navigator.language);
  saved = new Set(JSON.parse(localStorage.picks || "[]"));
} catch {}
const t = (a, b) => (zh ? b : a);
const icon = (d, f = "none") =>
  `<svg aria-hidden="true" viewBox="0 0 24 24" fill="${f}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
$("#search").innerHTML = icon(
  "M16 16l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0",
);
function references(p) {
  return Object.entries(p.citations)
    .map(([creator, items]) => {
      const label = creator === "hellogithub" ? "HelloGitHub" : "IT咖啡馆";
      return items
        .map(
          (item) =>
            `<a href="${item.source}" target="_blank" rel="noopener">${label} #${item.number} ↗</a>`,
        )
        .join(" · ");
    })
    .join(" · ");
}
function card(p) {
  const { path, color = "#f1eee6", logo = "" } = p;
  const name = displayName(p);
  const [en, cn] = p.category || ["Open source", "开源项目"];
  const [desc, translation] = p.description || ["", ""];
  return `<article><div class="row"><div class="logo" style="background:${color}">${p.icon ? `<img src="icons/${p.icon}" width="48" height="48" alt="">` : logo ? `<svg viewBox="0 0 24 24">${logo}</svg>` : name.slice(0, 2).toUpperCase()}</div>
 <button class="save" data-save="${path}" aria-label="${t("Save", "收藏")} ${name}" aria-pressed="${saved.has(path)}">${icon("M5 4Q5 3 6 3H18Q19 3 19 4V21L12 16 5 21Z")}</button></div>
 <div><h3><a href="https://github.com/${path}" target="_blank" rel="noopener">${name}</a></h3><span class="owner">${path}</span></div>
 <p>${t(desc, translation)}</p><div class="links"><span class="tag">${t(en, cn)}</span><a href="https://github.com/${path}" target="_blank" rel="noopener">GitHub ↗</a></div><div class="refs">${references(p)}</div></article>`;
}

function label(i) {
  const n = episodes[i].number;
  return [2024, 2025].includes(n)
    ? n + t(" year in review", " 年度回顾")
    : t("Issue #", "第 ") + n + t("", " 期");
}
function title(i) {
  const e = episodes[i];
  return esc(
    e.topics
      ? t(...e.topics)
      : zh && e.title
        ? e.title
        : e.projects
            ?.map((path) => displayName(projectMap.get(path)))
            .join(", ") || "",
  );
}
function platform(e) {
  return e.bilibili && (zh || !e.youtube) ? "Bilibili" : "YouTube";
}
function dateText(e) {
  return new Date(e.date).toLocaleDateString(t("en-US", "zh-CN"), {
    year: "numeric",
    month: "short",
    day: "numeric",
    timeZone: "UTC",
  });
}
function bookmark(path) {
  return `<button class="save" data-save="${path}" aria-pressed="${saved.has(path)}" aria-label="${t("Save", "收藏")} ${path}">${icon("M5 4Q5 3 6 3H18Q19 3 19 4V21L12 16 5 21Z")}</button>`;
}
function showIssue(i, provider = platform(episodes[i])) {
  const e = episodes[i],
    yt = provider === "YouTube";
  const url = yt
    ? "https://www.youtube.com/watch?v=" + e.youtube
    : "https://www.bilibili.com/video/" + e.bilibili + "/";
  const embed = yt
    ? "https://www.youtube-nocookie.com/embed/" + e.youtube + "?autoplay=1"
    : "https://player.bilibili.com/player.html?bvid=" +
      e.bilibili +
      (e.bilibiliCid ? "&cid=" + e.bilibiliCid : "&p=1") +
      "&autoplay=1";
  const choices = ["YouTube", "Bilibili"].filter((p) => e[p.toLowerCase()]);
  const controls = choices
    .map(
      (p) =>
        `<button data-platform="${p}" data-play="${i}" aria-pressed="${p === provider}">${p}</button>`,
    )
    .join("");
  const player = hasVideo(e)
    ? `<div class="players">${controls}<a href="${url}" rel="noopener" target="_blank">${t("Open", "打开")} ${provider} ↗</a></div>
 <iframe title="IT咖啡馆 · ${provider}" allow="autoplay; fullscreen; picture-in-picture" src="${embed}"></iframe>`
    : "";
  const source = e.source?.startsWith("https://itcoffee66.github.io/")
    ? `<a target="_blank" rel="noopener" href="${e.source}">${t("Original article", "阅读原文")} ↗</a>`
    : "";
  const repos = (e.projects || [])
    .map(
      (path) =>
        `<div class="repo"><a href="https://github.com/${path}" target="_blank" rel="noopener">${path} ↗</a>${bookmark(path)}</div>`,
    )
    .join("");
  modal(
    label(i) + " · IT咖啡馆",
    player +
      `<p>${title(i)}</p>${repos}<div class="row credits">${e.date ? dateText(e) : ""} ${source}</div>`,
  );
  dialog.scrollTop = 0;
}
function render() {
  const page = ["#week", "#archive", "#saved"].indexOf(location.hash),
    week = page < 1;
  document.documentElement.lang = t("en", "zh-CN");
  $("#language").textContent = t("中文", "EN");
  $("footer span").textContent = t(
    "Independent digest · Videos by IT咖啡馆",
    "独立周刊 · 视频来自 IT咖啡馆",
  );
  $("footer a").textContent = t("YouTube playlist ↗", "完整播放列表 ↗");
  document.querySelectorAll("nav a").forEach((a, i) => {
    a.classList.toggle("active", i === Math.max(0, page));
    a.textContent = t(
      ["This week", "Archive", "Saved"][i],
      ["本周", "往期", "收藏"][i],
    );
  });
  if (page === 1) {
    main.innerHTML = `<div class="heading"><h2>${t("Issue archive", "往期内容")} <small>/ ${episodes.length}</small></h2></div><input type="search" id="filter" placeholder="${t("Find an issue, project or topic", "搜索刊号、项目或主题")}"><div class="grid"></div><button class="btn" id="more">${t("Load more", "加载更多")}</button>`;
    $("#filter").oninput = () => {
      limit = 12;
      archive();
    };
    $("#more").onclick = () => {
      limit += 12;
      archive();
    };
    archive();
    return;
  }
  const items = week
    ? featured.projects.map((path) => projectMap.get(path))
    : projects.filter((p) => saved.has(p.path));
  main.innerHTML =
    (week
      ? `<section class="hero"><div><div class="meta">${label(current)}<i></i>${dateText(featured)}</div>
 <h1>This Week<br>in GitHub<span>.</span></h1>
 <p>${t("Open source projects worth exploring this week.", "每周精选值得一试的开源项目。")}</p>
 <div class="actions"><button class="btn" data-play="${current}">${icon("M5 3L20 12 5 21Z", "currentColor")}${hasVideo(featured) ? t("Watch episode", "观看本期") : t("Read issue", "阅读本期")}</button><span class="duration">${[featured.youtube && "YouTube", featured.bilibili && "Bilibili"].filter(Boolean).join(" · ")}</span></div></div></section>`
      : "") +
    `<div class="heading"><h2>${week ? t("This week’s picks", "本周精选") : t("Saved projects", "我的收藏")} <small>/ ${String(items.length).padStart(2, "0")}</small></h2><div class="switch">
 <button aria-label="Grid" class="${list ? "" : "on"}">${icon("M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z")}</button>
 <button aria-label="List" class="${list ? "on" : ""}">${icon("M3 5h2m4 0h12M3 12h2m4 0h12M3 19h2m4 0h12")}</button></div></div>
 <div class="grid ${list ? "list" : ""}">${items.map(card).join("") || `<a href="#week">${t("Bookmark a project from this week →", "去本周精选收藏项目 →")}</a>`}</div>`;
  if (week) {
    $(".hero").append(art);
    updateCat();
  }
  document.querySelectorAll(".switch button").forEach(
    (b, i) =>
      (b.onclick = () => {
        list = !!i;
        render();
      }),
  );
}
function matching(q) {
  if (/^#?\d+$/.test(q.trim()))
    return episodes.flatMap(({ number: n }, i) =>
      n === Number(q.trim().replace("#", "")) ? [i] : [],
    );
  return episodes
    .map((_, i) => i)
    .filter((i) =>
      (
        label(i) +
        " " +
        [
          episodes[i].title,
          ...(episodes[i].topics || []),
          ...(episodes[i].projects || []),
        ].join(" ")
      )
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
    );
}
function cover(i) {
  const e = episodes[i];
  const fallback = `<span class="cover">${e.bilibili ? "Bilibili" : "IT咖啡馆"} · #${e.number}</span>`;
  return e.youtube
    ? `<img loading="lazy" alt="" src="https://i.ytimg.com/vi/${e.youtube}/mqdefault.jpg">` +
        fallback
    : fallback;
}
main.addEventListener(
  "error",
  (e) => {
    if (e.target.matches(".episode img")) e.target.remove();
  },
  true,
);
function archive() {
  const found = matching($("#filter").value);
  $(".grid").innerHTML =
    found
      .slice(0, limit)
      .map(
        (i) =>
          `<button class="episode" data-play="${i}">${cover(i)}<span class="number">${hasVideo(episodes[i]) ? "▶" : "☰"} ${label(i)}</span>${title(i)}</button>`,
      )
      .join("") || t("No matching issues", "没有匹配的内容");
  $("#more").style.display = found.length > limit ? "flex" : "none";
}
function modal(name, html) {
  $("form strong").textContent = name;
  body.innerHTML = html;
  if (!dialog.open) dialog.showModal();
}
dialog.onclose = () => body.replaceChildren();
document.onclick = (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  const { save, play } = b.dataset;
  if (save) {
    if (saved.has(save)) saved.delete(save);
    else saved.add(save);
    try {
      localStorage.picks = JSON.stringify([...saved]);
    } catch {}
    b.setAttribute("aria-pressed", String(saved.has(save)));
    if (!dialog.open || location.hash === "#saved") render();
  }
  if (play !== undefined) showIssue(+play, b.dataset.platform);
};
$("#language").onclick = () => {
  zh = !zh;
  try {
    localStorage.lang = t("en", "zh");
  } catch {}
  render();
};
$("#search").onclick = () => {
  modal(
    t("Search", "搜索"),
    `<input type="search" id="query" placeholder="${t("Projects and episodes", "搜索项目和视频")}"><div id="results"></div>`,
  );
  const input = $("#query");
  input.focus();
  input.oninput = () => {
    const q = input.value.trim().toLowerCase();
    $("#results").innerHTML =
      projects
        .filter((p) =>
          [
            p.path,
            p.name,
            ...Object.keys(p.citations),
            ...(p.category || []),
            ...(p.description || []),
          ]
            .join(" ")
            .toLowerCase()
            .includes(q),
        )
        .map(
          (p) =>
            `<div class="hit"><a href="https://github.com/${p.path}" target="_blank" rel="noopener">${p.path} ↗</a><div class="refs">${references(p)}</div></div>`,
        )
        .join("") +
        matching(q)
          .map(
            (i) =>
              `<button class="hit" data-play="${i}">${hasVideo(episodes[i]) ? "▶" : "☰"} ${label(i)} · ${title(i) || "IT咖啡馆"}</button>`,
          )
          .join("") || t("No results", "无结果");
  };
  input.oninput();
};
window.onhashchange = () => {
  render();
  scrollTo(0, 0);
};
render();
