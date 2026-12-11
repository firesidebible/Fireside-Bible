# Chronological order (Dec 11, 2026)

Our own chronological reading order for the Fireside Bible, built on the general plan of a chronological Bible (events in the order they happened, psalms and prophets placed with their history, the Gospels woven into one account, Paul's letters placed where Acts shows him writing them). Only the Fireside text is used; there is no connecting narration.

Pop's choices: our own order (Dec 11), the Gospels woven by section with every verse kept, the Apocrypha left out (66 books only), and the print book with no notes in one volume set like Vol. 2.

- `order-ot.txt`, `order-nt.txt`: the order. `## Part` starts a part; each line is `Book ch`, `Book ch-ch` or `Book ch:v-ch:v`, with an optional ` | reason` that is not printed.
- `build_order.py`: checks the order against `fsb-content.json` (every verse once, no book missed, every passage starting at a section heading and ending where a section ends) and writes `fsb-chrono.json` at the repo root, which the web reader's Chronological mode reads:

      python3 claude/chrono/build_order.py claude/chrono/order-ot.txt claude/chrono/order-nt.txt

Rerun it after any change to the order or to the section headings in `fsb-content.json`.
