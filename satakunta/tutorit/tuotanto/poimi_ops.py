#!/usr/bin/env python3
"""Poimi OPS-tekstiversion aineosat paikallisesta genai-mafyke-kloonista.
Oletuksena erillinen tuloshakemisto; ei muokkaa julkaistuja tiedostoja.
"""
import argparse, html, json, re, hashlib
from pathlib import Path
from functools import lru_cache

def normalize(s):
    return " ".join(s.split())

@lru_cache(maxsize=256)
def chunk(repo, pid, start):
    path = repo / "tietopankki" / f"peruste-{pid}-{start}-{start+11}.html"
    raw = path.read_text(encoding="utf-8")
    return {int(n): html.unescape(p) for n,p in re.findall(
        r'<section id="s(\d+)"><h2>[^<]+</h2><pre>([\s\S]*?)</pre></section>', raw)}

def extract(repo, pid, bounds):
    a,b,start,end = bounds
    active = finished = False
    result = []
    for p in range(a,b+1):
        content = chunk(repo,pid,((p-1)//12)*12+1)[p]
        lines = []
        for line in content.split("\n"):
            n = normalize(line)
            if not active and n.startswith(start):
                active = True
            if active and n.startswith(end):
                finished = True
                break
            if active:
                lines.append(line)
        if lines:
            result.append(f"\n\n[PDF-sivu {p}]\n" + "\n".join(lines))
        if finished:
            break
    if not active or not finished or not result:
        raise ValueError(f"Puuttuva rajaus: {pid} {bounds}")
    return "".join(result)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--config",type=Path,default=Path(__file__).with_name("ops-rajaukset.json"))
    args=parser.parse_args()
    c=json.loads(args.config.read_text(encoding="utf-8"))
    report=[]
    for subject,s in c["subjects"].items():
        for level,ranges in s["ranges"].items():
            src=c["source"][level]
            body="".join(extract(args.repo,src["id"],r) for r in ranges)
            header=(f"# {level} - {subject}\nLahde: OPH, ePerusteet {src['id']}, PDF luotu {src['pdf_created']}.\n"
                    f"Rajaus: {s['scope']}\nKoneellinen poiminta. Tarkista PDF-taulukot ja ajantasaisuus.\n")
            path=args.out/subject/f"{level}-{s['code']}.txt"
            path.parent.mkdir(parents=True,exist_ok=True)
            data=(header+body+"\n").encode("utf-8")
            path.write_bytes(data)
            report.append({"path":str(path),"bytes":len(data),"pages":body.count("[PDF-sivu "), "sha256":hashlib.sha256(data).hexdigest()})
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"raportti.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
