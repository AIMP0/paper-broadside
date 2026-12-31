"""Pass a local PDF or download the pinned arXiv version via curl. Requires pymupdf."""
from pathlib import Path
from statistics import mean,median,pstdev
from itertools import product
import hashlib, subprocess, re, sys
import pymupdf

def get(url,sha,index):
    b=Path(sys.argv[index]).read_bytes() if len(sys.argv)>index else subprocess.check_output(['curl','-fsSL','--retry','2',url])
    if hashlib.sha256(b).hexdigest()!=sha:
        raise ValueError('Source mismatch: '+url)
    return b

def pdf_lines(page):
    ylines=[]
    for x,y,end,y2,w,*_ in sorted(page.get_text("words"),key=lambda a:(a[1],a[0])):
        mid=(y+y2)/2
        if ylines and abs(mid-ylines[-1][0])<2.6:
            ylines[-1][1].append((x,w))
        else:
            ylines.append([mid,[(x,w)]])
    return [' '.join(w for _,w in sorted(a)) for _,a in ylines]

def rows(page):
    lines=pdf_lines(page)
    j=next(j for j,s in enumerate(lines) if s.lower().startswith('alien '))
    data=[]
    for line in lines[j:j+26]:
        s=re.sub(r'\([^)]*\)','',line.replace('−','-').replace('–','-').replace(',','')).strip()
        pos=re.search(r'(?<![\w.])-?[0-9]',s)
        data.append([s[:pos.start()].strip(),*s[pos.start():].split()])
    assert len(set(x[0].lower() for x in data))==26
    assert len(set(map(len,data)))==1
    assert re.sub(r'\W','',data[-1][0].lower())=='upndown'
    return data

PAGE=8
doc=pymupdf.open(stream=get("https://arxiv.org/pdf/2004.04136v4", "30600b6955c79d3912e5fc41c2828cfedac5f6feac12865469c9bf7dd6e4930a",1),filetype="pdf")
raw=rows(doc[PAGE-1])

assert any("19 out" in s for s in pdf_lines(doc[7]))
print("table 2, reported wins vs Eff. Rainbow: 19/26")
summary=pdf_lines(doc[18])
means={}
def key(game):
    n=re.sub(r'[^a-z]','',game.lower())
    return {'pacman':'mspacman','choppercomm':'choppercommand'}.get(n,n)
for prefix in ('Pacman ','UpNDown '):
    j=next(j for j,s in enumerate(summary) if s.startswith(prefix))
    block=[list(map(float,s.split())) for s in summary[j+1:j+21]]
    assert all(len(row)==13 for row in block)
    for name,column in zip(summary[j].split(),zip(*block)):
        means[key(name)]=mean(column)
assert len(means)==26
gaps=[(r[0],float(r[-1])-float(r[-2])) for r in raw]
print("table wins:",sum(v>0 for _,v in gaps),"non-wins:",[(g,round(v,2)) for g,v in gaps if v<=0])
print("smallest absolute gap:",min(abs(v) for _,v in gaps))
print("appendix wins:",sum(means[key(r[0])]>float(r[-2]) for r in raw))
print("max mean discrepancy:",round(max(abs(means[key(r[0])]-float(r[-1])) for r in raw),5))
print("wins against all four methods:",sum(float(r[-1])>max(map(float,r[3:-1])) for r in raw))
print("above human:",[r[0] for r in raw if float(r[-1])>float(r[1])])
