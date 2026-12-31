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

PAGE=24
doc=pymupdf.open(stream=get("https://arxiv.org/pdf/2306.10711v3", "dc151b40eca17f4d0cde23383ebec35901686278469a26fcdb81ccfd912f275d",1),filetype="pdf")
raw=rows(doc[PAGE-1])

# Parse only the pinned constant dictionaries and the six-line score function.
import ast
code=get("https://raw.githubusercontent.com/dojeon-ai/plastic/37360714ee07e23ffe810c71f9783da83d497777/atari/vis/utils.py",
         "be17f8b68286ff6811dda306c8f371558ba956c8735fc3db50fa8d7194557d40",2)
nodes=ast.parse(code).body
target=next(x for x in nodes if isinstance(x,ast.FunctionDef) and x.name=='score_normalization')
assert target.lineno==55 and target.end_lineno==60
scope={}
exec(compile(ast.Module([target],[]),'score_normalization','exec'),scope)
lo,hi=[next(ast.literal_eval(n.value) for n in nodes if isinstance(n,ast.Assign) and n.targets[0].id==key) for key in ('RANDOM_SCORES','HUMAN_SCORES')]
for row in raw:
    g,r,h=row[:3]
    if (float(r),float(h))!=(lo[g],hi[g]):
        print("printed vs code:",g,r,h,"=>",lo[g],hi[g])
for j in range(3,9):
    values={r[0]:float(r[j]) for r in raw}
    official=scope['score_normalization'](values,lo,hi)
    assert all(abs(official[g]-norm(lo[g],hi[g],values[g]))<1e-9 for g in values)
    printed=[norm(float(r[1]),float(r[2]),float(r[j])) for r in raw]
    print("column",j,"printed mean/median",round(mean(printed),6),round(median(printed),6),
          "by name",round(mean(official.values()),6),round(median(official.values()),6))
