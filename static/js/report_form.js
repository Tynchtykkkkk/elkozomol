(function () {
  var E = window.EK, D = E.D;
  var lat = document.getElementById("id_lat"), lng = document.getElementById("id_lng");
  var city = document.getElementById("id_city"), cat = document.getElementById("id_category");
  var box = document.getElementById("dup-box");
  var start = (lat.value && lng.value) ? [parseFloat(lat.value), parseFloat(lng.value)] : [42.87, 74.59];
  var map = L.map("pick-map").setView(start, lat.value ? 15 : 12);
  E.tiles(map);
  var marker = null;
  function setPos(la, ln, pan) {
    lat.value = la.toFixed(6); lng.value = ln.toFixed(6);
    if (!marker) {
      marker = L.marker([la, ln], {draggable: true, icon: E.pin(cat.value)}).addTo(map);
      marker.on("dragend", function () { var p = marker.getLatLng(); setPos(p.lat, p.lng, false); });
    } else marker.setLatLng([la, ln]);
    if (pan) map.setView([la, ln], Math.max(map.getZoom(), 15));
    checkDup();
  }
  function checkDup() {
    if (!lat.value || !lng.value) return;
    fetch("/api/nearby/?lat=" + lat.value + "&lng=" + lng.value + "&category=" + encodeURIComponent(cat.value))
      .then(function (r) { return r.json(); }).then(function (d) {
        box.innerHTML = "";
        if (!d.results.length) { box.hidden = true; return; }
        var p = document.createElement("p"); p.textContent = D.T.dup_warning; box.appendChild(p);
        d.results.forEach(function (r) {
          var a = document.createElement("a"); a.href = r.url; a.target = "_blank"; a.rel = "noopener";
          a.textContent = r.number + " — " + r.title; box.appendChild(a);
        });
        box.hidden = false;
      });
  }
  map.on("click", function (e) { setPos(e.latlng.lat, e.latlng.lng, false); });
  if (lat.value && lng.value) setPos(parseFloat(lat.value), parseFloat(lng.value), false);
  cat.addEventListener("change", function () { if (marker) marker.setIcon(E.pin(cat.value)); checkDup(); });
  city.addEventListener("change", function () {
    var c = D.cities[city.value.trim()];
    if (c) map.setView(c, 13);
  });
  document.getElementById("locate").addEventListener("click", function () {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(function (p) { setPos(p.coords.latitude, p.coords.longitude, true); });
  });
})();
