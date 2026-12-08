(function () {
  var D = EK.D, url = document.currentScript.dataset.url;
  var palette = ["#e11d2e", "#2563eb", "#f59e0b", "#16a34a", "#8b5cf6", "#0ea5e9", "#ec4899", "#64748b"];
  function chart(id, cfg) { return new Chart(document.getElementById(id), cfg); }
  fetch(url).then(function (r) { return r.json(); }).then(function (s) {
    var cats = Object.keys(s.by_category);
    if (!cats.length) { document.getElementById("no-data").hidden = false; return; }
    var opt = {responsive: true, maintainAspectRatio: false};
    chart("ch-cat", {type: "doughnut", data: {labels: cats.map(function (c) { return (D.cats[c] || {}).label || c; }),
      datasets: [{data: cats.map(function (c) { return s.by_category[c]; }), backgroundColor: cats.map(function (c) { return (D.cats[c] || {}).color; })}]}, options: opt});
    chart("ch-month", {type: "line", data: {labels: s.months, datasets: [{label: D.T.st_total, data: s.created, borderColor: "#e11d2e", backgroundColor: "#e11d2e33", fill: true, tension: .3}]}, options: opt});
    chart("ch-solved", {type: "bar", data: {labels: s.months, datasets: [{label: D.T.st_solved, data: s.solved, backgroundColor: "#16a34a"}]}, options: opt});
    chart("ch-city", {type: "bar", data: {labels: s.cities, datasets: [{label: D.T.st_total, data: s.city_counts, backgroundColor: "#e11d2e"}]}, options: Object.assign({indexAxis: "y"}, opt)});
    chart("ch-geo", {type: "bar", data: {labels: s.cities, datasets: Object.keys(s.geo).map(function (c, i) {
      return {label: (D.cats[c] || {}).label || c, data: s.geo[c], backgroundColor: (D.cats[c] || {}).color || palette[i % 8]};
    })}, options: Object.assign({}, opt, {scales: {x: {stacked: true}, y: {stacked: true, beginAtZero: true}}})});
  });
})();
