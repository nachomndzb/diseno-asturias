// Mejora opcional de tabla_filtrable: filtros, orden y paginación en el cliente.
// Sin este script se ven todas las filas y los filtros no aparecen. Uso: disenoTablaFiltrable(raiz).
(function () {
  function numero(celda) {
    var n = celda.dataset.orden === undefined ? NaN : parseFloat(celda.dataset.orden);
    return isNaN(n) ? null : n;
  }

  function montar(caja) {
    if (caja.dataset.listo) return;
    caja.dataset.listo = "1";
    var tabla = caja.querySelector("table"), cuerpo = tabla.tBodies[0];
    var filas = Array.prototype.slice.call(cuerpo.rows);
    var panel = caja.querySelector(".filtrable__filtros");
    var vivo = caja.querySelector(".filtrable__resultados");
    var nav = caja.querySelector(".paginacion");
    var tam = parseInt(caja.dataset.porPagina, 10) || 0;
    var controles = Array.prototype.slice.call(panel.querySelectorAll("[data-col]"));
    var pagina = 1;
    panel.hidden = false;

    function coincide(fila) {
      return controles.every(function (c) {
        if (c.value === "") return true;
        var celda = fila.cells[c.dataset.col];
        if (c.dataset.tipo === "select") return celda.textContent.trim() === c.value;
        var n = numero(celda);
        if (n === null) return false;
        return c.dataset.tipo === "desde" ? n >= parseFloat(c.value) : n <= parseFloat(c.value);
      });
    }

    function botones(paginas) {
      var lista = [];
      for (var p = 1; p <= paginas; p++) {
        if (p === 1 || p === paginas || Math.abs(p - pagina) <= 1) lista.push(p);
        else if (lista[lista.length - 1] !== "…") lista.push("…");
      }
      return lista;
    }

    function pintarNav(paginas) {
      var activo = document.activeElement && nav.contains(document.activeElement) ? document.activeElement.dataset.p : null;
      nav.hidden = paginas < 2;
      nav.textContent = "";
      if (paginas < 2) return;
      var ul = document.createElement("ul");
      function boton(texto, p, etiqueta, inactivo) {
        var li = document.createElement("li"), b = document.createElement("button");
        b.type = "button";
        b.textContent = texto;
        b.dataset.p = p;
        if (etiqueta) b.setAttribute("aria-label", etiqueta);
        if (p === pagina && texto !== "Anterior" && texto !== "Siguiente") b.setAttribute("aria-current", "page");
        if (inactivo) b.setAttribute("aria-disabled", "true");
        else b.addEventListener("click", function () { pagina = p; aplicar(true); });
        li.appendChild(b);
        ul.appendChild(li);
      }
      boton("Anterior", Math.max(1, pagina - 1), "Página anterior", pagina === 1);
      botones(paginas).forEach(function (p) {
        if (p === "…") { var li = document.createElement("li"); li.textContent = "…"; ul.appendChild(li); }
        else boton(String(p), p, "Página " + p);
      });
      boton("Siguiente", Math.min(paginas, pagina + 1), "Página siguiente", pagina === paginas);
      nav.appendChild(ul);
      var otra = activo && nav.querySelector('button[data-p="' + activo + '"]');
      if (otra) otra.focus();
    }

    function aplicar(cambioPagina) {
      var visibles = filas.filter(coincide);
      var paginas = tam ? Math.max(1, Math.ceil(visibles.length / tam)) : 1;
      pagina = Math.min(pagina, paginas);
      var desde = tam ? (pagina - 1) * tam : 0, hasta = tam ? desde + tam : visibles.length;
      filas.forEach(function (f) { f.hidden = true; });
      visibles.slice(desde, hasta).forEach(function (f) { f.hidden = false; });
      var texto = visibles.length === 0
        ? "Ninguna fila coincide con los filtros. Hay " + filas.length + " en total."
        : "Mostrando " + (visibles.length === filas.length ? "las " + filas.length : visibles.length + " de " + filas.length) + " filas.";
      if (paginas > 1) texto += " Página " + pagina + " de " + paginas + ".";
      vivo.textContent = texto;
      pintarNav(paginas);
      if (cambioPagina) tabla.scrollIntoView({ block: "nearest" });
    }

    controles.forEach(function (c) {
      c.addEventListener("input", function () { pagina = 1; aplicar(); });
    });
    panel.querySelector('[data-accion="quitar"]').addEventListener("click", function () {
      controles.forEach(function (c) { c.value = ""; });
      pagina = 1;
      aplicar();
    });

    tabla.tHead.querySelectorAll("th").forEach(function (th, col) {
      var b = document.createElement("button"), asc = true;
      b.type = "button";
      b.className = "orden-boton";
      while (th.firstChild) b.appendChild(th.firstChild);
      th.appendChild(b);
      th.classList.add("orden");
      b.addEventListener("click", function () {
        filas.sort(function (a, c) {
          var x = a.cells[col], y = c.cells[col], nx = numero(x), ny = numero(y);
          var r = nx !== null && ny !== null ? nx - ny : x.textContent.trim().localeCompare(y.textContent.trim(), "es", { numeric: true });
          return asc ? r : -r;
        });
        filas.forEach(function (f) { cuerpo.appendChild(f); });
        tabla.tHead.querySelectorAll("th").forEach(function (o) { o.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", asc ? "ascending" : "descending");
        asc = !asc;
        pagina = 1;
        aplicar();
      });
    });

    aplicar();
  }

  window.disenoTablaFiltrable = function (raiz) {
    (raiz || document).querySelectorAll("[data-filtrable]").forEach(montar);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { window.disenoTablaFiltrable(); });
  else window.disenoTablaFiltrable();
})();
