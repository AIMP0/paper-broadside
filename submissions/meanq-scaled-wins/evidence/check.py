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

PAGE=10
doc=pymupdf.open(stream=get("https://arxiv.org/pdf/2611.19733v1", "d99820020467deee0fcb56540ff58a105b90de3de1154cf47aa9fb75f3c9cd46",1),filetype="pdf")
raw=rows(doc[PAGE-1])

assert any("19/26" in s for s in pdf_lines(doc[4]))
print("section 5.2, reported wins vs Scaled BBF: 19/26")
for j,label in [(-3,"BBF"),(-2,"Scaled BBF")]:
    gaps=[(r[0],float(r[-1])-float(r[j])) for r in raw]
    print(label,"wins, ties, losses:",*[sum(1 for _,g in gaps if (g>0)-(g<0)==k) for k in (1,0,-1)])
    print("non-wins:",[(game,round(v,2)) for game,v in gaps if v<=0])
    print("min absolute difference:",round(min(abs(v) for _,v in gaps),3))
    print("strict wins after normalization:",sum(norm(float(r[1]),float(r[2]),float(r[-1]))>norm(float(r[1]),float(r[2]),float(r[j])) for r in raw))
