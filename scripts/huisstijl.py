"""Zet het scherm van de MenuBouwer om naar de lichte huisstijl van Werdens Media.

Vervangt het volledige <style>-blok en de kop; alle id's, klassen en het script blijven
gelijk, zodat het gedrag niet verandert.
"""
from pathlib import Path

NIEUWE_STIJL = r"""<style>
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
  font-size:15px;overflow:hidden;-webkit-font-smoothing:antialiased}
button,input,textarea,select{font:inherit;color:inherit}
button{cursor:pointer}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
h1,h2,h3{margin:0;font-weight:600}

/* ---------- kop ---------- */
header{
  display:flex;align-items:center;gap:18px;justify-content:space-between;
  padding:14px 26px;background:var(--kaart);border-bottom:1px solid var(--lijn);
}
.kop-links{display:flex;align-items:center;gap:16px;min-width:0}
.logo{height:46px;width:auto;display:block}
.kop-tekst{min-width:0}
.merk{font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--diep);font-weight:600}
h1{font-size:22px;letter-spacing:-.01em;margin-top:2px}
.kop-sub{color:var(--gedempt);font-size:13px;margin-top:2px}
.kop-rechts{display:flex;align-items:center;gap:12px;color:var(--zwak);font-size:12.5px;white-space:nowrap}
.merkstreep{height:3px;background:var(--merk);border-radius:3px;margin-top:8px;width:120px}

/* ---------- hoofdindeling ---------- */
main{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(330px,.85fr);
  height:calc(100vh - 78px)}
#links{overflow-y:auto;padding:22px 26px 130px}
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
  main{grid-template-columns:1fr;height:auto;overflow:auto}
  body{overflow:auto}
  #rechts{border-left:none;border-top:1px solid var(--lijn)}
}
</style>"""

NIEUWE_KOP = r"""<header>
  <div class="kop-links">
    <img class="logo" src="__LOGO__" alt="Werdens Media">
    <div class="kop-tekst">
      <div class="merk">__TAGLINE__</div>
      <h1>MenuBouwer</h1>
      <div class="kop-sub">Maakt het dvd-menu voor je USB-stick: naam instellen, bestanden aanwijzen, klaar.</div>
    </div>
  </div>
  <div class="kop-rechts">
    <span id="versie">versie __VERSIE__</span>
    <button class="knop klein" id="knop-afsluiten">Afsluiten</button>
  </div>
</header>"""


def main() -> None:
    pad = Path("bouwer/ui.py")
    tekst = pad.read_text(encoding="utf-8")

    begin = tekst.index("<style>")
    eind = tekst.index("</style>") + len("</style>")
    oud = tekst[begin:eind]
    assert "background:var(--bg)" in oud or "--achtergrond" in NIEUWE_STIJL, "onverwachte stijlblok"
    tekst = tekst[:begin] + NIEUWE_STIJL + tekst[eind:]

    kop_begin = tekst.index("<header>")
    kop_eind = tekst.index("</header>") + len("</header>")
    tekst = tekst[:kop_begin] + NIEUWE_KOP + tekst[kop_eind:]

    pad.write_text(tekst, encoding="utf-8")
    print("stijl:", len(NIEUWE_STIJL), "tekens | kop vervangen | bestand nu", len(tekst), "tekens")


if __name__ == "__main__":
    main()
