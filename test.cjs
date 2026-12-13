const { JSDOM } = require("jsdom");
const fs = require("node:fs"),
  assert = require("node:assert/strict");
const { window: w } = new JSDOM(fs.readFileSync("dist/index.html", "utf8"), {
  url: "https://example.org/",
  runScripts: "outside-only",
});
const $ = (s) => w.document.querySelector(s);
const count = (s) => w.document.querySelectorAll(s).length;
w.scrollTo = () => {};
w.HTMLCanvasElement.prototype.getContext = () => ({ fillRect() {} });
w.HTMLDialogElement.prototype.showModal = function () {
  this.open = true;
};
for (const file of ["art", "app"])
  w.eval(fs.readFileSync("dist/" + file + ".js", "utf8"));
assert.equal(count("article"), 5);
$(".save").click();
assert.equal(JSON.parse(w.localStorage.picks)[0], "microsoft/FreeHand");
$(".switch button:last-child").click();
assert.ok($(".grid.list"));
$(".hero button").click();
assert.ok($("iframe").src.includes("_NIE5FS_tF8"));
function page(hash) {
  w.location.hash = hash;
  w.onhashchange();
}
page("saved");
assert.equal(count("article"), 1);
$(".save").click();
assert.equal(count("article"), 0);
page("archive");
assert.equal(count(".episode"), 12);
while ($("#more").style.display !== "none") $("#more").click();
assert.equal(count(".episode"), 126);
for (const select of ["img", ".number"])
  assert.equal(
    new Set(
      [...w.document.querySelectorAll(select)].map(
        (n) => n.src || n.textContent,
      ),
    ).size,
    126,
  );
$("#filter").value = "111";
$("#filter").oninput();
assert.equal(count(".episode"), 1);
$(".episode").click();
assert.ok($("iframe").src.includes("MreEoXnLysc"));
$("#language").click();
assert.match($("h2").textContent, /往期/);
$("#search").click();
$("#query").value = "AutoClip";
$("#query").oninput();
assert.equal($(".hit").href, "https://github.com/zhouxiaoka/autoclip");
w.close();
console.log(
  "Passed homepage, bookmarks, layout, archive, video URLs, translation and search",
);
