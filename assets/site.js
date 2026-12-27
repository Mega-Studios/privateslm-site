// Vercel Web Analytics: page views, and presses on links to the App Store.
// No cookies. Only on omnimo.ai: not on GitHub Pages, previews or a local copy.
(function () {
  if (location.hostname !== "omnimo.ai") return;
  window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
  var s = document.createElement("script");
  s.defer = true;
  s.src = "/_vercel/insights/script.js";
  document.head.appendChild(s);
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href*="apps.apple.com"]');
    if (!a) return;
    var app = a.href.indexOf("6504996891") > 0 ? "Omnimo" : "other";
    window.va("event", { name: "App Store", data: { page: location.pathname, app: app } });
  });
})();
