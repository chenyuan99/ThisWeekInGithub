import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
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
unique(issues, "number");
for (const v of videos) {
  assert(v.youtube || v.bilibili);
  if (v.youtube !== undefined) assert(/^[\w-]{11}$/.test(v.youtube));
  if (v.bilibili !== undefined) assert(/^BV[a-zA-Z0-9]{10}$/.test(v.bilibili));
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
const projects = [...paths.values()].map((path) => ({
  path,
  ...metadata[path],
}));
assert(issues.length && projects.length);
mkdirSync("public", { recursive: true });
for (const file of ["index.html", "art.js", "app.js", "style.css"])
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
