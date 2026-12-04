"""Download official published PDFs from ePerusteet (no generation, no login).
Sources: OPH public API and eperusteet DokumenttiController. Python 3 standard library.
Default: current Finnish-language basic vocational qualifications, general upper
secondary and basic education. Use --all-vocational for AT/EAT as well.
"""
import argparse, csv, hashlib, json, re, time, unicodedata
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://eperusteet.opintopolku.fi/eperusteet-service/api"
ROOT = Path(__file__).resolve().parent
def get(path, params=None):
    url = BASE + path + ("?" + urlencode(params) if params else "")
    request = Request(url, headers={"User-Agent":"GenAI-MAFYKE-OPS-Archive/1.0", "Caller-Id":"MikaSet.genai-mafyke", "Accept":"*/*"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=60) as response:
                return response.read()
        except Exception:
            if attempt == 2: raise
            time.sleep(2**attempt)
def obj(path, params=None):
    return json.loads(get(path, params))
def listing(code, transition=False):
    seen = set()
    for page in range(50):
        data = obj("/external/perusteet", {"koulutustyyppi":"koulutustyyppi_"+code,"kieli":"fi","tyyppi":"normaali","tulevat":"false","voimassa":"true","siirtyma":str(transition).lower(),"poistuneet":"false","sivu":page,"sivukoko":50})
        rows = data.get("content", data.get("data"))
        if not isinstance(rows,list): raise ValueError("Unexpected list response")
        if not rows: return
        new = [r for r in rows if r.get("id") not in seen]
        if not new: raise ValueError("Pagination repeated")
        seen.update(r["id"] for r in new)
        for r in new:
            if r.get("koulutustyyppi") == "koulutustyyppi_"+code and r.get("nimi",{}).get("fi"):
                yield r
        if len(rows)<50: return
    raise ValueError("Too many pages")
def slug(s):
    return re.sub(r"[^a-zA-Z0-9]+","_",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode()).strip("_")
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--all-vocational",action="store_true")
    parser.add_argument("--transition",action="store_true",help="Include transition-period vocational curricula")
    args=parser.parse_args()
    groups=[("1","ammatillinen/perustutkinnot"),("2","lukio"),("16","perusopetus")]
    if args.all_vocational: groups += [("11","ammatillinen/ammattitutkinnot"),("12","ammatillinen/erikoisammattitutkinnot")]
    report=[]; errors=[]; counts={}
    for code, folder in groups:
        try:
            records=list(listing(code,args.transition and code in ("1","11","12")))
            # Filter to Finnish-language actual curriculum titles, not translations or guides.
            if code=="2": records=[r for r in records if r["nimi"]["fi"].startswith("Lukion opetussuunnitelman perusteet")]
            if code=="16": records=[r for r in records if r["nimi"]["fi"].startswith("Perusopetuksen opetussuunnitelman perusteet")]
            if code=="1": records=[r for r in records if "perustutkinto" in r["nimi"]["fi"].lower()]
            counts[folder]=len(records)
            if not records: raise ValueError("No matching curricula")
            if code=="1" and not args.transition and len(records)!=42:
                errors.append(f"Expected 42 current basic vocational qualifications in Dec 2026; API returned {len(records)}; check official list.")
        except Exception as e:
            errors.append(f"{folder}: {e}")
            continue
        for r in records:
            name=r["nimi"]["fi"]; pid=r["id"]
            try:
                doc=obj("/dokumentit/julkaistu",{"perusteId":pid,"kieli":"fi"})
                did=doc["id"]
                if doc.get("perusteId") not in (None,pid): raise ValueError("Wrong curriculum ID")
                if doc.get("kieli") not in (None,"fi"): raise ValueError("Wrong language")
                data=get(f"/dokumentit/{did}.pdf")
                if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-2048:]: raise ValueError("Not a complete PDF")
                path=ROOT/folder/f"{slug(name)}_{pid}.pdf"
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(data)
                report.append({"nimi":name,"diaarinumero":r.get("diaarinumero"),"voimassaoloAlkaa":r.get("voimassaoloAlkaa"),"voimassaoloLoppuu":r.get("voimassaoloLoppuu"),"siirtymaPaattyy":r.get("siirtymaPaattyy"),"peruste_id":pid,"pdf_id":did,"lahde":BASE+f"/dokumentit/{did}.pdf","tiedosto":str(path.relative_to(ROOT)),"sha256":hashlib.sha256(data).hexdigest(),"tavut":len(data)})
                print("OK",name,pid,flush=True)
            except Exception as e:
                errors.append(f"{name} ({pid}): {e}"); print("FAIL",name,e,flush=True)
            time.sleep(.25)
    (ROOT/"latausraportti.json").write_text(json.dumps({"maarat":counts,"onnistuneet":report,"virheet":errors},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Downloaded {len(report)}; issues {len(errors)}")
    if errors: raise SystemExit(1)
if __name__=="__main__": main()
