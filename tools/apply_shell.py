# Writes the shared header, menu, footer and SEO tags from shared.py into the two home pages.
# The pay and gift pages get theirs when build_pay.py / build_gift.py run.
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shared, faq

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'

for path, lang, img, lang_href in [('index.html', 'nn', 'img/', 'en/'), ('en/index.html', 'en', '../img/', '../')]:
    p = os.path.join(ROOT, path)
    s = open(p, encoding='utf-8').read()
    header, footer = shared.parts(lang, '', img, lang_href)
    s, n1 = re.subn(r'<header class="nav" id="nav">.*?(?=\n\n<main)', lambda m: header, s, count=1, flags=re.S)
    s, n2 = re.subn(r'<footer>.*?</footer>', lambda m: footer, s, count=1, flags=re.S)
    title = re.search(r'<title>(.*?)</title>', s).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    block = '\n'.join(['<!-- seo -->', shared.seo('', lang, title, desc, 'img/deck-fjord.jpg'), shared.place(lang, desc), '<!-- /seo -->'])
    s, n3 = re.subn(r'<!-- seo -->.*?<!-- /seo -->', lambda m: block, s, count=1, flags=re.S)
    wx = '\n'.join(['<!-- weather -->', shared.weather(lang), '<!-- /weather -->'])
    s, n4 = re.subn(r'<!-- weather -->.*?<!-- /weather -->', lambda m: wx, s, count=1, flags=re.S)
    mc = '\n'.join(['<!-- mailcopy -->', '<style>' + shared.MAIL_CSS + '</style>', '<script>' + shared.MAIL_JS + '</script>', '<!-- /mailcopy -->'])
    s, n5 = re.subn(r'<!-- mailcopy -->.*?<!-- /mailcopy -->', lambda m: mc, s, count=1, flags=re.S)
    root = ''
    fq = '\n'.join(['<!-- faq -->', '<style>' + faq.CSS + '</style>', faq.section(lang, root), faq.data(lang), '<!-- /faq -->'])
    s, n6 = re.subn(r'<!-- faq -->.*?<!-- /faq -->', lambda m: fq, s, count=1, flags=re.S)
    um = '\n'.join(x for x in ['<!-- umami -->', shared.umami(), '<!-- /umami -->'] if x)
    s, n7 = re.subn(r'<!-- umami -->.*?<!-- /umami -->', lambda m: um, s, count=1, flags=re.S)
    tr = '\n'.join(['<!-- track -->', '<script>' + shared.TRACK_JS + '</script>', '<!-- /track -->'])
    s, n8 = re.subn(r'<!-- track -->.*?<!-- /track -->', lambda m: tr, s, count=1, flags=re.S)
    assert (n1, n2, n3, n4, n5, n6, n7, n8) == (1, 1, 1, 1, 1, 1, 1, 1), (path, n1, n2, n3, n4, n5, n6, n7, n8)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)
    print('updated', path)
