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
