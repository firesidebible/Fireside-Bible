#!/bin/bash
# prep every book in a list with no notes (4 at a time)
cd /home/claude/print
python3 -c "import json,sys;print('\n'.join(json.load(open(sys.argv[1]))))" "$1" | xargs -P4 -I{} python3 prep.py "{}" 0 0 >/dev/null
