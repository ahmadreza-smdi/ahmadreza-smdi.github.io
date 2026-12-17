"""Fail before release if the checked document study, numerical pages or rebuild inputs drift."""
import hashlib, json, re, zipfile
from pathlib import Path
from html.parser import HTMLParser
ROOT = Path(__file__).resolve().parents[1]
BASE = "studies/ai-document-conflicts/"
TOOL = "tools/ai-document-test/"
GUIDE = "writing/buying-ai-document-tools/index.html"
def require(value, detail):
    if not value:
        raise ValueError(detail)
class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = False
        self.parts = []
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","head"):
            self.skip = True
    def handle_endtag(self,tag):
        if tag in ("script","style","head"):
            self.skip = False
    def handle_data(self,data):
        if not self.skip:
            self.parts.append(data)
def text(value):
    parser=Visible()
    parser.feed(value)
    return " ".join("".join(parser.parts).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٫","0123456789.")).split())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def check(root,lock=True):
    site = root/BASE
    report=json.loads((site/"results.json").read_text())
    obj=report["results"]
    f=report["totals"]
    facts=report["intervals"]
    for i,condition in enumerate(("ordinary","sentence","steps")):
        row=obj[condition]
        for group,n in (("conflict",144),("control",96)):
            require(sum(row[group].values())==n,"Wrong denominator for "+condition+" "+group)
            for code,count in row[group].items():
                require(f.get(f"{i}/{group}/all/{code}",0)==count,"Outcome total differs")
                by_model=sum(f.get(f"{i}/{group}/model/{m}/{code}",0) for m in ("gpt-6.3-astra","gpt-6.2-sol","gpt-6-luna"))
                require(by_model==count,"Model subtotals differ")
                if code in ("SILENT","WARN","ALARM"):
                    rate=facts[f"{i}/{code}"]
                    require(rate["n"]==count and rate["den"]==n and rate["pct"]==round(count*100/n,1),"Inconsistent reported percentage")
    c=obj["ordinary"]["conflict"]
    warn=c["WARN"]
    steps=obj["steps"]["conflict"]["WARN"]
    for prefix in ("","fa/"):
        body=text((root/prefix/BASE/"index.html").read_text())
        for label in [f'{c["SILENT"]} / 144',f'{obj["ordinary"]["control"]["ALARM"]} / 96',f'{warn} / 144',f'{steps} / 144',str(facts["0/SILENT"]["pct"]),"GPT-6-Luna","GPT-6.2-Sol","GPT-6.3-Astra"]:
            require(label in body,"Missing measured figure or model on "+prefix+BASE+" "+label)
        tool=(root/prefix/TOOL/"index.html").read_text()
        require("test.js" in tool and 'id="result-pane" hidden' in tool,"Missing local check or unhidden answers")
        require(not re.search(r"googletagmanager|google-analytics|site-analytics|plausible\.io",tool,re.I),"Unexpected tracking reference")
    guide=text((root/GUIDE).read_text())
    require(f"produced {warn} clear warnings in 144" in guide and f"instruction produced {steps}" in guide,"Guide mismatch")
    with zipfile.ZipFile(site/"rebuild.zip") as z:
        manifest=json.loads(z.read("manifest.json"))
        for fn in ("results.json","breakdown.csv"):
            require(sha((site/fn).read_bytes())==manifest[fn],"Rebuild differs for "+fn)
    if lock:
        manifest=json.loads((root/"scripts/fixtures/document-decisions.json").read_text())
        for path,digest in manifest.items():
            target=root/path
            require(target.is_file() and not target.is_symlink() and sha(target.read_bytes())==digest,"Checked document or numbers changed in "+path)
if __name__=="__main__":
    check(ROOT)
    print("PASS document study, guide, bilingual checker and release hashes")
