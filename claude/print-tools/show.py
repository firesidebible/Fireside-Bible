import json,sys
B,WF=sys.argv[1],sys.argv[2]
V=json.load(open(f'/home/claude/print/{B}.vt.json'))
W={}
for e in json.load(open(WF)):
    if 'verseNumber' in e and 'value' in e:
        k=f"{e['chapterNumber']}:{e['verseNumber']}"; W[k]=W.get(k,'')+' '+e['value']
for a in sys.argv[3:]:
    c,r=a.split(':'); s,e=map(int,r.split('-'))
    for v in range(s,e+1):
        k=f'{c}:{v}'; print(f'{k} F: {V.get(k)}\n     W: {W.get(k,"").strip()}')
    print('---')
