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

def bounds(x):
    d=x.strip('%')
    delta=0.5*10**(-len(d.partition('.')[2]))
    scale=100 if '%' in x else 1
    return (float(d)-delta)/scale,(float(d)+delta)/scale

def norm(r,h,s):
    assert h>r
    return (s-r)/(h-r)

PAGE=8
doc=pymupdf.open(stream=get("https://arxiv.org/pdf/2111.00210v2", "057c3466e3aabec6d9a7dc6ac597b43caf546d73ea50241263f7113fdc416a69",1),filetype="pdf")
raw=rows(doc[PAGE-1])

appendix=rows(doc[20])
assert all(a[0].replace("Cmd","Command")==b[0].replace("Battle Zone","BattleZone") for a,b in zip(raw,appendix))
print("main vs appendix mean differences:",[(a[0],a[-1],b[-2]) for a,b in zip(raw,appendix) if float(a[-1])!=float(b[-2])])
for name in ['Alien','Qbert']:
    t=next(r for r in appendix if r[0]==name)
    samples=list(map(float,t[1:4]))
    print(name,samples,"mean, population std:",round(mean(samples),5),round(pstdev(samples),5))
for variant in ['main','replace_Qbert_by_appendix_mean','appendix_three_seeds']:
    hns=[]
    for r,t in zip(raw,appendix):
        s=float(r[-1])
        if variant=='replace_Qbert_by_appendix_mean' and r[0]=='Qbert':
            s=float(t[-2])
        if variant=='appendix_three_seeds':
            s=mean(map(float,t[1:4]))
        hns.append(norm(float(r[1]),float(r[2]),s))
    print(variant,round(mean(hns),6),round(median(hns),6))
