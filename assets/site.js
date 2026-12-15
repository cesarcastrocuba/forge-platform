// Forge Platform site script (copied into the theme by scripts/theme_extras.py, loaded by every page).
// - Search: a magnifier button in the header opens a search dialog over the page; it reads
//   search.json (written by scripts/finish_site.py) on first use. "/" or Ctrl+K opens it, Escape or a
//   click outside closes it, arrows move through the results.
// - Code: a copy button on every code block.
(function () {
  "use strict";
  var ICON = '<svg aria-hidden="true" focusable="false" width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001q.044.06.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1 1 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0"/></svg>';

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  // ---- Search -------------------------------------------------------------------------------
  var index = null;
  var loading = null;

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

  function snippet(text, words) {
    var low = text.toLowerCase();
    var at = -1;
    for (var i = 0; i < words.length && at < 0; i++) at = low.indexOf(words[i]);
    var start = Math.max(0, at - 60);
    var s = (start > 0 ? "…" : "") + text.slice(start, start + 170) + (text.length > start + 170 ? "…" : "");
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
    return hits.slice(0, 10).map(function (h) { return { e: h.d.e, words: words }; });
  }

  var dialog = document.createElement("dialog");
  dialog.className = "fp-search-dialog";
  dialog.setAttribute("aria-label", "Search the site");
  dialog.innerHTML =
    '<div class="fp-search-box">' + ICON +
    '<input type="search" placeholder="Search the Forge Platform" autocomplete="off" aria-label="Search the site">' +
    '<kbd>Esc</kbd></div><div class="fp-search-out" aria-live="polite"><p class="fp-search-hint">Type to search every page of the site.</p></div>';
  document.body.appendChild(dialog);
  var input = dialog.querySelector("input");
  var out = dialog.querySelector(".fp-search-out");

  function show() {
    var q = input.value.trim();
    if (!q) { out.innerHTML = '<p class="fp-search-hint">Type to search every page of the site.</p>'; return; }
    load().then(function () {
      var hits = search(q);
      if (!hits.length) { out.innerHTML = '<p class="fp-search-hint">No page matches “' + esc(q) + "”.</p>"; return; }
      out.innerHTML = "<ul>" + hits.map(function (h) {
        var where = h.e.heading ? esc(h.e.page) + " › " + esc(h.e.heading) : esc(h.e.page);
        return '<li><a href="' + esc(h.e.url) + '"><b>' + where + "</b><span>" + snippet(h.e.text, h.words) + "</span></a></li>";
      }).join("") + "</ul>";
    });
  }

  function open() {
    load();
    if (!dialog.open) dialog.showModal();
    input.focus();
    input.select();
  }

  function close() { if (dialog.open) dialog.close(); }

  input.addEventListener("input", show);
  dialog.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { ev.preventDefault(); close(); }
  });
  input.addEventListener("keydown", function (ev) {
    var links = out.querySelectorAll("a");
    if (ev.key === "Enter" && links.length) { ev.preventDefault(); links[0].click(); }
    else if (ev.key === "ArrowDown" && links.length) { ev.preventDefault(); links[0].focus(); }
  });
  out.addEventListener("keydown", function (ev) {
    var links = Array.prototype.slice.call(out.querySelectorAll("a"));
    var at = links.indexOf(document.activeElement);
    if (ev.key === "ArrowDown" && at < links.length - 1) { ev.preventDefault(); links[at + 1].focus(); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); (at > 0 ? links[at - 1] : input).focus(); }
  });
  out.addEventListener("click", function (ev) { if (ev.target.closest("a")) close(); });
  dialog.addEventListener("click", function (ev) { if (ev.target === dialog) close(); });  // the backdrop

  var nav = document.querySelector(".site-nav > ul");
  if (nav) {
    var item = document.createElement("li");
    item.className = "fp-search-item";
    item.innerHTML = '<button type="button" class="fp-search-btn" aria-label="Search the site" title="Search (/)">' + ICON + "<span>Search</span></button>";
    var source = nav.querySelector(".site-source");
    nav.insertBefore(item, source ? source.parentNode : null);
    item.querySelector("button").addEventListener("click", open);
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-fp-search]"), function (b) { b.addEventListener("click", open); });
  document.addEventListener("keydown", function (ev) {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    var typing = tag === "INPUT" || tag === "TEXTAREA";
    if ((ev.key === "/" && !typing) || (ev.key.toLowerCase() === "k" && (ev.ctrlKey || ev.metaKey))) { ev.preventDefault(); open(); }
  });

  // ---- Copy buttons on code -------------------------------------------------------------------
  Array.prototype.forEach.call(document.querySelectorAll(".site-main pre"), function (pre) {
    if (!navigator.clipboard) return;
    var button = document.createElement("button");
    button.type = "button";
    button.className = "fp-copy";
    button.textContent = "Copy";
    button.addEventListener("click", function () {
      navigator.clipboard.writeText((pre.querySelector("code") || pre).textContent).then(function () {
        button.textContent = "Copied";
        setTimeout(function () { button.textContent = "Copy"; }, 1600);
      });
    });
    pre.appendChild(button);
  });
})();
