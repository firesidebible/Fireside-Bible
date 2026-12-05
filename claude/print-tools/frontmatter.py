# frontmatter.py VOL BODY.pdf OUT.pdf [BOOKS.json]
# Builds the KDP front matter for Vol. 1 or Vol. 2 and puts it ahead of the finished body PDF
# (the output of mkvol2.py). The body keeps its own page numbers (1, 2, 3 ...); the front matter
# is numbered in roman (i, ii ...) and always has an even page count, so page 1 stays on a right-hand page.
# The contents page reads each book's first page from the hidden "BK<n>" title marks in the body.
# Wording that only Pop can supply is set in FM below; bracketed text there is a placeholder.
import sys, re, json, subprocess, io, html
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import Paragraph, Frame
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT

VOL, BODY, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = '/home/user/fireside-bible'
BL = sys.argv[4] if len(sys.argv) > 4 else (f'{REPO}/claude/print-tools/books.json' if VOL == '1' else f'{REPO}/claude/print-tools/vol2/books_all.json')
FD = '/root/.fonts/gelasio-static/'
for n, f in (('G', 'Regular'), ('GB', 'Bold'), ('GI', 'Italic')):
    pdfmetrics.registerFont(TTFont(n, FD + f'Gelasio-{f}.ttf'))
addMapping('G', 0, 0, 'G'); addMapping('G', 1, 0, 'GB'); addMapping('G', 0, 1, 'GI'); addMapping('G', 1, 1, 'GB')

GOLD, BROWN, DARK, BODYC = '9B7B52', '5C3A1E', '2C1A0E', '1A1A1A'
W, H = 7 * inch, 10 * inch
MI, MO, MT, MB = 0.875 * inch, 0.5 * inch, 0.75 * inch, 0.75 * inch
TW = W - MI - MO
rgb = lambda c: tuple(int(c[k:k + 2], 16) / 255 for k in (0, 2, 4))

# ---- wording ---------------------------------------------------------------------------------
FM = {
    '1': {'volume': 'Volume One', 'sub': ['The Old and New Testaments', 'with Notes'],
          'isbn': 'ISBN [to come: Volume One]', 'apocrypha_para': False, 'abbrev': True},
    '2': {'volume': 'Volume Two', 'sub': ['The Old and New Testaments', 'with the Apocrypha'],
          'isbn': 'ISBN [to come: Volume Two]', 'apocrypha_para': True, 'abbrev': False},
}[VOL]
COPYRIGHT = [
    'Copyright © 2026 Christopher Gibson. All rights reserved.',
    '',
    'The Fireside Bible is a paraphrase built on the World English Bible, which is in the public domain.',
    '',
    FM['isbn'],
]
ABBREV = [
    ('KJV', 'King James Version (1611)'),
    ('LXX', 'the Septuagint, the ancient Greek translation of the Old Testament'),
    ('NA28', 'Nestle–Aland, <i>Novum Testamentum Graece</i>, 28th edition'),
    ('P46, P66 …', 'early papyrus copies of the New Testament, by their standard numbers'),
    ('RSV', 'Revised Standard Version'),
    ('WEB', 'World English Bible'),
    ('YHWH', 'the divine name'),
    ('v., vv.', 'verse, verses'),
]
NOTES_HOWTO = ('The notes stand at the foot of the page. A small letter in the text (a, b, c, starting again on each page) '
               'points to its note, which opens with the chapter and verse.')

# ---- book start pages from the body ----------------------------------------------------------
books = json.load(open(BL))
D = json.load(open(f'{REPO}/fsb-content.json'))
TEST = {b['name']: t['name'] for t in D['testaments'] for b in t['books']}
x = subprocess.run(['pdftotext', '-bbox', BODY, '-'], capture_output=True, text=True).stdout
start = {}
for n, pm in enumerate(re.finditer(r'<page width="[\d.]+" height="[\d.]+">(.*?)</page>', x, re.S), 1):
    for w in re.finditer(r'>(BK\d+)</word>', pm.group(1)):
        start.setdefault(books[int(w.group(1)[2:])], n)
miss = [b for b in books if b not in start]
assert not miss, f'no start page for {miss}'

# ---- the note on the translation, from the repo README ---------------------------------------
md = open(f'{REPO}/README.md', encoding='utf-8').read().strip().split('\n')
title = md[0].lstrip('# ').strip()
paras = [p.strip() for p in '\n'.join(md[1:]).split('\n\n') if p.strip()]
if not FM['apocrypha_para']:
    paras = [p for p in paras if not p.startswith('Between the Testaments stands')]
def mdi(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', s)

# ---- drawing helpers -------------------------------------------------------------------------
buf = io.BytesIO(); cv = canvas.Canvas(buf, pagesize=(W, H), initialFontName='G', initialFontSize=10); cv.setTitle('The Fireside Bible')
pageno = [0]
def roman(n):
    out = ''
    for v, s in ((10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += s; n -= v
    return out
def left():  # left edge of the text block on this page (mirrored margins)
    return MI if (pageno[0] + 1) % 2 == 1 else MO
def text(t, y, font='G', size=10, color=DARK, align='c', cs=0):
    cv.setFillColorRGB(*rgb(color)); w = pdfmetrics.stringWidth(t, font, size) + cs * (len(t) - 1)
    x0 = left() + (TW - w) / 2 if align == 'c' else left()
    to = cv.beginText(); to.setFont(font, size); to.setCharSpace(cs); to.setTextOrigin(x0, y); to.textOut(t); to.setCharSpace(0); cv.drawText(to)  # reset Tc, which persists
def rule(y, w=1.2 * inch, color=GOLD, lw=0.75):
    cv.setStrokeColorRGB(*rgb(color)); cv.setLineWidth(lw); cx = left() + TW / 2; cv.line(cx - w / 2, y, cx + w / 2, y)
def endpage(number=True):
    pageno[0] += 1
    if number:
        n = roman(pageno[0]); cv.setFillColorRGB(*rgb(DARK)); cv.setFont('G', 7.5)
        cx = (MI if pageno[0] % 2 == 1 else MO) + TW / 2
        cv.drawCentredString(cx, MB - 22, n)
    cv.showPage()
def heading(t, y):
    text(t.upper(), y, 'GB', 13, DARK, cs=1.2); rule(y - 12)
def flow(ps, y_top, y_bot=None):
    """Lay out paragraphs in the text block from y_top down; returns what did not fit."""
    fr = Frame(left(), y_bot if y_bot is not None else MB, TW, y_top - (y_bot if y_bot is not None else MB), 0, 0, 0, 0, showBoundary=0)
    rest = list(ps); fr.addFromList(rest, cv); return rest

# ---- i: half title ---------------------------------------------------------------------------
text('THE FIRESIDE BIBLE', H - 3.2 * inch, 'GB', 15, DARK, cs=2)
endpage(False)
endpage(False)  # ii: blank
# ---- iii: title page -------------------------------------------------------------------------
y = H - 2.6 * inch
text('THE', y + 34, 'G', 13, BROWN, cs=3)
text('FIRESIDE BIBLE', y, 'GB', 28, DARK, cs=2.5)
rule(y - 22, 1.6 * inch)
text(FM['volume'], y - 56, 'GI', 15, BROWN)
for i, s in enumerate(FM['sub']):
    text(s, y - 100 - i * 20, 'G', 12, DARK)
endpage(False)
# ---- iv: copyright ---------------------------------------------------------------------------
cst = ParagraphStyle('c', fontName='G', fontSize=8, leading=11, textColor='#' + BODYC, alignment=TA_LEFT)
cps = [Paragraph('<i>The Fireside Bible</i>, ' + FM['volume'] + ': ' + ' '.join(FM['sub']), cst), Paragraph('&nbsp;', cst)]
cps += [Paragraph(mdi(l) if l else '&nbsp;', cst) for l in COPYRIGHT]
hgt = sum(p.wrap(TW, H)[1] for p in cps)
flow(cps, MB + hgt + 4, MB)
endpage(False)
# ---- contents --------------------------------------------------------------------------------
heading('Contents', H - MT - 14)
groups = []
for b in books:
    t = TEST[b]
    if not groups or groups[-1][0] != t: groups.append((t, []))
    groups[-1][1].append(b)
cols = [groups[:1], groups[1:]] if len(groups) > 1 else [groups]
colw = (TW - 18) / 2; LEAD = 11.6; SZ = 8.6
for ci, col in enumerate(cols):
    x0 = left() + ci * (colw + 18); yy = H - MT - 52
    for t, bs in col:
        cv.setFillColorRGB(*rgb(BROWN)); cv.setFont('GB', 7.5)
        to = cv.beginText(); to.setFont('GB', 7.5); to.setCharSpace(0.8); to.setTextOrigin(x0, yy); to.textOut(t.upper()); to.setCharSpace(0); cv.drawText(to)
        yy -= LEAD * 1.4
        for b in bs:
            cv.setFillColorRGB(*rgb(BODYC)); cv.setFont('G', SZ); cv.drawString(x0, yy, b)
            pn = str(start[b]); cv.setFillColorRGB(*rgb(DARK)); cv.drawRightString(x0 + colw, yy, pn)
            # dot leader
            a = x0 + pdfmetrics.stringWidth(b, 'G', SZ) + 4; z = x0 + colw - pdfmetrics.stringWidth(pn, 'G', SZ) - 4
            cv.setFillColorRGB(*rgb(GOLD)); d = a + (4 - a % 4)
            while d < z: cv.circle(d, yy + 1.6, 0.35, stroke=0, fill=1); d += 4
            yy -= LEAD
        yy -= LEAD * 0.9
    assert yy > MB, 'contents column overflows'
endpage()
if pageno[0] % 2 == 1: endpage(False)  # keep the note on a right-hand page
# ---- a note on this translation --------------------------------------------------------------
pst = ParagraphStyle('p', fontName='G', fontSize=9.5, leading=13.4, textColor='#' + BODYC, alignment=TA_JUSTIFY, firstLineIndent=14)
pfirst = ParagraphStyle('pf', parent=pst, firstLineIndent=0)
ps = [Paragraph(mdi(p), pfirst if i == 0 else pst) for i, p in enumerate(paras)]
for p in ps: p.spaceAfter = 0
heading(title, H - MT - 14)
rest = flow(ps, H - MT - 40)
while rest:
    endpage(); rest = flow(rest, H - MT)
endpage()
# ---- abbreviations and how the notes work (Vol. 1) -------------------------------------------
if FM['abbrev']:
    if pageno[0] % 2 == 1: endpage(False)
    heading('About the Notes', H - MT - 14)
    ast = ParagraphStyle('a', fontName='G', fontSize=9.5, leading=13.4, textColor='#' + BODYC, alignment=TA_JUSTIFY)
    items = [Paragraph(NOTES_HOWTO, ast), Paragraph('&nbsp;', ast),
             Paragraph(f'<font color="#{BROWN}"><b>ABBREVIATIONS</b></font>', ParagraphStyle('ah', parent=ast, fontSize=7.5))]
    flow(items, H - MT - 40)
    # aligned two-part rows, drawn by hand so the meanings line up
    yy = H - MT - 40 - sum(p.wrap(TW, H)[1] for p in items) - 12
    for k, v in ABBREV:
        cv.setFillColorRGB(*rgb(DARK)); cv.setFont('GB', 8.6); cv.drawString(left(), yy, k)
        p = Paragraph(v, ParagraphStyle('v', fontName='G', fontSize=8.6, leading=11.6, textColor='#' + BODYC))
        _, ph = p.wrap(TW - 72, H); p.drawOn(cv, left() + 72, yy - ph + 8.6); yy -= max(ph, 11.6) + 3
    endpage()
if pageno[0] % 2 == 1: endpage(False)  # page 1 of the Bible must fall on a right-hand page
cv.save(); buf.seek(0)

# ---- join ------------------------------------------------------------------------------------
wtr = PdfWriter()
for pg in PdfReader(buf).pages: wtr.add_page(pg)
nfm = len(wtr.pages)
body = PdfReader(BODY)
for pg in body.pages: wtr.add_page(pg)
try:
    from pypdf.constants import PageLabelStyle
    wtr.set_page_label(0, nfm - 1, style=PageLabelStyle.LOWERCASE_ROMAN)
    wtr.set_page_label(nfm, len(wtr.pages) - 1, style=PageLabelStyle.DECIMAL, start=1)
except Exception as e:
    print('page labels skipped:', e)
wtr.add_metadata({'/Title': f'The Fireside Bible, {FM["volume"]}'})
wtr.write(OUT)
print(f'Vol. {VOL}: front matter {nfm} pages + body {len(body.pages)} = {len(wtr.pages)} pages ({828 - len(wtr.pages)} under 828)')
