"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const quieto = matchMedia("(prefers-reduced-motion: reduce)");

const ingles = document.documentElement.lang === "en";
const region = ingles ? "en-GB" : "es-ES";
const T = ingles ? {
  copiar: "Copy BibTeX", copiado: "Copied", sinCopiar: "Could not copy", abrir: "Open all", cerrar: "Close all",
  mapa: "Map of clients and warehouses", almacen: "Warehouse", vacio: "Open at least one warehouse to serve the clients.",
  optimo: "You have reached the best solution I know for this map.",
  exceso: p => `You are ${p}% above the best solution I know.`,
  buscando: "Searching: the algorithm opens and closes warehouses…",
  ahorro: p => `Done. The algorithm cut the cost by ${p}%.`, igual: "Done. The algorithm cannot find anything better."
} : {
  copiar: "Copiar BibTeX", copiado: "Copiado", sinCopiar: "No se pudo copiar", abrir: "Abrir todo", cerrar: "Cerrar todo",
  mapa: "Mapa de clientes y almacenes", almacen: "Almacén", vacio: "Abre al menos un almacén para atender a los clientes.",
  optimo: "Has llegado a la mejor solución que conozco para este mapa.",
  exceso: p => `Estás un ${p} % por encima de la mejor solución que conozco.`,
  buscando: "Buscando: el algoritmo abre y cierra almacenes…",
  ahorro: p => `Listo. El algoritmo ha bajado el coste un ${p} %.`, igual: "Listo. El algoritmo no encuentra nada mejor."
};

/* ---------- Tema y menú ---------- */
{
  const boton = $(".tema"), raiz = document.documentElement;
  boton.hidden = false;
  boton.addEventListener("click", () => {
    const oscuro = raiz.dataset.tema ? raiz.dataset.tema === "oscuro" : matchMedia("(prefers-color-scheme: dark)").matches;
    raiz.dataset.tema = oscuro ? "claro" : "oscuro";
    try { localStorage.setItem("tema", raiz.dataset.tema); } catch (e) { /* sin almacenamiento */ }
  });
  const menu = $(".menu"), nav = $("#navegacion");
  menu.hidden = false;
  document.body.classList.add("con-menu");
  menu.addEventListener("click", () => menu.setAttribute("aria-expanded", nav.classList.toggle("abierto")));
}

/* ---------- Copiar BibTeX ---------- */
if (navigator.clipboard) for (const boton of $$(".copiar")) {
  boton.hidden = false;
  boton.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("pre", boton.parentElement).textContent);
      boton.textContent = T.copiado;
    } catch (e) { boton.textContent = T.sinCopiar; }
    setTimeout(() => { boton.textContent = T.copiar; }, 1800);
  });
}

/* ---------- Filtros del cronograma ---------- */
if ($(".filtros")) {
  const botones = $$("[data-filtro]"), hitos = $$("#cronograma .hito"), abrir = $(".desplegar");
  $(".filtros").hidden = false;
  const filtrar = tipo => {
    for (const b of botones) b.setAttribute("aria-pressed", b.dataset.filtro === tipo);
    for (const h of hitos) h.hidden = tipo !== "todo" && h.dataset.tipo !== tipo;
    for (const a of $$("#cronograma .anio")) a.hidden = !$(".hito:not([hidden])", a);
  };
  for (const b of botones) b.addEventListener("click", () => {
    filtrar(b.dataset.filtro);
    history.replaceState(null, "", b.dataset.filtro === "todo" ? location.pathname : "#" + b.dataset.filtro);
  });
  abrir.addEventListener("click", () => {
    const todo = abrir.getAttribute("aria-pressed") !== "true";
    abrir.setAttribute("aria-pressed", todo);
    abrir.textContent = todo ? T.cerrar : T.abrir;
    for (const h of hitos) $("details", h).open = todo;
  });
  const inicial = location.hash.slice(1);
  if (botones.some(b => b.dataset.filtro === inicial)) filtrar(inicial);
}

/* ---------- Demostración: localización de instalaciones ---------- */
if ($("#demo-mapa")) demo();

function demo() {
  const mapa = $("#demo-mapa"), precio = $("#demo-precio"), mensaje = $("#demo-mensaje"), resolver = $("#demo-resolver");
  const NS = "http://www.w3.org/2000/svg", formato = new Intl.NumberFormat(region, { maximumFractionDigits: 0 });
  let clientes, lugares, cercanos, dist, abiertos, mejor, lineas, grupos, extremos, cuadro, turno = 0;
  $(".demo-panel").hidden = false;

  const el = (tipo, atributos, padre) => {
    const e = document.createElementNS(NS, tipo);
    for (const k in atributos) e.setAttribute(k, atributos[k]);
    return padre.appendChild(e);
  };

  /* Puntos al azar con una separación mínima, que se relaja si no caben. */
  function repartir(n, ancho, alto, margen, separacion, evitar = []) {
    const puntos = [];
    for (let intento = 0; puntos.length < n; intento++) {
      const p = { x: margen + Math.random() * (ancho - 2 * margen), y: margen + Math.random() * (alto - 2 * margen) };
      const s = separacion * Math.max(0.3, 1 - intento / 4000);
      if (puntos.every(q => Math.hypot(p.x - q.x, p.y - q.y) > s) && evitar.every(q => Math.hypot(p.x - q.x, p.y - q.y) > 22)) puntos.push(p);
    }
    return puntos;
  }

  function coste(sol) {
    let total = 0;
    for (const a of sol) total += a * precio.value;
    for (let c = 0; c < clientes.length; c++) {
      const f = cercanos[c].find(i => sol[i]);
      if (f === undefined) return Infinity;
      total += dist[c][f];
    }
    return total;
  }

  /* Búsqueda local: abrir, cerrar o intercambiar mientras el coste baje. */
  function busquedaLocal(sol, valor) {
    for (let mejora = true; mejora;) {
      mejora = false;
      let elegida = null;
      const probar = s => { const v = coste(s); if (v < valor - 1e-9) { valor = v; elegida = s.slice(); } };
      for (let i = 0; i < sol.length; i++) {
        sol[i] ^= 1; probar(sol);
        if (!sol[i]) for (let j = 0; j < sol.length; j++) if (!sol[j] && j !== i) { sol[j] = 1; probar(sol); sol[j] = 0; }
        sol[i] ^= 1;
      }
      if (elegida) { sol = elegida; mejora = true; }
    }
    return [sol, valor];
  }

  /* Búsqueda de vecindad variable (VNS) básica. */
  function vns(inicio, vueltas) {
    let [sol, valor] = busquedaLocal(inicio.slice(), coste(inicio));
    const pasos = [{ sol, valor }];
    for (let v = 0; v < vueltas; v++) for (let k = 1; k <= 5;) {
      const vecina = sol.slice();
      for (let i = 0; i < k; i++) vecina[Math.floor(Math.random() * vecina.length)] ^= 1;
      const [s, c] = busquedaLocal(vecina, coste(vecina));
      if (c < valor - 1e-9) { sol = s; valor = c; k = 1; pasos.push({ sol, valor }); } else k++;
    }
    return pasos;
  }

  function buscarReferencia() {
    mejor = { valor: Infinity };
    for (let i = 0; i < 4; i++) {
      const final = vns(lugares.map(() => +(Math.random() < 0.3)), 4).at(-1);
      if (final.valor < mejor.valor) mejor = final;
    }
  }

  function nuevoMapa() {
    turno++;
    const estrecho = mapa.clientWidth < 520;
    const ancho = Math.max(300, mapa.clientWidth), alto = estrecho ? 400 : Math.max(480, mapa.clientHeight);
    lugares = repartir(estrecho ? 13 : 22, ancho, alto, 32, estrecho ? 72 : 84);
    clientes = repartir(estrecho ? 50 : 95, ancho, alto, 14, estrecho ? 24 : 28, lugares);
    dist = clientes.map(c => lugares.map(l => Math.hypot(c.x - l.x, c.y - l.y) / 5));
    cercanos = dist.map(d => d.map((_, i) => i).sort((a, b) => d[a] - d[b]));
    abiertos = lugares.map((_, i) => +(i < 2));
    extremos = clientes.map(c => ({ x: c.x, y: c.y }));

    mapa.replaceChildren();
    const svg = el("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "group", "aria-label": T.mapa }, mapa);
    lineas = clientes.map(c => el("line", { x1: c.x, y1: c.y, x2: c.x, y2: c.y }, svg));
    clientes.forEach(c => el("circle", { cx: c.x, cy: c.y, r: 3.2 }, svg));
    grupos = lugares.map((l, i) => {
      const g = el("g", { class: "lugar", role: "button", tabindex: 0 }, svg);
      el("rect", { x: l.x - 22, y: l.y - 22, width: 44, height: 44, fill: "transparent" }, g);
      el("rect", { class: "marcador", x: l.x - 8, y: l.y - 8, width: 16, height: 16, rx: 2.5 }, g);
      const alternar = () => { turno++; resolver.disabled = false; abiertos[i] ^= 1; pintar(); };
      g.addEventListener("click", alternar);
      g.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); alternar(); } });
      return g;
    });
    resolver.disabled = false;
    buscarReferencia();
    pintar();
  }

  function pintar(texto) {
    const valor = coste(abiertos), n = abiertos.reduce((a, b) => a + b, 0);
    grupos.forEach((g, i) => {
      g.setAttribute("aria-pressed", !!abiertos[i]);
      g.setAttribute("aria-label", `${T.almacen} ${i + 1}`);
    });
    $("#demo-coste").textContent = n ? formato.format(valor) : "–";
    $("#demo-abiertos").textContent = n;
    if (valor < mejor.valor - 1e-9) mejor = { sol: abiertos.slice(), valor };
    const exceso = (valor / mejor.valor - 1) * 100;
    mensaje.textContent = texto || (!n ? T.vacio
      : exceso < 0.005 ? T.optimo
      : T.exceso(exceso.toLocaleString(region, { maximumFractionDigits: exceso < 1 ? 2 : 0 })));
    moverLineas(clientes.map((c, i) => { const f = cercanos[i].find(j => abiertos[j]); return f === undefined ? c : lugares[f]; }));
  }

  function moverLineas(destino) {
    cancelAnimationFrame(cuadro);
    const origen = extremos.map(p => ({ ...p })), inicio = performance.now(), duracion = quieto.matches ? 0 : 380;
    const paso = ahora => {
      const t = duracion ? Math.min(1, Math.max(0, (ahora - inicio) / duracion)) : 1, e = 1 - (1 - t) ** 3;
      lineas.forEach((l, i) => {
        extremos[i].x = origen[i].x + (destino[i].x - origen[i].x) * e;
        extremos[i].y = origen[i].y + (destino[i].y - origen[i].y) * e;
        l.setAttribute("x2", extremos[i].x); l.setAttribute("y2", extremos[i].y);
      });
      if (t < 1) cuadro = requestAnimationFrame(paso);
    };
    paso(inicio);
  }

  /* Muestra el camino del algoritmo desde la solución actual hasta la mejor. */
  resolver.addEventListener("click", async () => {
    const mio = ++turno, antes = coste(abiertos);
    resolver.disabled = true;
    const pasos = vns(abiertos, 6);
    if (pasos.at(-1).valor > mejor.valor + 1e-9) pasos.push(mejor);
    /* Intercala los cambios de uno en uno para que se vea cada decisión. */
    for (const p of pasos) for (let i = 0; i < abiertos.length; i++) if (abiertos[i] !== p.sol[i]) {
      if (!quieto.matches) await new Promise(r => setTimeout(r, 330));
      if (mio !== turno) return;
      abiertos[i] = p.sol[i];
      pintar(T.buscando);
    }
    const ahorro = Number.isFinite(antes) ? (1 - coste(abiertos) / antes) * 100 : 0;
    pintar(ahorro > 0.5 ? T.ahorro(formato.format(ahorro)) : T.igual);
    resolver.disabled = false;
  });

  $("#demo-nuevo").addEventListener("click", nuevoMapa);
  precio.addEventListener("input", () => {
    turno++; resolver.disabled = false;
    $("#demo-precio-valor").textContent = precio.value;
    buscarReferencia(); pintar();
  });
  let anchoPrevio = mapa.clientWidth;
  addEventListener("resize", () => {
    if ((mapa.clientWidth < 520) !== (anchoPrevio < 520)) nuevoMapa();
    anchoPrevio = mapa.clientWidth;
  });
  nuevoMapa();
}
