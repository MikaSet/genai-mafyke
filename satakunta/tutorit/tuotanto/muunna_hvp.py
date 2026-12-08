#!/usr/bin/env python3
"""Muunna opettajan luvalliset, paikallisesti talletetut HVP-HTML-tiedostot.
Ei verkkohakua, ei julkaisua. Edellytys: pip install beautifulsoup4 markdownify.
Nimea alkuperaiset tiedostot YYYY-MM-DD_CODE_fi.html rekisterin mukaan.
"""
import argparse, json, hashlib, re
from pathlib import Path
from bs4 import BeautifulSoup
from markdownify import markdownify

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input-dir",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--registry",type=Path,default=Path(__file__).with_name("hvp-rekisteri.json"))
    p.add_argument("--confirm-rights",action="store_true",help="Vahvista, etta aineistojen paikallinen kasittely on sallittua.")
    a=p.parse_args()
    if not a.confirm_rights:
        p.error("Tarkista aineiston oikeudet ja vahvista --confirm-rights. Ei automaattista julkaisua.")
    reg=json.loads(a.registry.read_text(encoding="utf-8"))
    report=[]
    for r in reg["records"]:
        key=f"{r['date']}_{r['code']}_fi"
        src=a.input_dir/(key+".html")
        if not src.is_file():
            report.append({"id":key,"status":"missing"})
            continue
        raw=src.read_bytes()
        doc=BeautifulSoup(raw,"html.parser")
        content=doc.find("main") or doc.find("body") or doc
        for tag in content.find_all(["script","style","nav","footer"]):
            tag.decompose()
        plain=content.get_text(" ",strip=True)
        version="manual-review"
        # Erota dokumentin alkuosan ilmoitus myohemmin olevasta yleisesta tekstista.
        m=re.search(r"(Alustavat|Lopulliset)\s+hyv.n vastauksen piirteet\s+\d{1,2}\.\d{1,2}\.\d{4}",plain[:1800],re.I)
        if m: version=m.group(1).lower()
        media=[]
        for tag in content.find_all(["img","audio","video","source","iframe"]):
            media.append({"tag":tag.name,"src":tag.get("src"),"alt":tag.get("alt")})
            if tag.name in ("img","audio","video","iframe"):
                tag.replace_with(doc.new_string("[MEDIA EI KOPIOITU; tarkista alkuperainen]"))
        md=markdownify(str(content),heading_style="ATX")
        dest=a.out/r["subject"]/(key+".md")
        dest.parent.mkdir(parents=True,exist_ok=True)
        header=f"# {r['session']} - {r['exam']}\nLahde: {r['url']}\nVersiotunnistus: {version}; opettajan tarkistettava.\nEi automaattiseen arvosteluun. Alkuperainen tiedosto SHA256 {hashlib.sha256(raw).hexdigest()}.\n\n"
        dest.write_text(header+md,encoding="utf-8")
        report.append({"id":key,"status":version,"tables":len(content.find_all("table")),"media":media,"output":str(dest)})
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"raportti.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
