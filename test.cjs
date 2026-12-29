const { JSDOM } = require("jsdom");
const fs = require("node:fs"),
  assert = require("node:assert/strict");
const { window: w } = new JSDOM(fs.readFileSync("public/index.html", "utf8"), {
  url: "https://example.org/",
  runScripts: "outside-only",
});
const $ = (s) => w.document.querySelector(s);
const count = (s) => w.document.querySelectorAll(s).length;
w.scrollTo = () => {};
const motion = new w.EventTarget();
motion.matches = true;
w.matchMedia = () => motion;
w.HTMLDialogElement.prototype.showModal = function () {
  this.open = true;
};
w.eval(
  ["catalog", "app"]
    .map((file) => fs.readFileSync("public/" + file + ".js", "utf8"))
    .join("\n"),
);
const videos = require("./data/videos.json"),
  issues = require("./data/issues.json");
const total = new Set([...videos, ...issues].map((e) => e.number)).size;
assert.equal(count("article"), issues[0].projects.length);
for (const img of w.document.querySelectorAll("article .logo img")) {
  assert.ok(fs.existsSync("public/" + img.getAttribute("src")));
  assert.equal(img.alt, "");
}
const cat = $(".mascot img");
assert.equal(cat.getAttribute("src"), "cat.png");
motion.matches = false;
motion.dispatchEvent(new w.Event("change"));
assert.equal(cat.getAttribute("src"), "cat.gif");
$(".mascot").click();
assert.equal(cat.getAttribute("src"), "cat.png");
$(".mascot").click();
assert.equal(cat.getAttribute("src"), "cat.gif");
$(".save").click();
assert.equal(JSON.parse(w.localStorage.picks)[0], issues[0].projects[0]);
$(".switch button:last-child").click();
assert.ok($(".grid.list"));
$(".hero button").click();
assert.equal(count(".repo"), issues[0].projects.length);
function page(hash) {
  w.location.hash = hash;
  w.onhashchange();
}
page("saved");
assert.equal(count("article"), 1);
w.document.querySelector("dialog").open = false;
$(".save").click();
assert.equal(count("article"), 0);
page("archive");
assert.equal(count(".episode"), 12);
while ($("#more").style.display !== "none") $("#more").click();
assert.equal(count(".episode"), total);
for (const select of [".number"])
  assert.equal(
    new Set(
      [...w.document.querySelectorAll(select)].map(
        (n) => n.src || n.textContent,
      ),
    ).size,
    total,
  );
$("#filter").value = "111";
$("#filter").oninput();
assert.equal(count(".episode"), 1);
$(".episode").click();
assert.ok($("iframe").src.includes("MreEoXnLysc"));
const openIssue = (n) => {
  $("#filter").value = String(n);
  $("#filter").oninput();
  assert.equal(count(".episode"), 1);
  $(".episode").click();
};
openIssue(143);
assert.match($("iframe").src, /sc-jtlUkm-8/);
assert.equal(count(".repo"), 5);
assert.equal(
  $(".credits a").href,
  "https://itcoffee66.github.io/githubweekly/143.html",
);
openIssue(142);
assert.match($("iframe").src, /xmRKlzMYS_w/);
assert.equal(count(".repo"), 5);
$('[data-platform="Bilibili"]').click();
assert.match($("iframe").src, /bvid=BV1WiUvzLE1o&cid=44565925103/);
openIssue(141);
assert.match($("iframe").src, /_NIE5FS_tF8/);
$('[data-platform="Bilibili"]').click();
assert.match($("iframe").src, /bvid=BV18GyPzdEiH&p=1/);
assert.equal(count(".repo"), 5);
$(".repo .save").click();
assert.equal($(".repo .save").getAttribute("aria-pressed"), "true");
openIssue(123);
assert.match($("iframe").src, /bilibili/);
assert.equal(count(".players button"), 1);
$("#language").click();
page("archive");
openIssue(143);
assert.match($("iframe").src, /bvid=BV11dSgzEEtt&cid=44776816768/);
assert.equal($(".players a").href, "https://www.bilibili.com/video/BV11dSgzEEtt/");
assert.match($(".credits a").textContent, /阅读原文/);
openIssue(141);
assert.match($("iframe").src, /bilibili/);
openIssue(videos.find((v) => v.youtube && !v.bilibili).number);
assert.match($("iframe").src, /youtube/);
$("#filter").value = "paper-orchestra";
$("#filter").oninput();
assert.match($(".episode").textContent, /140/);
assert.match($("h2").textContent, /往期/);
$("#search").click();
$("#query").value = "AutoClip";
$("#query").oninput();
assert.equal($(".hit a").href, "https://github.com/zhouxiaoka/autoclip");
$("#query").value = "stablyai/orca";
$("#query").oninput();
assert.match($(".hit .refs").textContent, /HelloGitHub/);
assert.match($(".hit .refs").textContent, /IT咖啡馆/);
w.close();
console.log(
  "Passed homepage, bookmarks, layout, archive, video URLs, translation and search",
);
