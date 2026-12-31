"""Wire the design system into the generated HTML.

The pages are produced by build_site.py / build_pages.py / build_index.py from
the source site in /workspace/mededfill, which does not carry the design-system
link. This step adds it (plus the scroll layer) to index.html and every college
page, and it is idempotent: run it as often as you like.

    python3 apply_design.py

Optimize.mjs runs after this and swaps the plain file names for content-hashed
ones, so the pages end up pointing at ds.<hash>.css and scroll.<hash>.js.
"""
import os
import re

SITE = '/workspace/site'
HEAD_SCRIPT = '<script>document.documentElement.className+=" js";</script>'

LINK = '<link rel="stylesheet" href="%sds.css">'
SCROLL = '<script src="%sscroll.js" defer></script>'
MOTION_RE = re.compile(r'<script src="([^"]*motion[^"]*\.js)" defer></script>')


def patch(path, prefix):
    with open(path, encoding='utf-8') as fh:
        html = fh.read()
    if 'ds.css' in html:
        return False

    # after the theme stylesheet, so the design system wins the cascade
    theme = re.search(r'<link rel="stylesheet" href="%stheme[^"]*\.css">' % re.escape(prefix), html)
    if theme:
        html = html[:theme.end()] + LINK % prefix + html[theme.end():]
    else:
        html = html.replace('</head>', LINK % prefix + '</head>', 1)

    # the class is what lets CSS hide reveal targets before the observer runs
    html = html.replace('</head>', HEAD_SCRIPT + '</head>', 1)

    # the scroll layer loads after the existing motion layer
    motion = MOTION_RE.search(html)
    if motion:
        html = html[:motion.end()] + SCROLL % prefix + html[motion.end():]
    else:
        html = html.replace('</body>', SCROLL % prefix + '</body>', 1)

    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(html)
    return True


def main():
    changed = 0
    index = os.path.join(SITE, 'index.html')
    if os.path.exists(index) and patch(index, ''):
        changed += 1
    college = os.path.join(SITE, 'college')
    for name in sorted(os.listdir(college)):
        if name.endswith('.html') and patch(os.path.join(college, name), '../'):
            changed += 1
    print('design system wired into %d pages' % changed)


if __name__ == '__main__':
    main()
