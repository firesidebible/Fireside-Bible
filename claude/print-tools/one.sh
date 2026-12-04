#!/bin/bash
# one.sh "BOOK" WORKER : prep, build, patch, convert one book
B="$1"; W="$2"; cd /home/claude/print
export NODE_PATH=/opt/npm-tools/node_modules
python3 prep.py "$B" 0 0 "$B.hand${HSFX}.json" > "vol/log/$B.prep" 2>&1 || { echo "FAIL prep $B"; exit 1; }
node build.js "$B" > "vol/log/$B.build" 2>&1 || { echo "FAIL build $B"; exit 1; }
python3 patch.py "${B}_test.docx" || { echo "FAIL patch $B"; exit 1; }
soffice -env:UserInstallation=file:///tmp/lo$W --headless --convert-to pdf --outdir /home/claude/print "${B}_test.docx" > "vol/log/$B.lo" 2>&1
[ -s "${B}_test.pdf" ] && [ "${B}_test.pdf" -nt "${B}_test.docx" ] && echo "ok $B" || echo "FAIL pdf $B"
