(function () {
  var E = window.EK, D = E.D;
  var map = L.map("map").setView([41.5, 74.6], 7);
  E.tiles(map);
  var layer = L.layerGroup().addTo(map), counter = document.getElementById("map-count");
  function load() {
    var p = new URLSearchParams();
    ["category", "city", "status"].forEach(function (k) {
      var v = document.getElementById("f_" + k).value;
      if (v) p.set(k, v);
    });
    fetch("/api/reports/?" + p.toString()).then(function (r) { return r.json(); }).then(function (rows) {
      layer.clearLayers();
      var pts = [];
      rows.forEach(function (r) {
        var cat = D.cats[r.category] || {label: r.category};
        var html = "<b>" + E.esc(r.title) + "</b><br>" + E.esc(cat.label) + " · " + E.esc(D.status[r.status] || r.status) +
          "<br>📍 " + E.esc(r.city) + "<br>👍 " + r.votes + '<br><a href="' + E.esc(r.url) + '">' + E.esc(D.T.open) + "</a>";
        L.marker([r.lat, r.lng], {icon: E.pin(r.category)}).bindPopup(html).addTo(layer);
        pts.push([r.lat, r.lng]);
      });
      counter.textContent = D.T.found + ": " + rows.length;
      if (pts.length) map.fitBounds(pts, {padding: [40, 40], maxZoom: 13});
    });
  }
    if (typeof L === "undefined") { document.getElementById("map").innerHTML = "<p style='padding:24px'>Не удалось загрузить карту. Проверьте интернет.</p>"; return; }
  ["category", "city", "status"].forEach(function (k) { document.getElementById("f_" + k).addEventListener("change", load); });
  load();
})();
