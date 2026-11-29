
// Light/dark toggle; when embedded in the q78717.github.io site, follow the wrapper's toggle instead.
(function () {
  var r = document.documentElement;
  function effective() {
    return r.getAttribute("data-theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }
  var b = document.createElement("button");
  b.className = "rv-toggle"; b.type = "button"; b.setAttribute("aria-label", "Toggle light and dark mode");
  b.innerHTML = '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="5"/><path d="M12 1v3M12 20v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M1 12h3M20 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/></svg>';
  b.addEventListener("click", function () {
    var next = effective() === "dark" ? "light" : "dark";
    r.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (e) {}
  });
  document.body.appendChild(b);
  window.addEventListener("message", function (e) {
    if (e.origin !== "https://q78717.github.io" || !e.data || e.data.type !== "rv-theme") return;
    var t = e.data.theme;
    if (t === "light" || t === "dark") r.setAttribute("data-theme", t);
    else r.removeAttribute("data-theme");
  });
  // Ask the wrapper for its theme once listening, so frame load timing can't drop it.
  if (r.classList.contains("rv-embedded")) {
    try { window.parent.postMessage({ type: "rv-theme-ready" }, "https://q78717.github.io"); } catch (e) {}
  }
})();
