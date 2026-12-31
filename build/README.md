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

- Colour follows a 60/30/10 split: paper `#faf8f3` for the page, sage surfaces
  for cards and wells, emerald `#0f6b4a` for actions and emphasis only.
- Spacing is the 8-point grid (`--sp-1` 4px through `--sp-10` 96px). Every new
  rule uses those variables; 4px is only for tight pairs inside a component.
- Type is one scale on a 1.25 ratio, fluid from 40px to 64px at display size,
  with Outfit for headings and Inter for text and numbers.
- The hero is 2D: type, colour and a small SVG-free bar chart of the four
  streams, drawn in CSS. No WebGL, nothing that delays first paint.
- `scroll.js` adds the scroll layer: an IntersectionObserver reveal, a slow
  drift on the hero glow, the score field's invalid state, and press feedback.
  Everything is optional; with JavaScript off the page is complete and static,
  and under `prefers-reduced-motion` all of it is switched off.

`apply_design.py` adds the link and the script to the generated pages (it is
idempotent, so run it after any page rebuild), and `optimize.mjs` hashes both
files so they can be cached for good.
