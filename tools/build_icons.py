"""Cut the Phosphor icon fonts down to the icons the site uses. Needs fonttools and brotli. Run after adding an icon:
    python tools/build_icons.py .
then rebuild the pages. Reads vendor/phosphor/*.css and *.woff2, writes icons.css, icons-regular.woff2, icons-light.woff2.
"""
import glob
import hashlib
import os
import re
import sys
from fontTools import subset

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
V = os.path.join(ROOT, 'vendor', 'phosphor')
text = ''
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) + glob.glob(os.path.join(ROOT, 'tools', '*.py')):
    if os.sep + 'v2' + os.sep not in f and '_source' not in f and 'build_demo' not in f:
        text += open(f, encoding='utf-8').read()
# The weather line picks its icon in script (shared.py, icon())
WEATHER = ['cloud-lightning', 'cloud-snow', 'cloud-rain', 'cloud-fog', 'cloud', 'cloud-moon', 'cloud-sun', 'moon', 'sun']
out = '/* Phosphor Icons 2.1.1, MIT licence, phosphoricons.com. Only the icons this site uses: see tools/build_icons.py */\n'
for cls, font, css, name, extra in (('ph', 'Phosphor', 'regular', 'icons-regular', WEATHER), ('ph-light', 'Phosphor-Light', 'light', 'icons-light', [])):
    codes = dict(re.findall(r'\.%s\.ph-([a-z0-9-]+):before \{\s*content: "\\([0-9a-f]+)"' % cls, open(os.path.join(V, css + '.css'), encoding='utf-8').read()))
    used = sorted(set(re.findall(r'\b%s ph-([a-z](?:[a-z0-9-]*[a-z0-9])?)(?![a-z0-9-])' % cls, text)) | set(extra))
    missing = [u for u in used if u not in codes]
    assert not missing, f'Unknown icons: {missing}'
    dest = os.path.join(V, name + '.woff2')
    subset.main([os.path.join(V, font + '.woff2'), '--unicodes=' + ','.join(codes[u] for u in used), '--layout-features=', '--flavor=woff2', '--output-file=' + dest])
    v = hashlib.sha1(open(dest, 'rb').read()).hexdigest()[:8]
    out += f'''@font-face {{ font-family: "{font}"; src: url("./{name}.woff2?v={v}") format("woff2"); font-weight: normal; font-style: normal; font-display: block; }}
.{cls} {{ font-family: "{font}" !important; speak: never; font-style: normal; font-weight: normal; font-variant: normal; text-transform: none; line-height: 1; letter-spacing: 0; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }}
''' + ''.join(f'.{cls}.ph-{u}:before {{ content: "\\{codes[u]}"; }}\n' for u in used)
    print(cls, len(used), 'icons', os.path.getsize(dest), 'bytes')
open(os.path.join(V, 'icons.css'), 'w', encoding='utf-8', newline='\n').write(out)
