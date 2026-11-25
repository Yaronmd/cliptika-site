// Static, local demos for whats-new.html. Sample data only: never reads the clipboard, files or anything on the device.
(function () {
  "use strict";
  var L = window.CLIPTIKA_L || function (t) { return t; };   // i18n.js
  var LOC = document.documentElement.lang === "en" ? undefined : document.documentElement.lang;   // localized pages: their own date format
  function pad(n) { return String(n).padStart(2, "0"); }
  function fakeUUID() { // deterministic per page load, for display only
    var h = "8f3c2a1e9b7d4c6fa2e15b0c7d9e3f41";
    return (h.slice(0, 8) + "-" + h.slice(8, 12) + "-" + h.slice(12, 16) + "-" + h.slice(16, 20) + "-" + h.slice(20)).toUpperCase();
  }
  var tpl = document.getElementById("wn-tpl"), out = document.querySelector("[data-wn-tpl-out]");
  function expand(s) {
    var d = new Date();
    var map = {
      date: d.toLocaleDateString(LOC, { year: "numeric", month: "short", day: "numeric" }),
      time: d.toLocaleTimeString(LOC, { hour: "numeric", minute: "2-digit" }),
      datetime: d.toLocaleDateString(LOC, { year: "numeric", month: "short", day: "numeric" }) + ", " + d.toLocaleTimeString(LOC, { hour: "numeric", minute: "2-digit" }),
      uuid: fakeUUID(),
      clipboard: L("(your clipboard text)")
    };
    return s.replace(/\\\{\{/g, "\u0000").replace(/\{\{\s*([a-z]+)\s*\}\}/gi, function (m, k) {
      k = k.toLowerCase(); return Object.prototype.hasOwnProperty.call(map, k) ? map[k] : m;
    }).replace(/\u0000/g, "{{");
  }
  if (tpl && out) { tpl.dir = out.dir = "auto";   // a Hebrew template reads right to left
    var u = function () { out.textContent = expand(tpl.value); }; tpl.addEventListener("input", u); u(); }

  var org = document.querySelector("[data-wn-organize]");
  if (org) {
    var list = org.querySelector("[data-wn-files]");
    var before = ["Invoice March.pdf", "IMG_2041.heic", "notes.txt", "Screenshot 2026-11-20 at 10.12.04.png", "report.docx", "archive.zip"];
    var after = [[L("PDFs"), ["Invoice March.pdf"]], [L("Images"), ["IMG_2041.heic"]], [L("Screenshots"), ["Screenshot 2026-11-20 at 10.12.04.png"]],
                 [L("Text"), ["notes.txt"]], [L("Documents"), ["report.docx"]], [L("Archives"), ["archive.zip"]]];
    var render = function (state) {
      list.innerHTML = "";
      if (state === "before") before.forEach(function (n) { var li = document.createElement("li"); li.textContent = n; list.appendChild(li); });
      else after.forEach(function (g) {
        var f = document.createElement("li"); f.className = "wn-folder"; f.textContent = "📁 " + g[0]; list.appendChild(f);
        g[1].forEach(function (n) { var li = document.createElement("li"); li.textContent = n; list.appendChild(li); });
      });
      org.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.state === state)); });
    };
    org.addEventListener("click", function (e) { var b = e.target.closest("button[data-state]"); if (b) render(b.dataset.state); });
    render("before");
  }

  var dest = document.querySelector("[data-wn-dest]");
  if (dest) {
    var dl = dest.querySelector("[data-wn-dest-list]");
    var orders = { chat: [L("Clean URL"), L("Copy Markdown Link"), L("Generate GET Request ›"), L("URL Encode")], code: [L("Generate GET Request ›"), L("URL Encode"), L("Clean URL"), L("Copy Markdown Link")] };
    var show = function (app) {
      dl.innerHTML = ""; orders[app].forEach(function (n) { var li = document.createElement("li"); li.textContent = n; dl.appendChild(li); });
      dest.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.app === app)); });
    };
    dest.addEventListener("click", function (e) { var b = e.target.closest("button[data-app]"); if (b) show(b.dataset.app); });
    show("chat");
  }
})();
