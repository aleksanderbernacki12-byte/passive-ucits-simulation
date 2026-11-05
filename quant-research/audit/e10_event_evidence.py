import json, os, re, glob, urllib.parse, collections
from pathlib import Path
import pandas as pd
from quant_research.edge import e10_sources as e
from quant_research.edge.e10_sources import *
from quant_research.edge.spinoff import parse_form_index
os.environ.pop("TIINGO_API_TOKEN", None)
e.SEC_HOSTS = (*e.SEC_HOSTS, "https://efts.sec.gov/")
c = SecClient(os.environ)
C = Path("data/raw/E10GATE-20261104T152908/cache"); A = C / "audit"; A.mkdir(exist_ok=True)
def cached(path, fetch):
    if path.exists(): return path.read_text()
    t = fetch(); path.write_text(t); return t
def dec(b): return b.decode("utf-8","replace")
L = pd.read_csv("data/raw/E10TI-20261104T152908/supported_tickers.csv",dtype=str,keep_default_na=False)
L = L[L.assetType!="Mutual Fund"]; L["s"]=pd.to_datetime(L.startDate,errors="coerce")
rows = parse_form_index("\n".join(p.read_text() for p in sorted(C.glob("form_*.idx")))).sort_values("filed")
M = "(?:January|February|March|April|May|June|July|August|September|October|November|December) \\d{1,2}, \\d{4}"
failed=[]
def fts(q,forms,y,frm=0):
    u="https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode({"q":q,"forms":forms,"dateRange":"custom","startdt":f"{y}-01-01","enddt":f"{y}-12-31","from":frm})
    return json.loads(dec(c.get(u)))
def hits_of(p,q,forms,y,frm=0):
    try: return json.loads(cached(p,lambda:json.dumps(fts(q,forms,y,frm)["hits"]["hits"])))
    except SecError as er:
        failed.append([q,forms,y,frm]); return []
# full text search: independent discovery
def fts(q,forms,y,frm=0):
    u="https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode({"q":q,"forms":forms,"dateRange":"custom","startdt":f"{y}-01-01","enddt":f"{y}-12-31","from":frm})
    return json.loads(dec(c.get(u)))
Q=['"completed the spin-off"','"completed its spin-off"','"completed the separation"','"completed its separation"','"completed the previously announced spin-off"','"completed the previously announced separation"','"completion of the spin-off"','"completes spin-off"','"completion of spin-off"','"spin-off" "distribution date" "record date"']
F={}
for y in range(2016,2022):
    for q in Q:
        safe=re.sub(r"\W+","_",q)
        for frm in (0,100):
            p=A/f"fts_{y}_{safe}_{frm}.json"
            hits=hits_of(p,q,"8-K",y,frm)
            for h in hits:
                s=h["_source"]; ck=str(int(s["ciks"][0])); F.setdefault(ck,{"name":s["display_names"][0],"dates":set(),"q":set()}); F[ck]["dates"].add(s["file_date"]); F[ck]["q"].add(safe[:24])
            if len(hits)<100: break
(A/"fts_8k.json").write_text(json.dumps({k:{"name":v["name"],"dates":sorted(v["dates"]),"q":sorted(v["q"])} for k,v in F.items()},indent=0))
print("fts filers",len(F),flush=True)
PATH={}
for y in range(2016,2022):
    for form,q in [("10-12G",'"spin-off" "New York Stock Exchange"'),("10-12G",'"spin-off" "Nasdaq"'),("S-1",'"spin-off" "information statement"'),("S-4",'"spin-off" "reverse morris trust"'),("S-4",'"spin-off" "exchange offer" "split-off"'),("S-11",'"spin-off" "distribution" "information statement"'),("20-F",'"spin-off" "distribution" "holders of record of parent"'),("F-1",'"spin-off" "information statement"')]:
        safe=re.sub(r"\W+","_",q)[:30]
        p=A/f"path_{y}_{form}_{safe}.json"
        hits=hits_of(p,q,form,y)
        for h in hits:
            s=h["_source"]; ck=str(int(s["ciks"][0])); PATH.setdefault(ck,{"name":s["display_names"][0],"forms":set(),"dates":set()}); PATH[ck]["forms"].add(form); PATH[ck]["dates"].add(s["file_date"])
(A/"fts_paths.json").write_text(json.dumps({k:{"name":v["name"],"forms":sorted(v["forms"]),"dates":sorted(v["dates"])[:3]} for k,v in PATH.items()},indent=0))
print("path filers",len(PATH),flush=True)

(A/"fts_failed.json").write_text(json.dumps(failed))
print("failed queries",len(failed),flush=True)
