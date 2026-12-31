# College images

One image per college page: the logo the college publishes on its own official
website. Nothing here is stock photography, a generic campus picture, another
college's mark, or AI-generated. Where no logo could be verified, the college
page shows a neutral monogram tile instead and no file exists here.

Each file is named after the college's page slug, so `assets/colleges/<slug>.png`
belongs to `college/<slug>.html`.

Every tile is a 900x360 canvas built by `build/images/build_assets.py` from the
source image recorded in `build/images/sources.json`. That record gives, for each
college, the official site and the exact image URL the logo came from, so a
college that wants its mark taken down can be traced and removed in one step:
delete the PNG, drop its row from `sources.json`, and re-run the page patch.

The marks remain the property of their colleges and are used here only to
identify the institution.
