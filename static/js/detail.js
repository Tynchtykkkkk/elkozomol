(function () {
  var el = document.getElementById("mini-map");
  if (!el) return;
  var lat = parseFloat(el.dataset.lat), lng = parseFloat(el.dataset.lng);
  var map = L.map(el).setView([lat, lng], 15);
  EK.tiles(map);
  L.marker([lat, lng], {icon: EK.pin(el.dataset.cat)}).addTo(map);
})();
