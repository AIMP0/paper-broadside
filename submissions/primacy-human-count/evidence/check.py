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

PAGE=20
doc=pymupdf.open(stream=get("https://arxiv.org/pdf/2205.07802v1", "48c07912b3adc648ae9979718aea24e58c78191a3b1d144bb5a3d6b2bc6c7d44",1),filetype="pdf")
raw=rows(doc[PAGE-1])

print(next(s for s in pdf_lines(doc[19]) if '#Games > 0' in s))
print("games:",len(raw),"positive raw human scores:",sum(float(r[2])>0 for r in raw))
print("positive HNS by column:",[sum(float(r[j])>float(r[1]) for r in raw) for j in range(1,7)])
print("H > R for all games:",all(float(r[2])>float(r[1]) for r in raw))
print("SPR+resets > Human:",sum(float(r[-1])>float(r[2]) for r in raw))
print("mean HNS, SPR+resets:",round(mean((float(r[-1])-float(r[1]))/(float(r[2])-float(r[1])) for r in raw),6))
