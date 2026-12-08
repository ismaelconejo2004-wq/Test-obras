/* global OBRES, PERIODES */
const $ = (s) => document.querySelector(s);
// Cada imatge és {f: fitxer local, src: nom del fitxer a Wikimedia Commons}
const imgUrl = (im) => im.f;

// ---------- Estadístiques (localStorage) ----------
const STATS_KEY = "testObres.stats";
const stats = JSON.parse(localStorage.getItem(STATS_KEY) || "{}");
const desaStats = () => localStorage.setItem(STATS_KEY, JSON.stringify(stats));
function registra(id, encert) {
  const s = (stats[id] ||= { ok: 0, ko: 0, ultim: null });
  encert ? s.ok++ : s.ko++;
  s.ultim = encert;
  desaStats();
}

// ---------- Navegació ----------
document.querySelectorAll(".tab").forEach((b) =>
  b.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((x) => x.classList.toggle("active", x === b));
    document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === b.dataset.view));
    if (b.dataset.view === "estudi") pintaEstudi();
  })
);

// ---------- Lightbox ----------
const lb = $("#lightbox");
function obreLightbox(f) { lb.querySelector("img").src = imgUrl(f); lb.classList.remove("hidden"); }
lb.addEventListener("click", () => lb.classList.add("hidden"));
document.addEventListener("keydown", (e) => { if (e.key === "Escape") lb.classList.add("hidden"); });

function imgEl(f) {
  const i = document.createElement("img");
  i.loading = "lazy";
  i.src = imgUrl(f);
  i.alt = "";
  i.addEventListener("click", () => obreLightbox(f));
  return i;
}

// ---------- Chips de períodes ----------
function chips(cont, onChange) {
  const sel = new Set(PERIODES);
  const tots = document.createElement("button");
  tots.className = "chip on"; tots.textContent = "Tots";
  cont.appendChild(tots);
  const bs = PERIODES.map((p) => {
    const b = document.createElement("button");
    b.className = "chip on"; b.textContent = p; b.type = "button";
    b.addEventListener("click", () => {
      sel.has(p) ? sel.delete(p) : sel.add(p);
      b.classList.toggle("on", sel.has(p));
      tots.classList.toggle("on", sel.size === PERIODES.length);
      onChange(sel);
    });
    cont.appendChild(b);
    return b;
  });
  tots.type = "button";
  tots.addEventListener("click", () => {
    const totsOn = sel.size === PERIODES.length;
    PERIODES.forEach((p) => (totsOn ? sel.delete(p) : sel.add(p)));
    bs.forEach((b) => b.classList.toggle("on", !totsOn));
    tots.classList.toggle("on", !totsOn);
    onChange(sel);
  });
  return sel;
}

// ---------- MODE ESTUDI ----------
let amagaNoms = false;
const selEstudi = chips($("#filtres-estudi"), () => pintaEstudi());
const toggle = document.createElement("label");
toggle.className = "check";
toggle.innerHTML = '<input type="checkbox" id="amaga"> Amaga els noms (clica per revelar-los) per autoavaluar-te';
$("#estudi .toolbar").appendChild(toggle);
$("#amaga").addEventListener("change", (e) => { amagaNoms = e.target.checked; pintaEstudi(); });
$("#cerca").addEventListener("input", () => pintaEstudi());

function pintaEstudi() {
  const q = normalitza($("#cerca").value);
  const llista = $("#llista");
  llista.innerHTML = "";
  PERIODES.filter((p) => selEstudi.has(p)).forEach((p) => {
    const obres = OBRES.filter((o) => o.periode === p && (!q || normalitza(o.nom + " " + (o.alies || []).join(" ")).includes(q)));
    if (!obres.length) return;
    const sec = document.createElement("div");
    sec.className = "periode";
    sec.innerHTML = `<h2>${p} <small class="muted">(${obres.length})</small></h2>`;
    const grid = document.createElement("div");
    grid.className = "obres";
    obres.forEach((o) => {
      const c = document.createElement("div");
      c.className = "obra" + (amagaNoms ? " amagat" : "");
      const im = document.createElement("div");
      im.className = "imatges n" + Math.min(o.imatges.length, 3);
      o.imatges.slice(0, 3).forEach((f) => im.appendChild(imgEl(f)));
      const s = stats[o.id];
      const info = document.createElement("div");
      info.className = "info";
      info.innerHTML = `<h3>${o.nom}</h3><div class="per">${o.periode}</div>` +
        (o.nota ? `<div class="stat">${o.nota}</div>` : "") +
        (s ? `<div class="stat">Test: ✅ ${s.ok} · ❌ ${s.ko}</div>` : "");
      info.addEventListener("click", () => c.classList.remove("amagat"));
      c.append(im, info);
      grid.appendChild(c);
    });
    sec.appendChild(grid);
    llista.appendChild(sec);
  });
}

// ---------- Comparació de respostes ----------
const STOP = new Set(["de", "del", "d", "la", "el", "l", "les", "els", "a", "i", "o", "dit", "dita", "the", "of", "art", "en", "al"]);
function normalitza(s) {
  return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
    .replace(/·/g, "").replace(/[^a-z0-9]+/g, " ").trim();
}
const tokens = (s) => normalitza(s).split(" ").filter((t) => t && !STOP.has(t));
function lev(a, b) {
  const m = a.length, n = b.length;
  if (!m) return n; if (!n) return m;
  let prev = Array.from({ length: n + 1 }, (_, j) => j);
  for (let i = 1; i <= m; i++) {
    const cur = [i];
    for (let j = 1; j <= n; j++)
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    prev = cur;
  }
  return prev[n];
}
const sim = (a, b) => (a || b ? 1 - lev(a, b) / Math.max(a.length, b.length) : 1);
// Puntuació 0..1 entre la resposta i un nom candidat
function puntua(resposta, candidat) {
  const r = tokens(resposta), c = tokens(candidat);
  if (!r.length || !c.length) return 0;
  const global = sim(r.join(" "), c.join(" "));
  // tots els mots del candidat apareixen (aproximadament) a la resposta
  const cobertura = c.filter((t) => r.some((x) => sim(x, t) >= 0.75)).length / c.length;
  return Math.max(global, cobertura * 0.98);
}
function puntuaObra(resposta, o) {
  return Math.max(...[o.nom, ...(o.alies || [])].map((n) => puntua(resposta, n)));
}

// ---------- MODE TEST ----------
const selTest = chips($("#filtres-test"), () => infoPool());
function pool() {
  return OBRES.filter((o) => selTest.has(o.periode) && o.imatges.length &&
    (!$("#nomes-errors").checked || (stats[o.id] && stats[o.id].ultim === false)));
}
function infoPool() { $("#info-pool").textContent = `${pool().length} obres seleccionades.`; }
$("#nomes-errors").addEventListener("change", infoPool);
infoPool();

$("#noms").innerHTML = OBRES.map((o) => `<option value="${o.nom.replace(/"/g, "&quot;")}">`).join("");
$("#resposta-periode").innerHTML = '<option value="">— Període —</option>' + PERIODES.map((p) => `<option>${p}</option>`).join("");

let preguntes = [], idx = 0, punts = 0, actual = null, respost = false, errors = [];
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

$("#comenca").addEventListener("click", () => {
  const p = pool();
  if (!p.length) { alert("No hi ha cap obra seleccionada."); return; }
  preguntes = shuffle(p.slice()).map((o) => ({ o, f: o.imatges[Math.floor(Math.random() * o.imatges.length)] }));
  idx = 0; punts = 0; errors = [];
  $("#resposta-periode").classList.toggle("hidden", !$("#demana-periode").checked);
  $("#config-test").classList.add("hidden");
  $("#resultat").classList.add("hidden");
  $("#joc").classList.remove("hidden");
  seguent();
});
$("#sortir").addEventListener("click", final);

function seguent() {
  if (idx >= preguntes.length) return final();
  actual = preguntes[idx];
  respost = false;
  $("#img-test").src = imgUrl(actual.f);
  $("#resposta").value = "";
  $("#resposta-periode").value = "";
  $("#feedback").className = "hidden";
  $("#form-resposta button[type=submit]").textContent = "Comprova";
  $("#progres").textContent = `Pregunta ${idx + 1} / ${preguntes.length}`;
  $("#punts").textContent = `Encerts: ${punts}`;
  $("#resposta").focus();
}

$("#form-resposta").addEventListener("submit", (e) => {
  e.preventDefault();
  if (respost) { idx++; seguent(); } else corregeix(false);
});
$("#no-ho-se").addEventListener("click", () => { if (respost) { idx++; seguent(); } else corregeix(true); });

function corregeix(rendit) {
  respost = true;
  const o = actual.o;
  const resp = $("#resposta").value;
  const ps = rendit ? 0 : puntuaObra(resp, o);
  const okNom = ps >= 0.72;
  const demanaPer = $("#demana-periode").checked;
  const okPer = !demanaPer || $("#resposta-periode").value === o.periode;
  // Quina obra s'assembla més al que ha escrit (per si confon dues obres)
  let millor = null;
  if (!okNom && resp.trim()) {
    millor = OBRES.map((x) => [x, puntuaObra(resp, x)]).sort((a, b) => b[1] - a[1])[0];
    if (millor[0] === o || millor[1] < 0.72) millor = null;
  }
  const encert = okNom && okPer;
  if (encert) punts++; else errors.push({ o, resp, per: $("#resposta-periode").value });
  registra(o.id, encert);

  const fb = $("#feedback");
  fb.className = encert ? "ok" : okNom ? "mig" : "ko";
  let html = encert ? "<strong>✅ Correcte!</strong>" :
    okNom ? "<strong>🟠 Nom correcte, però el període no.</strong>" : "<strong>❌ Incorrecte.</strong>";
  html += `<div>És: <strong>${o.nom}</strong> — <em>${o.periode}</em></div>`;
  if (o.nota) html += `<div class="muted">${o.nota}</div>`;
  if (millor) html += `<div class="muted">Has escrit una cosa semblant a «${millor[0].nom}» (${millor[0].periode}).</div>`;
  if (!encert && !rendit && resp.trim()) html += `<button type="button" id="override" class="link">Ho tenia bé (compta-ho com a encert)</button>`;
  html += `<div class="mini"></div>`;
  fb.innerHTML = html;
  o.imatges.forEach((f) => fb.querySelector(".mini").appendChild(imgEl(f)));
  const ov = $("#override");
  if (ov) ov.addEventListener("click", () => {
    punts++; errors.pop();
    stats[o.id].ko--; stats[o.id].ok++; stats[o.id].ultim = true; desaStats();
    fb.className = "ok"; ov.remove();
    $("#punts").textContent = `Encerts: ${punts}`;
  });
  $("#punts").textContent = `Encerts: ${punts}`;
  $("#form-resposta button[type=submit]").textContent = idx + 1 < preguntes.length ? "Següent →" : "Veure resultat";
  $("#form-resposta button[type=submit]").focus();
}

function final() {
  const fetes = idx + (respost ? 1 : 0);
  $("#joc").classList.add("hidden");
  const r = $("#resultat");
  r.classList.remove("hidden");
  const pct = fetes ? Math.round((100 * punts) / fetes) : 0;
  r.innerHTML = `<h2>Resultat: ${punts} / ${fetes} (${pct}%)</h2>` +
    (errors.length ? `<p>Obres a repassar:</p><ul class="taula-errors">${errors.map((e) =>
      `<li><strong>${e.o.nom}</strong> — ${e.o.periode}${e.resp ? ` <span class="muted">(has dit: «${e.resp}»${e.per ? ", " + e.per : ""})</span>` : ""}</li>`).join("")}</ul>` : "<p>Cap error. 🎉</p>") +
    `<button class="primary" id="torna">Nou test</button>`;
  $("#torna").addEventListener("click", () => { r.classList.add("hidden"); $("#config-test").classList.remove("hidden"); infoPool(); });
}

pintaEstudi();
