"""Build a static, search-engine-readable text edition from the archived official PDFs.
Run in the repository root with Python 3 and Poppler pdftotext.
The PDF remains authoritative; text extraction can distort layout, tables and symbols.
"""
from pathlib import Path
import json, hashlib, subprocess, html, collections, re, urllib.parse
ROOT=Path(__file__).resolve().parents[2]
PDF=ROOT/"ops"/"pdf"
OUT=ROOT/"tietopankki"
BASE="https://mikaset.github.io/genai-mafyke/tietopankki/"
report=json.loads((PDF/"latausraportti.json").read_text(encoding="utf-8"))
OUT.mkdir(exist_ok=True)
e=html.escape
def page(file,title,body,historical=False):
    meta='<meta name="robots" content="noindex,follow">' if historical else '<meta name="robots" content="index,follow">'
    dest=OUT/file
    dest.write_text(f'<!doctype html><html lang="fi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{meta}<title>{e(title)}</title><link rel="canonical" href="{BASE}{file}"><style>body{{font:17px/1.6 system-ui,sans-serif;color:#17333d;max-width:900px;margin:32px auto;padding:0 20px}}h1,h2{{line-height:1.2}}a{{color:#075e74}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;background:#f6f8f9;padding:16px;border:1px solid #d5e0e3;border-radius:8px}}small{{color:#4b6067}}</style></head><body><main>{body}</main></body></html>',encoding="utf-8")
    return file
groups=collections.defaultdict(list); sitemap=[]; failures=[]; completed=[]
labels={"lukio":"Lukio","perusopetus":"Perusopetus","ammatillinen/perustutkinnot":"Ammatilliset perustutkinnot","ammatillinen/ammattitutkinnot":"Ammattitutkinnot","ammatillinen/erikoisammattitutkinnot":"Erikoisammattitutkinnot"}
for r in report["onnistuneet"]:
    name=r["nimi"]; pid=r["peruste_id"]; historical=pid==1372910
    source=PDF/r["tiedosto"]; diaari=r.get("diaarinumero") or ""
    if historical: continue
    try:
        assert hashlib.sha256(source.read_bytes()).hexdigest()==r["sha256"], "PDF hash mismatch"
        text=subprocess.check_output(["pdftotext","-layout","-enc","UTF-8",str(source),"-"],stderr=subprocess.PIPE,timeout=120).decode("utf-8")
        pages=text.split("\f")
        if pages and not pages[-1].strip(): pages.pop()
        if not pages or sum(len(x.strip()) for x in pages)<100: raise ValueError("No substantial text")
        blank=[i+1 for i,p in enumerate(pages) if not p.strip()]
        links=[]
        source_url="../ops/pdf/"+urllib.parse.quote(r["tiedosto"])
        top=f'<p><a href="index.html">Tietopankki</a> · <a href="{e(source_url)}">Alkuperäinen PDF arkistossa</a> · <a href="{e(r["lahde"])}">OPH:n alkuperäinen PDF</a></p><p><strong>Määräys:</strong> {e(diaari)}. Perusteen tunniste: {pid}. Teksti on poimittu PDF:stä automaattisesti. Tarkista taulukot, merkinnät ja asiakirjan sovellettavuus alkuperäisestä PDF:stä.</p>'
        for i in range(0,len(pages),12):
            end=min(i+12,len(pages)); filename=f"peruste-{pid}-{i+1}-{end}.html"; label=f"PDF-sivut {i+1}–{end}"
            body=top+f'<h1>{e(name)} – {label}</h1><p><a href="peruste-{pid}.html">Asiakirjan kaikki sivut</a></p>'
            for n,p in enumerate(pages[i:end],i+1):
                body+=f'<section id="s{n}"><h2>PDF-sivu {n}</h2><pre>{e(p) if p.strip() else "Ei koneellisesti poimittavaa tekstiä tällä sivulla."}</pre></section>'
            sitemap.append(page(filename,name+" – "+label,body))
            links.append(f'<li><a href="{filename}">{label}</a></li>')
        filename=f"peruste-{pid}.html"
        sitemap.append(page(filename,name,top+f'<h1>{e(name)}</h1><p>{len(pages)} PDF-sivua. Valitse sivuväli:</p><ul>{"".join(links)}</ul>'))
        group=str(Path(r["tiedosto"]).parent)
        groups[group].append((name,filename,diaari))
        completed.append({"nimi":name,"id":pid,"pdf_sivuja":len(pages),"tyhjat_tekstisivut":blank,"html":filename})
    except Exception as exc:
        failures.append({"nimi":name,"id":pid,"virhe":str(exc)})
body='<p><a href="../ops/">PDF-lataussivu</a></p><h1>Valtakunnalliset perusteet – tekstimuotoinen tietopankki</h1><p>Opetushallituksen julkaisemien valtakunnallisten perusteasiakirjojen automaattisesti poimittu teksti. PDF-tiedostojen arkisto noudettiin 4.12.2026. Alkuperäinen PDF on ensisijainen lähde. LOPS 2015 on jätetty tästä tietopankista pois vanhentuneena.</p>'
body+=f'<p>Tekstimuotoisia asiakirjoja: {len(completed)}. Puuttuvia alkuperäisiä PDF-tiedostoja: {len(report["virheet"])}. Muunnosvirheitä: {len(failures)}.</p>'
for group,label in labels.items():
    body+=f'<h2>{e(label)}</h2><ul>'+''.join(f'<li><a href="{filename}">{e(name)}</a> – {e(diaari)}</li>' for name,filename,diaari in sorted(groups[group]))+"</ul>"
body+='<p><a href="sitemap.xml">Sivukartta</a> · <a href="muunnosraportti.json">Muunnosraportti</a></p>'
sitemap.append(page("index.html","Valtakunnalliset perusteet – tekstimuotoinen tietopankki",body))
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{f}</loc></url>' for f in sitemap)+'</urlset>',encoding="utf-8")
(OUT/"muunnosraportti.json").write_text(json.dumps({"onnistuneet":completed,"virheet":failures,"html_sivuja":len(sitemap),"lahdepdf_puuttuu":report["virheet"]},ensure_ascii=False,indent=2),encoding="utf-8")
print("Documents:",len(completed),"HTML pages:",len(sitemap),"Failures:",len(failures))
if failures: raise SystemExit(1)
