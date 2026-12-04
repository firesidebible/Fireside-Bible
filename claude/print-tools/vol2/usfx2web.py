# usfx2web.py USFX OUTDIR : WEB deuterocanon (open-bibles eng-web.usfx.xml) -> TehShrike-style lists per book
import re,sys,json,html
src=open(sys.argv[1],encoding='utf-8').read()
MAP={'TOB':'Tobit','JDT':'Judith','WIS':'Wisdom','SIR':'Sirach','BAR':'Baruch','LJE':'Baruch','1MA':'1 Maccabees','2MA':'2 Maccabees'}
out={}
for m in re.finditer(r'<book id="([A-Z0-9]+)"(.*?)</book>',src,re.S):
    bid=m.group(1)
    if bid not in MAP: continue
    s=m.group(2)
    s=re.sub(r'<f\b.*?</f>','',s,flags=re.S); s=re.sub(r'<x\b.*?</x>','',s,flags=re.S)
    s=re.sub(r'<(h|toc|id|ide|mt|ms|s|d)\b[^>]*>.*?</\1>','',s,flags=re.S)
    toks=re.split(r'(<c [^>]*/>|<v [^>]*/>|<ve/>)',s)
    ch=None; v=None; L=out.setdefault(MAP[bid],[])
    choff=5 if bid=='LJE' else 0
    for t in toks:
        mc=re.match(r'<c id="(\d+)"',t); mv=re.match(r'<v id="(\d+)',t)
        if mc: ch=int(mc.group(1))+choff if bid!='LJE' else 6; continue
        if mv: v=int(mv.group(1)); continue
        if t=='<ve/>': v=None; continue
        if v is None or ch is None: continue
        txt=html.unescape(re.sub(r'<[^>]+>',' ',t)); txt=re.sub(r'\s+',' ',txt).strip()
        if txt: L.append({'type':'paragraph text','chapterNumber':ch,'verseNumber':v,'value':txt})
for b,L in out.items():
    fn=b.lower().replace(' ','')
    json.dump(L,open(f'{sys.argv[2]}/{fn}.json','w'),ensure_ascii=False)
    print(b,len({(e['chapterNumber'],e['verseNumber']) for e in L}))
