# stamp.py IN.pdf OUT.pdf BOOK : running heads "BOOK 30–31" (chapters on the page) + page numbers, one baseline.
# Chapter markers are the 1-pt white ChapRef paragraphs; the header holds a white "HEADMARK" for position.
import sys,re,subprocess,html,io
from pypdf import PdfReader,PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
IN,OUT,BOOK=sys.argv[1],sys.argv[2],sys.argv[3]
FONT='/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf'
pdfmetrics.registerFont(TTFont('HF',FONT)); face=pdfmetrics.getFont('HF').face
TW=(7-0.875-0.5)*72; SIZE=7.5
x=subprocess.run(['pdftotext','-bbox',IN,'-'],capture_output=True,text=True).stdout
pages=[]
for pm in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',x,re.S):
    W=float(pm.group(1)); words=[]
    for w in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pm.group(3)):
        a,b,c,d=map(float,w.groups()[:4]); words.append((a,b,c,d,html.unescape(w.group(5))))
    pages.append((W,words))
cur=None; info=[]
for W,words in pages:
    mark=[w for w in words if w[4]=='HEADMARK']
    # body = everything below the header (chapter markers at a column top sit at ~45 pt)
    hb=(mark[0][3] if mark else 35)+4
    body=[w for w in words if w[1]>=hb]
    # column split at the middle of the text block (mirrored margins shift it on even pages)
    mid=(mark[0][0]+TW/2) if mark else W/2
    marks=sorted([w for w in body if w[3]-w[1]<2.5 and w[4].isdigit()],key=lambda w:(w[0]>=mid,w[1]))
    text=sorted([w for w in body if not (w[3]-w[1]<2.5)],key=lambda w:(w[0]>=mid,w[1]))
    top=cur
    if marks and text and (marks[0][0]>=mid)==(text[0][0]>=mid) and marks[0][1]<=text[0][1]: top=int(marks[0][4])
    if marks: cur=int(marks[-1][4])
    info.append((mark[0] if mark else None,top,cur))
wtr=PdfWriter(clone_from=IN)
for i,(pg,(mk,top,bot)) in enumerate(zip(wtr.pages,info)):
    n=i+1
    if mk and i>0:
        H=float(pg.mediabox.height); W=float(pg.mediabox.width)
        # baseline: top of the HEADMARK box + the font's ascent (HEADMARK is 7.5 pt)
        base=H-(mk[1]+face.ascent/1000*SIZE)
        left=mk[0]; right=left+TW
        label=BOOK.upper()+' '+(str(top) if top==bot or top is None else f'{top}–{bot}')
        buf=io.BytesIO(); cv=canvas.Canvas(buf,pagesize=(W,H),initialFontName='HF',initialFontSize=SIZE)
        def put(t,xx,align,color,cs=0):
            cv.setFillColorRGB(*[int(color[k:k+2],16)/255 for k in (0,2,4)])
            to=cv.beginText(); to.setFont('HF',SIZE); to.setCharSpace(cs)
            wdt=pdfmetrics.stringWidth(t,'HF',SIZE)+cs*(len(t)-1)
            to.setTextOrigin(xx-wdt if align=='r' else xx,base); to.textOut(t); cv.drawText(to)
        if n%2==0: put(str(n),left,'l','2C1A0E'); put(label,right,'r','5C3A1E',0.8)
        else: put(label,left,'l','5C3A1E',0.8); put(str(n),right,'r','2C1A0E')
        cv.save(); buf.seek(0); pg.merge_page(PdfReader(buf).pages[0])
wtr.write(OUT)
print('pages',len(info),[(i+1,t,b) for i,(m,t,b) in enumerate(info)][20:24])
