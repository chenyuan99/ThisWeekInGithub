import {
  readdirSync,
  readFileSync,
  writeFileSync,
  mkdirSync,
  copyFileSync,
} from "node:fs";
import assert from "node:assert/strict";

const data = (name) =>
  JSON.parse(readFileSync("data/" + name + ".json", "utf8"));
const videos = data("videos"),
  issues = data("issues"),
  metadata = data("projects");
const byNumber = new Map(),
  paths = new Map();
function unique(rows, field) {
  const values = rows.map((r) => r[field]).filter((x) => x !== undefined);
  assert.equal(new Set(values).size, values.length, "Duplicate " + field);
}
unique(videos, "number");
unique(videos, "youtube");
unique(videos, "bilibili");
unique(videos, "bilibiliCid");
unique(issues, "number");
for (const v of videos) {
  assert(v.youtube || v.bilibili);
  if (v.youtube !== undefined) assert(/^[\w-]{11}$/.test(v.youtube));
  if (v.bilibili !== undefined) assert(/^BV[a-zA-Z0-9]{10}$/.test(v.bilibili));
  if (v.bilibiliCid !== undefined) {
    assert(v.bilibili && typeof v.bilibiliCid === "string");
    assert(/^[1-9]\d*$/.test(v.bilibiliCid));
  }
  if (v.topics)
    assert(
      v.topics.length === 2 && v.topics.every((s) => typeof s === "string"),
    );
  byNumber.set(v.number, v);
}
for (const issue of issues) {
  const { number, date, title, projects, source } = issue;
  assert(typeof title === "string" && title.trim());
  assert(
    /^\d{4}-\d{2}-\d{2}$/.test(date) &&
      new Date(date).toISOString().slice(0, 10) === date,
  );
  const video = byNumber.get(number);
  assert(
    source ===
      "https://itcoffee66.github.io/githubweekly/" + number + ".html" ||
      (video?.youtube &&
        source === "https://www.youtube.com/watch?v=" + video.youtube) ||
      (video?.bilibili &&
        source === "https://www.bilibili.com/video/" + video.bilibili + "/"),
  );
  assert(Array.isArray(projects) && projects.length > 0);
  const refs = projects.map((path) => {
    assert(
      /^[\w-]+\/[\w.-]+$/.test(path) &&
        ![".", ".."].includes(path.split("/")[1]),
      path,
    );
    const key = path.toLowerCase();
    if (!paths.has(key)) paths.set(key, path);
    return paths.get(key);
  });
  assert.equal(new Set(refs).size, refs.length);
  byNumber.set(number, {
    ...video,
    number,
    date,
    title,
    projects: refs,
    source,
  });
}
const episodes = [...byNumber.values()];
for (const e of episodes)
  assert(Number.isSafeInteger(e.number) && e.number > 0);
const year = (e) => [2024, 2025].includes(e.number);
// Keep annual recaps adjacent to their original playlist neighbours.
const rank = (e) => (year(e) ? (e.number === 2024 ? 55.5 : 98.5) : e.number);
episodes.sort((a, b) => rank(b) - rank(a));
// Preserve every citation, but count each creator only once per repository.
const citations = new Map();
function cite(creator, issue) {
  for (const ref of issue.projects) {
    assert(
      /^[a-z0-9-]+\/[a-z0-9_.-]+$/i.test(ref) &&
        ![".", ".."].includes(ref.split("/")[1]),
    );
    const key = ref.toLowerCase();
    if (!paths.has(key)) paths.set(key, ref);
    if (!citations.has(key)) citations.set(key, {});
    const byCreator = citations.get(key);
    (byCreator[creator] ??= []).push({
      number: issue.number,
      source: issue.source,
    });
  }
}
for (const issue of issues) cite("itcoffee66", issue);
for (const file of readdirSync("data/hellogithub")
  .filter((f) => f.endsWith(".json"))
  .sort()) {
  const issue = data("hellogithub/" + file.slice(0, -5));
  assert(Number.isSafeInteger(issue.number) && file === issue.number + ".json");
  assert(
    issue.source ===
      "https://hellogithub.com/periodical/volume/" + issue.number,
  );
  assert(
    issue.projects.length > 0 &&
      new Set(issue.projects.map((p) => p.toLowerCase())).size ===
        issue.projects.length,
  );
  cite("hellogithub", issue);
}
const discovered = data("icons");
for (const [repo, entry] of Object.entries(discovered)) {
  assert(paths.has(repo) && /^auto-[a-f0-9]{24}\.png$/.test(entry.icon));
  assert(entry.source.startsWith("https://github.com/" + repo + "/blob/"));
  assert(/\/blob\/[a-f0-9]{40}\/[a-z0-9_./-]+\.png$/i.test(entry.source));
}
const curated = new Map(Object.entries(metadata).map(([p, m]) => [p.toLowerCase(), m]));
const projects = [...paths.values()].map((path) => {
  const key = path.toLowerCase();
  const details = curated.get(key);
  const fallback = details?.icon || details?.logo ? undefined : discovered[key]?.icon;
  return {
    path,
    ...(fallback && { icon: fallback }),
    ...details,
    citations: citations.get(key),
  };
});
assert(issues.length && projects.length);
mkdirSync("public", { recursive: true });
for (const { icon } of projects) {
  if (icon === undefined) continue;
  assert(typeof icon === "string" && /^[a-z0-9-]+[.](png|svg)$/.test(icon));
  mkdirSync("public/icons", { recursive: true });
  copyFileSync("dist/icons/" + icon, "public/icons/" + icon);
}
for (const file of ["index.html", "cat.gif", "cat.png", "app.js", "style.css"])
  copyFileSync("dist/" + file, "public/" + file);
writeFileSync(
  "public/catalog.js",
  "const catalog = " +
    JSON.stringify({ episodes, projects }).replaceAll("<", "\\u003c") +
    ";\n",
);
console.log(
  episodes.length,
  "archive entries,",
  issues.length,
  "written issues,",
  projects.length,
  "unique repositories",
);
