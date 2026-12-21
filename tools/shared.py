# One header, menu and footer for every page. The home page is the source of truth;
# subpages get the same markup with paths adjusted, and the header starts in its "solid" state.

import hashlib
import os

CALENDLY = 'https://calendly.com/vanylvensauna/sauna'
# Gift card orders go to this service (separate Vercel project, see the vanylven_vouchers folder)
SHARE_IMAGE = 'https://www.vanylvensauna.no/share/'  # rewritten to the gift card service's /api/og (vercel.json)
VOUCHER_API = 'https://vanylven-vouchers.vercel.app/api/order'

# Public address of the site. Change this one line when the site moves to its own domain,
# then rerun all generators and update sitemap.xml and robots.txt.
SITE = 'https://www.vanylvensauna.no/'

TEXT = {
  'en': dict(book='Book a session', skip='Skip to content', open='Open menu', close='Close menu', menu='Menu', main='Main', contact='Contact and social',
             email='Email', lang_name='Norsk', lang_code='nn', privacy='Privacy', credit='Vanylven Sauna is built by Stad Kystbygg and run by volunteers from Vanylven.', design='Website design and coding by',
             links=[('ritual', 'The ritual', '#ritual'), ('plan', 'Prices and booking', '#plan'), ('pay', 'How to pay', 'pay/'),
                    ('gift', 'Gift cards', 'gift/'), ('rules', 'Before you come', '#rules'), ('find', 'Find us', 'find/')]),
  'nn': dict(book='Book ei økt', skip='Hopp til innhaldet', open='Opne meny', close='Lukk meny', menu='Meny', main='Hovudmeny', contact='Kontakt og sosiale medium',
             email='E-post', lang_name='English', lang_code='en', privacy='Personvern', credit='Vanylven Sauna er bygd av Stad Kystbygg og drifta av frivillige frå Vanylven.', design='Design og koding av nettsida:',
             links=[('ritual', 'Ritualet', '#ritual'), ('plan', 'Prisar og booking', '#plan'), ('pay', 'Slik betaler du', 'pay/'),
                    ('gift', 'Gåvekort', 'gift/'), ('rules', 'Før du kjem', '#rules'), ('find', 'Finn oss', 'find/')]),
}


def seo(page, lang, title, desc, image):
    """Canonical, language alternates and share tags for one page.
    page: path below the language root ('' for home, 'gift/', 'pay/'). image: path below the site root."""
    en, nn = SITE + 'en/' + page, SITE + page
    # Live share picture (photo, page summary, weather in Fiskå), drawn by the gift card service
    share = SHARE_IMAGE + f"{lang}/{(page.strip('/') or 'home')}.jpg?v=2"
    url = en if lang == 'en' else nn
    locale = 'en_GB' if lang == 'en' else 'nn_NO'
    return f'''<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{en}">
<link rel="alternate" hreflang="nn" href="{nn}">
<link rel="alternate" hreflang="nb" href="{nn}">
<link rel="alternate" hreflang="no" href="{nn}">
<link rel="alternate" hreflang="x-default" href="{en}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Vanylven Sauna">
<meta property="og:locale" content="{locale}">
<meta property="og:locale:alternate" content="{'nn_NO' if lang == 'en' else 'en_GB'}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{share}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{title}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{share}">'''


def place(lang, desc):
    """Structured data for the home pages: what the sauna is, where, when, and what it costs.
    Search engines and AI answers read this instead of guessing from the page design."""
    import json
    url = SITE + 'en/' if lang == 'en' else SITE
    data = {
        '@context': 'https://schema.org',
        '@type': ['LocalBusiness', 'SportsActivityLocation'],
        '@id': SITE + '#sauna',
        'name': 'Vanylven Sauna',
        'url': url,
        'description': desc,
        'inLanguage': 'en' if lang == 'en' else 'nn',
        'image': [SITE + 'img/deck-fjord.jpg', SITE + 'img/interior-bench.jpg', SITE + 'img/exterior-dock.jpg'],
        'logo': SITE + 'img/logo-mark.png',
        'email': 'vanylvensauna@gmail.com',
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Fiskå', 'postalCode': '6143',
                    'addressRegion': 'Møre og Romsdal', 'addressCountry': 'NO'},
        'hasMap': 'https://maps.app.goo.gl/YxkPj1qFpbwp8hvf6',
        'geo': {'@type': 'GeoCoordinates', 'latitude': 62.0973003, 'longitude': 5.5577698},
        'currenciesAccepted': 'NOK',
        'paymentAccepted': 'Vipps, bank transfer',
        'priceRange': 'NOK 100-600',
        'openingHoursSpecification': [
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Thursday', 'Friday', 'Saturday', 'Sunday'], 'opens': '10:00', 'closes': '20:00'},
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Wednesday', 'opens': '17:00', 'closes': '20:00'},
        ],
        'makesOffer': [
            {'@type': 'Offer', 'name': 'Private sauna, 2 hours, up to 8 people' if lang == 'en' else 'Privat badstue, 2 timar, opptil 8 personar',
             'price': '600', 'priceCurrency': 'NOK', 'url': CALENDLY},
            {'@type': 'Offer', 'name': 'Open sauna, Wednesday 17:00 to 20:00, per person' if lang == 'en' else 'Open badstue, onsdag 17:00 til 20:00, per person',
             'price': '100', 'priceCurrency': 'NOK'},
            {'@type': 'Offer', 'name': 'Gift card for 2, 4 or 6 hours, valid for one year' if lang == 'en' else 'Gåvekort for 2, 4 eller 6 timar, gyldig i eitt år',
             'price': '600', 'priceCurrency': 'NOK', 'url': SITE + ('en/gift/' if lang == 'en' else 'gift/')},
        ],
        'sameAs': ['https://www.instagram.com/vanylvensauna/', 'https://www.facebook.com/profile.php?id=61570144756846', 'https://maps.app.goo.gl/YxkPj1qFpbwp8hvf6'],
        'areaServed': ['Vanylven', 'Stad', 'Sunnmøre', 'Nordfjord', 'Møre og Romsdal'],
        'knowsLanguage': ['no', 'en'],
        'publicAccess': True,
        'maximumAttendeeCapacity': 8,
        'amenityFeature': [
            {'@type': 'LocationFeatureSpecification', 'name': 'Sea swimming in the Vanylvsfjord' if lang == 'en' else 'Bading i Vanylvsfjorden', 'value': True},
            {'@type': 'LocationFeatureSpecification', 'name': 'Private sessions for up to 8 people' if lang == 'en' else 'Privat badstue for opptil 8 personar', 'value': True},
            {'@type': 'LocationFeatureSpecification', 'name': 'Open sauna on Wednesday evenings' if lang == 'en' else 'Open badstue onsdagskveldar', 'value': True},
        ],
    }
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n</script>'


def _icons_version():
    # The address changes with the file, because vendor/ is cached for a year
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vendor', 'phosphor', 'icons.css'), 'rb') as f:
        return hashlib.sha1(f.read().replace(b'\r\n', b'\n')).hexdigest()[:8]


ICONS_V = _icons_version()


def assets(root):
    """Fonts and icons, served from this site so no visitor's IP goes to Google or a CDN."""
    return '\n'.join([
        f'<link rel="preload" href="{root}fonts/schibsted-grotesk-normal-latin.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="{root}fonts/fonts.css">',
        f'<link rel="stylesheet" href="{root}vendor/phosphor/icons.css?v={ICONS_V}">',
        ANALYTICS,
        umami(),
    ])


# Vercel Web Analytics: cookieless visit counts, served from this site's own address (/_vercel/insights)
ANALYTICS = ('<script>window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };</script>\n'
             '<script defer src="/_vercel/insights/script.js"></script>')


def icons(img):
    """Round favicon (SVG for browsers that take it, PNG for the rest and for home screens), plus fonts and icon styles."""
    return assets(img[:-len('img/')]) + '\n' + '\n'.join([
        f'<link rel="icon" href="{img}favicon.svg" type="image/svg+xml">',
        f'<link rel="icon" href="{img}favicon.png" sizes="192x192" type="image/png">',
        f'<link rel="apple-touch-icon" href="{img}favicon.png">',
    ])


def parts(lang, home, img, lang_href, here=None):
    """home: path to this language's home ('' on the home page itself, '../' on a subpage).
    lang_href: link to the same page in the other language. here: id of the current page, marked aria-current."""
    t = TEXT[lang]
    brand_href = '#top' if home == '' else home
    def href(target):
        return target if home == '' else home + target
    cur = ' aria-current="page"'
    links = ''.join(
        f'      <a href="{href(u)}" style="--i:{i}" data-close{cur if k == here else ""}>{label}</a>\n'
        for i, (k, label, u) in enumerate(t['links']))
    lc = t['lang_code']
    header = f'''<header class="nav{"" if home == "" else " solid"}" id="nav">
  <a class="skip" href="{'#top' if home == '' else '#main'}">{t['skip']}</a>
  <div class="wrap">
    <a class="brand" href="{brand_href}"><img src="{img}logo-symbol.svg" alt="" width="35" height="44">Vanylven Sauna</a>
    <span class="spacer"></span>
    <a class="btn btn-heat book" href="{CALENDLY}" target="_blank" rel="noopener">{t['book']}</a>
    <button class="menu-btn pebble" type="button" aria-label="{t['open']}" aria-controls="fog" aria-expanded="false"><i class="ph ph-list" aria-hidden="true"></i></button>
  </div>
</header>

<div class="fog" id="fog" role="dialog" aria-modal="true" aria-label="{t['menu']}">
  <div class="wrap" style="display:flex;flex-direction:column;height:100%">
    <div class="top">
      <a class="brand" href="{brand_href}" data-close><img src="{img}logo-symbol.svg" alt="" width="35" height="44">Vanylven Sauna</a>
      <button class="menu-btn pebble p3" type="button" aria-label="{t['close']}" data-close><i class="ph ph-x" aria-hidden="true"></i></button>
    </div>
    <nav aria-label="{t['main']}">
{links}    </nav>
    <div class="foot">
      <a class="btn btn-heat book" href="{CALENDLY}" target="_blank" rel="noopener">{t['book']} <i class="ph ph-arrow-up-right" aria-hidden="true"></i></a>
      <a href="mailto:vanylvensauna@gmail.com">vanylvensauna@gmail.com</a>
      <a class="social" href="https://www.instagram.com/vanylvensauna/" target="_blank" rel="noopener" aria-label="Instagram"><i class="ph ph-instagram-logo" aria-hidden="true"></i></a>
      <a class="social" href="https://www.facebook.com/profile.php?id=61570144756846" target="_blank" rel="noopener" aria-label="Facebook"><i class="ph ph-facebook-logo" aria-hidden="true"></i></a>
      <a href="{lang_href}" hreflang="{lc}" lang="{lc}">{t['lang_name']}</a>
    </div>
  </div>
</div>'''
    footer = f'''<footer>
  <div class="wrap row">
    <a class="logo" href="{brand_href}"><img src="{img}logo-full.svg" alt="Vanylven Sauna" width="122" height="80"></a>
    <nav aria-label="{t['contact']}">
      <a href="mailto:vanylvensauna@gmail.com"><i class="ph ph-envelope-simple" aria-hidden="true"></i>{t['email']}</a>
      <a href="https://www.instagram.com/vanylvensauna/" target="_blank" rel="noopener"><i class="ph ph-instagram-logo" aria-hidden="true"></i>Instagram</a>
      <a href="https://www.facebook.com/profile.php?id=61570144756846" target="_blank" rel="noopener"><i class="ph ph-facebook-logo" aria-hidden="true"></i>Facebook</a>
      <a href="{href('privacy/')}"><i class="ph ph-shield-check" aria-hidden="true"></i>{t['privacy']}</a>
      <a href="{lang_href}" hreflang="{lc}" lang="{lc}">{t['lang_name']}</a>
    </nav>
  </div>
  <p class="wrap credit"><span>{t['credit']}</span><span>{t['design']} <a href="https://www.lossless.cz/en/" target="_blank" rel="noopener">Lossless</a>.</span></p>
</footer>'''
    return header, footer


# Same rules as the home page; the shell always uses the home page's 1280px width and 32/18px gutters.
CSS = '''
  /* ---- Shared shell: header, menu, footer (identical on every page) ---- */
  .nav .wrap, .fog .wrap, footer .wrap { max-width: 1280px; margin: 0 auto; padding: 0 32px; }
  .nav { position: fixed; inset: 0 0 auto; z-index: 60; transition: background-color .4s, backdrop-filter .4s; }
  .nav.solid { background: rgb(11 16 18 / .55); backdrop-filter: blur(18px) saturate(1.2); -webkit-backdrop-filter: blur(18px) saturate(1.2); }
  .nav .wrap { height: 72px; display: flex; align-items: center; gap: 16px; }
  .brand { display: flex; align-items: center; gap: 12px; text-decoration: none; font-weight: 700; letter-spacing: -0.01em; }
  .brand img { width: auto; height: 44px; }
  .nav .spacer { flex: 1; }
  .nav .btn { padding: 12px 20px; font-size: .95rem; }
  .menu-btn { width: 48px; height: 46px; border: 0; cursor: pointer; background: rgb(255 255 255 / .1); font-size: 1.35rem; display: inline-grid; place-items: center; }
  .menu-btn:hover { background: rgb(255 255 255 / .18); }
  /* Keep the scrollbar's space while the menu is open, so the page does not jump sideways */
  html { scrollbar-gutter: stable; }
  body.locked { overflow: hidden; }
  /* Skip link: hidden until a keyboard user tabs to it */
  .skip { position: absolute; left: 16px; top: -80px; z-index: 90; padding: 12px 18px; border-radius: 999px; background: var(--heat); color: var(--on-heat); font-weight: 700; text-decoration: none; transition: top .2s; }
  .skip:focus { top: 14px; }
  .fog {
    position: fixed; inset: 0; z-index: 80; display: flex; flex-direction: column; padding: 0 0 40px;
    background: rgb(11 16 18 / .55); backdrop-filter: blur(28px) saturate(1.2); -webkit-backdrop-filter: blur(28px) saturate(1.2);
    opacity: 0; visibility: hidden; transition: opacity .5s var(--ease), visibility 0s .5s;
  }
  .fog.open { opacity: 1; visibility: visible; transition: opacity .5s var(--ease); }
  .fog > .wrap { width: 100%; }
  .fog .top { height: 72px; display: flex; align-items: center; justify-content: space-between; }
  .fog nav { display: grid; gap: 2px; margin-top: 6vh; }
  .fog nav a {
    font-size: clamp(2.2rem, 6vw, 4.2rem); font-weight: 800; letter-spacing: -0.04em; text-decoration: none; line-height: 1.15;
    opacity: 0; filter: blur(12px); transform: translateY(14px);
    transition: opacity .7s, filter .7s, transform .7s var(--ease), color .2s; transition-delay: calc(var(--i) * 60ms + 100ms);
  }
  .fog nav a:hover, .fog nav a[aria-current] { color: var(--heat-soft); }
  .fog.open nav a { opacity: 1; filter: blur(0); transform: none; }
  .fog .foot { margin-top: auto; padding-top: 36px; display: flex; flex-wrap: wrap; gap: 16px 28px; align-items: center; color: var(--muted); }
  .fog .foot .social { font-size: 1.5rem; line-height: 1; margin-right: -14px; text-decoration: none; transition: color .2s; }
  .fog .foot .social:hover { color: var(--heat-soft); }
  footer { background: var(--brand); color: #f3eee9; padding: 40px 0; }
  footer .credit { margin-top: 24px; font-size: .85rem; color: rgb(243 238 233 / .6); display: flex; flex-wrap: wrap; gap: 8px 24px; justify-content: space-between; }
  footer .credit a { display: inline; text-decoration: underline; text-underline-offset: 3px; }
  footer .row { display: flex; flex-wrap: wrap; gap: 28px; justify-content: space-between; align-items: center; }
  footer nav { display: flex; flex-wrap: wrap; gap: 24px; }
  footer a { text-decoration: none; display: inline-flex; align-items: center; gap: 8px; opacity: .9; }
  footer .logo { opacity: 1; }
  footer .logo img { width: auto; height: 80px; }
  footer a:hover { opacity: 1; text-decoration: underline; text-underline-offset: 4px; }
  @media (max-width: 767px) {
    .nav .wrap, .fog .wrap, footer .wrap { padding: 0 18px; }
    .nav .wrap { height: 64px; }
    .nav .btn { display: none; }
  }
'''

JS = '''
  // Shared shell: fogged menu
  (() => {
    const nav = document.getElementById('nav'), fog = document.getElementById('fog'), openBtn = nav.querySelector('.menu-btn');
    const setMenu = (open) => {
      fog.classList.toggle('open', open); document.body.classList.toggle('locked', open);
      openBtn.setAttribute('aria-expanded', open);
      (open ? fog.querySelector('nav a') : openBtn).focus({ preventScroll: true });
    };
    openBtn.addEventListener('click', () => setMenu(true));
    fog.querySelectorAll('[data-close]').forEach((el) => el.addEventListener('click', () => setMenu(false)));
    addEventListener('keydown', (e) => {
      if (!fog.classList.contains('open')) return;
      if (e.key === 'Escape') return setMenu(false);
      // Keep Tab inside the open menu
      if (e.key !== 'Tab') return;
      const f = [...fog.querySelectorAll('a[href], button')], first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      else if (!fog.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
    });
  })();
'''


WEATHER_API = 'https://vanylven-vouchers.vercel.app/api/weather'


def weather(lang):
    """Small 'right now in Fiskå' line: fills every [data-weather] element on the page.
    Data from MET Norway through our own cached endpoint; the line stays hidden if it fails."""
    import json
    w = {
        'en': dict(now='Now in Fiskå', sea='Sea', sunrise='Sunrise', sunset='Sunset', src='Weather data: MET Norway',
                   sky=dict(clearsky='Clear', fair='Mostly clear', partlycloudy='Partly cloudy', cloudy='Cloudy', fog='Fog',
                            rain='Rain', lightrain='Light rain', heavyrain='Heavy rain', showers='Showers', sleet='Sleet', snow='Snow', thunder='Thunder')),
        'nn': dict(now='No på Fiskå', sea='Sjøen', sunrise='Soloppgang', sunset='Solnedgang', src='Vêrdata: Meteorologisk institutt',
                   sky=dict(clearsky='Klårvêr', fair='Lettskya', partlycloudy='Delvis skya', cloudy='Skya', fog='Skodde',
                            rain='Regn', lightrain='Lett regn', heavyrain='Kraftig regn', showers='Regnbyer', sleet='Sludd', snow='Snø', thunder='Torevêr')),
    }[lang]
    return '''<style>
  [data-weather] { margin-top: 18px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px; color: var(--muted); font-size: .95rem; }
  [data-weather] .w-label { color: var(--faint); font-size: .8rem; letter-spacing: .08em; text-transform: uppercase; }
  [data-weather] span { display: inline-flex; align-items: center; gap: 7px; }
  [data-weather] i { font-size: 1.15em; color: var(--ink); opacity: .8; }
</style>
<script>
  // Right now in Fiskå (MET Norway via our cached endpoint)
  (() => {
    const boxes = document.querySelectorAll('[data-weather]');
    if (!boxes.length) return;
    const W = %s;
    const icon = (c, night) => /thunder/.test(c) ? 'cloud-lightning' : /snow/.test(c) ? 'cloud-snow' : /rain|sleet/.test(c) ? 'cloud-rain'
      : c === 'fog' ? 'cloud-fog' : c === 'cloudy' ? 'cloud' : c === 'partlycloudy' ? (night ? 'cloud-moon' : 'cloud-sun') : (night ? 'moon' : 'sun');
    const word = (c) => W.sky[c] || (/thunder/.test(c) ? W.sky.thunder : /snow/.test(c) ? W.sky.snow : /sleet/.test(c) ? W.sky.sleet
      : /showers/.test(c) ? W.sky.showers : /^light/.test(c) ? W.sky.lightrain : /^heavy/.test(c) ? W.sky.heavyrain : /rain/.test(c) ? W.sky.rain : '');
    fetch('%s').then((r) => r.ok ? r.json() : Promise.reject()).then((d) => {
      // Only numbers, HH:MM times and known sky codes reach the page
      const num = (x) => (x === null || x === '' || !isFinite(x) ? null : Math.round(+x));
      const hm = (x) => (/^\d\d:\d\d$/.test(x || '') ? x : null);
      d = { air: num(d.air), sea: num(d.sea), sunrise: hm(d.sunrise), sunset: hm(d.sunset), sky: /^[a-z_]{1,40}$/.test(d.sky || '') ? d.sky : '' };
      if (d.air == null) return;
      const code = (d.sky || '').replace(/_(day|night|polartwilight)$/, ''), night = /_night$/.test(d.sky || '');
      const parts = [
        `<span class="w-label">${W.now}</span>`,
        `<span><i class="ph ph-${icon(code, night)}" aria-hidden="true"></i>${d.air}°${code ? ' ' + word(code) : ''}</span>`,
        d.sea != null ? `<span><i class="ph ph-waves" aria-hidden="true"></i>${W.sea} ${d.sea}°</span>` : '',
        d.sunrise ? `<span><i class="ph ph-sun" aria-hidden="true"></i>${W.sunrise} ${d.sunrise}</span>` : '',
        d.sunset ? `<span><i class="ph ph-sun-horizon" aria-hidden="true"></i>${W.sunset} ${d.sunset}</span>` : '',
      ].join('');
      boxes.forEach((b) => { b.innerHTML = parts; b.title = W.src; b.hidden = false; });
    }).catch(() => {});
  })();
</script>''' % (json.dumps(w, ensure_ascii=False), WEATHER_API)


# Every mailto link: if no email app takes over (the page keeps focus), offer the address to copy.
MAIL_CSS = '''
  /* Mail fallback: shown when a mailto link opened nothing */
  .mailcopy { position: fixed; left: 50%; bottom: 24px; z-index: 95; transform: translate(-50%, 16px); opacity: 0; visibility: hidden;
    width: min(440px, calc(100% - 32px)); padding: 18px 18px 18px 22px; border-radius: 20px; display: grid; grid-template-columns: 1fr auto; gap: 4px 14px; align-items: center;
    background: rgb(18 26 29 / .96); box-shadow: 0 20px 60px rgb(0 0 0 / .45), inset 0 0 0 1px rgb(255 255 255 / .1); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
    transition: opacity .3s, transform .3s, visibility .3s; }
  .mailcopy.show { opacity: 1; visibility: visible; transform: translate(-50%, 0); }
  .mailcopy p { margin: 0; color: var(--muted); font-size: .88rem; grid-column: 1; }
  .mailcopy b { font-size: 1.05rem; color: var(--ink); word-break: break-all; grid-column: 1; }
  .mailcopy .mc-copy { grid-column: 2; grid-row: 1 / span 2; border: 0; cursor: pointer; border-radius: 999px; padding: 12px 18px; min-width: 124px;
    font: inherit; font-weight: 700; background: var(--heat); color: var(--on-heat); display: inline-flex; gap: 8px; align-items: center; justify-content: center; }
  .mailcopy .mc-close { position: absolute; top: -10px; right: -10px; width: 30px; height: 30px; border-radius: 50%; border: 0; cursor: pointer;
    background: #2a3438; color: var(--ink); display: grid; place-items: center; font-size: .9rem; }
  @media (prefers-reduced-motion: reduce) { .mailcopy { transition: none; } }
'''

MAIL_JS = '''
  // Mail fallback: a mailto link that opens no email app shows the address to copy instead
  (() => {
    const nn = document.documentElement.lang === 'nn';
    const T = nn ? { lead: 'Ingen e-postapp opna seg. Kopier adressa:', copy: 'Kopier', done: 'Kopiert', close: 'Lukk' }
                 : { lead: 'No email app opened. Copy the address:', copy: 'Copy', done: 'Copied', close: 'Close' };
    let box, timer;
    const build = () => {
      box = document.createElement('div');
      box.className = 'mailcopy'; box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite');
      box.innerHTML = `<p>${T.lead}</p><b></b><button class="mc-copy" type="button"><i class="ph ph-copy" aria-hidden="true"></i><span>${T.copy}</span></button>`
        + `<button class="mc-close" type="button" aria-label="${T.close}"><i class="ph ph-x" aria-hidden="true"></i></button>`;
      document.body.appendChild(box);
      const btn = box.querySelector('.mc-copy');
      btn.addEventListener('click', async () => {
        const text = box.querySelector('b').textContent;
        try { await navigator.clipboard.writeText(text); }
        catch { const r = document.createRange(); r.selectNodeContents(box.querySelector('b')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('copy'); s.removeAllRanges(); }
        btn.querySelector('span').textContent = T.done; btn.querySelector('i').className = 'ph ph-check';
        clearTimeout(timer); timer = setTimeout(hide, 2500);
      });
      box.querySelector('.mc-close').addEventListener('click', hide);
      addEventListener('keydown', (e) => { if (e.key === 'Escape' && box.classList.contains('show')) hide(); });
    };
    const hide = () => box && box.classList.remove('show');
    const show = (address) => {
      if (!box) build();
      box.querySelector('b').textContent = address;
      const btn = box.querySelector('.mc-copy');
      btn.querySelector('span').textContent = T.copy; btn.querySelector('i').className = 'ph ph-copy';
      box.classList.add('show'); clearTimeout(timer); timer = setTimeout(hide, 12000);
      btn.focus({ preventScroll: true });
    };
    document.addEventListener('click', (e) => {
      const a = e.target.closest('a[href^="mailto:"]');
      if (!a || e.defaultPrevented) return;
      const address = decodeURIComponent(a.getAttribute('href').slice(7).split('?')[0]);
      let left = false;
      const away = () => { left = true; };
      addEventListener('blur', away, { once: true });
      document.addEventListener('visibilitychange', away, { once: true });
      setTimeout(() => {
        removeEventListener('blur', away);
        document.removeEventListener('visibilitychange', away);
        if (!left && document.visibilityState === 'visible' && document.hasFocus()) show(address);
      }, 900);
    });
  })();
'''

CSS += MAIL_CSS
JS += MAIL_JS


# ---- Umami: which buttons and links people use (cookieless) ----
# Fill in the website ID from Umami (Settings > Websites) to switch it on. Empty = nothing is loaded.
UMAMI_ID = ''
UMAMI_SRC = 'https://cloud.umami.is/script.js'


def umami():
    """The Umami tag for <head>. Counts only on the live domain, so local copies and the portfolio demo stay out."""
    if not UMAMI_ID:
        return ''
    return (f'<script defer src="{UMAMI_SRC}" data-website-id="{UMAMI_ID}" '
            'data-domains="www.vanylvensauna.no,vanylvensauna.no" data-do-not-track="true"></script>')


TRACK_JS = '''
  // Click tracking: one listener names each click by where the link goes and where on the page it sits.
  // Events go to Vercel Web Analytics (Analytics > Events), and to Umami too if it is ever switched on.
  (() => {
    const track = (name, data) => {
      try { if (window.va) window.va('event', { name, data }); } catch {}
      try { if (window.umami) umami.track(name, data); } catch {}
    };
    const lang = document.documentElement.lang;
    // Where on the page: the menu, the header, a section's id or first class, the footer
    const place = (el) => {
      const box = el.closest('#fog, .nav, .mbar, footer, section, aside, form, .done, .copybox, .mailcopy');
      if (!box) return 'page';
      if (box.id === 'fog') return 'menu';
      if (box.classList.contains('nav')) return 'header';
      if (box.classList.contains('mbar')) return 'mobile-bar';
      if (box.tagName === 'FOOTER') return 'footer';
      if (box.classList.contains('duo')) return 'gift-find';
      return box.id || box.classList[0] || box.tagName.toLowerCase();
    };
    const rules = [
      [/calendly\.com/, 'book'],
      [/^mailto:/, 'contact', { channel: 'email' }],
      [/facebook\.com/, 'contact', { channel: 'messenger' }],
      [/instagram\.com/, 'contact', { channel: 'instagram' }],
      [/g\.page\/.*review/, 'review'],
      [/google\.com\/maps\/dir|maps\.app\.goo\.gl/, 'directions', { app: 'google' }],
      [/maps\.apple\.com/, 'directions', { app: 'apple' }],
      [/lossless\.cz/, 'credit'],
      [/(^|\/)gift\/$/, 'gift-open'],
      [/(^|\/)pay\/(#.*)?$/, 'pay-open'],
      [/(^|\/)find\/$/, 'find-open'],
      [/(^|\/)privacy\/$/, 'privacy-open'],
    ];
    document.addEventListener('click', (e) => {
      const el = e.target.closest('a[href], button');
      if (!el) return;
      const where = place(el);
      if (el.tagName === 'A') {
        const href = el.getAttribute('href');
        if (el.hasAttribute('hreflang')) return track('language', { to: el.getAttribute('hreflang'), place: where });
        for (const [re, name, extra] of rules) if (re.test(href)) return track(name, { place: where, ...(extra || {}) });
        if (/#plan$/.test(href)) return track(where === 'menu' ? 'menu' : 'prices', { target: 'plan', place: where });
        if (where === 'menu' && href.includes('#')) return track('menu', { target: href.split('#')[1] });
        return;
      }
      // Buttons
      if (el.matches('.menu-btn[aria-controls]')) return track('menu-open');
      if (el.matches('.go-next, .go-prev')) return track('carousel', { which: el.closest('.ritual') ? 'ritual' : 'shore', dir: el.matches('.go-next') ? 'next' : 'prev' });
      if (el.matches('[role=tab]')) return track('pay-tab', { tab: el.getAttribute('aria-controls') });
      if (el.matches('.copy[data-copy]')) {
        const v = el.dataset.copy;
        return track('copy', { what: /^\d{6}$/.test(v) ? 'vipps' : /^NO\d/.test(v) ? 'iban' : /XXX$/.test(v) ? 'swift' : 'account-name' });
      }
      if (el.matches('.mc-copy')) return track('copy', { what: 'email-address' });
    }, true);
    // Questions people open in the FAQ
    document.addEventListener('toggle', (e) => {
      const d = e.target;
      if (d.tagName === 'DETAILS' && d.open && d.closest('.faq')) track('faq', { q: d.querySelector('summary').textContent.trim(), lang });
    }, true);
    window.vsTrack = track;
  })();
'''
JS += TRACK_JS
