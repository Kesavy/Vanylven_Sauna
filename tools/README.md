# Page generators

The header, menu and footer are shared by every page and live in `shared.py`.
The payment, gift card, Find us and privacy pages are generated, in English and Nynorsk, from `build_pay.py`, `build_gift.py`, `build_find.py` and `build_privacy.py`.

Run from the repository root:

```
python tools/apply_shell.py .
python tools/build_pay.py .
python tools/build_gift.py .
python tools/build_find.py .
python tools/build_privacy.py .
```

- Change the menu, header or footer: edit `shared.py`, then run all five.
- Change payment or gift card text: edit the `en` / `nn` dictionaries in the build script, then run it.
- Do not edit `pay/`, `gift/`, `find/`, `privacy/` or their `nn/` copies by hand; the next build overwrites them.
- The home pages (`index.html`, `nn/index.html`) are edited by hand, except the header, the footer and the `<!-- seo -->` block in the head.
- SEO tags and the structured data (address, opening hours, prices) come from `seo()` and `place()` in `shared.py`. If hours or prices change on the page, change them there too.
- The public address is `SITE` in `shared.py` (https://www.vanylvensauna.no/). If it ever changes, change it there, run all three, then replace the old address in `sitemap.xml`, `robots.txt` and `v2/`.
- New or changed photo on the home page: put the original in `img/`, add it to `build_images.py` and run it (needs Pillow). Give a replaced photo a new name, because browsers keep photos for a month.
- New icon: use it in the page, run `build_icons.py` (needs fonttools and brotli), run all the generators, and put the new `icons.css?v=` value into both home pages.
