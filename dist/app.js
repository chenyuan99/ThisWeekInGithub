const ids =
  `4RzqzPSzkI0 7qsGrBPO8DI NqH_t_Rb1Bk eBXnZIc7Qn8 w6Ytka1DzX4 EoCuFCx3e_A bWrwj_5ojOE Dzunb_wETZ8 -_O7ZM7JXuM 1lDShEqrVTA Dm6nICXTbeI do0FlKamnjE DrbSC84opa8 FggtJgKoIYg eKKyO3r8m2k DYpheAFsZr8 US6k7BKG6O4 SLVJDETfXOA SlFOeKksWYg 6Z1TfY5ixQI 1k-vsq048Ug DvJDASheiuo 5q5Xi-lbTT4 Y6cfdIo4GEQ MYLoT-EXKxo KK7JodGu5gs LQUxCX2KKSs Kq88gZUm3v4 h7bRlK7-DMY uBq5i4NSoS4 -M4Kt9DoJUM 9WyLopJr29Y DZrlDPH-jsQ btdtHAUc-tc TrPwZaphgOU YkXUV2B7WUQ tAz-8ku7MsU eDnH3cxWr3o eGIh0E4FDLY lhZ9srdYD6k LxAp2v2BIaY zVJSZc32uKM ET_ji6iHyyw EMf5Y4vaOM8 yzLRWCTPS8c 4M4K5wDNs2k tg9RD4yLGG4 d7z7bjlSeYc EE1-H_q1KSs RzWyeJuJJgg N9ph6HD1bPQ wk3tZLB3SDQ s60Swu9erTo RKEo7X9jo0c V7gFlTzJDts OTGShtbX1eU jGdlBdPAYl8 MUmwpTvOfd4 L7P2DOSztZE MReodrJJ__M LylZhmCFlv4 Hqdbzu2n-N4 wx8GElmdN9k NioVrC1zYv8 mVAKTVT9n1M tOCv94b577k pigryECWMWk KuGGHX5mTEY QN0kblcyHZE Ck7u7Pc51IU Nc4t3Hnrjfw 6tmCSKDBeWs oBDgOIw1z1s Kc7GjB2Ptpc nArYA1aergw Jdq59DTiyGI TeifItj0tDI FMKQHHJyn2k Ph79t5upNM4 pjQftatKpjc SX52I3NojV0 mtmhG-fobvY sHuKFFUzMXY JQ3IVYUxlwI qqNKnqFjCAc gpBmJDdZguc ZPsVbUJ-0-s uUGNDRQjKY0 AVohqUFGIHU P2lqzRLomQI 5D-Vye45dXc LKU2neZg8-s Q_yROwbr8z0 pHF7s-oOTx0 F4t1h0izsTA HBOcjqCWVh8 O3Gl0yxs2Pw iBGVMcXnkWo MreEoXnLysc I1A0O2TCwlU jjtfs8lug2s 7CcdgvKJTzI KbZHF8s3CQA lxPHok-Jqeg Oruwe_eBbfw 6OTbcHwjxFc Znn0gU6FBh0 ENzar8HIf1g 7PKGa1L2nGw 1Yw0CEJnnS4 g2k5a4FvBS8 yEQfbuFT3B0 TY4JQhwEm1s rLymrqM9vCI KDz1RpudZ1o uBuBebzHd-U OzFszgfi5eI q7HMQLM93qY K_2Lu41SEuw n8jL89H5d-c 1QpE9zu-MFI Qx4mrAfCs08 aZOuB8kQ_Yw LvyC-FTblTM JZcIzxi3zwk _NIE5FS_tF8`
    .split(" ")
    .reverse();
const numbers = [
  19, 20, 1, 21, 22, 23, 2, 24, 25, 26, 27, 28, 29, 30, 3, 31, 32, 33, 34, 35,
  36, 37, 38, 39, 40, 41, 4, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54,
  55, 2024, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72,
  73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91,
  92, 93, 94, 95, 96, 97, 98, 2025, 99, 100, 101, 102, 103, 104, 105, 106, 107,
  108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122,
  124, 126, 127, 128, 129, 130, 131, 132, 134, 135, 136, 137, 138, 139, 140,
  141,
].reverse();
const topics = [
  [
    "FreeHand, AutoClip, Orca, CrossDesk & OpenUI",
    "智能体、视频剪辑、远程桌面与生成式 UI",
  ],
  ["Are video models having a DeepSeek moment?", "视频模型的 DeepSeek 时刻？"],
  [
    "Open ledgers, agent protocols and frontend guides",
    "开源账本、智能体通信协议与前端指南",
  ],
  [
    "Agent workbenches, web crawling and Meta design",
    "多智能体编程工作台、爬虫与 Meta 设计系统",
  ],
  ["DeepSeek SuperAgent explained", "快速看懂 DeepSeek SuperAgent"],
  [
    "Running DeepSeek with limited GPU memory",
    "用内存和 SSD 在小显卡上运行 DeepSeek",
  ],
  [
    "An IDE for artists, AI slides and virtual pets",
    "艺术家的 IDE、AI 幻灯片和虚拟宠物",
  ],
];
const projects = [
  [
    "FreeHand",
    "microsoft/FreeHand",
    "AI agents",
    "智能体",
    "A minimal framework from Microsoft for running AI agents and connecting them to tools.",
    "微软的轻量级智能体框架，用于运行智能体并连接工具。",
    "#f5f4ef",
    '<path fill="#f35325" d="M2 2h9v9H2z"/><path fill="#81bc06" d="M13 2h9v9h-9z"/><path fill="#05a6f0" d="M2 13h9v9H2z"/><path fill="#ffba08" d="M13 13h9v9h-9z"/>',
  ],
  [
    "AutoClip",
    "zhouxiaoka/autoclip",
    "Video",
    "视频",
    "Turn long videos into short clips with AI that picks out highlights and cuts them into segments.",
    "用 AI 识别长视频中的精彩段落，自动剪成短片。",
    "#e9e2ff",
    '<path fill="#7242dd" d="M3 3l15 9-15 9zM16 3h5v5h-5zM16 16h5v5h-5z"/>',
  ],
  [
    "Orca",
    "stablyai/orca",
    "AI agents",
    "智能体",
    "Run multiple coding agents in parallel and coordinate their work from one place.",
    "同时运行多个编程智能体，在一处协调各自的任务。",
    "#d8edff",
    '<path fill="#1458ae" d="M1 16Q3 8 12 8L9 3Q15 3 17 9Q20 10 22 7Q22 12 19 14Q16 22 1 16"/><ellipse cx="8" cy="13" rx="3" ry="1.4" fill="white"/>',
  ],
  [
    "CrossDesk",
    "kunkundi/crossdesk",
    "Remote desktop",
    "远程桌面",
    "Connect to another computer and control its desktop across operating systems.",
    "跨系统连接另一台电脑，远程操作桌面。",
    "#ddf3df",
    '<path stroke="#278450" stroke-width="2" fill="none" d="M2 4h20v13H2zM7 21h10M12 17v4M6 11h12l-4-4"/>',
  ],
  [
    "OpenUI",
    "thesysdev/openui",
    "Frontend",
    "前端",
    "Render AI responses as interactive interfaces so users can work with the results directly.",
    "把 AI 回复渲染成交互界面，让用户直接操作结果。",
    "#ffe2cf",
    '<path fill="#ec6427" d="M2 2h20v6H2zm0 8h8v12H2zm10 0h10v12H12z"/>',
  ],
];
const $ = (s) => document.querySelector(s),
  main = $("main"),
  art = $("canvas"),
  dialog = $("dialog"),
  body = $("#body");
let zh = false,
  list = false,
  saved = new Set(),
  limit = 12;
try {
  zh = localStorage.lang === "zh";
  saved = new Set(JSON.parse(localStorage.picks || "[]"));
} catch {}
const t = (a, b) => (zh ? b : a);
const icon = (d, f = "none") =>
  `<svg aria-hidden="true" viewBox="0 0 24 24" fill="${f}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
$("#search").innerHTML = icon(
  "M16 16l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0",
);
function card([name, path, en, cn, desc, translation, color, logo]) {
  return `<article><div class="row"><div class="logo" style="background:${color}"><svg viewBox="0 0 24 24">${logo}</svg></div>
 <button class="save" data-save="${path}" aria-label="${t("Save", "收藏")} ${name}" aria-pressed="${saved.has(path)}">${icon("M5 4Q5 3 6 3H18Q19 3 19 4V21L12 16 5 21Z")}</button></div>
 <div><h3><a href="https://github.com/${path}" target="_blank" rel="noopener">${name}</a></h3><span class="owner">${path}</span></div>
 <p>${t(desc, translation)}</p><div class="links"><span class="tag">${t(en, cn)}</span><a href="https://github.com/${path}" target="_blank" rel="noopener">GitHub ↗</a></div></article>`;
}
function label(i) {
  return numbers[i] > 2000
    ? numbers[i] + t(" year in review", " 年度回顾")
    : t("Issue #", "第 ") + numbers[i] + t("", " 期");
}
function title(i) {
  return topics[i] ? t(...topics[i]) : "";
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
    main.innerHTML = `<div class="heading"><h2>${t("Episode archive", "往期视频")} <small>/ ${ids.length}</small></h2></div><input type="search" id="filter" placeholder="${t("Filter by issue number or recent topic", "按刊号或近期主题筛选")}"><div class="grid"></div><button class="btn" id="more">${t("Load more", "加载更多")}</button>`;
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
  const items = projects.filter((p) => week || saved.has(p[1]));
  main.innerHTML =
    (week
      ? `<section class="hero"><div><div class="meta">${label(0)}<i></i>${t("Dec 12, 2026", "2026 年 12 月 12 日")}</div>
 <h1>This Week<br>in GitHub<span>.</span></h1>
 <p>${t("Five open source projects worth exploring this week.", "每周精选五个值得一试的开源项目。")}</p>
 <div class="actions"><button class="btn" data-play="0">${icon("M5 3L20 12 5 21Z", "currentColor")}${t("Watch episode", "观看本期")}</button><span class="duration">8:38 · ${t("Mandarin", "普通话")}</span></div></div></section>`
      : "") +
    `<div class="heading"><h2>${week ? t("This week’s picks", "本周精选") : t("Saved projects", "我的收藏")} <small>/ ${String(items.length).padStart(2, "0")}</small></h2><div class="switch">
 <button aria-label="Grid" class="${list ? "" : "on"}">${icon("M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z")}</button>
 <button aria-label="List" class="${list ? "on" : ""}">${icon("M3 5h2m4 0h12M3 12h2m4 0h12M3 19h2m4 0h12")}</button></div></div>
 <div class="grid ${list ? "list" : ""}">${items.map(card).join("") || `<a href="#week">${t("Bookmark a project from this week →", "去本周精选收藏项目 →")}</a>`}</div>`;
  if (week) {
    $(".hero").append(art);
    art.hidden = false;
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
    return numbers.flatMap((n, i) =>
      n === Number(q.trim().replace("#", "")) ? [i] : [],
    );
  return ids
    .map((_, i) => i)
    .filter((i) =>
      (label(i) + " " + (topics[i] || []).join(" "))
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
    );
}
function archive() {
  const found = matching($("#filter").value);
  $(".grid").innerHTML =
    found
      .slice(0, limit)
      .map(
        (i) =>
          `<button class="episode" data-play="${i}"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/${ids[i]}/mqdefault.jpg"><span class="number">▶ ${label(i)}</span>${title(i)}</button>`,
      )
      .join("") || t("No matching videos", "没有匹配的视频");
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
    render();
  }
  if (play !== undefined)
    modal(
      label(+play) + " · IT咖啡馆",
      `<iframe title="IT咖啡馆" allow="autoplay; fullscreen; picture-in-picture" src="https://www.youtube-nocookie.com/embed/${ids[play]}?autoplay=1"></iframe><p>${title(+play)}</p><a target="_blank" rel="noopener" href="https://www.youtube.com/watch?v=${ids[play]}">${t("Watch on YouTube", "在 YouTube 观看")} ↗</a>`,
    );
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
        .filter((p) => p.slice(0, 6).join(" ").toLowerCase().includes(q))
        .map(
          ([name, path]) =>
            `<a class="hit" href="https://github.com/${path}" target="_blank" rel="noopener">${name} ↗</a>`,
        )
        .join("") +
        matching(q)
          .map(
            (i) =>
              `<button class="hit" data-play="${i}">▶ ${label(i)} · ${title(i) || "IT咖啡馆"}</button>`,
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
