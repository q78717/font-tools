
(function () {
  var r = document.documentElement;
  if (window.self !== window.top) r.classList.add("rv-embedded");
  else { try { var t = localStorage.getItem("theme"); if (t === "light" || t === "dark") r.setAttribute("data-theme", t); } catch (e) {} }
})();
