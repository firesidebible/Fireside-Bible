# Print tools (copied from the work folder, Dec 4)

Working copies of the scripts behind the Vol. 1 test PDF. They expect the work folder at `/home/claude/print/` (the `vol/` scripts in `/home/claude/print/vol/`), the repo at `/home/user/fireside-bible` (mkvol.py) or `/home/claude/fireside-bible` (the older scripts; one is a symlink to the other), `NODE_PATH=/opt/npm-tools/node_modules`, and static Gelasio in `/root/.fonts/gelasio-static/`.

- `prep.py`, `build.js`, `patch.py`: one book to a test DOCX. `prep.py` now prints each note's own ref from the hand list (e.g. "16:9,11"). `build.js` sets `*…*` in italics (Selah and the psalm and Habakkuk music notes) and takes `SZ`, `LEAD`, `MT`, `MB` from the environment (half-points and twips) for page-count tests.
- `mkhand.py`: writes every book's `BOOK.hand.json` from `claude/print-notes-*.json` (66 books, 1,804 notes) and `books.json` (canonical order).
- `one.sh BOOK WORKER`: prep, build, patch, convert one book. `runall.sh VARIANT`: all books on four workers (`jobs.txt`), PDFs copied to `vol/VARIANT/`.
- `mkvol.py SRCDIR OUT.pdf`: joins the book PDFs into one volume with running heads and continuous page numbers; it replaces `stamp.py` for the volume. A book that lands on a left-hand page is shifted sideways so the mirrored margins stay right.
- `fill.py`: estimates the pages saved by running books on instead of starting each on a new page.
- `vtext.py`, `show.py`, `bcheck.py`, `bcheck23.py`, `p3f.py`, `movemk.py`: the verse-marker sweep (see `claude/print-edition-next.md`). `moves/` holds the Dec 4 moves for Genesis, Exodus, Leviticus, Numbers and Matthew.
- `fv.py`, `lcheck.py`, `stamp.py`: as in `claude/print-edition-next.md`.
