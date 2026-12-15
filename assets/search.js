// Forge Platform site search: shows the hero's search field, reads search.json (written by
// scripts/finish_site.py) on first use and lists the best sections as the reader types.
// "/" focuses the field, Escape clears it, arrows move through the results.
(function () {
  "use strict";
  var input = document.getElementById("fp-q");
  if (!input) return;
  var out = input.parentNode.querySelector(".fp-search-out");
  var index = null;
  var loading = null;
  input.hidden = false;

  function load() {
    if (!loading) {
      loading = fetch("search.json")
        .then(function (r) { return r.json(); })
        .then(function (data) {
          index = data.map(function (e) {
            return { e: e, t: e.page.toLowerCase(), h: e.heading.toLowerCase(), x: e.text.toLowerCase() };
          });
        })
        .catch(function () { index = []; });
    }
    return loading;
  }

  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  function snippet(text, words) {
    var low = text.toLowerCase();
    var at = -1;
    for (var i = 0; i < words.length && at < 0; i++) at = low.indexOf(words[i]);
    var start = Math.max(0, at - 50);
    var s = (start > 0 ? "…" : "") + text.slice(start, start + 160) + (text.length > start + 160 ? "…" : "");
    var html = esc(s);
    words.forEach(function (w) {
      if (w.length > 1) html = html.replace(new RegExp("(" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi"), "<mark>$1</mark>");
    });
    return html;
  }

  function search(q) {
    var words = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length || !index) return [];
    var hits = [];
    index.forEach(function (d) {
      var score = 0;
      for (var i = 0; i < words.length; i++) {
        var w = words[i];
        var s = (d.t.indexOf(w) >= 0 ? 6 : 0) + (d.h.indexOf(w) >= 0 ? 4 : 0) + (d.x.indexOf(w) >= 0 ? 1 : 0);
        if (!s) return;
        score += s;
      }
      hits.push({ d: d, s: score });
    });
    hits.sort(function (a, b) { return b.s - a.s; });
    return hits.slice(0, 8).map(function (h) { return { e: h.d.e, words: words }; });
  }

  function show() {
    var q = input.value.trim();
    if (!q) { out.innerHTML = ""; return; }
    load().then(function () {
      var hits = search(q);
      if (!hits.length) { out.innerHTML = '<p class="fp-search-none">No page matches “' + esc(q) + "”.</p>"; return; }
      out.innerHTML = "<ul>" + hits.map(function (h) {
        var where = h.e.heading ? esc(h.e.page) + " › " + esc(h.e.heading) : esc(h.e.page);
        return '<li><a href="' + esc(h.e.url) + '"><b>' + where + "</b><span>" + snippet(h.e.text, h.words) + "</span></a></li>";
      }).join("") + "</ul>";
    });
  }

  input.addEventListener("focus", load);
  input.addEventListener("input", show);
  input.addEventListener("keydown", function (ev) {
    var links = out.querySelectorAll("a");
    if (ev.key === "Escape") { input.value = ""; show(); input.blur(); }
    else if (ev.key === "Enter" && links.length) { links[0].click(); }
    else if (ev.key === "ArrowDown" && links.length) { ev.preventDefault(); links[0].focus(); }
  });
  out.addEventListener("keydown", function (ev) {
    var links = Array.prototype.slice.call(out.querySelectorAll("a"));
    var at = links.indexOf(document.activeElement);
    if (ev.key === "ArrowDown" && at < links.length - 1) { ev.preventDefault(); links[at + 1].focus(); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); (at > 0 ? links[at - 1] : input).focus(); }
    else if (ev.key === "Escape") { input.focus(); }
  });
  document.addEventListener("keydown", function (ev) {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    if (ev.key === "/" && tag !== "INPUT" && tag !== "TEXTAREA") { ev.preventDefault(); input.focus(); }
  });
})();
