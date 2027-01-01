# MedEdfill build

The site is generated from `build/data.json`. Regenerate everything with:

    bash build/run_all.sh

- `assemble.py` merges the ACPUGMEC cut-off tables and the official seat-intake and fee lists into `data.json`
- `gen_data_js.py` writes `data.js` (what the page loads) and sets each college's admission status and page slug
- `build_site.py` copies the previous site and patches `script.js`
- `build_pages.py` writes the 148 pages under `college/`
- `build_index.py` rewrites the metrics, city browse, FAQ, JSON-LD and disclaimer in `index.html`, plus `sitemap.xml`
- `extra.css` and `glass.css` are appended to `style.css`

Sources, all official (ACPUGMEC / medadmgujarat.org):
- Institutewise Last Rank of UG-2026: http://medadmgujarat.ncode.in/web/ug2026/Compiled_Closure_UG_202627.pdf
- Medical Seat Intake_Fees 2025-26 and Dental Seat Intake_Fees 2025-26
- List of Ayurvedic Colleges with Intake & Fees 2026-27
- List of Homoeopathic Colleges with Intake & Fees 2025-26

Fee figures carry the year of their list. The lists do not state an annual or course-total period, so the site claims none.

## Design system

`ds.css` is the visual layer. It loads after `style`, `college`, `liquid` and
`theme` on `index.html` and on all 148 college pages, and it drives the whole
look from one set of tokens, so a colour or spacing change is made in one place.

- Direction: the admission ledger. Warm ruled paper `#f6f3ea`, ink `#1b2420`,
  one deep green stamp `#14653f` for actions, the key figure and the closing-score
  tick. No gradients, no glass, no glows, with one exception he asked for: the
  floating bottom dock is liquid glass - a blurred, saturated paper field with a
  lit rim on the top edge, a shade under the bottom edge and a soft shadow. It is
  the only glass surface in the site, and it only exists below 900px.
- Spacing is a 4px scale (`--s1` 4px through `--s10` 96px); cards 24px padding,
  controls 44px tall, 8px radius, cards 12px.
- Type is IBM Plex Sans for the interface and IBM Plex Mono for figures, meta
  and the closing scores. Headings are weight 500; no uppercase labels.
- The hero is text on the left and the stream chart on the right, drawn in CSS.
- `scroll.js` keeps the score field's invalid state, the sticky header state and
  the "Browse all colleges" toggle. `motion.js` only opens the quick-jump menu.
  Everything is optional; with JavaScript off the page is complete and static.

`apply_design.py` adds the link and the script to the generated pages (it is
idempotent, so run it after any page rebuild), and `optimize.mjs` hashes both
files so they can be cached for good.
