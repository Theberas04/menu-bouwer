"""Het scherm van de MenuBouwer (HTML + CSS + JS in één stuk, geen losse bestanden nodig)."""

SCHERM = r"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MenuBouwer - dvd-menu voor de USB-stick</title>
<style>
/* ---------- Huisstijl Werdens Media (licht, blauw accent) ---------- */
:root{
  --achtergrond:#f4f7fb;
  --kaart:#ffffff;
  --lijn:#e3eaf4;
  --lijn-sterk:#cbd8e8;
  --tekst:#0f172a;
  --gedempt:#5b6b80;
  --zwak:#8a99ab;
  --accent:#2ea3f2;
  --accent-zacht:#e8f4fe;
  --diep:#1e73be;
  --merk:linear-gradient(90deg,#5ff0e8,#2ea3f2,#1e73be);
  --groen:#15803d;
  --groen-zacht:#eaf7ee;
  --amber:#b45309;
  --amber-zacht:#fdf4e7;
  --rood:#b91c1c;
  --rood-zacht:#fdeceb;
  --schaduw:0 1px 2px rgba(15,23,42,.05),0 8px 24px -18px rgba(15,23,42,.35);
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:var(--achtergrond);color:var(--tekst);font-family:var(--sans);
  font-size:15px;height:100vh;display:flex;flex-direction:column;
  overflow:hidden;-webkit-font-smoothing:antialiased}
button,input,textarea,select{font:inherit;color:inherit}
button{cursor:pointer}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
h1,h2,h3{margin:0;font-weight:600}

/* ---------- kop ---------- */
header{
  flex:0 0 auto;display:flex;align-items:center;gap:18px;justify-content:space-between;
  padding:14px 26px;background:var(--kaart);border-bottom:1px solid var(--lijn);
}
.kop-links{display:flex;align-items:center;gap:16px;min-width:0}
.logo{width:66px;height:66px;flex:none;display:block}
.logo img{width:100%;height:100%;object-fit:contain;display:block}
.kop-tekst{min-width:0}
.merk{font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--diep);font-weight:600}
h1{font-size:22px;letter-spacing:-.01em;margin-top:2px}
.kop-sub{color:var(--gedempt);font-size:13px;margin-top:2px}
.kop-rechts{display:flex;align-items:center;gap:12px;color:var(--zwak);font-size:12.5px;white-space:nowrap}
.merkstreep{height:3px;background:var(--merk);border-radius:3px;margin-top:8px;width:120px}

/* ---------- hoofdindeling ---------- */
main{flex:1 1 auto;min-height:0;display:grid;
  grid-template-columns:minmax(0,1.35fr) minmax(330px,.85fr)}
#links{overflow-y:auto;min-height:0;padding:22px 26px 130px}
#rechts{border-left:1px solid var(--lijn);background:#fbfdff;display:flex;flex-direction:column;min-height:0}
#rechts .kop{padding:18px 22px 14px;border-bottom:1px solid var(--lijn);background:var(--kaart)}
#voorbeeld{flex:1;overflow-y:auto;padding:16px 22px 24px;display:flex;flex-direction:column;gap:12px}
#rechts .voet{padding:14px 22px;border-top:1px solid var(--lijn);background:var(--kaart)}

/* ---------- stappen ---------- */
.stap{background:var(--kaart);border:1px solid var(--lijn);border-radius:14px;
  padding:20px 22px;margin-bottom:18px;box-shadow:var(--schaduw)}
.stap.hf{display:flex;align-items:center;gap:12px;margin-bottom:12px}
.nr{font-size:14px;color:#fff;background:var(--merk);width:28px;height:28px;border-radius:50%;
  display:grid;place-items:center;flex:0 0 auto;font-weight:700}
.stap h2{font-size:18px}
.stap p.uitleg{color:var(--gedempt);font-size:13.5px;margin:0 0 16px;line-height:1.65}
.rij{display:flex;gap:14px;flex-wrap:wrap}
.veld{display:flex;flex-direction:column;gap:6px;flex:1 1 220px;min-width:0}
.veld.kort{flex:0 1 130px}
label{font-size:11px;letter-spacing:.09em;text-transform:uppercase;color:var(--zwak);font-weight:600}
input[type=text],textarea,select{
  background:var(--kaart);border:1px solid var(--lijn-sterk);border-radius:10px;
  padding:11px 13px;width:100%;min-height:44px;resize:vertical;color:var(--tekst);
}
input[type=text]::placeholder,textarea::placeholder{color:#a9b6c6}
input[type=text]:focus,textarea:focus,select:focus{
  border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-zacht);outline:none}
.padveld{display:flex;gap:10px}
.padveld input{font-family:ui-monospace,"Cascadia Mono",Consolas,monospace;font-size:13px}
.knop{
  border:1px solid var(--lijn-sterk);background:var(--kaart);border-radius:10px;
  padding:11px 18px;min-height:44px;display:inline-flex;align-items:center;gap:9px;
  font-weight:600;font-size:14px;color:var(--tekst);
  transition:background .18s ease,border-color .18s ease,box-shadow .18s ease;
}
.knop:hover{background:var(--accent-zacht);border-color:var(--accent)}
.knop.hoofd{background:var(--diep);color:#fff;border-color:var(--diep)}
.knop.hoofd:hover{background:#1a63a6;border-color:#1a63a6}
.knop.zacht{background:transparent;border-color:transparent;color:var(--diep)}
.knop.zacht:hover{background:var(--accent-zacht);border-color:transparent}
.knop.klein{padding:7px 12px;min-height:34px;font-size:12.5px}
.knop.gevaar{color:var(--rood)}
.knop.gevaar:hover{background:var(--rood-zacht);border-color:#e7a9a5}
.knop:disabled{opacity:.45;cursor:not-allowed}
.knoppen{display:flex;gap:10px;flex-wrap:wrap}
.vinkje{display:flex;align-items:center;gap:10px;color:var(--gedempt);font-size:13.5px;margin-top:16px}
.vinkje input{width:17px;height:17px;accent-color:var(--diep)}

/* ---------- tabellen ---------- */
.tabel{width:100%;border-collapse:separate;border-spacing:0 8px;font-size:13.5px}
.tabel th{font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--zwak);
  text-align:left;padding:0 10px 2px;font-weight:700}
.tabel td{background:var(--kaart);border-top:1px solid var(--lijn);border-bottom:1px solid var(--lijn);
  padding:10px;vertical-align:middle}
.tabel tr td:first-child{border-left:1px solid var(--lijn);border-radius:10px 0 0 10px;padding-left:12px}
.tabel tr td:last-child{border-right:1px solid var(--lijn);border-radius:0 10px 10px 0;padding-right:12px}
.tabel input[type=text]{min-height:36px;padding:7px 10px;font-size:13px;border-color:var(--lijn)}
.mini{width:78px;height:44px;border-radius:8px;object-fit:cover;background:var(--lijn);display:block}
.naam-cel{display:flex;gap:10px;align-items:center;min-width:190px}
.bestandsnaam{font-size:12px;color:var(--gedempt);overflow-wrap:anywhere;line-height:1.4}
.bestandsnaam b{display:block;color:var(--tekst);font-weight:600;font-size:13px}
.icoonrij{display:flex;gap:6px}
.leeg{color:var(--gedempt);font-size:13.5px;padding:18px 4px;border:1px dashed var(--lijn-sterk);
  border-radius:10px;text-align:center;background:#fbfdff}

/* ---------- voorbeeld ---------- */
.vkaart{display:flex;gap:12px;background:var(--kaart);border:1px solid var(--lijn);
  border-radius:12px;overflow:hidden;align-items:stretch;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.vkaart .beeld{flex:0 0 132px;background:linear-gradient(135deg,#dce8f5,#eef4fb);
  background-size:cover;background-position:center;position:relative;min-height:76px}
.vkaart .beeld .nr2{position:absolute;left:8px;top:6px;font-size:15px;font-weight:700;color:#fff;
  background:rgba(30,115,190,.85);border-radius:6px;padding:1px 7px}
.vkaart .tekst{padding:10px 12px 10px 0;min-width:0}
.vkaart .dag{font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:700}
.vkaart .titel{font-size:15.5px;font-weight:600;margin-top:3px;overflow-wrap:anywhere}
.vkaart .oms{color:var(--gedempt);font-size:12.5px;margin-top:4px;line-height:1.5}
.vleeg{color:var(--gedempt);font-size:13.5px;text-align:center;padding:48px 10px;line-height:1.7}

/* ---------- status ---------- */
#status{font-size:13px;color:var(--gedempt);line-height:1.65}
#status b{color:var(--tekst)}
#status .ok,#status div.ok{color:var(--groen)}
#status .let,#status div.let{color:var(--amber)}
#status .fout,#status div.fout{color:var(--rood)}
#status ul{margin:6px 0 0;padding-left:18px}
#onderbalk{
  position:fixed;left:0;right:0;bottom:0;display:flex;gap:12px;align-items:center;flex-wrap:wrap;
  padding:14px 26px;background:var(--kaart);border-top:1px solid var(--lijn);
  box-shadow:0 -8px 24px -20px rgba(15,23,42,.5);
}
#onderbalk .tussen{flex:1}
#onderbalk .hint{color:var(--zwak);font-size:12.5px}

/* ---------- melding over een nieuwe versie ---------- */
#updatebalk{
  display:none;align-items:center;gap:16px;justify-content:space-between;flex-wrap:wrap;
  padding:12px 26px;background:var(--accent-zacht);border-bottom:1px solid #cfe8fb;
}
#updatebalk.aan{display:flex}
#updatebalk .tekst{min-width:0}
#updatebalk b{font-size:14.5px}
#updatebalk .notities{color:var(--gedempt);font-size:12.5px;margin-top:3px;max-width:96ch;
  white-space:pre-line}
#updatebalk .knoppen{display:flex;gap:10px;flex:none}
.versiechip{font-variant-numeric:tabular-nums}

/* ---------- mappenkiezer ---------- */
#doek{position:fixed;inset:0;background:rgba(15,23,42,.42);display:none;place-items:center;
  z-index:20;padding:24px}
#doek.aan{display:grid}
#kiezer{background:var(--kaart);border:1px solid var(--lijn);border-radius:16px;
  width:min(880px,96vw);height:min(640px,90vh);display:flex;flex-direction:column;
  box-shadow:0 40px 90px -40px rgba(15,23,42,.6)}
#kiezer .kop{display:flex;justify-content:space-between;align-items:center;gap:16px;
  padding:16px 20px;border-bottom:1px solid var(--lijn)}
#kruimel{font-family:ui-monospace,Consolas,monospace;font-size:12.5px;color:var(--gedempt);
  overflow-wrap:anywhere;margin-top:4px}
#kiezer .lijst{flex:1;overflow-y:auto;padding:8px 12px}
#kiezer .item{display:flex;align-items:center;gap:12px;padding:10px;border-radius:9px;width:100%;
  border:1px solid transparent;background:transparent;text-align:left;font-size:14px}
#kiezer .item:hover{background:var(--accent-zacht);border-color:var(--lijn-sterk)}
#kiezer .item.gekozen{background:var(--accent-zacht);border-color:var(--accent)}
#kiezer .item .g{color:var(--diep);width:16px;font-weight:700}
#kiezer .item .maat{margin-left:auto;color:var(--zwak);font-size:12px;white-space:nowrap}
#kiezer .voet{display:flex;gap:10px;align-items:center;padding:14px 20px;
  border-top:1px solid var(--lijn);flex-wrap:wrap}
#kiezer .filter{color:var(--gedempt);font-size:12.5px}
#soortfilter{flex:0 0 auto;width:auto;min-height:38px;padding:7px 10px}
@media (max-width:1000px){
  body{height:auto;min-height:100vh;display:block;overflow:auto}
  main{grid-template-columns:1fr;height:auto;overflow:visible}
  #links{overflow:visible;padding-bottom:150px}
  #rechts{border-left:none;border-top:1px solid var(--lijn)}
  #voorbeeld{overflow:visible}
}
</style>
</head>
<body>

<header>
  <div class="kop-links">
    <span class="logo"><img src="__LOGO__" alt="Werdens Media"></span>
    <div class="kop-tekst">
      <div class="merk">__TAGLINE__</div>
      <h1>MenuBouwer</h1>
      <div class="kop-sub">Maakt het dvd-menu voor je USB-stick: naam instellen, bestanden aanwijzen, klaar.</div>
    </div>
  </div>
  <div class="kop-rechts">
    <span id="versie" class="versiechip">versie __VERSIE__</span>
    <button class="knop klein" id="knop-update">Controleren op updates</button>
    <button class="knop klein" id="knop-afsluiten">Afsluiten</button>
  </div>
</header>

<div id="updatebalk">
  <div class="tekst">
    <b id="update-titel"></b>
    <div class="notities" id="update-notities"></div>
  </div>
  <div class="knoppen">
    <button class="knop hoofd klein" id="knop-bijwerken">Nu bijwerken</button>
    <button class="knop klein zacht" id="knop-later">Later</button>
  </div>
</div>

<main>
  <div id="links">

    <section class="stap">
      <div class="hf"><div class="nr">1</div><h2>De reis en de stick</h2></div>
      <p class="uitleg">Kies eerst de map op de USB-stick. Daar komt het menu in te staan, samen met
      de mappen <b>videos</b>, <b>posters</b> en <b>fotos</b>.</p>
      <div class="rij">
        <div class="veld"><label for="titel">Naam van de reis</label>
          <input type="text" id="titel" placeholder="Groepsreis Italië 2026"></div>
        <div class="veld"><label for="ondertitel">Ondertitel (mag leeg blijven)</label>
          <input type="text" id="ondertitel" placeholder="9 dagen met de hele groep"></div>
      </div>
      <div class="rij" style="margin-top:14px">
        <div class="veld"><label for="doel">Map op de USB-stick</label>
          <div class="padveld">
            <input type="text" id="doel" placeholder="E:\Groepsreis-menu">
            <button class="knop" id="knop-doel">Bladeren…</button>
          </div>
        </div>
      </div>
      <label class="vinkje"><input type="checkbox" id="kopieer" checked>
        Bestanden die nog niet op de stick staan, er automatisch naartoe kopiëren</label>
    </section>

    <section class="stap">
      <div class="hf"><div class="nr">2</div><h2>Video's</h2></div>
      <p class="uitleg">Zoek de video's op de stick, of wijs bestanden ergens anders aan. Per video
      vul je de titel in; de rest mag leeg blijven. Een plaatje met dezelfde naam
      (bijvoorbeeld <b>01-rome.mp4</b> en <b>01-rome.jpg</b>) wordt automatisch de poster.</p>
      <div class="knoppen">
        <button class="knop hoofd" id="knop-map-video">Video's zoeken in een map…</button>
        <button class="knop" id="knop-zoek-video">Video's zoeken op de stick</button>
        <button class="knop" id="knop-kies-video">Losse bestanden aanwijzen…</button>
        <button class="knop zacht" id="knop-leeg-video">Lijst leegmaken</button>
      </div>
      <div id="video-lijst" style="margin-top:16px"></div>
    </section>

    <section class="stap">
      <div class="hf"><div class="nr">3</div><h2>Foto's</h2></div>
      <p class="uitleg">Voor het fotoboek in het menu. Ook hier kun je zoeken op de stick of
      bestanden aanwijzen.</p>
      <div class="knoppen">
        <button class="knop hoofd" id="knop-map-foto">Foto's zoeken in een map…</button>
        <button class="knop" id="knop-zoek-foto">Foto's zoeken op de stick</button>
        <button class="knop" id="knop-kies-foto">Losse bestanden aanwijzen…</button>
        <button class="knop zacht" id="knop-leeg-foto">Lijst leegmaken</button>
      </div>
      <div id="foto-lijst" style="margin-top:16px"></div>
    </section>

    <section class="stap">
      <div class="hf"><div class="nr">4</div><h2>Zo ziet het menu eruit</h2></div>
      <p class="uitleg">In de kolom rechts zie je de hoofdstukken zoals ze in het menu komen.
      Klopt alles? Zet het menu dan hieronder op de stick.</p>
      <div class="knoppen">
        <button class="knop" id="knop-controle">Controleren</button>
        <button class="knop" id="knop-project">Bewaar mijn invullingen…</button>
        <button class="knop" id="knop-inlees">Eerdere invullingen openen…</button>
      </div>
    </section>
  </div>

  <aside id="rechts">
    <div class="kop">
      <div class="merk">Voorbeeld</div>
      <h2 id="v-titel" style="font-family:var(--serif);font-size:22px;margin-top:4px">Groepsreis</h2>
      <div class="kop-sub" id="v-onder"></div>
    </div>
    <div id="voorbeeld"></div>
    <div class="voet">
      <div id="status">Nog niets gedaan. Kies de map van je stick en voeg je video's toe.</div>
    </div>
  </aside>
</main>

<div id="onderbalk">
  <button class="knop hoofd" id="knop-maak">Menu op de stick zetten</button>
  <button class="knop" id="knop-down-html">Downloaden als één HTML-bestand</button>
  <button class="knop zacht" id="knop-down-js">afspeellijst.js</button>
  <span class="tussen"></span>
  <span class="hint">Werkt zonder internet · niets wordt verwijderd</span>
</div>

<div id="doek">
  <div id="kiezer">
    <div class="kop">
      <div>
        <div class="merk" id="kiezer-kop">Kies een map</div>
        <div id="kruimel">…</div>
      </div>
      <button class="knop klein" id="kiezer-sluiten">Sluiten (Esc)</button>
    </div>
    <div class="lijst" id="kiezer-lijst"></div>
    <div class="voet">
      <select id="soortfilter">
        <option value="alles">Alles tonen</option>
        <option value="video">Alleen video's</option>
        <option value="foto">Alleen foto's</option>
      </select>
      <span class="filter" id="kiezer-uitleg"></span>
      <span class="tussen" style="flex:1"></span>
      <button class="knop hoofd klein" id="kiezer-kies">Deze map kiezen</button>
    </div>
  </div>
</div>

<script>
"use strict";
var staat = {titel:"", ondertitel:"", achtergrond:"", doel:"", kopieer:true, videos:[], fotos:[]};
var kiezerDoel = "doel";          // "doel" | "video" | "foto" | "project" | "inlees"
var huidigeMap = "";

var $ = function(id){ return document.getElementById(id); };
function esc(t){ return String(t == null ? "" : t).replace(/[&<>"]/g, function(c){
  return ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[c]; }); }

/* ---------------- status ---------------- */
function meld(html){ $("status").innerHTML = html; }
function meldLijst(titel, regels, soort){
  if(!regels || !regels.length) return "";
  return '<div class="' + (soort||"") + '">' + esc(titel) + "<ul>" +
    regels.slice(0, 12).map(function(r){ return "<li>" + esc(r) + "</li>"; }).join("") +
    (regels.length > 12 ? "<li>… en nog " + (regels.length - 12) + "</li>" : "") + "</ul></div>";
}

/* ---------------- preview ---------------- */
function tekenVoorbeeld(){
  $("v-titel").textContent = staat.titel || "Groepsreis";
  $("v-onder").textContent = staat.ondertitel || (staat.videos.length + " hoofdstukken");
  var vak = $("voorbeeld");
  if(!staat.videos.length && !staat.fotos.length){
    vak.innerHTML = '<div class="vleeg">Hier verschijnen je hoofdstukken.<br>' +
      "Begin bij stap 1 en voeg video's toe.</div>";
    return;
  }
  vak.innerHTML = staat.videos.map(function(v, i){
    var poster = v.poster ? ' style="background-image:url(/api/beeld?pad=' +
      encodeURIComponent(v.poster) + ')"' : "";
    return '<div class="vkaart"><div class="beeld"' + poster + '><span class="nr2">' + (i+1) +
      '</span></div><div class="tekst"><div class="dag">' + esc(v.dag || ("Hoofdstuk " + (i+1))) +
      '</div><div class="titel">' + esc(v.titel || ("Hoofdstuk " + (i+1))) + "</div>" +
      (v.omschrijving ? '<div class="oms">' + esc(v.omschrijving) + "</div>" : "") +
      "</div></div>";
  }).join("") + (staat.fotos.length ? '<div class="vkaart"><div class="beeld"></div><div class="tekst">' +
      '<div class="dag">Fotoboek</div><div class="titel">' + staat.fotos.length +
      " foto's</div></div></div>" : "");
}

/* ---------------- tabellen ---------------- */
function tekenVideos(){
  var vak = $("video-lijst");
  if(!staat.videos.length){
    vak.innerHTML = '<div class="leeg">Nog geen video\'s in het menu.</div>';
    return;
  }
  vak.innerHTML = '<table class="tabel"><thead><tr>' +
    '<th style="width:34%">Bestand</th><th style="width:26%">Titel</th><th style="width:12%">Dag</th>' +
    '<th style="width:10%">Duur</th><th style="width:23%">Omschrijving</th><th></th></tr></thead><tbody>' +
    staat.videos.map(function(v, i){
      var poster = v.poster ? ' src="/api/beeld?pad=' + encodeURIComponent(v.poster) + '"' : "";
      return "<tr>" +
        '<td><div class="naam-cel"><img class="mini"' + poster + ' alt="">' +
          '<span class="bestandsnaam"><b>' + esc(v.titel || "zonder titel") + "</b>" +
          esc(v.pad) + "</span></div></td>" +
        '<td><input type="text" data-v="' + i + '" data-veld="titel" value="' + esc(v.titel) + '"></td>' +
        '<td><input type="text" data-v="' + i + '" data-veld="dag" value="' + esc(v.dag) + '" placeholder="Dag 1"></td>' +
        '<td><input type="text" data-v="' + i + '" data-veld="duur" value="' + esc(v.duur) + '" placeholder="6:20"></td>' +
        '<td><input type="text" data-v="' + i + '" data-veld="omschrijving" value="' + esc(v.omschrijving) + '"></td>' +
        '<td><div class="icoonrij">' +
          '<button class="knop klein" data-omhoog="' + i + '" title="Naar boven">↑</button>' +
          '<button class="knop klein" data-omlaag="' + i + '" title="Naar beneden">↓</button>' +
          '<button class="knop klein" data-poster="' + i + '" title="Poster kiezen">▣</button>' +
          '<button class="knop klein gevaar" data-wegv="' + i + '" title="Verwijderen">✕</button>' +
        "</div></td></tr>";
    }).join("") + "</tbody></table>";
}
function tekenFotos(){
  var vak = $("foto-lijst");
  if(!staat.fotos.length){
    vak.innerHTML = '<div class="leeg">Nog geen foto\'s in het fotoboek.</div>';
    return;
  }
  vak.innerHTML = '<table class="tabel"><thead><tr><th style="width:60%">Bestand</th>' +
    '<th style="width:34%">Bijschrift</th><th></th></tr></thead><tbody>' +
    staat.fotos.map(function(f, i){
      return "<tr>" +
        '<td><div class="naam-cel"><img class="mini" src="/api/beeld?pad=' + encodeURIComponent(f.pad) +
          '" alt=""><span class="bestandsnaam">' + esc(f.pad) + "</span></div></td>" +
        '<td><input type="text" data-f="' + i + '" data-veld="bijschrift" value="' + esc(f.bijschrift) + '"></td>' +
        '<td><div class="icoonrij">' +
          '<button class="knop klein" data-omhoog-f="' + i + '">↑</button>' +
          '<button class="knop klein" data-omlaag-f="' + i + '">↓</button>' +
          '<button class="knop klein gevaar" data-wegf="' + i + '">✕</button>' +
        "</div></td></tr>";
    }).join("") + "</tbody></table>";
}
function teken(){ tekenVideos(); tekenFotos(); tekenVoorbeeld(); }

/* ---------------- server ---------------- */
function vraag(pad, gegevens, methode){
  return fetch(pad, {
    method: methode || "POST",
    headers: {"Content-Type": "application/json"},
    body: gegevens === undefined ? undefined : JSON.stringify(gegevens)
  }).then(function(antwoord){
    return antwoord.json().then(function(uitkomst){
      if(!antwoord.ok) throw new Error(uitkomst.fout || ("fout " + antwoord.status));
      return uitkomst;
    });
  });
}

/* ---------------- map- en bestandskiezer ---------------- */
var aangevinkt = [];
function openKiezer(doel){
  kiezerDoel = doel;
  aangevinkt = [];
  var filterbaar = (doel === "video" || doel === "foto" || doel === "poster" ||
                    doel === "zoekvideo" || doel === "zoekfoto");
  $("soortfilter").style.display = filterbaar ? "" : "none";
  $("soortfilter").value = (doel === "video" || doel === "zoekvideo") ? "video" :
    (filterbaar ? "foto" : "alles");
  $("kiezer-kop").textContent =
    doel === "doel" ? "Kies de map op de USB-stick" :
    doel === "zoekvideo" ? "Kies de map met je video's" :
    doel === "zoekfoto" ? "Kies de map met je foto's" :
    doel === "poster" ? "Kies een poster (plaatje)" : "Vink de bestanden aan";
  $("doek").classList.add("aan");
  verken(huidigeMap || staat.doel || "");
  zetKiesKnop();
}
function zetKiesKnop(){
  var knop = $("kiezer-kies");
  if(kiezerDoel === "doel"){ knop.textContent = "Deze map kiezen"; knop.disabled = false; }
  else if(kiezerDoel === "zoekvideo" || kiezerDoel === "zoekfoto"){
    knop.textContent = "Deze map doorzoeken"; knop.disabled = false; }
  else if(kiezerDoel === "poster"){ knop.textContent = "Klik een plaatje aan"; knop.disabled = true; }
  else { knop.textContent = "Toevoegen (" + aangevinkt.length + ")"; knop.disabled = !aangevinkt.length; }
}
function sluitKiezer(){ $("doek").classList.remove("aan"); }

function verken(pad){
  vraag("/api/map?pad=" + encodeURIComponent(pad), undefined, "GET").then(function(uitkomst){
    huidigeMap = uitkomst.pad;
    $("kruimel").textContent = uitkomst.pad;
    var filter = $("soortfilter").value;
    var video = [".mp4",".m4v",".webm",".mkv",".mov",".avi",".mpg",".mpeg",".wmv",".mts",".m2ts",".3gp"];
    var foto = [".jpg",".jpeg",".png",".webp",".bmp",".gif",".heic",".heif",".avif"];
    function past(naam){
      var punt = naam.lastIndexOf(".");
      var ext = punt < 0 ? "" : naam.slice(punt).toLowerCase();
      if(filter === "video") return video.indexOf(ext) >= 0;
      if(filter === "foto") return foto.indexOf(ext) >= 0;
      if(kiezerDoel === "video" || kiezerDoel === "poster") return video.indexOf(ext) >= 0 || foto.indexOf(ext) >= 0;
      if(kiezerDoel === "foto") return foto.indexOf(ext) >= 0;
      return true;
    }
    var lijst = $("kiezer-lijst");
    var html = "";
    if(uitkomst.boven){
      html += '<button class="item" data-map="' + esc(uitkomst.boven) + '"><span class="g">↑</span>' +
        '<span>… een map hoger</span></button>';
    }
    uitkomst.mappen.forEach(function(m){
      html += '<button class="item" data-map="' + esc(m.pad) + '"><span class="g">▸</span>' +
        "<span>" + esc(m.naam) + "</span></button>";
    });
    var bestanden = uitkomst.bestanden.filter(function(b){ return past(b.naam); });
    bestanden.forEach(function(b){
      var maat = b.grootte > 1048576 ? (b.grootte / 1048576).toFixed(1) + " MB"
        : Math.max(1, Math.round(b.grootte / 1024)) + " kB";
      var kiesbaar = kiezerDoel === "video" || kiezerDoel === "foto" || kiezerDoel === "poster";
      var aan = aangevinkt.indexOf(b.pad) >= 0;
      html += '<button class="item' + (aan ? " gekozen" : "") + '" data-bestand="' + esc(b.pad) +
        '" data-kiesbaar="' + (kiesbaar ? 1 : 0) + '">' +
        '<span class="g">' + (kiesbaar ? (aan ? "☑" : "☐") : "•") + "</span><span>" + esc(b.naam) + "</span>" +
        '<span class="maat">' + maat + "</span></button>";
    });
    if(!html) html = '<div class="leeg">Deze map is leeg of bevat niets dat past.</div>';
    lijst.innerHTML = html;
    $("kiezer-uitleg").textContent = bestanden.length + " bestand(en), " + uitkomst.mappen.length + " map(pen)";
  }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); });
}

function kiesMap(pad){
  verken(pad);          // doorklikken; kiezen gebeurt met de knop onderin
}

function neemBestanden(lijst){
  // elk item is een pad (tekst) of een regel van de server met {pad, poster}
  var regels = (lijst || []).map(function(item){
    return typeof item === "string" ? {pad:item, poster:""} : {pad:item.pad, poster:item.poster || ""};
  });
  if(kiezerDoel === "poster"){
    if(regels.length){ staat.videos[posterDoelIndex].poster = regels[0].pad; }
    sluitKiezer(); teken();
    return;
  }
  if(!regels.length){ sluitKiezer(); return; }
  regels.forEach(function(regel){
    if(kiezerDoel === "video" || kiezerDoel === "zoekvideo"){
      if(!regel.pad || staat.videos.some(function(v){ return v.pad === regel.pad; })) return;
      var video = maakVideo(regel.pad);
      video.poster = regel.poster;
      staat.videos.push(video);
    }else{
      if(!regel.pad || staat.fotos.some(function(f){ return f.pad === regel.pad; })) return;
      staat.fotos.push(maakFoto(regel.pad));
    }
  });
  sluitKiezer(); teken();
}
function mooieNaam(pad){
  var naam = pad.split(/[\\/]/).pop().replace(/\.[^.]+$/, "");
  naam = naam.replace(/^[\d\s._-]+/, "").replace(/[_-]+/g, " ").trim();
  return naam ? naam.charAt(0).toUpperCase() + naam.slice(1) : pad;
}
function maakVideo(pad){
  return {pad:pad, titel:mooieNaam(pad), dag:"", duur:"", omschrijving:"", poster:""};
}
function maakFoto(pad){ return {pad:pad, bijschrift:mooieNaam(pad), miniatuur:""}; }

/* ---------------- knoppen ---------------- */
var posterDoelIndex = -1;

$("knop-doel").onclick = function(){ openKiezer("doel"); };
$("knop-map-video").onclick = function(){ openKiezer("zoekvideo"); };
$("knop-map-foto").onclick = function(){ openKiezer("zoekfoto"); };
$("knop-kies-video").onclick = function(){ openKiezer("video"); };
$("knop-kies-foto").onclick = function(){ openKiezer("foto"); };
$("knop-leeg-video").onclick = function(){ if(confirm("Alle video's uit het menu halen?")){ staat.videos = []; teken(); } };
$("knop-leeg-foto").onclick = function(){ if(confirm("Alle foto's uit het fotoboek halen?")){ staat.fotos = []; teken(); } };
$("titel").oninput = function(){ staat.titel = this.value; tekenVoorbeeld(); };
$("ondertitel").oninput = function(){ staat.ondertitel = this.value; tekenVoorbeeld(); };
$("doel").oninput = function(){ staat.doel = this.value; };
$("kopieer").onchange = function(){ staat.kopieer = this.checked; };
$("kiezer-sluiten").onclick = sluitKiezer;
$("kiezer-kies").onclick = function(){
  if(kiezerDoel === "doel"){
    staat.doel = huidigeMap;
    $("doel").value = huidigeMap;
    sluitKiezer();
    meld("Doelmap: <b>" + esc(huidigeMap) + "</b>");
    return;
  }
  if(kiezerDoel === "zoekvideo" || kiezerDoel === "zoekfoto"){
    var soort = kiezerDoel === "zoekvideo" ? "video" : "foto";
    var map = huidigeMap;
    meld("Bezig met zoeken in " + esc(map) + "…");
    vraag("/api/zoek", {pad: map, soort: soort}).then(function(uitkomst){
      neemBestanden(uitkomst.bestanden);
      meld(uitkomst.bestanden.length + " " + (soort === "video" ? "video's" : "foto's") +
        " gevonden in " + esc(map) + "." +
        (soort === "video" ? " Posters die naast de video staan, worden automatisch meegenomen." : ""));
    }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); });
    return;
  }
  if(aangevinkt.length){ neemBestanden(aangevinkt.slice()); }
};
$("doek").onclick = function(gebeurtenis){ if(gebeurtenis.target === this) sluitKiezer(); };
$("soortfilter").onchange = function(){ verken(huidigeMap); };

document.addEventListener("keydown", function(gebeurtenis){
  if(gebeurtenis.key === "Escape") sluitKiezer();
});

document.addEventListener("click", function(gebeurtenis){
  var knop = gebeurtenis.target.closest("button, [data-map], [data-bestand]");
  if(!knop) return;
  if(knop.dataset.map !== undefined){ kiesMap(knop.dataset.map); return; }
  if(knop.dataset.bestand !== undefined){
    var pad = knop.dataset.bestand;
    if(knop.dataset.kiesbaar !== "1"){ meld("Dit is geen bestand dat je hier kunt kiezen."); return; }
    if(kiezerDoel === "poster"){ neemBestanden([pad]); return; }
    var plek = aangevinkt.indexOf(pad);
    if(plek >= 0){ aangevinkt.splice(plek, 1); } else { aangevinkt.push(pad); }
    knop.classList.toggle("gekozen");
    knop.querySelector(".g").textContent = knop.classList.contains("gekozen") ? "☑" : "☐";
    zetKiesKnop();
    return;
  }
  var d = knop.dataset;
  if(d.wegv !== undefined){ staat.videos.splice(+d.wegv, 1); teken(); return; }
  if(d.wegf !== undefined){ staat.fotos.splice(+d.wegf, 1); teken(); return; }
  if(d.omhoog !== undefined){ wissel(staat.videos, +d.omhoog, -1); teken(); return; }
  if(d.omlaag !== undefined){ wissel(staat.videos, +d.omlaag, 1); teken(); return; }
  if(d.omhoogF !== undefined){ wissel(staat.fotos, +d.omhoogF, -1); teken(); return; }
  if(d.omlaagF !== undefined){ wissel(staat.fotos, +d.omlaagF, 1); teken(); return; }
  if(d.poster !== undefined){ posterDoelIndex = +d.poster; openKiezer("poster"); return; }
});
function wissel(lijst, i, richting){
  var j = i + richting;
  if(j < 0 || j >= lijst.length) return;
  var tijdelijk = lijst[i]; lijst[i] = lijst[j]; lijst[j] = tijdelijk;
}
document.addEventListener("input", function(gebeurtenis){
  var veld = gebeurtenis.target;
  if(veld.dataset.v !== undefined){
    staat.videos[+veld.dataset.v][veld.dataset.veld] = veld.value;
    if(veld.dataset.veld === "titel"){ tekenVoorbeeld(); }
  }
  if(veld.dataset.f !== undefined){
    staat.fotos[+veld.dataset.f][veld.dataset.veld] = veld.value;
  }
});

/* ---------------- zoeken, maken, downloaden ---------------- */
$("knop-zoek-video").onclick = function(){
  if(!staat.doel){ meld('<span class="let">Kies eerst de map op de stick (stap 1).</span>'); return; }
  meld("Bezig met zoeken…");
  vraag("/api/zoek", {pad:staat.doel, soort:"video"}).then(function(uitkomst){
    var nieuw = 0;
    uitkomst.bestanden.forEach(function(b){
      if(staat.videos.some(function(v){ return v.pad === b.pad; })) return;
      var v = maakVideo(b.pad); v.poster = b.poster || ""; staat.videos.push(v); nieuw++;
    });
    teken();
    meld(nieuw + " video's toegevoegd. Totaal " + staat.videos.length + " hoofdstukken.");
  }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); });
};
$("knop-zoek-foto").onclick = function(){
  if(!staat.doel){ meld('<span class="let">Kies eerst de map op de stick (stap 1).</span>'); return; }
  meld("Bezig met zoeken…");
  vraag("/api/zoek", {pad:staat.doel, soort:"foto"}).then(function(uitkomst){
    var nieuw = 0;
    uitkomst.bestanden.forEach(function(b){
      if(staat.fotos.some(function(f){ return f.pad === b.pad; })) return;
      staat.fotos.push(maakFoto(b.pad)); nieuw++;
    });
    teken();
    meld(nieuw + " foto's toegevoegd. Totaal " + staat.fotos.length + " foto's.");
  }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); });
};
$("knop-controle").onclick = function(){
  vraag("/api/controleer", staat).then(function(uitkomst){
    if(!uitkomst.meldingen.length){ meld('<span class="ok">Alles ziet er goed uit.</span>'); return; }
    meld(uitkomst.meldingen.map(function(m){
      return '<div class="' + m.soort + '">' + (m.soort === "fout" ? "✕ " : "! ") + esc(m.tekst) + "</div>";
    }).join(""));
  }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); });
};
$("knop-maak").onclick = function(){
  if(!staat.doel){ meld('<span class="let">Kies eerst de map op de stick (stap 1).</span>'); return; }
  meld("Bezig met wegschrijven…");
  this.disabled = true;
  var knop = this;
  vraag("/api/maak", staat).then(function(rapport){
    var html = '<div class="ok">Klaar: ' + rapport.aantal_videos + " hoofdstukken en " +
      rapport.aantal_fotos + " foto's staan in <b>" + esc(rapport.doel) + "</b>.</div>" +
      '<div>Open daar <b>index.html</b> (dubbelklikken) om het menu te bekijken.</div>';
    html += meldLijst("Gekopieerd naar de stick", rapport.gekopieerd, "ok");
    html += meldLijst("Let op", rapport.waarschuwingen, "let");
    html += meldLijst("Niet gevonden, overgeslagen", rapport.video_ontbreekt.concat(rapport.foto_ontbreekt), "fout");
    meld(html);
  }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); })
    .then(function(){ knop.disabled = false; });
};
function download(soort){
  meld("Bezig met maken…");
  fetch("/api/download", {
    method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify(Object.assign({soort:soort}, staat))
  }).then(function(antwoord){
    if(!antwoord.ok) throw new Error("fout " + antwoord.status);
    return antwoord.blob();
  }).then(function(brok){
    var a = document.createElement("a");
    a.href = URL.createObjectURL(brok);
    a.download = soort === "html" ? "index.html" : "afspeellijst.js";
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(function(){ URL.revokeObjectURL(a.href); }, 4000);
    meld('<span class="ok">Download gestart: <b>' + a.download + "</b></span>" +
      "<div>Zet het bestand in de map op de stick en dubbelklik het daar.</div>");
  }).catch(function(fout){ meld('<span class="fout">' + esc(fout.message) + "</span>"); });
}
$("knop-down-html").onclick = function(){ download("html"); };
$("knop-down-js").onclick = function(){ download("js"); };

$("knop-project").onclick = function(){
  var blob = new Blob([JSON.stringify(staat, null, 2)], {type:"application/json"});
  var a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "menubouwer-invullingen.json";
  a.click();
  meld("Invullingen bewaard als <b>menubouwer-invullingen.json</b>. Bewaar dat bestand naast je video's; " +
    "met 'Eerdere invullingen openen' lees je het later terug.");
};
$("knop-inlees").onclick = function(){
  var invoer = document.createElement("input");
  invoer.type = "file"; invoer.accept = ".json,application/json";
  invoer.onchange = function(){
    var bestand = invoer.files[0];
    if(!bestand) return;
    var lezer = new FileReader();
    lezer.onload = function(){
      try{
        var gegevens = JSON.parse(lezer.result);
        Object.keys(staat).forEach(function(sleutel){ if(gegevens[sleutel] !== undefined) staat[sleutel] = gegevens[sleutel]; });
        $("titel").value = staat.titel; $("ondertitel").value = staat.ondertitel;
        $("doel").value = staat.doel; $("kopieer").checked = staat.kopieer;
        teken();
        meld('<span class="ok">Invullingen ingelezen: ' + staat.videos.length + " video's en " +
          staat.fotos.length + " foto's.</span>");
      }catch(fout){ meld('<span class="fout">Dit is geen geldig invullingenbestand.</span>'); }
    };
    lezer.readAsText(bestand);
  };
  invoer.click();
};
/* ---------------- bijwerken ---------------- */
function toonUpdate(uitkomst){
  if(!uitkomst || !uitkomst.beschikbaar){
    $("updatebalk").classList.remove("aan");
    if(uitkomst && uitkomst.melding){ meld(esc(uitkomst.melding)); }
    return;
  }
  $("update-titel").textContent = "Versie " + uitkomst.nieuw + " is beschikbaar" +
    (uitkomst.huidig ? " (je hebt " + uitkomst.huidig + ")" : "") + ".";
  $("update-notities").textContent = uitkomst.notities || "";
  $("updatebalk").classList.add("aan");
  meld('<span class="ok">Versie ' + esc(uitkomst.nieuw) + " staat klaar om te installeren.</span>");
}
function controleerUpdate(stil){
  if(!stil){ meld("Bezig met kijken of er een nieuwe versie is…"); }
  var knoppen = [$("knop-update")];
  knoppen.forEach(function(k){ if(k){ k.disabled = true; } });
  fetch("/api/update", {method:"POST", headers:{"Content-Type":"application/json"}, body:"{}"})
    .then(function(antwoord){ return antwoord.json(); })
    .then(function(uitkomst){
      toonUpdate(uitkomst);
    })
    .catch(function(){
      if(!stil){ meld('De update-informatie is niet te lezen. Controleer je internetverbinding.'); }
    })
    .then(function(){ knoppen.forEach(function(k){ if(k){ k.disabled = false; } }); });
}
$("knop-update").onclick = function(){ controleerUpdate(false); };
$("knop-later").onclick = function(){
  $("updatebalk").classList.remove("aan");
  meld("Je kunt later bijwerken via <b>Controleren op updates</b> rechtsboven.");
};
$("knop-bijwerken").onclick = function(){
  var knop = this;
  knop.disabled = true;
  meld("Bezig met ophalen van de nieuwe versie…");
  fetch("/api/bijwerken", {method:"POST", headers:{"Content-Type":"application/json"}, body:"{}"})
    .then(function(antwoord){ return antwoord.json(); })
    .then(function(uitkomst){
      if(!uitkomst.ok){
        knop.disabled = false;
        meld('<span class="fout">' + esc(uitkomst.melding || "Bijwerken mislukt.") + "</span>");
        return;
      }
      if(!uitkomst.bijgewerkt){
        meld('<span class="ok">' + esc(uitkomst.melding || "Je hebt de nieuwste versie.") + "</span>");
        knop.disabled = false;
        return;
      }
      meld('<span class="ok">' + esc(uitkomst.melding) + "</span>");
      $("update-notities").textContent = "De applicatie sluit nu af en start opnieuw.";
    })
    .catch(function(){
      knop.disabled = false;
      meld('<span class="fout">Bijwerken mislukt: geen verbinding met de server.</span>');
    });
};

$("knop-afsluiten").onclick = function(){
  if(!confirm("De MenuBouwer sluiten? Je kunt hem later opnieuw starten.")) return;
  vraag("/api/afsluiten", {}).then(function(){ document.body.innerHTML =
    '<div style="padding:40px;font-family:var(--sans,#eee);color:#f6f2e9;background:#0a0b0f;height:100vh">' +
    '<h1 style="font-family:Georgia,serif;font-weight:400">De MenuBouwer is afgesloten</h1>' +
    '<p style="color:rgba(246,242,233,.7)">Je kunt dit venster sluiten. Je menu staat op de stick.</p></div>'; });
};

/* ---------------- starten ---------------- */
vraag("/api/omgeving", undefined, "GET").then(function(uitkomst){
  if(!huidigeMap) huidigeMap = uitkomst.startmap;
  if(!staat.doel && uitkomst.schijven.length === 2){
    staat.doel = uitkomst.schijven[1].pad;      // eerste verwisselbare schijf als hint
    $("doel").value = staat.doel;
  }
  meld("Klaar voor gebruik." + (uitkomst.schijven.length > 1
    ? " Gevonden: " + uitkomst.schijven.map(function(s){ return s.naam; }).join(", ") + "."
    : " Geen aparte schijf gevonden; kies de map met Bladeren."));
  teken();
  setTimeout(function(){ controleerUpdate(true); }, 1200);      // stil kijken of er iets nieuws is
}).catch(function(fout){ meld('<span class="fout">Kan de omgeving niet lezen: ' + esc(fout.message) + "</span>"); });
teken();
</script>
</body>
</html>
"""
