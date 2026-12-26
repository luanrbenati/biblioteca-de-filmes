#!/usr/bin/env python3
"""Gera o index.html da Biblioteca de Filmes a partir de ../movies.json + ../posters.json.

Uso:  python3 build.py
O site final é só o index.html (HTML+CSS+JS inline, dados embutidos).
As capas dos filmes são carregadas das URLs em posters.json (com fallback
tipográfico se faltarem ou falharem); o resto funciona offline e no GitHub Pages.
"""
import hashlib
import json
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "movies.json")
SRC_POSTERS = os.path.join(HERE, "..", "posters.json")
OUT = os.path.join(HERE, "index.html")

MOVIE_FIELDS = [
    "title", "title_confidence", "year", "genre", "where_to_watch",
    "instagram_url", "instagram_urls", "author_username",
    "author_usernames", "date", "dates", "sources", "notes", "poster_url",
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

    # Capas: posters.json alinhado por title+instagram_url (poster_url ou null).
    posters = {}
    if os.path.exists(SRC_POSTERS):
        with open(SRC_POSTERS, encoding="utf-8") as fh:
            for entry in json.load(fh):
                posters[(entry.get("title"), entry.get("instagram_url"))] = \
                    entry.get("poster_url")

    movies = []
    for m in raw["movies"]:
        item = pick(m, MOVIE_FIELDS)
        item["poster_url"] = posters.get((m.get("title"), m.get("instagram_url")))
        item["id"] = stable_id(m)
        movies.append(item)

    # Só números-resumo da cobertura entram no site (sem notas internas da extração).
    data = {
        "movies": movies,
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
    with_poster = sum(1 for m in movies if m.get("poster_url"))
    print(f"index.html gerado: {len(movies)} filmes, {with_poster} com capa, "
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
.controls{background:rgba(23,19,31,.72);border:1px solid var(--line);
  border-radius:var(--radius);padding:10px;margin:14px 0 8px}
.controls .row{display:flex;gap:8px}
.controls input[type=search]{flex:1 1 auto;min-width:0;width:100%}
.controls .actions-row{margin-top:8px}
.controls .actions-row button{flex:1 1 0;min-width:0;padding:10px 6px;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
button.filters-btn{font-weight:700}
button.filters-btn.has-active{border-color:var(--accent);color:var(--accent)}
.filters-panel{display:none;margin-top:10px;border-top:1px solid var(--line);padding-top:12px}
.filters-panel.open{display:block}
.filters-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}
.filters-head h2{font-size:1rem;margin:0}
.filters-head button{padding:6px 12px}
.filters-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
.filters-grid label{display:block;color:var(--muted);font-size:.85rem;margin:0 0 5px}
.filters-grid select{width:100%;min-height:44px}
.filters-foot{display:flex;gap:8px;margin-top:12px}
.filters-foot button{flex:1}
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
button.danger{color:#ffb3c0;border-color:#7a2f42}
button.add{background:linear-gradient(135deg,#57d9a3,#2fae7d);border:none;color:#0c241a;font-weight:700}
.results-line{color:var(--muted);font-size:.92rem;margin:10px 2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.card{background:linear-gradient(165deg,var(--card2),var(--card));border:1px solid var(--line);
  border-radius:var(--radius);padding:16px;display:flex;flex-direction:column;gap:8px;
  cursor:pointer;transition:transform .12s ease,border-color .12s ease;text-align:left;width:100%}
.card:hover{transform:translateY(-2px);border-color:var(--accent)}
.poster{position:relative;aspect-ratio:2/3;border-radius:10px;overflow:hidden;
  background:linear-gradient(135deg,#2e2150,#171126);border:1px solid var(--line)}
.poster .poster-fallback{position:absolute;inset:0;display:flex;flex-direction:column;gap:6px;
  align-items:center;justify-content:center;text-align:center;padding:10px;
  font-size:2rem;color:var(--muted)}
.poster .poster-fallback small{font-size:.8rem;line-height:1.3}
.poster img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.sheet .poster.detail-poster{width:min(220px,62vw);margin:4px auto 14px}
.card h3{margin:2px 0 0;font-size:1.08rem;line-height:1.25}
.meta{color:var(--muted);font-size:.88rem}
.badges{display:flex;gap:6px;flex-wrap:wrap}
.badge{font-size:.74rem;padding:3px 9px;border-radius:999px;background:var(--chip);
  border:1px solid var(--line);color:var(--muted)}
.badge.chat{color:#ffd9a0;border-color:#6b5320}
.badge.salvos{color:#a9e6ff;border-color:#24556b}
.badge.both{color:#ffc4d1;border-color:#7a2f42}
.badge.where{color:var(--text)}
.badge.manual{color:#b7f0d4;border-color:#256b4a}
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
.sheet input{width:100%;background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;outline:none}
.sheet input:focus{border-color:var(--accent)}
.sheet .form-note{color:var(--muted);font-size:.88rem;margin:10px 0 0}
.sheet label{display:block;margin:16px 0 6px;color:var(--muted);font-size:.9rem}
.sheet .links{margin:8px 0;padding-left:18px}
.roll-title{font-size:1.6rem;text-align:center;margin:18px 0 4px;min-height:2.2em;
  display:flex;align-items:center;justify-content:center}
.roll-sub{text-align:center;color:var(--muted);margin:0 0 8px}
.sheet .actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.sheet .actions button{flex:1}
@media(max-width:560px){.grid{grid-template-columns:1fr 1fr;gap:10px}
  .wrap{padding:12px 12px 48px}
  header.hero{padding:14px 4px 4px}
  .hero h1{font-size:1.9rem}
  .hero p.sub{font-size:.92rem}
  .counters{gap:6px;margin:12px 0 2px}
  .counter{padding:5px 11px;font-size:.82rem}
  .controls{padding:8px;margin:10px 0 6px}
  .filters-grid{grid-template-columns:1fr}
  .card{padding:10px}.poster .poster-fallback{font-size:1.6rem}}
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
      <input type="search" id="q" placeholder="Buscar filme, gênero, onde assistir…" aria-label="Buscar filmes">
    </div>
    <div class="row actions-row">
      <button class="filters-btn" id="btn-filtros" type="button" aria-expanded="false" aria-controls="filters-panel">⚙️ Filtros</button>
      <button class="add" id="btn-add" type="button" aria-label="Adicionar filme">＋ Adicionar</button>
      <button class="primary" id="btn-sortear" type="button" aria-label="Sortear um filme">🎲 Sortear</button>
    </div>
    <div class="row actions-row">
      <button class="ghost" id="btn-compartilhar" type="button">🔗 Compartilhar marcações</button>
    </div>
    <div class="filters-panel" id="filters-panel" hidden>
      <div class="filters-head">
        <h2>⚙️ Filtros</h2>
        <button class="ghost" id="btn-fechar-filtros" type="button">Fechar ✕</button>
      </div>
      <div class="filters-grid">
        <div>
          <label for="f-fonte">Fonte</label>
          <select id="f-fonte" aria-label="Filtrar por fonte">
            <option value="">Todas as fontes</option>
            <option value="chat">💬 Indicados pela Marcelle</option>
            <option value="salvos">🔖 Dos salvos</option>
            <option value="ambos">💬🔖 Nos dois lugares</option>
            <option value="manual">✏️ Manuais</option>
          </select>
        </div>
        <div>
          <label for="f-genero">Gênero</label>
          <select id="f-genero" aria-label="Filtrar por gênero"><option value="">Todos os gêneros</option></select>
        </div>
        <div>
          <label for="f-onde">Onde assistir</label>
          <select id="f-onde" aria-label="Filtrar por onde assistir"><option value="">Onde assistir: tudo</option></select>
        </div>
        <div>
          <label for="f-status">Status</label>
          <select id="f-status" aria-label="Filtrar por status">
            <option value="">Qualquer status</option>
            <option value="want">🍿 Quero assistir</option>
            <option value="seen">✅ Já assisti</option>
            <option value="none">Sem status</option>
          </select>
        </div>
        <div>
          <label for="f-ordem">Ordenação</label>
          <select id="f-ordem" aria-label="Ordenar">
            <option value="recentes">Mais recentes</option>
            <option value="az">Título A–Z</option>
            <option value="ano">Ano (mais novo)</option>
          </select>
        </div>
      </div>
      <div class="filters-foot">
        <button class="ghost" id="btn-limpar" type="button">Limpar filtros</button>
        <button class="primary" id="btn-aplicar-filtros" type="button">Ver resultados</button>
      </div>
    </div>
  </div>

  <p class="results-line" id="results-line"></p>
  <main class="grid" id="grid"></main>
  <div class="empty" id="empty" hidden>Nenhum filme bate com esses filtros. Tenta limpar a busca. 🍿</div>

  <footer>
    Coleta parcial: chat lido de 23/06/2025 a 26/12/2026 e 534 de 671 salvos entregues pelo Instagram — a biblioteca pode ser atualizada com uma nova coleta.<br>
    Filmes adicionados manualmente, status, estrelas e anotações ficam salvos só neste navegador (localStorage). Para mandar suas marcações para outra pessoa ou aparelho, use o botão <b>🔗 Compartilhar marcações</b> e envie o link gerado.
  </footer>
</div>

<div class="overlay" id="overlay" role="dialog" aria-modal="true">
  <div class="sheet" id="sheet"></div>
</div>

<script>
"use strict";
const DATA = __DATA_JSON__;
const BASE_MOVIES = DATA.movies;
const LS_KEY = "biblioteca-filmes-v1";
const LS_MANUAL_KEY = "biblioteca-filmes:manual";
let manualMovies = [];
try { manualMovies = JSON.parse(localStorage.getItem(LS_MANUAL_KEY) || "[]") || []; } catch (e) { manualMovies = []; }
if (!Array.isArray(manualMovies)) manualMovies = [];
let MOVIES = BASE_MOVIES.concat(manualMovies);
function saveManual(){
  try { localStorage.setItem(LS_MANUAL_KEY, JSON.stringify(manualMovies)); } catch (e) {}
  MOVIES = BASE_MOVIES.concat(manualMovies);
}
function isManual(m){ return (m.sources || []).includes("manual"); }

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
  if (isManual(m)) return '<span class="badge manual">✏️ Manual</span>';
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

function posterHtml(m, extraClass){
  const fallback = '<span class="poster-fallback" aria-hidden="true">' + iconFor(m) +
    "<small>" + esc(m.title) + "</small></span>";
  const img = m.poster_url
    ? '<img src="' + esc(m.poster_url) + '" alt="Capa de ' + esc(m.title) +
      '" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
    : "";
  return '<div class="poster' + (extraClass ? " " + extraClass : "") + '">' +
    fallback + img + "</div>";
}

/* ---------- filtros ---------- */
const els = { q:$("#q"), fonte:$("#f-fonte"), genero:$("#f-genero"),
              onde:$("#f-onde"), status:$("#f-status"), ordem:$("#f-ordem") };

function fillFilterOptions(){
  const prevGenero = els.genero.value, prevOnde = els.onde.value;
  els.genero.length = 1; els.onde.length = 1;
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
  els.genero.value = prevGenero; els.onde.value = prevOnde;
}
fillFilterOptions();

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
  if (f === "manual" && !isManual(m)) return false;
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
    posterHtml(m) +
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
        '" target="_blank" rel="noopener noreferrer">' +
        (isManual(m) ? "Abrir link ↗" : "Ver no Instagram ↗") + "</a>"
      : "") +
  "</article>";
}
function activeFilterCount(){
  let n = 0;
  if (els.fonte.value) n++;
  if (els.genero.value) n++;
  if (els.onde.value) n++;
  if (els.status.value) n++;
  if (els.ordem.value && els.ordem.value !== "recentes") n++;
  return n;
}
function renderFilterButton(){
  const btn = $("#btn-filtros");
  if (!btn) return;
  const n = activeFilterCount();
  btn.textContent = "⚙️ Filtros" + (n ? " (" + n + ")" : "");
  btn.classList.toggle("has-active", n > 0);
}
function setFiltersOpen(open){
  const panel = $("#filters-panel"), btn = $("#btn-filtros");
  if (!panel || !btn) return;
  panel.hidden = !open;
  panel.classList.toggle("open", open);
  btn.setAttribute("aria-expanded", open ? "true" : "false");
}
function render(){
  renderFilterButton();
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
    posterHtml(m, "detail-poster") +
    "<h2>" + esc(m.title) + "</h2>" +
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
      (isManual(m) ? "Abrir link" : "Ver no Instagram") +
      (links.length > 1 ? " (" + (i+1) + ")" : "") + " ↗</a></li>"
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
      esc(st.note || "") + "</textarea>" +
    (isManual(m)
      ? '<div class="actions">' +
          '<button type="button" data-edit-manual="' + esc(m.id) + '">✏️ Editar filme</button>' +
          '<button type="button" class="danger" data-delete-manual="' + esc(m.id) + '">🗑️ Excluir filme</button>' +
        "</div>" +
        '<p class="form-note">Filme adicionado manualmente: fica salvo só neste navegador, sem sincronizar.</p>'
      : "")
  );
}

/* ---------- adicionar / editar filme manual ---------- */
function openManualForm(existing){
  const m = existing || {};
  openSheet(
    '<button class="close" type="button" data-close aria-label="Fechar">✕</button>' +
    "<h2>" + (existing ? "✏️ Editar filme" : "＋ Adicionar filme") + "</h2>" +
    '<p class="form-note">Filmes manuais ficam salvos só neste navegador (localStorage). Para enviar para outra pessoa, use o botão 🔗 Compartilhar marcações.</p>' +
    '<label for="mf-title">Título *</label>' +
    '<input id="mf-title" type="text" required placeholder="Ex.: Duna: Parte Dois" value="' + esc(m.title || "") + '">' +
    '<label for="mf-year">Ano</label>' +
    '<input id="mf-year" type="number" inputmode="numeric" min="1888" max="2100" placeholder="Ex.: 2024" value="' + esc(m.year || "") + '">' +
    '<label for="mf-genre">Gênero</label>' +
    '<input id="mf-genre" type="text" placeholder="Ex.: ficção científica" value="' + esc(m.genre || "") + '">' +
    '<label for="mf-where">Onde assistir</label>' +
    '<input id="mf-where" type="text" placeholder="Ex.: Netflix, Prime Video, cinemas…" value="' + esc(m.where_to_watch || "") + '">' +
    '<label for="mf-link">Link (opcional)</label>' +
    '<input id="mf-link" type="url" placeholder="https://…" value="' + esc(m.instagram_url || "") + '">' +
    '<label for="mf-poster">URL da capa (opcional)</label>' +
    '<input id="mf-poster" type="url" placeholder="https://…/capa.jpg" value="' + esc(m.poster_url || "") + '">' +
    '<label for="mf-notes">Anotação (opcional)</label>' +
    '<textarea id="mf-notes" placeholder="Ex.: indicação do fulano, assistir no sábado…">' + esc(m.notes || "") + "</textarea>" +
    '<div class="actions">' +
      '<button type="button" class="primary" id="mf-save">' + (existing ? "Salvar alterações" : "Adicionar filme") + "</button>" +
      '<button type="button" data-close>Cancelar</button>' +
    "</div>" +
    (existing
      ? '<div class="actions"><button type="button" class="danger" data-delete-manual="' + esc(m.id) + '">🗑️ Excluir filme</button></div>'
      : "")
  );
  const titleEl = $("#mf-title");
  if (titleEl) titleEl.focus();
  $("#mf-save").addEventListener("click", () => saveManualForm(existing));
}
function saveManualForm(existing){
  const title = $("#mf-title").value.trim();
  if (!title){ alert("Informe o título do filme."); $("#mf-title").focus(); return; }
  const yearRaw = $("#mf-year").value.trim();
  let year = null;
  if (yearRaw){
    year = Number(yearRaw);
    if (!Number.isInteger(year) || year < 1888 || year > 2100){
      alert("Informe um ano válido (1888–2100) ou deixe em branco."); return;
    }
  }
  let link = $("#mf-link").value.trim();
  if (link && !/^https?:\/\//i.test(link)) link = "https://" + link;
  let poster = $("#mf-poster").value.trim();
  if (poster && !/^https?:\/\//i.test(poster)) poster = "https://" + poster;
  const duplicate = MOVIES.find(x => norm(x.title) === norm(title) &&
                                     (!existing || x.id !== existing.id));
  if (duplicate && !confirm('Já existe um filme chamado "' + duplicate.title +
      '" na biblioteca. Adicionar mesmo assim?')) return;
  const fields = {
    title: title, title_confidence: "alta", year: year,
    genre: $("#mf-genre").value.trim() || null,
    where_to_watch: $("#mf-where").value.trim() || null,
    instagram_url: link || null,
    poster_url: poster || null,
    instagram_urls: link ? [link] : [],
    author_username: null, author_usernames: [],
    notes: $("#mf-notes").value.trim() || null,
    sources: ["manual"],
  };
  if (existing){
    const idx = manualMovies.findIndex(x => x.id === existing.id);
    if (idx >= 0) manualMovies[idx] = Object.assign({}, existing, fields);
  } else {
    const now = new Date().toISOString();
    manualMovies.push(Object.assign({
      id: "manual-" + Date.now().toString(36) + "-" +
          Math.random().toString(36).slice(2, 8),
      date: now, dates: [now],
    }, fields));
  }
  saveManual();
  fillFilterOptions();
  closeSheet();
  render();
}
function deleteManual(id){
  const m = manualMovies.find(x => x.id === id);
  if (!m) return;
  if (!confirm('Excluir "' + m.title + '" da biblioteca? Isso apaga o filme manual deste navegador.')) return;
  manualMovies = manualMovies.filter(x => x.id !== id);
  delete state[id]; saveState();
  saveManual();
  fillFilterOptions();
  closeSheet();
  render();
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

/* ---------- compartilhar / sincronizar marcações ----------
   Sem backend: o estado pessoal (status/estrelas/anotações) e os filmes
   manuais são codificados num JSON compacto e vão no hash da URL
   (#dados=<base64url>), ou num arquivo JSON exportado/importado.
   Formato v1: {"v":1,"s":{"<id>":["w"|"s",estrelas,"anotação"]},
                "m":[{"i":id,"t":título,"y":ano,"g":gênero,"w":onde,
                      "l":link,"p":capa,"n":notas,"d":data}]}
   Campos vazios são omitidos. */
const SHARE_LIMIT = 1800;
function compactManual(m){
  const o = { i: m.id, t: m.title };
  if (m.year) o.y = m.year;
  if (m.genre) o.g = m.genre;
  if (m.where_to_watch) o.w = m.where_to_watch;
  if (m.instagram_url) o.l = m.instagram_url;
  if (m.poster_url) o.p = m.poster_url;
  if (m.notes) o.n = m.notes;
  if (m.date) o.d = m.date;
  return o;
}
function buildSharePayload(){
  const s = {};
  Object.keys(state).forEach(id => {
    const st = state[id] || {};
    if (!st.status && !st.rating && !st.note) return;
    const arr = [st.status === "seen" ? "s" : st.status === "want" ? "w" : ""];
    if (st.rating || st.note) arr.push(st.rating || 0);
    if (st.note) arr.push(st.note);
    s[id] = arr;
  });
  return { v: 1, s: s, m: manualMovies.map(compactManual) };
}
function payloadCounts(p){
  return { marked: Object.keys(p.s || {}).length, manual: (p.m || []).length };
}
function encodePayload(p){
  const json = JSON.stringify(p);
  return btoa(unescape(encodeURIComponent(json)))
    .replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
function decodePayload(text){
  const b64 = String(text || "").replace(/-/g, "+").replace(/_/g, "/");
  const json = decodeURIComponent(escape(atob(b64)));
  return sanitizePayload(JSON.parse(json));
}
function sanitizePayload(p){
  if (!p || typeof p !== "object" || p.v !== 1) throw new Error("formato");
  const s = {};
  if (p.s && typeof p.s === "object"){
    Object.keys(p.s).slice(0, 2000).forEach(id => {
      const raw = p.s[id];
      if (typeof id !== "string" || id.length > 200) return;
      /* aceita o formato compacto ["w",5,"nota"] e o interno {status,rating,note} */
      const arr = Array.isArray(raw) ? raw
        : (raw && typeof raw === "object")
          ? [raw.status === "seen" ? "s" : raw.status === "want" ? "w" : "",
             raw.rating, raw.note]
          : null;
      if (!arr) return;
      const entry = {};
      if (arr[0] === "w") entry.status = "want";
      else if (arr[0] === "s") entry.status = "seen";
      const rating = Number(arr[1]);
      if (Number.isInteger(rating) && rating >= 1 && rating <= 5) entry.rating = rating;
      if (typeof arr[2] === "string" && arr[2].trim()) entry.note = arr[2].slice(0, 2000);
      if (entry.status || entry.rating || entry.note) s[id] = entry;
    });
  }
  const m = [];
  if (Array.isArray(p.m)){
    p.m.slice(0, 500).forEach(x0 => {
      if (!x0 || typeof x0 !== "object") return;
      /* aceita o formato compacto {i,t,y,…} e o interno {id,title,year,…} */
      const x = (typeof x0.t === "string") ? x0 : {
        i: x0.id, t: x0.title, y: x0.year, g: x0.genre, w: x0.where_to_watch,
        l: x0.instagram_url, p: x0.poster_url, n: x0.notes, d: x0.date,
      };
      if (typeof x.t !== "string" || !x.t.trim()) return;
      const str = (v, max) => (typeof v === "string" && v.trim()) ? v.trim().slice(0, max || 500) : null;
      const year = Number(x.y);
      const link = str(x.l, 2000), poster = str(x.p, 2000);
      const date = str(x.d, 40) || new Date().toISOString();
      m.push({
        id: (typeof x.i === "string" && x.i && x.i.length <= 200)
          ? x.i : "manual-" + Math.random().toString(36).slice(2, 10),
        title: x.t.trim().slice(0, 300), title_confidence: "alta",
        year: (Number.isInteger(year) && year >= 1888 && year <= 2100) ? year : null,
        genre: str(x.g, 200), where_to_watch: str(x.w, 200),
        instagram_url: link, instagram_urls: link ? [link] : [],
        poster_url: poster,
        author_username: null, author_usernames: [],
        date: date, dates: [date],
        notes: str(x.n, 2000), sources: ["manual"],
      });
    });
  }
  return { v: 1, s: s, m: m };
}
function applyPayload(p, mode){
  /* mode "merge": união; em conflito vale o importado (campo a campo).
     mode "replace": as marcações/manuais locais são trocados pelos importados. */
  const imported = sanitizePayload(p);
  if (mode === "replace"){
    manualMovies = imported.m;
    const known = new Set(BASE_MOVIES.concat(manualMovies).map(x => x.id));
    state = {};
    Object.keys(imported.s).forEach(id => { if (known.has(id)) state[id] = imported.s[id]; });
  } else {
    imported.m.forEach(mv => {
      const idx = manualMovies.findIndex(x => x.id === mv.id);
      if (idx >= 0) manualMovies[idx] = mv; else manualMovies.push(mv);
    });
    Object.keys(imported.s).forEach(id => {
      state[id] = Object.assign({}, state[id], imported.s[id]);
    });
  }
  saveState();
  saveManual();
  fillFilterOptions();
  render();
}
function shareLink(){
  return location.href.split("#")[0] + "#dados=" + encodePayload(buildSharePayload());
}
function clearHash(){
  try { history.replaceState(null, "", location.pathname + location.search); }
  catch (e) { location.hash = ""; }
}
function openShare(){
  const payload = buildSharePayload();
  const counts = payloadCounts(payload);
  const link = shareLink();
  const tooBig = link.length > SHARE_LIMIT;
  openSheet(
    '<button class="close" type="button" data-close aria-label="Fechar">✕</button>' +
    "<h2>🔗 Compartilhar marcações</h2>" +
    '<p class="form-note">Suas marcações ficam só neste navegador. Este link leva ' +
      "<b>" + counts.marked + " filme(s) marcado(s)</b> (status, estrelas e anotações) e " +
      "<b>" + counts.manual + " filme(s) manual(is)</b> para quem abrir — a pessoa escolhe " +
      "mesclar com as marcações dela ou substituir. Quem recebe não altera as suas.</p>" +
    '<label for="share-link">Link com suas marcações</label>' +
    '<input id="share-link" type="text" readonly value="' + esc(link) + '">' +
    (tooBig
      ? '<p class="form-note">⚠️ O link ficou grande (' + link.length +
        " caracteres) e alguns apps podem cortá-lo. Prefira <b>Exportar JSON</b> e enviar o arquivo.</p>"
      : "") +
    '<p class="form-note" id="share-feedback" aria-live="polite"></p>' +
    '<div class="actions">' +
      '<button type="button" class="primary" id="btn-copy-link">📋 Copiar link</button>' +
      (navigator.share
        ? '<button type="button" id="btn-native-share">Compartilhar…</button>' : "") +
    "</div>" +
    '<div class="actions">' +
      '<button type="button" id="btn-export">⬇️ Exportar JSON</button>' +
      '<button type="button" id="btn-import">⬆️ Importar JSON</button>' +
    "</div>" +
    '<input type="file" id="import-file" accept="application/json,.json" hidden>' +
    '<p class="form-note">Ao importar, <b>mesclar</b> mantém as marcações dos dois lados ' +
      "(em conflito, vale a importada); <b>substituir</b> troca tudo pelas importadas.</p>"
  );
  const feedback = (msg) => { const el = $("#share-feedback"); if (el) el.textContent = msg; };
  $("#btn-copy-link").addEventListener("click", async () => {
    const input = $("#share-link");
    try {
      await navigator.clipboard.writeText(link);
      feedback("✅ Link copiado! É só colar e enviar.");
    } catch (e) {
      input.focus(); input.select();
      let ok = false;
      try { ok = document.execCommand("copy"); } catch (err) {}
      feedback(ok ? "✅ Link copiado! É só colar e enviar."
                  : "Selecione o link acima e copie manualmente.");
    }
  });
  const nativeBtn = $("#btn-native-share");
  if (nativeBtn) nativeBtn.addEventListener("click", async () => {
    try {
      await navigator.share({ title: "Biblioteca de Filmes — minhas marcações",
        text: "Minhas marcações da Biblioteca de Filmes 🎬", url: link });
    } catch (e) { /* usuário cancelou */ }
  });
  $("#btn-export").addEventListener("click", exportJson);
  const fileInput = $("#import-file");
  $("#btn-import").addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", () => {
    const file = fileInput.files && fileInput.files[0];
    if (!file) return;
    const done = (text) => {
      try { openImportConfirm(sanitizePayload(JSON.parse(text))); }
      catch (e) { alert("Não consegui ler esse arquivo. Ele precisa ser o JSON exportado da Biblioteca de Filmes."); }
    };
    if (file.text) file.text().then(done).catch(() => alert("Não consegui ler o arquivo."));
    else {
      const reader = new FileReader();
      reader.onload = () => done(String(reader.result || ""));
      reader.onerror = () => alert("Não consegui ler o arquivo.");
      reader.readAsText(file);
    }
  });
}
function exportJson(){
  const text = JSON.stringify(buildSharePayload(), null, 2);
  const blob = new Blob([text], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "biblioteca-de-filmes-marcacoes.json";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
function openImportConfirm(payload){
  const counts = payloadCounts(payload);
  openSheet(
    '<button class="close" type="button" data-close aria-label="Fechar">✕</button>' +
    "<h2>📥 Marcações compartilhadas</h2>" +
    "<p>Você recebeu marcações compartilhadas: <b>" + counts.marked +
      " filme(s) marcado(s)</b> e <b>" + counts.manual + " filme(s) manual(is)</b>. Importar?</p>" +
    '<p class="form-note"><b>Mesclar</b> mantém as suas e as recebidas (em conflito, vale a recebida). ' +
      "<b>Substituir</b> apaga as suas marcações e filmes manuais atuais e fica só com as recebidas.</p>" +
    '<div class="actions">' +
      '<button type="button" class="primary" id="btn-merge">Mesclar com as minhas</button>' +
    "</div>" +
    '<div class="actions">' +
      '<button type="button" class="danger" id="btn-replace">Substituir as minhas</button>' +
      '<button type="button" id="btn-ignore">Ignorar</button>' +
    "</div>"
  );
  const finish = (mode) => {
    if (mode) applyPayload(payload, mode);
    clearHash();
    closeSheet();
    if (mode) alert("✅ Marcações importadas!");
  };
  $("#btn-merge").addEventListener("click", () => finish("merge"));
  $("#btn-replace").addEventListener("click", () => {
    if (confirm("Substituir apaga suas marcações e filmes manuais atuais. Continuar?"))
      finish("replace");
  });
  $("#btn-ignore").addEventListener("click", () => finish(null));
}
function checkSharedHash(){
  const match = /(?:^#|&)dados=([A-Za-z0-9_-]+)/.exec(location.hash || "");
  if (!match) return;
  let payload;
  try { payload = decodePayload(match[1]); }
  catch (e) {
    clearHash();
    alert("Esse link de marcações parece incompleto ou inválido. Peça para enviarem de novo (ou o arquivo JSON exportado).");
    return;
  }
  const counts = payloadCounts(payload);
  if (!counts.marked && !counts.manual){ clearHash(); return; }
  openImportConfirm(payload);
}

/* ---------- eventos ---------- */
Object.values(els).forEach(el => el.addEventListener("input", render));
els.ordem.addEventListener("change", render);
$("#btn-limpar").addEventListener("click", () => {
  els.q.value = ""; els.fonte.value = ""; els.genero.value = "";
  els.onde.value = ""; els.status.value = ""; els.ordem.value = "recentes";
  render();
});
$("#btn-filtros").addEventListener("click", () => {
  setFiltersOpen($("#filters-panel").hidden);
});
$("#btn-fechar-filtros").addEventListener("click", () => setFiltersOpen(false));
$("#btn-aplicar-filtros").addEventListener("click", () => setFiltersOpen(false));
$("#btn-sortear").addEventListener("click", sortear);
$("#btn-add").addEventListener("click", () => openManualForm(null));
$("#btn-compartilhar").addEventListener("click", openShare);
window.addEventListener("hashchange", checkSharedHash);

document.addEventListener("click", (e) => {
  const editBtn = e.target.closest("[data-edit-manual]");
  if (editBtn){
    const m = manualMovies.find(x => x.id === editBtn.dataset.editManual);
    if (m) openManualForm(m);
    return;
  }
  const deleteBtn = e.target.closest("[data-delete-manual]");
  if (deleteBtn){ deleteManual(deleteBtn.dataset.deleteManual); return; }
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
checkSharedHash();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
