# p3f.py FILE : pass-3 items whose Fireside break doesn't share words with the WEB break (likely slips)
import sys,re
STOP=set('the and that this with from they them their your you have will shall into unto there were what when which said says say because for not are his him was who all but out has had then been also upon over before those these its don’t won’t can’t whom any every one made make said’ he she it i we me my our us of to in a an is be on at as by or so no yes now look behold here’s here let come go went says, said,'.split())
def cw(t):
    return {w[:4] for w in re.findall(r"[a-z’']+",t.lower()) if len(w)>2 and w not in STOP}
s=open(sys.argv[1]).read().split('=== PASS 3')[1].strip().split('\n')
for i in range(0,len(s)-1,2):
    m=re.match(r'([\d:]+): (.*)',s[i])
    if not m: continue
    ft,fh=m.group(2).split('‖') if '‖' in m.group(2) else (m.group(2),'')
    w=s[i+1].strip()[3:]; wt,wh=w.split('‖') if '‖' in w else (w,'')
    ft=ft.split('…')[-1]; wt=wt.split('…')[-1]
    a=len(cw(fh)&cw(wh)); b=len(cw(ft)&cw(wt[-60:])); x=len(cw(fh)&cw(wt)); y=len(cw(ft)&cw(wh))
    if (fh.strip() and a==0) or (not fh.strip() and b==0) or x>a or y>b:
        print(m.group(1),'|',m.group(2)[-75:].strip(),'##',w[-95:].strip())
