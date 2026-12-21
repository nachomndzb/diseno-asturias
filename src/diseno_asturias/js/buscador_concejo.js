// Mejora opcional de buscador_concejo: el campo filtra la lista de enlaces, anuncia cuántos
// concejos coinciden y "Ir a la ficha" abre el concejo elegido. Uso: disenoBuscadorConcejo(raiz).
(function () {
  function plano(texto) {
    return texto.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
  }

  function montar(caja) {
    if (caja.dataset.listo) return;
    caja.dataset.listo = "1";
    var campo = caja.querySelector("input"), form = caja.querySelector("form");
    var vivo = caja.querySelector('[role="status"]'), lista = caja.querySelector(".buscador__lista");
    var enlaces = Array.prototype.slice.call(lista.querySelectorAll("li"));
    var opciones = Array.prototype.slice.call(caja.querySelectorAll("option"));

    function filtrar() {
      var q = plano(campo.value), n = 0;
      enlaces.forEach(function (li) {
        var si = !q || plano(li.textContent).indexOf(q) !== -1;
        li.hidden = !si;
        if (si) n++;
      });
      if (q) lista.open = true;
      vivo.textContent = n === 0 ? "Ningún concejo coincide con «" + campo.value + "»." : n === 1 ? "1 concejo coincide." : n + " concejos coinciden.";
    }

    campo.addEventListener("input", filtrar);
    form.addEventListener("submit", function (e) {
      var q = plano(campo.value);
      var elegida = opciones.filter(function (o) { return plano(o.value) === q; })[0]
        || (opciones.filter(function (o) { return plano(o.value).indexOf(q) === 0; }).length === 1 && q
          ? opciones.filter(function (o) { return plano(o.value).indexOf(q) === 0; })[0] : null);
      e.preventDefault();
      if (elegida) window.location.href = elegida.dataset.url;
      else filtrar();
    });
  }

  window.disenoBuscadorConcejo = function (raiz) {
    (raiz || document).querySelectorAll("[data-buscador]").forEach(montar);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { window.disenoBuscadorConcejo(); });
  else window.disenoBuscadorConcejo();
})();
