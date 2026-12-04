import json,re,sys
vt=json.load(open(sys.argv[2]+'.vt.json')); web=json.load(open(sys.argv[1]))
W={}
for x in web:
    if x.get('type','').startswith(('paragraph','line')) and 'value' in x:
        k=f"{x['chapterNumber']}:{x['verseNumber']}"; W[k]=W.get(k,'')+' '+x['value']
STOP=set('the a an and of to in on at for with by from is are be was were it its he she they them him her his their this that these those i you we my your our me us so as but or not no all then there here when which who what into out up over upon also has have had do does did will would shall should can could may might let am like than how why yes look behold if'.split())
def st(t):
    out=set()
    for w in re.findall(r"[a-z]+",t.lower().replace('yahweh','yhwh')):
        if w in STOP or len(w)<3: continue
        for s in ('ing','ed','es','s'):
            if len(w)>4 and w.endswith(s): w=w[:-len(s)];break
        out.add(w[:5])
    return out
ks=list(vt)
for i,k in enumerate(ks):
    lines=vt[k].split(' / ')
    if len(lines)<2: continue
    c=k.split(':')[0]
    for j,ln in enumerate(lines):
        if 0<j<len(lines)-1: continue
        nb=ks[i-1] if j==0 else (ks[i+1] if i+1<len(ks) else None)
        if not nb or nb.split(':')[0]!=c or k not in W or nb not in W: continue
        s=st(ln); own=len(s&st(W[k])); oth=len(s&st(W[nb]))
        if oth-own>=int(sys.argv[3] if len(sys.argv)>3 else 2): print(f'{k} line{j+1} own{own} {nb}:{oth} | {ln}\n   W{k}: {W[k].strip()[:110]}\n   W{nb}: {W[nb].strip()[:110]}')
