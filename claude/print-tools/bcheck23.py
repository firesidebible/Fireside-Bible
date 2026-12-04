import json,re,sys
WEBF,BOOK=sys.argv[1],sys.argv[2]
V=json.load(open(f'/home/claude/print/{BOOK}.vt.json'))
W={}
for e in json.load(open(WEBF)):
    if 'verseNumber' in e and 'value' in e:
        k=f"{e['chapterNumber']}:{e['verseNumber']}"; W[k]=W.get(k,'')+' '+e['value']
ks=list(V)
r={k:len(V[k].replace(' / ',' ').split())/max(1,len(W.get(k,'').split())) for k in V}
print('=== PASS 2')
for a,b in zip(ks,ks[1:]):
    if a.split(':')[0]!=b.split(':')[0]: continue
    if ((r[a]<0.85 and r[b]>1.15) or (r[a]>1.15 and r[b]<0.85)) and abs(r[a]-r[b])>0.45:
        print(f'{a} {r[a]:.2f} | {b} {r[b]:.2f}\n  F{a} …{V[a][-80:]}\n  F{b} {V[b][:80]}\n  W{b} {W[b].strip()[:80]}')
print('=== LEAD-INS')
for k,t in V.items():
    if t.rstrip().endswith(':') and not W.get(k,'').rstrip().endswith((':',',')): print(k,'…'+t[-60:],'| W:',W.get(k,'').strip()[-50:])
print('=== PASS 3')
for a,b in zip(ks,ks[1:]):
    if a.split(':')[0]!=b.split(':')[0]: continue
    ta=V[a].replace(' / ',' | '); tb=V[b].replace(' / ',' | ')
    pa=re.split(r'(?<=[.!?”’|])\s+',ta); pb=re.split(r'(?<=[.!?”’|])\s+',tb)
    tail=pa[-1] if len(pa)>1 else ''; head=pb[0] if len(pb)>1 else ''
    if (tail and len(tail.split())<=7) or (head and len(head.split())<=7):
        wa=W[a].split(); wb=W[b].split()
        print(f'{b}: …{tail if tail and len(tail.split())<=7 else ""} ‖ {head if head and len(head.split())<=7 else ""}\n    W: …{" ".join(wa[-7:])} ‖ {" ".join(wb[:9])}')
