# fill.py DIR : how full each book's last page is (two columns), and the pages a run-on layout would save
import json,subprocess,re,sys
from pypdf import PdfReader
D=sys.argv[1]; tot=0; save=0
TOP=63; BOT=720-41   # text block top/bottom in pt (MT 900tw=45pt + header; MB 820tw=41pt)
for b in json.load(open('books.json')):
    f=f'{D}/{b}_test.pdf'; n=len(PdfReader(f).pages); tot+=n
    x=subprocess.run(['pdftotext','-bbox','-f',str(n),'-l',str(n),f,'-'],capture_output=True,text=True).stdout
    ws=[tuple(map(float,m.groups())) for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)"',x)]
    ws=[w for w in ws if w[1]>50 and w[3]-w[1]>2.5]
    W=504; mid=W/2
    L=[w[3] for w in ws if w[0]<mid-5]; R=[w[3] for w in ws if w[0]>=mid-5]
    fl=lambda c:(max(c)-TOP)/(BOT-TOP) if c else 0
    used=(fl(L)+fl(R))/2
    save+=1-used
print(D,'pages',tot,'run-on would save about',round(save),'pages')
