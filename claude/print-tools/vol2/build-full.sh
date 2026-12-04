#!/bin/bash
# vol2/build-full.sh [TAG] : Vol. 2 as Pop chose it (Dec 4): all 66 books plus the Apocrypha
# (between the Testaments), no notes, 8.5 on 9.2 pt, Tobit and Matthew on new pages -> vol2/out/TAG-final.pdf (806 pages)
set -e; cd /home/claude/print
vol2/prepall.sh vol2/books_all.json
VOLBOOKS=vol2/books_all.json NEWPAGE=Tobit,Matthew CHA=60 bash vol2/build.sh ${1:-vol2} 17 184
