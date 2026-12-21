// Opcional: ordenar tablas al pulsar un encabezado. Sin este script las tablas funcionan igual.
(function () {
  document.querySelectorAll("table.ordenable").forEach(function (tabla) {
    if (tabla.closest(".filtrable")) return; // las gestiona tabla_filtrable.js
    var cuerpo = tabla.tBodies[0];
    tabla.tHead.querySelectorAll("th").forEach(function (th, col) {
      th.tabIndex = 0;
      th.setAttribute("role", "columnheader");
      th.classList.add("orden");
      var asc = true;
      function ordenar() {
        var filas = Array.prototype.slice.call(cuerpo.rows);
        filas.sort(function (a, b) {
          var ca = a.cells[col], cb = b.cells[col];
          var va = ca.dataset.orden !== undefined ? parseFloat(ca.dataset.orden) : ca.textContent.trim();
          var vb = cb.dataset.orden !== undefined ? parseFloat(cb.dataset.orden) : cb.textContent.trim();
          var r = (typeof va === "number" && typeof vb === "number") ? va - vb : String(va).localeCompare(String(vb), "es");
          return asc ? r : -r;
        });
        filas.forEach(function (f) { cuerpo.appendChild(f); });
        tabla.tHead.querySelectorAll("th").forEach(function (o) { o.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", asc ? "ascending" : "descending");
        asc = !asc;
      }
      th.addEventListener("click", ordenar);
      th.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); ordenar(); }
      });
    });
  });
})();
