#!/usr/bin/env python3
"""Gera o index.html autocontido da Biblioteca de Filmes a partir de ../movies.json.

Uso:  python3 build.py
O site final é só o index.html (HTML+CSS+JS inline, dados embutidos).
Nenhum recurso externo é referenciado: funciona offline e no GitHub Pages.
"""
import hashlib
import json
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "movies.json")
OUT = os.path.join(HERE, "index.html")

MOVIE_FIELDS = [
    "title", "title_confidence", "year", "genre", "where_to_watch",
    "instagram_url", "instagram_urls", "author_username",
    "author_usernames", "date", "dates", "sources", "notes",
]
UNCERTAIN_FIELDS = [
    "title", "title_confidence", "year", "genre", "where_to_watch",
    "instagram_url", "author_username", "date", "notes", "reason", "sources",
]


def slugify(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:60] or "filme"


def stable_id(movie):
    """ID estável p/ o localStorage: título + primeiro link (não muda se a ordem mudar)."""
    basis = (movie.get("title") or "") + "|" + (movie.get("instagram_url") or "")
    digest = hashlib.sha1(basis.encode("utf-8")).hexdigest()[:8]
    return slugify(movie.get("title")) + "-" + digest


def pick(item, fields):
    return {k: item.get(k) for k in fields}


def main():
    with open(SRC, encoding="utf-8") as fh:
        raw = json.load(fh)

    movies = []
    for m in raw["movies"]:
        item = pick(m, MOVIE_FIELDS)
        item["id"] = stable_id(m)
        movies.append(item)

    uncertain = [pick(u, UNCERTAIN_FIELDS) for u in raw.get("uncertain", [])]

    # Só números-resumo da cobertura entram no site (sem notas internas da extração).
    data = {
        "movies": movies,
        "uncertain": uncertain,
        "meta": {
            "total": len(movies),
            "chat_period": "23/06/2025 a 26/12/2026",
            "saved_scanned": 534,
            "saved_total": 671,
        },
    }

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # Evita que qualquer texto dos dados feche a tag <script> embutida.
    payload = payload.replace("</", "<\\/")

    html = TEMPLATE.replace("__DATA_JSON__", payload)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"index.html gerado: {len(movies)} filmes, {len(uncertain)} para revisar, "
          f"{os.path.getsize(OUT)} bytes")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Biblioteca de Filmes</title>
<meta name="description" content="Filmes indicados pela Marcelle no Instagram e filmes salvos, reunidos numa biblioteca só.">
<style>
:root{
  --bg:#0d0b12; --bg2:#17131f; --card:#1d1829; --card2:#241d36;
  --text:#f3eefc; --muted:#b8add1; --line:#352b4d;
  --accent:#e8b64c; --accent2:#ff5d73; --ok:#57d9a3; --chip:#2b2144;
  --radius:16px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1100px 500px at 50% -120px,#3a2560 0,var(--bg) 55%);
  color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
.wrap{max-width:1120px;margin:0 auto;padding:20px 16px 64px}
header.hero{text-align:center;padding:28px 8px 10px}
.hero .kicker{letter-spacing:.28em;text-transform:uppercase;font-size:.72rem;color:var(--accent);margin:0}
.hero h1{font-size:clamp(2rem,6vw,3.2rem);margin:.15em 0 .1em;line-height:1.05}
.hero p.sub{color:var(--muted);margin:0 auto;max-width:560px}
.counters{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:20px 0 6px}
.counter{background:var(--card);border:1px solid var(--line);border-radius:999px;
  padding:7px 16px;font-size:.92rem;color:var(--muted)}
.counter b{color:var(--text);font-size:1.05rem}
.counter.want b{color:var(--accent)} .counter.seen b{color:var(--ok)}
.controls{position:sticky;top:0;z-index:20;background:rgba(13,11,18,.92);
  backdrop-filter:blur(8px);border:1px solid var(--line);border-radius:var(--radius);
  padding:12px;margin:16px 0 8px}
.controls .row{display:flex;gap:8px;flex-wrap:wrap}
.controls input[type=search]{flex:1 1 220px}
.controls select{flex:1 1 130px}
input,select,textarea,button{font:inherit;color:var(--text)}
input[type=search],select,textarea{background:var(--bg2);border:1px solid var(--line);
  border-radius:10px;padding:10px 12px;outline:none}
input[type=search]:focus,select:focus,textarea:focus{border-color:var(--accent)}
button{cursor:pointer;border:1px solid var(--line);background:var(--chip);
  border-radius:10px;padding:9px 14px}
button:hover{border-color:var(--accent)}
button.primary{background:linear-gradient(135deg,var(--accent2),#ff8a5c);border:none;
  color:#22101a;font-weight:700}
button.ghost{background:transparent;color:var(--muted)}
.results-line{color:var(--muted);font-size:.92rem;margin:10px 2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.card{background:linear-gradient(165deg,var(--card2),var(--card));border:1px solid var(--line);
  border-radius:var(--radius);padding:16px;display:flex;flex-direction:column;gap:8px;
  cursor:pointer;transition:transform .12s ease,border-color .12s ease;text-align:left;width:100%}
.card:hover{transform:translateY(-2px);border-color:var(--accent)}
.card .poster{height:74px;border-radius:10px;display:flex;align-items:center;justify-content:center;
  font-size:2rem;background:linear-gradient(135deg,#2e2150,#171126);border:1px solid var(--line)}
.card h3{margin:2px 0 0;font-size:1.08rem;line-height:1.25}
.meta{color:var(--muted);font-size:.88rem}
.badges{display:flex;gap:6px;flex-wrap:wrap}
.badge{font-size:.74rem;padding:3px 9px;border-radius:999px;background:var(--chip);
  border:1px solid var(--line);color:var(--muted)}
.badge.chat{color:#ffd9a0;border-color:#6b5320}
.badge.salvos{color:#a9e6ff;border-color:#24556b}
.badge.both{color:#ffc4d1;border-color:#7a2f42}
.badge.where{color:var(--text)}
.card .spacer{flex:1}
.status-row{display:flex;gap:6px}
.status-row button{flex:1;padding:7px 4px;font-size:.82rem;border-radius:8px;color:var(--muted)}
.status-row button.on-want{background:#4a3a12;color:var(--accent);border-color:var(--accent);font-weight:700}
.status-row button.on-seen{background:#123a2a;color:var(--ok);border-color:var(--ok);font-weight:700}
.stars{display:flex;gap:2px;align-items:center}
.stars button{background:none;border:none;padding:2px;font-size:1.15rem;color:#57497a;line-height:1}
.stars button.lit{color:var(--accent)}
.note-flag{font-size:.8rem;color:var(--muted)}
.ig-link{font-size:.88rem;text-decoration:none;font-weight:600}
.ig-link:hover{text-decoration:underline}
.empty{text-align:center;color:var(--muted);padding:48px 16px;border:1px dashed var(--line);
  border-radius:var(--radius)}
section.review{margin-top:44px;background:var(--bg2);border:1px solid var(--line);
  border-radius:var(--radius);padding:20px}
section.review h2{margin-top:0}
.review ul{margin:0;padding-left:18px;color:var(--muted)}
.review li{margin:8px 0}
.review .t{color:var(--text)}
.notice{margin-top:16px;color:var(--muted);font-size:.9rem;border-left:3px solid var(--accent);
  padding:4px 0 4px 12px}
footer{color:var(--muted);text-align:center;font-size:.85rem;margin-top:36px}
/* Modal */
.overlay{position:fixed;inset:0;background:rgba(5,3,10,.78);z-index:50;display:none;
  align-items:flex-end;justify-content:center;padding:0}
.overlay.open{display:flex}
.sheet{background:var(--bg2);border:1px solid var(--line);border-radius:20px 20px 0 0;
  width:100%;max-width:640px;max-height:92vh;overflow:auto;padding:22px 20px 28px}
@media(min-width:640px){.overlay{align-items:center;padding:20px}.sheet{border-radius:20px}}
.sheet h2{margin:0 40px 4px 0;font-size:1.5rem;line-height:1.2}
.sheet .close{position:sticky;float:right;border-radius:999px;width:38px;height:38px;padding:0}
.sheet textarea{width:100%;min-height:76px;resize:vertical}
.sheet label{display:block;margin:16px 0 6px;color:var(--muted);font-size:.9rem}
.sheet .links{margin:8px 0;padding-left:18px}
.roll-title{font-size:1.6rem;text-align:center;margin:18px 0 4px;min-height:2.2em;
  display:flex;align-items:center;justify-content:center}
.roll-sub{text-align:center;color:var(--muted);margin:0 0 8px}
.sheet .actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.sheet .actions button{flex:1}
@media(max-width:560px){.grid{grid-template-columns:1fr 1fr;gap:10px}
  .card{padding:12px}.card .poster{height:52px;font-size:1.5rem}}
@media(max-width:380px){.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <p class="kicker">🎬 Noite de cinema</p>
    <h1>Biblioteca de Filmes</h1>
    <p class="sub">Os filmes que a Marcelle indicou no chat do Instagram, junto com os filmes salvos — tudo num lugar só.</p>
    <div class="counters" id="counters"></div>
  </header>

  <div class="controls">
    <div class="row">
      <input type="search" id="q" placeholder="Buscar por título, gênero, onde assistir, autor…" aria-label="Buscar filmes">
      <button class="primary" id="btn-sortear" type="button">🎲 Sortear um filme</button>
    </div>
    <div class="row" style="margin-top:8px">
      <select id="f-fonte" aria-label="Filtrar por fonte">
        <option value="">Todas as fontes</option>
        <option value="chat">💬 Indicados pela Marcelle</option>
        <option value="salvos">🔖 Dos salvos</option>
        <option value="ambos">💬🔖 Nos dois lugares</option>
      </select>
      <select id="f-genero" aria-label="Filtrar por gênero"><option value="">Todos os gêneros</option></select>
      <select id="f-onde" aria-label="Filtrar por onde assistir"><option value="">Onde assistir: tudo</option></select>
      <select id="f-status" aria-label="Filtrar por status">
        <option value="">Qualquer status</option>
        <option value="want">🍿 Quero assistir</option>
        <option value="seen">✅ Já assisti</option>
        <option value="none">Sem status</option>
      </select>
      <select id="f-ordem" aria-label="Ordenar">
        <option value="recentes">Mais recentes</option>
        <option value="az">Título A–Z</option>
        <option value="ano">Ano (mais novo)</option>
      </select>
      <button class="ghost" id="btn-limpar" type="button">Limpar filtros</button>
    </div>
  </div>

  <p class="results-line" id="results-line"></p>
  <main class="grid" id="grid"></main>
  <div class="empty" id="empty" hidden>Nenhum filme bate com esses filtros. Tenta limpar a busca. 🍿</div>

  <section class="review" id="review"></section>

  <footer>
    Status, estrelas e anotações ficam salvos só neste navegador (localStorage) — não sincronizam entre aparelhos ou pessoas.
  </footer>
</div>

<div class="overlay" id="overlay" role="dialog" aria-modal="true">
  <div class="sheet" id="sheet"></div>
</div>

<script>
"use strict";
const DATA = __DATA_JSON__;
const MOVIES = DATA.movies;
const LS_KEY = "biblioteca-filmes-v1";

/* ---------- estado pessoal (localStorage) ---------- */
let state = {};
try { state = JSON.parse(localStorage.getItem(LS_KEY) || "{}") || {}; } catch (e) { state = {}; }
function saveState(){ try { localStorage.setItem(LS_KEY, JSON.stringify(state)); } catch (e) {} }
function myState(id){ return state[id] || {}; }
function setMyState(id, patch){
  state[id] = Object.assign({}, state[id], patch);
  if (!state[id].status && !state[id].rating && !state[id].note) delete state[id];
  saveState();
}

/* ---------- utilidades ---------- */
const $ = (s) => document.querySelector(s);
function esc(s){
  return String(s == null ? "" : s)
    .replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")
    .replace(/"/g,"&quot;").replace(/'/g,"&#39;");
}
function norm(s){
  return String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
}
function fmtDate(iso){
  if (!iso) return "";
  const d = new Date(iso);
  if (isNaN(d)) return String(iso).slice(0,10).split("-").reverse().join("/");
  return d.toLocaleDateString("pt-BR", {day:"2-digit", month:"short", year:"numeric"});
}
function genreTokens(genre){
  if (!genre) return [];
  return genre.split("/").map(t => t.trim()).filter(Boolean)
    .map(t => t.charAt(0).toUpperCase() + t.slice(1).toLowerCase());
}
function whereCats(where){
  if (!where) return [];
  const w = norm(where), cats = [];
  if (w.includes("netflix")) cats.push("Netflix");
  if (w.includes("prime video")) cats.push("Prime Video");
  if (w.includes("hbo") || w.includes("max")) cats.push("HBO Max");
  if (w.includes("youtube")) cats.push("YouTube");
  if (w.includes("mubi")) cats.push("Mubi");
  if (w.includes("paramount")) cats.push("Paramount+");
  if (w.includes("claro")) cats.push("Claro TV");
  if (w.includes("telegram")) cats.push("Telegram");
  if (w.includes("cinema")) cats.push("Cinemas");
  if (!cats.length) cats.push("Outro / link na bio");
  return cats;
}
function sourceBadge(m){
  const chat = m.sources.includes("chat"), salvos = m.sources.includes("salvos");
  if (chat && salvos) return '<span class="badge both">💬🔖 Marcelle + Salvos</span>';
  if (chat) return '<span class="badge chat">💬 Marcelle no chat</span>';
  return '<span class="badge salvos">🔖 Salvos</span>';
}
const GENRE_ICON = [
  [/terror/, "👻"], [/suspense/, "🔍"], [/anim/, "🎨"], [/document/, "🎥"],
  [/comedia/, "😂"], [/romance/, "💘"], [/fantasia|ficcao/, "🐉"],
  [/drama/, "🎭"], [/familia/, "🏠"],
];
function iconFor(m){
  const g = norm(m.genre);
  for (const [re, icon] of GENRE_ICON) if (re.test(g)) return icon;
  return "🎬";
}

/* ---------- filtros ---------- */
const els = { q:$("#q"), fonte:$("#f-fonte"), genero:$("#f-genero"),
              onde:$("#f-onde"), status:$("#f-status"), ordem:$("#f-ordem") };

(function fillFilterOptions(){
  const genres = new Map(), wheres = new Map();
  MOVIES.forEach(m => {
    genreTokens(m.genre).forEach(g => genres.set(g, (genres.get(g)||0)+1));
    whereCats(m.where_to_watch).forEach(c => wheres.set(c, (wheres.get(c)||0)+1));
  });
  [...genres.keys()].sort((a,b)=>a.localeCompare(b,"pt-BR")).forEach(g => {
    const o = document.createElement("option");
    o.value = g; o.textContent = g + " (" + genres.get(g) + ")";
    els.genero.appendChild(o);
  });
  [...wheres.keys()].sort((a,b)=>a.localeCompare(b,"pt-BR")).forEach(c => {
    const o = document.createElement("option");
    o.value = c; o.textContent = c + " (" + wheres.get(c) + ")";
    els.onde.appendChild(o);
  });
})();

function matches(m){
  const q = norm(els.q.value.trim());
  if (q){
    const hay = norm([m.title, m.genre, m.where_to_watch,
      (m.author_usernames||[]).join(" "), m.year].join(" "));
    if (!q.split(/\s+/).every(word => hay.includes(word))) return false;
  }
  const f = els.fonte.value;
  if (f === "chat" && !m.sources.includes("chat")) return false;
  if (f === "salvos" && !m.sources.includes("salvos")) return false;
  if (f === "ambos" && !(m.sources.includes("chat") && m.sources.includes("salvos"))) return false;
  if (els.genero.value && !genreTokens(m.genre).includes(els.genero.value)) return false;
  if (els.onde.value && !whereCats(m.where_to_watch).includes(els.onde.value)) return false;
  const st = myState(m.id).status || "none";
  if (els.status.value && st !== els.status.value) return false;
  return true;
}
function visibleMovies(){
  const list = MOVIES.filter(matches);
  const ord = els.ordem.value;
  if (ord === "az") list.sort((a,b)=>a.title.localeCompare(b.title,"pt-BR"));
  else if (ord === "ano") list.sort((a,b)=>((b.year||0)-(a.year||0)) ||
                                     a.title.localeCompare(b.title,"pt-BR"));
  else list.sort((a,b)=>String(b.date||"").localeCompare(String(a.date||"")));
  return list;
}

/* ---------- renderização ---------- */
function renderCounters(){
  let want = 0, seen = 0;
  MOVIES.forEach(m => {
    const s = myState(m.id).status;
    if (s === "want") want++; else if (s === "seen") seen++;
  });
  $("#counters").innerHTML =
    '<span class="counter"><b>' + MOVIES.length + '</b> filmes</span>' +
    '<span class="counter want">🍿 <b>' + want + '</b> quero assistir</span>' +
    '<span class="counter seen">✅ <b>' + seen + '</b> já assistidos</span>';
}
function starsHtml(m){
  const rating = myState(m.id).rating || 0;
  let html = '<span class="stars" role="group" aria-label="Sua avaliação">';
  for (let i = 1; i <= 5; i++){
    html += '<button type="button" data-star="' + i + '" data-id="' + esc(m.id) +
      '" class="' + (i <= rating ? "lit" : "") + '" aria-label="' + i + ' estrela(s)">' +
      (i <= rating ? "★" : "☆") + "</button>";
  }
  return html + "</span>";
}
function cardHtml(m){
  const st = myState(m.id);
  const metaBits = [m.year, m.genre, fmtDate(m.date)].filter(Boolean).join(" · ");
  return '<article class="card" data-open="' + esc(m.id) + '" tabindex="0" role="button" ' +
      'aria-label="Detalhes de ' + esc(m.title) + '">' +
    '<div class="poster" aria-hidden="true">' + iconFor(m) + "</div>" +
    "<h3>" + esc(m.title) + "</h3>" +
    (metaBits ? '<div class="meta">' + esc(metaBits) + "</div>" : "") +
    '<div class="badges">' + sourceBadge(m) +
      (m.where_to_watch ? '<span class="badge where">📺 ' + esc(m.where_to_watch) + "</span>" : "") +
    "</div>" +
    '<div class="spacer"></div>' +
    starsHtml(m) +
    (st.note ? '<div class="note-flag">📝 ' + esc(st.note.slice(0,60)) +
               (st.note.length > 60 ? "…" : "") + "</div>" : "") +
    '<div class="status-row">' +
      '<button type="button" data-status="want" data-id="' + esc(m.id) + '" class="' +
        (st.status === "want" ? "on-want" : "") + '">🍿 Quero assistir</button>' +
      '<button type="button" data-status="seen" data-id="' + esc(m.id) + '" class="' +
        (st.status === "seen" ? "on-seen" : "") + '">✅ Já assisti</button>' +
    "</div>" +
    (m.instagram_url
      ? '<a class="ig-link" href="' + esc(m.instagram_url) +
        '" target="_blank" rel="noopener noreferrer">Ver no Instagram ↗</a>'
      : "") +
  "</article>";
}
function render(){
  const list = visibleMovies();
  $("#grid").innerHTML = list.map(cardHtml).join("");
  $("#empty").hidden = list.length > 0;
  $("#results-line").textContent = list.length === MOVIES.length
    ? "Mostrando todos os " + MOVIES.length + " filmes."
    : "Mostrando " + list.length + " de " + MOVIES.length + " filmes.";
  renderCounters();
}

/* ---------- detalhe (modal) ---------- */
const overlay = $("#overlay"), sheet = $("#sheet");
function openSheet(html){ sheet.innerHTML = html; overlay.classList.add("open"); }
function closeSheet(){ overlay.classList.remove("open"); sheet.innerHTML = ""; }
overlay.addEventListener("click", (e) => { if (e.target === overlay) closeSheet(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeSheet(); });

function openDetail(id){
  const m = MOVIES.find(x => x.id === id);
  if (!m) return;
  const st = myState(id);
  const authors = (m.author_usernames && m.author_usernames.length)
    ? m.author_usernames : (m.author_username ? [m.author_username] : []);
  const dates = (m.dates && m.dates.length) ? m.dates : (m.date ? [m.date] : []);
  const links = (m.instagram_urls && m.instagram_urls.length)
    ? m.instagram_urls : (m.instagram_url ? [m.instagram_url] : []);
  openSheet(
    '<button class="close" type="button" data-close aria-label="Fechar">✕</button>' +
    "<h2>" + iconFor(m) + " " + esc(m.title) + "</h2>" +
    '<div class="meta">' + esc([m.year, m.genre].filter(Boolean).join(" · ")) + "</div>" +
    '<div class="badges" style="margin-top:8px">' + sourceBadge(m) +
      (m.where_to_watch ? '<span class="badge where">📺 ' + esc(m.where_to_watch) + "</span>" : "") +
      (m.title_confidence && m.title_confidence !== "alta"
        ? '<span class="badge">título: confiança ' + esc(m.title_confidence) + "</span>" : "") +
    "</div>" +
    (m.notes ? "<p>" + esc(m.notes) + "</p>" : "") +
    (authors.length ? '<p class="meta">Post de: ' +
      authors.map(a => "@" + esc(a)).join(", ") + "</p>" : "") +
    (dates.length ? '<p class="meta">Data(s): ' +
      dates.map(fmtDate).map(esc).join(", ") + "</p>" : "") +
    (links.length ? '<ul class="links">' + links.map((u,i) =>
      '<li><a href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">' +
      "Ver no Instagram" + (links.length > 1 ? " (" + (i+1) + ")" : "") + " ↗</a></li>"
    ).join("") + "</ul>" : "") +
    "<label>Status</label>" +
    '<div class="status-row">' +
      '<button type="button" data-status="want" data-id="' + esc(m.id) + '" class="' +
        (st.status === "want" ? "on-want" : "") + '">🍿 Quero assistir</button>' +
      '<button type="button" data-status="seen" data-id="' + esc(m.id) + '" class="' +
        (st.status === "seen" ? "on-seen" : "") + '">✅ Já assisti</button>' +
    "</div>" +
    "<label>Sua avaliação</label>" + starsHtml(m) +
    '<label for="note-box">Sua anotação</label>' +
    '<textarea id="note-box" data-note="' + esc(m.id) +
      '" placeholder="Ex.: assistir com a Marcelle no sábado…">' +
      esc(st.note || "") + "</textarea>"
  );
}

/* ---------- sorteio ---------- */
function sortear(){
  const pool = visibleMovies().filter(m => myState(m.id).status !== "seen");
  if (!pool.length){
    openSheet('<button class="close" type="button" data-close aria-label="Fechar">✕</button>' +
      "<h2>🎲 Sortear um filme</h2><p>Nenhum filme não assistido bate com os filtros atuais. " +
      "Limpa os filtros ou desmarca algum “já assisti” e tenta de novo. 🍿</p>");
    return;
  }
  const winner = pool[Math.floor(Math.random() * pool.length)];
  openSheet('<button class="close" type="button" data-close aria-label="Fechar">✕</button>' +
    "<h2 style='text-align:center'>🎲 Filme da noite</h2>" +
    '<p class="roll-sub">Sorteando entre ' + pool.length + " filme(s) não assistido(s)" +
      " dos filtros atuais…</p>" +
    '<div class="roll-title" id="roll-title">🎬</div>' +
    '<p class="roll-sub" id="roll-sub"></p>' +
    '<div class="actions" id="roll-actions" hidden>' +
      '<button type="button" class="primary" data-open="' + esc(winner.id) + '">Ver detalhes</button>' +
      '<button type="button" id="btn-again">🎲 Sortear outro</button>' +
    "</div>");
  let ticks = 0;
  const timer = setInterval(() => {
    const el = $("#roll-title");
    if (!el){ clearInterval(timer); return; }
    el.textContent = pool[Math.floor(Math.random() * pool.length)].title;
    if (++ticks >= 14){
      clearInterval(timer);
      el.textContent = iconFor(winner) + " " + winner.title;
      $("#roll-sub").textContent = [winner.year, winner.genre, winner.where_to_watch]
        .filter(Boolean).join(" · ");
      $("#roll-actions").hidden = false;
      const again = $("#btn-again");
      if (again) again.addEventListener("click", sortear);
    }
  }, 90);
}

/* ---------- seção "Para revisar" + cobertura ---------- */
(function renderReview(){
  const items = DATA.uncertain.map(u =>
    "<li><span class='t'>" + esc(u.title) + "</span>" +
    (u.notes ? " — " + esc(u.notes) : "") +
    (u.instagram_url ? ' <a href="' + esc(u.instagram_url) +
      '" target="_blank" rel="noopener noreferrer">Ver no Instagram ↗</a>' : "") +
    "</li>").join("");
  $("#review").innerHTML =
    "<h2>🔎 Para revisar (" + DATA.uncertain.length + ")</h2>" +
    "<p class='meta'>Itens que apareceram nas fontes, mas sem título de filme identificável:</p>" +
    "<ul>" + items + "</ul>" +
    "<div class='notice'><b>Cobertura parcial:</b> do chat com a Marcelle foram lidas as mensagens de " +
    esc(DATA.meta.chat_period) + " (indicações mais antigas, ou sem o texto “filme”, podem ter ficado de fora). " +
    "Dos salvos, o Instagram entregou " + DATA.meta.saved_scanned + " de " + DATA.meta.saved_total +
    " itens. A biblioteca pode ser atualizada depois com uma nova coleta.</div>";
})();

/* ---------- eventos ---------- */
Object.values(els).forEach(el => el.addEventListener("input", render));
els.ordem.addEventListener("change", render);
$("#btn-limpar").addEventListener("click", () => {
  els.q.value = ""; els.fonte.value = ""; els.genero.value = "";
  els.onde.value = ""; els.status.value = ""; els.ordem.value = "recentes";
  render();
});
$("#btn-sortear").addEventListener("click", sortear);

document.addEventListener("click", (e) => {
  const close = e.target.closest("[data-close]");
  if (close){ closeSheet(); return; }
  const statusBtn = e.target.closest("[data-status]");
  if (statusBtn){
    const id = statusBtn.dataset.id, want = statusBtn.dataset.status;
    const current = myState(id).status;
    setMyState(id, { status: current === want ? null : want });
    render();
    if (overlay.classList.contains("open")) openDetail(id);
    return;
  }
  const star = e.target.closest("[data-star]");
  if (star){
    const id = star.dataset.id, value = Number(star.dataset.star);
    setMyState(id, { rating: myState(id).rating === value ? null : value });
    render();
    if (overlay.classList.contains("open")) openDetail(id);
    return;
  }
  if (e.target.closest("a")) return; // links do Instagram abrem normalmente
  const opener = e.target.closest("[data-open]");
  if (opener) openDetail(opener.dataset.open);
});
document.addEventListener("input", (e) => {
  const box = e.target.closest("[data-note]");
  if (box) setMyState(box.dataset.note, { note: box.value.trim() || null });
});
document.addEventListener("change", (e) => {
  if (e.target.closest("[data-note]")) render();
});
$("#grid").addEventListener("keydown", (e) => {
  if ((e.key === "Enter" || e.key === " ") && e.target.matches("[data-open]")){
    e.preventDefault(); openDetail(e.target.dataset.open);
  }
});

render();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
