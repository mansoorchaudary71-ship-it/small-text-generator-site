
function saveHistory(text) {
  try {
    var h = JSON.parse(localStorage.getItem("smalltext-history") || "[]");
    h = [text].concat(h.filter(function (x) { return x !== text; })).slice(0, 10);
    localStorage.setItem("smalltext-history", JSON.stringify(h));
  } catch (e) {}
  renderHistory();
}
function renderHistory() {
  document.querySelectorAll("[data-history]").forEach(function (box) {
    var h = [];
    try { h = JSON.parse(localStorage.getItem("smalltext-history") || "[]"); } catch (e) {}
    box.hidden = !h.length;
    var ul = box.querySelector("ul"); ul.innerHTML = "";
    h.forEach(function (text) {
      var li = document.createElement("li");
      var span = document.createElement("span"); span.textContent = text;
      var btn = document.createElement("button");
      btn.className = "btn small"; btn.type = "button"; btn.textContent = "Copy";
      btn.setAttribute("data-copy-text", text);
      li.appendChild(span); li.appendChild(btn); ul.appendChild(li);
    });
  });
}
document.querySelectorAll("[data-tool]").forEach(function (root) {
  var input = root.querySelector("textarea");
  var rows = root.querySelectorAll(".style-row");
  try {
    var saved = sessionStorage.getItem("smalltext-input");
    if (saved) input.value = saved;
  } catch (e) {}
  function render() {
    var text = input.value;
    try { sessionStorage.setItem("smalltext-input", text); } catch (e) {}
    rows.forEach(function (row) {
      row.querySelector(".out").textContent =
        convertText(text, row.getAttribute("data-style"));
    });
    var n = [...text].length;
    root.querySelectorAll("[data-count]").forEach(function (el) {
      el.textContent = n + " characters";
    });
    root.querySelectorAll("[data-limit]").forEach(function (el) {
      var left = parseInt(el.getAttribute("data-limit"), 10) - n;
      el.textContent = el.getAttribute("data-name") + ": " + left + " left";
      el.classList.toggle("over", left < 0);
    });
  }
  input.addEventListener("input", render);
  render();
  var clear = root.querySelector("[data-clear]");
  if (clear) clear.addEventListener("click", function () {
    input.value = ""; render(); input.focus();
  });
  var unstyle = root.querySelector("[data-unstyle]");
  if (unstyle) unstyle.addEventListener("click", function () {
    input.value = unstyleText(input.value); render(); input.focus();
  });
  root.querySelectorAll(".tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      root.querySelectorAll(".tab").forEach(function (t) {
        t.setAttribute("aria-selected", t === tab ? "true" : "false");
      });
      var want = tab.getAttribute("data-filter");
      var shown = 0;
      rows.forEach(function (row) {
        var show = want === "all" || row.getAttribute("data-style") === want;
        row.style.display = show ? "" : "none";
        if (show) {
          row.classList.remove("row-in");
          void row.offsetWidth;
          row.style.animationDelay = (shown++ * 0.07) + "s";
          row.classList.add("row-in");
        }
      });
    });
  });
  rows.forEach(function (row) {
    row.querySelector(".out").addEventListener("click", function () {
      row.querySelector("[data-copy]").click();
    });
  });
});
document.addEventListener("click", function (ev) {
  var btn = ev.target.closest("[data-copy],[data-copy-text]");
  if (!btn) return;
  var row = btn.closest(".style-row");
  var text = btn.getAttribute("data-copy-text") ||
    (row ? row.querySelector(".out").textContent : btn.getAttribute("data-copy"));
  if (!text) return;
  function done() {
    var toast = document.querySelector(".toast");
    toast.textContent = "Copied to clipboard";
    toast.classList.add("show");
    setTimeout(function () { toast.classList.remove("show"); }, 1800);
    var old = btn.textContent; btn.textContent = "Copied";
    setTimeout(function () { btn.textContent = old; }, 1800);
    saveHistory(text);
  }
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(done, function () { fallback(); });
  } else { fallback(); }
  function fallback() {
    var ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta);
    ta.select(); document.execCommand("copy"); ta.remove(); done();
  }
});
document.querySelectorAll("[data-history-clear]").forEach(function (btn) {
  btn.addEventListener("click", function () {
    try { localStorage.removeItem("smalltext-history"); } catch (e) {}
    renderHistory();
  });
});
renderHistory();
function countUp(el) {
  var target = parseInt(el.getAttribute("data-countup"), 10);
  var suffix = el.getAttribute("data-suffix") || "";
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    el.textContent = target + suffix; return;
  }
  var start = null;
  function step(ts) {
    if (!start) start = ts;
    var k = Math.min((ts - start) / 1100, 1);
    el.textContent = Math.round(target * (1 - Math.pow(1 - k, 3))) + suffix;
    if (k < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}
var io = "IntersectionObserver" in window ? new IntersectionObserver(function (es) {
  es.forEach(function (e) {
    if (e.isIntersecting) {
      e.target.classList.add("in");
      e.target.querySelectorAll("[data-countup]").forEach(countUp);
      if (e.target.hasAttribute("data-countup")) countUp(e.target);
      io.unobserve(e.target);
    }
  });
}, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' }) : null;
document.querySelectorAll("[data-countup]").forEach(function (el) {
  el.classList.add("reveal");
});
document.querySelectorAll(
  ".eyebrow,.steps li,.faq details,.stat,.example"
).forEach(function (el) {
  if (el.classList.contains("reveal")) return;
  var sibs = el.parentElement ? Array.prototype.indexOf.call(
    el.parentElement.children, el) : 0;
  el.style.setProperty("--d", Math.min(sibs, 5) * 0.09 + "s");
  if (el.getBoundingClientRect().top > window.innerHeight * 0.92) {
    el.classList.add("reveal");
  }
});
document.querySelectorAll(".reveal").forEach(function (el) {
  if (io) io.observe(el); else el.classList.add("in");
});
var headerEl = document.querySelector("header");
if (headerEl) {
  var onScroll = function () {
    headerEl.classList.toggle("scrolled", window.scrollY > 24);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
}
var consent = document.querySelector("[data-consent]");
if (consent) {
  if (!localStorage.getItem("smalltext-cookie-consent")) consent.hidden = false;
  consent.querySelector("button").addEventListener("click", function () {
    localStorage.setItem("smalltext-cookie-consent", "ok");
    consent.hidden = true;
  });
}
