#!/bin/bash
# runall.sh VARIANT : build every Vol. 1 book (env HSFX, LEAD pass through), copy the PDFs to vol/VARIANT
V="$1"; cd /home/claude/print/vol
for w in 0 1 2 3; do ( awk -F'\t' -v w=$w '$2==w{print $1}' jobs.txt | while read -r B; do ./one.sh "$B" $w; done > log/worker$w.txt 2>&1 ) & done; wait
grep -h FAIL log/worker*.txt; mkdir -p "$V"
python3 - "$V" <<'PY'
import json,sys,shutil
from pypdf import PdfReader
V=sys.argv[1]; t=0
for b in json.load(open('books.json')):
    shutil.copy(f'/home/claude/print/{b}_test.pdf',f'{V}/{b}_test.pdf'); t+=len(PdfReader(f'{V}/{b}_test.pdf').pages)
print(V,'pages',t)
PY
