// Mejora opcional de mapa_teselas. Sin este script la página muestra un mapa por indicador, apilados,
// cada uno con su leyenda y su tabla, y todas las teselas son enlaces a la ficha. Con el script:
// un solo selector de indicador, un panel con el concejo, resalte de su tramo de población, flechas
// por la rejilla, avisos aria-live y el estado en el hash de la URL.
// Uso: disenoMapaTeselas(raiz). Teclado: flechas, Inicio/Fin (en la fila), Ctrl+Inicio/Fin (en todo
// el mapa), Intro abre la ficha, Espacio fija el resalte del tramo, Escape lo quita, Tab sale.
(function () {
  var duenoDelHash = null;

  function leerHash() {
    var o = {};
    location.hash.slice(1).split("&").forEach(function (par) {
      var kv = par.split("=");
      if (kv[0]) o[kv[0]] = decodeURIComponent(kv[1] || "");
    });
    return o;
  }

  function montar(raiz) {
    if (raiz.dataset.listo) return;
    raiz.dataset.listo = "1";
    var figuras = Array.prototype.slice.call(raiz.querySelectorAll("[data-indicador]"));
    if (!figuras.length) return;
    var controles = raiz.querySelector("[data-controles]");
    var selector = raiz.querySelector("[data-selector]");
    var resalte = raiz.querySelector("[data-resalte]");
    var panel = raiz.querySelector("[data-panel-texto]");
    var ficha = raiz.querySelector("[data-panel-ficha]");
    var enlace = raiz.querySelector("[data-panel-enlace]");
    var vivo = raiz.querySelector("[data-vivo]");
    var conHash = raiz.hasAttribute("data-hash") && (!duenoDelHash || !duenoDelHash.isConnected);
    if (conHash) duenoDelHash = raiz;
    var estado = { ind: figuras[0].dataset.indicador, tramo: "", ine: "" };
    var inicial = panel.textContent;

    function teselas(fig) {
      if (!fig._t) fig._t = Array.prototype.slice.call(fig.querySelectorAll(".tesela"));
      return fig._t;
    }
    function activa() {
      return figuras.filter(function (f) { return f.dataset.indicador === estado.ind; })[0];
    }
    function anunciar(texto) { vivo.textContent = texto; }

    function escribirHash() {
      if (!conHash) return;
      var partes = [];
      if (estado.ind !== figuras[0].dataset.indicador) partes.push("indicador=" + estado.ind);
      if (estado.tramo) partes.push("tramo=" + estado.tramo);
      if (estado.ine) partes.push("concejo=" + estado.ine);
      var hash = partes.length ? "#" + partes.join("&") : "";
      history.replaceState(null, "", location.pathname + location.search + hash);
    }

    function textoDe(a) {
      var fig = a.closest("[data-indicador]");
      return fig.dataset.nombre + ". " + a.getAttribute("aria-label") + ". " + fig.dataset.fuente;
    }

    function mostrarPanel(a) {
      if (!a) {
        panel.textContent = inicial;
        ficha.hidden = true;
        return;
      }
      panel.textContent = textoDe(a);
      enlace.href = a.getAttribute("href");
      enlace.textContent = "Abrir la ficha de " + a.dataset.nombre;
      ficha.hidden = false;
    }

    function pintarResalte() {
      var cuantos = 0;
      figuras.forEach(function (fig) {
        teselas(fig).forEach(function (t) {
          var mismo = !!estado.tramo && t.dataset.tramo === estado.tramo;
          t.classList.toggle("tesela--mismo", mismo);
          t.classList.toggle("tesela--elegida", !!estado.ine && t.dataset.ine === estado.ine);
          if (mismo && fig === activa()) cuantos++;
        });
      });
      if (resalte) resalte.value = estado.tramo;
      return cuantos;
    }

    function fijarFoco(a, enfocar) {
      var fig = activa();
      teselas(fig).forEach(function (t) { t.tabIndex = t === a ? 0 : -1; });
      if (enfocar) a.focus();
    }

    function mostrar(clave, aviso) {
      estado.ind = clave;
      figuras.forEach(function (f) { f.hidden = f.dataset.indicador !== clave; });
      if (selector) {
        var radio = selector.querySelector('input[value="' + clave + '"]');
        if (radio) radio.checked = true;
      }
      var fig = activa();
      var actual = estado.ine && fig.querySelector('.tesela[data-ine="' + estado.ine + '"]');
      fijarFoco(actual || teselas(fig)[0], false);
      pintarResalte();
      if (aviso) anunciar(fig.dataset.anuncio);
    }

    function elegir(a) {
      estado.ine = a.dataset.ine;
      estado.tramo = a.dataset.tramo;
      var cuantos = pintarResalte();
      escribirHash();
      anunciar(textoDe(a) + (estado.tramo
        ? " Resaltados " + cuantos + " concejos del mismo tramo de población."
        : ""));
    }

    function quitar() {
      if (!estado.tramo && !estado.ine) return;
      estado.tramo = estado.ine = "";
      pintarResalte();
      escribirHash();
      anunciar("Resalte quitado.");
    }

    // Vecino en una dirección: en la misma fila para izquierda y derecha; en la fila más cercana
    // con teselas, y dentro de ella la columna más próxima, para arriba y abajo.
    function vecino(a, dx, dy) {
      var c = +a.dataset.col, f = +a.dataset.fila, mejor = null, mejorD = 1e9;
      teselas(activa()).forEach(function (t) {
        var tc = +t.dataset.col, tf = +t.dataset.fila, d;
        if (dy === 0) {
          if (tf !== f || (tc - c) * dx <= 0) return;
          d = Math.abs(tc - c);
        } else {
          if ((tf - f) * dy <= 0) return;
          d = Math.abs(tf - f) * 100 + Math.abs(tc - c);
        }
        if (d < mejorD) { mejorD = d; mejor = t; }
      });
      return mejor;
    }
    function extremo(a, global, ultimo) {
      var f = +a.dataset.fila;
      var lista = teselas(activa()).filter(function (t) { return global || +t.dataset.fila === f; });
      return lista[ultimo ? lista.length - 1 : 0];
    }

    // El teclado manda: un puntero quieto bajo el mapa no debe pisar el panel cuando el desplazamiento
    // al enfocar mueve otra tesela bajo él. Un movimiento real del ratón devuelve el mando al puntero.
    var teclado = false;
    raiz.addEventListener("mousemove", function (e) {
      if (e.movementX || e.movementY) teclado = false;
    });
    raiz.addEventListener("keydown", function (e) {
      if (e.key.indexOf("Arrow") === 0 || e.key === "Home" || e.key === "End") teclado = true;
      var a = e.target.closest && e.target.closest(".tesela");
      if (!a || e.altKey || e.metaKey) return;
      var sig = null, k = e.key;
      if (k === "ArrowRight") sig = vecino(a, 1, 0);
      else if (k === "ArrowLeft") sig = vecino(a, -1, 0);
      else if (k === "ArrowDown") sig = vecino(a, 0, 1);
      else if (k === "ArrowUp") sig = vecino(a, 0, -1);
      else if (k === "Home" || k === "End") sig = extremo(a, e.ctrlKey, k === "End");
      else if (k === " ") { e.preventDefault(); elegir(a); return; }
      else if (k === "Escape") { quitar(); return; }
      else return;
      e.preventDefault();
      if (sig) fijarFoco(sig, true);
    });
    raiz.addEventListener("focusin", function (e) {
      var a = e.target.closest && e.target.closest(".tesela");
      if (!a) return;
      fijarFoco(a, false);
      mostrarPanel(a);
    });
    raiz.addEventListener("mouseover", function (e) {
      var a = e.target.closest && e.target.closest(".tesela");
      if (a && !teclado) mostrarPanel(a);
    });
    raiz.addEventListener("mouseleave", function () {
      var d = document.activeElement;
      mostrarPanel(d && raiz.contains(d) && d.classList.contains("tesela") ? d : null);
    });
    if (selector) {
      selector.addEventListener("change", function (e) {
        mostrar(e.target.value, true);
        escribirHash();
      });
    }
    if (resalte) {
      resalte.addEventListener("change", function () {
        estado.tramo = resalte.value;
        estado.ine = "";
        var cuantos = pintarResalte();
        escribirHash();
        anunciar(estado.tramo
          ? "Resaltados " + cuantos + " concejos de " + resalte.options[resalte.selectedIndex].text + "."
          : "Resalte quitado.");
      });
    }

    function aplicarHash() {
      if (duenoDelHash !== raiz) return;
      var h = leerHash();
      var ind = figuras.some(function (f) { return f.dataset.indicador === h.indicador; })
        ? h.indicador : figuras[0].dataset.indicador;
      estado.tramo = resalte && /^t\d+$/.test(h.tramo || "") && resalte.querySelector('option[value="' + h.tramo + '"]')
        ? h.tramo : "";
      estado.ine = /^\d{5}$/.test(h.concejo || "") ? h.concejo : "";
      mostrar(ind, false);
    }
    if (conHash) window.addEventListener("hashchange", aplicarHash);

    controles.hidden = false;
    Array.prototype.forEach.call(raiz.querySelectorAll("[data-solo-js]"), function (el) { el.hidden = false; });
    if (conHash) aplicarHash(); else mostrar(estado.ind, false);
  }

  window.disenoMapaTeselas = function (raiz) {
    Array.prototype.forEach.call((raiz || document).querySelectorAll("[data-mapa-teselas]"), montar);
  };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { window.disenoMapaTeselas(); });
  } else window.disenoMapaTeselas();
})();
