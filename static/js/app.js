(function () {
  var b = document.getElementById("burger"), l = document.getElementById("links");
  if (b && l) b.addEventListener("click", function () { l.classList.toggle("open"); });
  document.querySelectorAll("[data-count]").forEach(function (el) {
    var end = parseInt(el.dataset.count, 10) || 0, t0 = null;
    if (end === 0 || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / 900, 1);
      el.textContent = Math.round(end * p);
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  });
})();
window.EK = (function () {
  var D = JSON.parse(document.getElementById("jsdata").textContent);
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }
  function tiles(map) {
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);
  }
  function pin(cat) {
    var m = D.cats[cat] || {color: "#e11d2e", icon: "📌"};
    return L.divIcon({
      className: "pin", iconSize: [34, 34], iconAnchor: [17, 34], popupAnchor: [0, -30],
      html: '<span style="background:' + m.color + '"><i>' + m.icon + "</i></span>"
    });
  }
  return {D: D, esc: esc, tiles: tiles, pin: pin};
})();
