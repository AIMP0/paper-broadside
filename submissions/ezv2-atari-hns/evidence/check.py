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

PAGE=7
doc=pymupdf.open(stream=get("https://arxiv.org/pdf/2403.00564v2", "05479ceac7af182f711e544d77971160ae3dd1e352433440b325e4f70c322981",1),filetype="pdf")
raw=rows(doc[PAGE-1])

print(*[s for s in pdf_lines(doc[PAGE-1]) if re.match(r'^(Normed )?(Mean|Median)',s)],sep='\n')
z=[norm(float(r[1]),float(r[2]),float(r[-1])) for r in raw]
corners=[[norm(*x) for x in product(*map(bounds,[r[1],r[2],r[-1]]))] for r in raw]
print("HNS sum:",round(sum(z),7),"N:",len(z))
for f in (mean,median):
    print(f.__name__,round(f(z),7),"rounding bounds",round(f(map(min,corners)),7),round(f(map(max,corners)),7))
print("middle games:",sorted((v,r[0]) for v,r in zip(z,raw))[12:14])
print("above human:",sum(v>1 for v in z))

print("BBF control:",*[round(f(norm(float(r[1]),float(r[2]),float(r[-2])) for r in raw),6) for f in (mean,median)])
print("score / human only:",*[round(f(float(r[-1])/float(r[2]) for r in raw),6) for f in (mean,median)])
ratio_corners=[[s/h for h,s in product(*map(bounds,[r[2],r[-1]]))] for r in raw]
print("score / human mean rounding range:",*[round(mean(map(f,ratio_corners)),6) for f in (min,max)])
print("fixed human, score varies by 0.05:",*[round(mean((float(r[-1])+d)/float(r[2]) for r in raw),7) for d in (-0.05,0.05)])
print("BBF score / human only:",*[round(f(float(r[-2])/float(r[2]) for r in raw),6) for f in (mean,median)])
