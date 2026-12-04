#!/bin/bash
# vol2/build.sh TAG SZ LEAD : whole Vol. 2 run-on, no notes -> vol2/out/TAG.pdf
set -e; cd /home/claude/print; export NODE_PATH=/opt/npm-tools/node_modules
TAG=$1; mkdir -p vol2/out
VOLBOOKS=${VOLBOOKS:-vol2/books.json} SZ=$2 LEAD=$3 MT=${MT:-800} MB=${MB:-720} node build.js VOL
python3 patch.py VOL_test.docx
cp VOL_test.docx vol2/out/$TAG.docx
soffice -env:UserInstallation=file:///tmp/lo_$TAG --headless --convert-to pdf --outdir vol2/out vol2/out/$TAG.docx >/dev/null 2>&1
python3 mkvol2.py vol2/out/$TAG.pdf vol2/out/$TAG-final.pdf ${VOLBOOKS:-vol2/books.json}
