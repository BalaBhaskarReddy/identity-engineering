// Book navigation: closed by default; the reader's last choice is remembered (review: navigation took too much space).
try { if (localStorage.getItem("ie-nav-open") === "1") document.documentElement.classList.add("nav-open"); } catch (e) { /* no storage */ }

/* Identity Engineering — interactive edition runtime.
   Shared helpers for figures, Mermaid rendering, mobile navigation and the on-this-page highlighter. */
(function () {
  "use strict";
  var Book = (window.Book = window.Book || {});

  Book.reducedMotion = function () {
    try { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; }
  };
  Book.isDark = function () {
    var t = document.documentElement.getAttribute("data-theme");
    if (t === "dark") return true;
    if (t === "light") return false;
    try { return window.matchMedia("(prefers-color-scheme: dark)").matches; } catch (e) { return false; }
  };
  Book.css = function (name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  };
  Book.svg = function (tag, attrs, text) {
    var el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (var k in attrs) if (Object.prototype.hasOwnProperty.call(attrs, k)) el.setAttribute(k, attrs[k]);
    if (text !== undefined) el.textContent = text;
    return el;
  };
  /* A simple stepper: calls render(i) for each step; play() advances every `ms` milliseconds. */
  Book.Stepper = function (count, render, ms) {
    var self = this, timer = null;
    self.i = 0;
    self.go = function (i) { self.i = (i + count) % count; render(self.i); };
    self.next = function () { self.go(self.i + 1); };
    self.prev = function () { self.go(self.i - 1); };
    self.playing = function () { return timer !== null; };
    self.stop = function () { if (timer) { clearInterval(timer); timer = null; } };
    self.play = function (onStop) {
      self.stop();
      timer = setInterval(function () {
        if (self.i === count - 1) { self.stop(); if (onStop) onStop(); return; }
        self.next();
      }, Book.reducedMotion() ? Math.max(ms, 2500) : ms);
    };
  };
  /* Move a marker along a polyline of points over `ms` milliseconds. */
  Book.travel = function (marker, pts, ms, done) {
    if (!pts || pts.length < 2) { if (done) done(); return; }
    var segs = [], total = 0;
    for (var i = 1; i < pts.length; i++) {
      var d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      segs.push(d); total += d;
    }
    marker.setAttribute("visibility", "visible");
    if (Book.reducedMotion()) {
      marker.setAttribute("cx", pts[pts.length - 1][0]); marker.setAttribute("cy", pts[pts.length - 1][1]);
      if (done) done(); return;
    }
    var start = null;
    function frame(ts) {
      if (start === null) start = ts;
      var t = Math.min(1, (ts - start) / ms), dist = t * total, k = 0;
      while (k < segs.length - 1 && dist > segs[k]) { dist -= segs[k]; k++; }
      var f = segs[k] ? dist / segs[k] : 1;
      marker.setAttribute("cx", pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f);
      marker.setAttribute("cy", pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f);
      if (t < 1) requestAnimationFrame(frame); else if (done) done();
    }
    requestAnimationFrame(frame);
  };


  /* ---------- generated diagrams (figures/src/diagram.py) ---------- */
  function cls(el, c, on) { if (on) el.classList.add(c); else el.classList.remove(c); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  /* Run `start` once when the figure first scrolls into view (immediately where IntersectionObserver is missing). */
  function onView(el, start) {
    if (!("IntersectionObserver" in window)) { start(false); return; }
    var io = new IntersectionObserver(function (en) {
      if (en.some(function (e) { return e.isIntersecting; })) { io.disconnect(); start(true); }
    }, { threshold: 0.2 });
    io.observe(el);
  }
  /* Graph figure: hover/focus/click a node to trace its connections; optional highlighted chapter region. */
  Book.graphFig = function (id, D) {
    var root = document.getElementById(id); if (!root) return;
    var svg = root.querySelector("svg"), panel = root.querySelector(".panel");
    var nodes = Array.prototype.slice.call(svg.querySelectorAll(".gf-n")), edges = Array.prototype.slice.call(svg.querySelectorAll(".gf-e"));
    var byId = {}; nodes.forEach(function (n) { byId[n.getAttribute("data-id")] = n; });
    var pinned = null, whole = false, wholeBtn = root.querySelector("[data-act=whole]");
    function rest() { panel.innerHTML = D.intro || "Hover over or select a component to trace its connections."; }
    function setMarker(e, on) {
      var p = e.querySelector("path"); ["marker-end", "marker-start"].forEach(function (a) {
        if (p.getAttribute(a)) p.setAttribute(a, "url(#" + (on ? D.markerHl : D.marker) + ")");
      });
    }
    function clear() {
      cls(svg, "tracing", false);
      nodes.forEach(function (n) { cls(n, "focus", false); cls(n, "near", false); });
      edges.forEach(function (e) { cls(e, "near", false); setMarker(e, e.classList.contains("hl") && svg.classList.contains("has-hl")); });
    }
    function show(nid) {
      clear(); if (!nid) { rest(); return; }
      var info = D.nodes[nid] || { t: nid, d: "" }, out = [], inn = [];
      cls(svg, "tracing", true); cls(byId[nid], "focus", true);
      edges.forEach(function (e) {
        var f = e.getAttribute("data-from"), t = e.getAttribute("data-to");
        if (f === nid || t === nid) {
          cls(e, "near", true); setMarker(e, true);
          var o = f === nid ? t : f; if (byId[o]) cls(byId[o], "near", true);
          var lab = (D.edges.filter(function (x) { return x[0] === e.getAttribute("data-id"); })[0] || [])[3];
          var name = (D.nodes[o] || { t: o }).t + (lab ? " (" + lab + ")" : "");
          (f === nid ? out : inn).push(name);
        }
      });
      var h = "<span class='k'>" + esc(info.t) + (info.s ? " · " + esc(info.s) : "") + "</span>" + (info.d ? esc(info.d) + " " : "");
      if (out.length) h += "<br><strong>To:</strong> " + out.map(esc).join("; ");
      if (inn.length) h += "<br><strong>From:</strong> " + inn.map(esc).join("; ");
      if (!info.d && !out.length && !inn.length) h += "No connections shown.";
      panel.innerHTML = h;
    }
    nodes.forEach(function (n) {
      var nid = n.getAttribute("data-id");
      n.addEventListener("mouseenter", function () { if (!pinned) show(nid); });
      n.addEventListener("mouseleave", function () { if (!pinned) show(null); });
      n.addEventListener("focus", function () { if (!pinned) show(nid); });
      n.addEventListener("blur", function () { if (!pinned) show(null); });
      function toggle() { pinned = pinned === nid ? null : nid; show(pinned || nid); if (!pinned) show(null); }
      n.addEventListener("click", toggle);
      n.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); toggle(); } });
    });
    Array.prototype.forEach.call(root.querySelectorAll(".gf-lg"), function (b) {
      b.addEventListener("click", function () {
        var on = b.getAttribute("aria-pressed") !== "true", layer = b.getAttribute("data-layer");
        Array.prototype.forEach.call(root.querySelectorAll(".gf-lg"), function (o) { o.setAttribute("aria-pressed", "false"); });
        b.setAttribute("aria-pressed", on ? "true" : "false");
        nodes.forEach(function (n) { cls(n, "hl", on && n.classList.contains("L-" + layer)); });
        edges.forEach(function (e) { cls(e, "hl", false); });
        cls(svg, "has-hl", on); clear();
        panel.innerHTML = on ? "<span class='k'>" + esc(b.textContent) + "</span>" + root.querySelectorAll(".gf-n.hl").length + " components highlighted. Select the button again to show all." : (D.intro || "");
      });
    });
    if (wholeBtn) wholeBtn.addEventListener("click", function () {
      whole = !whole; cls(svg, "has-hl", !whole); wholeBtn.setAttribute("aria-pressed", whole ? "true" : "false");
      wholeBtn.textContent = whole ? "Highlight this chapter" : "Show whole diagram"; clear();
    });
    rest(); clear();
    if (Book.reducedMotion()) return;
    cls(root, "gf-pre", true);
    if (D.hl) cls(svg, "has-hl", false);
    onView(root, function () {
      cls(root, "gf-pre", false); cls(root, "gf-anim", true);
      if (D.hl) setTimeout(function () { if (!whole) { cls(svg, "has-hl", true); clear(); } }, 1100);
      setTimeout(function () { cls(root, "gf-anim", false); }, 2600);
    });
  };
  /* Sequence figure: step through messages with Book.Stepper; the current message is highlighted and described. */
  Book.seqFig = function (id, D) {
    var root = document.getElementById(id); if (!root) return;
    var svg = root.querySelector("svg"), panel = root.querySelector(".panel"), dot = svg.querySelector(".sq-dot");
    var items = Array.prototype.slice.call(svg.querySelectorAll("[data-step]")), playBtn = root.querySelector("[data-act=play]");
    function rest() {
      cls(svg, "stepping", false); items.forEach(function (el) { cls(el, "cur", false); cls(el, "past", false); });
      dot.setAttribute("visibility", "hidden"); panel.innerHTML = D.intro;
    }
    function render(i) {
      cls(svg, "stepping", true);
      items.forEach(function (el, j) { cls(el, "cur", j === i); cls(el, "past", j < i); });
      var s = D.steps[i], el = items[i];
      panel.innerHTML = "<span class='k'>" + esc(s.k) + " of " + D.steps.length + "</span>" + (s.w ? "<span class='warn'>Error or attack path. </span>" : "") + esc(s.d);
      var x1 = +el.getAttribute("data-x1"), x2 = +el.getAttribute("data-x2"), y = +el.getAttribute("data-y");
      if (el.hasAttribute("data-x1") && x1 !== x2) Book.travel(dot, [[x1, y], [x2, y]], 800);
      else dot.setAttribute("visibility", "hidden");
    }
    var st = new Book.Stepper(items.length, render, 2600);
    function stopUi() { st.stop(); playBtn.textContent = "Step through"; }
    root.querySelector("[data-act=next]").onclick = function () { stopUi(); if (!svg.classList.contains("stepping")) st.go(0); else st.next(); };
    root.querySelector("[data-act=prev]").onclick = function () { stopUi(); if (!svg.classList.contains("stepping")) st.go(items.length - 1); else st.prev(); };
    root.querySelector("[data-act=all]").onclick = function () { stopUi(); rest(); };
    playBtn.onclick = function () {
      if (st.playing()) { stopUi(); return; }
      st.go(0); playBtn.textContent = "Pause";
      st.play(function () { playBtn.textContent = "Step through again"; });
    };
    items.forEach(function (el, j) { el.addEventListener("click", function () { stopUi(); st.go(j); }); });
    rest();
  };

  document.addEventListener("DOMContentLoaded", function () {
    var toggle = document.querySelector(".menu-toggle"), nav = document.querySelector(".booknav"), root = document.documentElement;
    function setNav(open) {
      root.classList.toggle("nav-open", open);
      if (nav) nav.classList.toggle("open", open);
      if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
      try { localStorage.setItem("ie-nav-open", open ? "1" : "0"); } catch (e) { /* storage unavailable: state lasts for this page */ }
    }
    if (toggle && nav) {
      toggle.setAttribute("aria-expanded", root.classList.contains("nav-open") ? "true" : "false");
      toggle.addEventListener("click", function () { setNav(!root.classList.contains("nav-open")); });
      document.addEventListener("keydown", function (e) {
        var t = e.target && e.target.tagName;
        if (t === "INPUT" || t === "TEXTAREA" || e.ctrlKey || e.metaKey || e.altKey) return;
        if (e.key === "\\") { e.preventDefault(); setNav(!root.classList.contains("nav-open")); }
        else if (e.key === "Escape" && root.classList.contains("nav-open") && window.innerWidth <= 860) setNav(false);
      });
    }
    var links = Array.prototype.slice.call(document.querySelectorAll(".onpage a"));
    if (links.length && "IntersectionObserver" in window) {
      var map = {};
      links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
      var obs = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting && map[en.target.id]) {
            links.forEach(function (a) { a.classList.remove("active"); });
            map[en.target.id].classList.add("active");
          }
        });
      }, { rootMargin: "0px 0px -70% 0px" });
      document.querySelectorAll(".chapter h2[id]").forEach(function (h) { obs.observe(h); });
    }
    if (window.mermaid && document.querySelector("pre.mermaid")) {
      try {
        window.mermaid.initialize({ startOnLoad: false, securityLevel: "strict", theme: Book.isDark() ? "dark" : "neutral",
          fontFamily: "IBM Plex Sans, system-ui, sans-serif" });
        window.mermaid.run({ querySelector: "pre.mermaid" });
      } catch (e) { /* diagrams stay as readable source text */ }
    }
  });
})();

// Open every figure's text version for printing (review B8).
window.addEventListener("beforeprint", function () {
  document.querySelectorAll("details.static-form").forEach(function (d) { d.open = true; });
});
