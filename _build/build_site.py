"""Builds the whole site from _build/books.json.
Run from the repo root:  python3 _build/build_site.py

To add a book: add an entry to _build/books.json. A "coming" book only needs slug, series,
number, title, status, label and blurb. To make it readable, set status to "free", add a cover
image and a chapters file (a JSON list of {"title": ..., "paras": [...]})."""
import json, html, os, shutil, datetime

SITE = 'https://chillymz.github.io/ChillyMZ'
RATINGS = 'https://chillymz.github.io/IMDb-website/'
SIGNUP = 'https://buttondown.com/api/emails/embed-subscribe/zoller'
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400&display=swap">')
E = html.escape
books = json.load(open('_build/books.json', encoding='utf8'))


def full(b):
    return f"{b['series']}: {b['title']}" if b.get('series') else b['title']


def chapter_slug(c):
    return 'epilogue' if c['title'] == 'Epilogue' else c['title'].split()[-1]


def minutes(c):
    return max(1, round(sum(len(p.split()) for p in c['paras']) / 230))


def head(title, desc, path, depth, css=('site',), jsonld=None, image='img/hero.webp'):
    up = '../' * depth
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    links = ''.join(f'<link rel="stylesheet" href="{up}assets/{c}.css">' for c in css)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}/{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="ChillyMZ"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}/{path}"><meta property="og:image" content="{SITE}/{image}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d1214"><link rel="icon" href="{up}cmz-logo.png" type="image/png"><link rel="apple-touch-icon" href="{up}cmz-logo.png">
{FONTS}{links}{ld}</head>'''


def nav(depth, tools=False):
    up = '../' * depth
    extra = ('<div class="tools"><button type="button" data-size="-1" aria-label="Smaller text">A−</button>'
             '<button type="button" data-size="1" aria-label="Bigger text">A+</button>'
             '<button type="button" data-night aria-pressed="false">Night</button></div>') if tools else \
        '<div class="social"><a data-track="nav_instagram" href="https://instagram.com/chillymz">Instagram</a><a data-track="nav_tiktok" href="https://www.tiktok.com/@chilly.mz">TikTok</a></div>'
    return f'''<header class="nav"><div class="wrap"><a class="logo" href="{up}"><img src="{up}cmz-logo.png" alt="CMZ logo" width="36" height="36"><span>ChillyMZ</span></a>
<ul><li><a data-track="nav_rate" href="{RATINGS}">Rate chapters</a></li><li><a data-track="nav_books" href="{up}#books">Books</a></li><li><a data-track="nav_about" href="{up}#about">About</a></li></ul>{extra}</div></header>'''


def footer(depth):
    up = '../' * depth
    return f'''<footer id="about"><div class="wrap"><span>ChillyMZ is Martin E. Zoller. Author of the Jace Halloway series. I rate books chapter by chapter on Instagram and TikTok.</span>
<nav><a data-track="footer_rate" href="{RATINGS}">Rate chapters</a><a data-track="footer_books" href="{up}#books">Books</a><a data-track="footer_instagram" href="https://instagram.com/chillymz">Instagram</a><a data-track="footer_tiktok" href="https://www.tiktok.com/@chilly.mz">TikTok</a><a data-track="footer_email" href="mailto:martin_zoller@icloud.com">Email</a><a data-track="footer_terms" href="https://chillymz.github.io/IMDb-website/terms/">Terms</a><a data-track="footer_privacy" href="https://chillymz.github.io/IMDb-website/privacy/">Privacy</a></nav></div></footer>'''


def jacket(b, depth, cls='jacket'):
    up = '../' * depth
    if b.get('cover'):
        return f'<div class="{cls}"><img src="{up}{b["cover"]}" width="600" height="900" alt="Cover of {E(full(b))}" loading="lazy"></div>'
    return f'<div class="{cls} blank"><div><b>{E(b["series"])}</b><span>{E(b["title"])}</span></div></div>'


def write(path, text):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w', encoding='utf8').write(text)


def signup_form(label):
    return (f'<form class="signup" data-track="signup" action="{SIGNUP}" method="post" target="_blank"><label for="email" style="position:absolute;left:-9999px">Email</label>'
            f'<input id="email" type="email" name="email" placeholder="you@example.com" autocomplete="email" required><button class="btn" type="submit">{E(label)}</button></form>'
            '<p class="note">No spam. Unsubscribe any time.</p>')


# Clean generated folders
for d in ('books', 'read'):
    shutil.rmtree(d, ignore_errors=True)

urls = ['']
free = [b for b in books if b['status'] == 'free']
first = free[0] if free else None
coming = [b for b in books if b['status'] == 'coming']

# ---------- Home ----------
shelf = ''.join(f'<a class="book" data-track="shelf_{b["slug"]}" href="books/{b["slug"]}/">{jacket(b, 0)}<small>{E(b["label"])}</small><strong>{E(b["title"])}</strong><em>{E(b["series"])} · Book {b["number"]}</em></a>' for b in books)
tiles = [f'''<a class="tile" data-track="tile_rate" href="{RATINGS}"><div class="pic grid-pic"><img src="img/grid.webp" width="900" height="822" alt="A real chapter rating grid from the site: Pet Sematary, every chapter coloured by its average score." loading="lazy"></div>
<h3>Rate chapters</h3><p>90 books. Score every chapter, see how readers rated it.</p><span class="arrow">Rate now</span></a>''']
if first:
    tiles.append(f'''<a class="tile" data-track="tile_read" href="books/{first["slug"]}/"><div class="pic"><img src="{first.get("tile") or first["cover"]}" width="700" height="493" alt="Jace Halloway holding a sword in a burning city" loading="lazy"></div>
<h3>{E(first["title"])}</h3><p>My {E(first["genre"].lower())} novel. {E(first["label"])}.</p><span class="arrow">Read free</span></a>''')
if coming:
    c = coming[0]
    tiles.append(f'''<a class="tile" data-track="tile_coming" href="books/{c["slug"]}/"><div class="pic type"><div><b>{E(c["label"].split()[-1])}</b><span>{E(c["series"])} · {E(c["title"])}</span></div></div>
<h3>{E(c["title"])} is coming</h3><p>Get news and early chapters by email.</p><span class="arrow">Sign up</span></a>''')
home_ld = {'@context': 'https://schema.org', '@type': 'Person', 'name': 'Martin E. Zoller', 'alternateName': 'ChillyMZ', 'url': SITE + '/',
           'sameAs': ['https://instagram.com/chillymz', 'https://www.tiktok.com/@chilly.mz'], 'jobTitle': 'Author'}
home = head('ChillyMZ · Rate books chapter by chapter', 'Rate every chapter of the books you have read and compare your scores with ChillyMZ and other readers. Plus Jace Halloway: When Shadows Stir, free to read.', '', 0, jsonld=home_ld) + f'''
<body data-view="site-home">
<div class="bar"><a data-track="top_bar" href="{('books/' + first['slug'] + '/') if first else RATINGS}">{E(full(first)) + ' is free to read' if first else 'Rate chapters'} →</a></div>
{nav(0)}
<main>
<section class="hero"><img src="img/hero.webp" width="832" height="505" alt="" fetchpriority="high">
<div class="wrap"><span class="chip">Chapter ratings</span><h1>Every chapter. Rated.</h1>
<p>Rate the books you've read, chapter by chapter, and see how your scores compare with mine and other readers.</p>
<div class="go"><a class="btn" data-track="hero_rate" href="{RATINGS}">Rate chapters</a>{f'<a class="arrow" data-track="hero_read" href="books/{first["slug"]}/">Read my book</a>' if first else ''}</div></div></section>
<section class="tiles"><div class="wrap">{''.join(tiles)}</div></section>
<section class="shelf" id="books"><div class="wrap"><div class="head"><h2>My books</h2></div><div class="books">{shelf}</div></div></section>
<section class="proof" aria-label="ChillyMZ in numbers"><div class="wrap"><div><b>1.1M</b><span>Views in 60 days</span></div><div><b>13K+</b><span>Followers</span></div><div><b>90</b><span>Books to rate</span></div></div></section>
</main>
{footer(0)}
<script src="assets/track.js" defer></script>
</body></html>'''
write('index.html', home)

# ---------- Book pages + chapters ----------
for b in books:
    base = f'books/{b["slug"]}'
    urls.append(base + '/')
    if b['status'] != 'free':
        ld = {'@context': 'https://schema.org', '@type': 'Book', 'name': full(b), 'author': {'@type': 'Person', 'name': 'Martin E. Zoller'}, 'bookFormat': 'https://schema.org/EBook', 'genre': b.get('genre')}
        page = head(f'{full(b)} · {b["label"]} · ChillyMZ', f'{full(b)} by Martin E. Zoller. {b["blurb"]}', base + '/', 2, jsonld=ld) + f'''
<body data-view="site-coming">{nav(2)}<main><section class="bookhero"><div class="wrap">{jacket(b, 2)}
<div><small>{E(b["series"])} · Book {b["number"]} · {E(b["label"])}</small><h1>{E(b["title"])}</h1><p>{E(b["blurb"])}</p>{signup_form('Get early chapters')}</div></div></section></main>
{footer(2)}<script src="../../assets/track.js" defer></script></body></html>'''
        write(base + '/index.html', page)
        continue
    chapters = json.load(open(b['chapters'], encoding='utf8'))
    total = sum(minutes(c) for c in chapters)
    rate_base = f'{RATINGS}?book={b["ratingsBook"]}'
    items = ''.join(f'<li><a data-track="toc_chapter" href="{chapter_slug(c)}/" data-id="{chapter_slug(c)}">{E(c["title"])}<small>{minutes(c)} min</small></a></li>' for c in chapters)
    ld = {'@context': 'https://schema.org', '@type': 'Book', 'name': full(b), 'author': {'@type': 'Person', 'name': 'Martin E. Zoller'},
          'bookFormat': 'https://schema.org/EBook', 'genre': b.get('genre'), 'isAccessibleForFree': True, 'url': f'{SITE}/{base}/', 'image': f'{SITE}/{b["cover"]}',
          'numberOfPages': None}
    ld.pop('numberOfPages')
    # Opening of the first chapter right on the book page, so visitors start reading before deciding.
    first_ch = chapters[0]; words = 0; opening = []
    for para in first_ch['paras']:
        opening.append(para); words += len(para.split())
        if words >= 170: break
    preview = (f'<section class="preview"><div class="preview-in"><p class="preview-kicker">Start reading · {E(first_ch["title"])}</p><div class="prose">'
               + ''.join(f'<p>{E(x)}</p>' for x in opening)
               + f'</div><div class="preview-fade" aria-hidden="true"></div><a class="btn" data-track="preview_continue" href="{chapter_slug(first_ch)}/">Keep reading {E(first_ch["title"])}</a>'
               + f'<p class="preview-note">{len(chapters)} parts · free · no sign-up</p></div></section>')
    book_page = head(f'Read {full(b)} free · ChillyMZ', f'Read {full(b)} by Martin E. Zoller free online, chapter by chapter. {b["blurb"][:110]}', base + '/', 2, css=('site', 'reader'), jsonld=ld, image=b['cover']) + f'''
<body data-book="{b["slug"]}" data-view="site-book" data-ratings-book="{b["ratingsBook"]}">{nav(2)}<main><section class="bookhero"><div class="wrap">{jacket(b, 2)}
<div><small>{E(b["series"])} · Book {b["number"]} · {E(b["label"])}</small><h1>{E(b["title"])}</h1><p>{E(b["blurb"])}</p><p class="tag">{E(b.get("tagline", ""))}</p>
<div class="go"><a class="btn" data-track="book_start" href="{chapter_slug(chapters[0])}/">Start reading</a><a class="btn continue" data-track="book_continue" href="#">Continue</a><a class="arrow" data-track="book_rate" href="{rate_base}">Rate the chapters</a></div>
<p class="note">{sum(c["title"] != "Epilogue" for c in chapters)} chapters{" + epilogue" if any(c["title"] == "Epilogue" for c in chapters) else ""} · about {round(total / 60)} hours · {E(b.get("genre", ""))}</p></div></div></section>
{preview}<section class="chapters"><div class="wrap"><div class="head"><h2>Chapters</h2></div><ol>{items}</ol><p class="note" style="color:var(--muted);margin-top:24px">{E(b.get("copyright", ""))}</p></div></section></main>
{footer(2)}<script src="../../assets/reader.js"></script><script src="../../assets/track.js" defer></script></body></html>'''
    write(base + '/index.html', book_page)
    for i, c in enumerate(chapters):
        s = chapter_slug(c)
        urls.append(f'{base}/{s}/')
        prev = chapters[i - 1] if i else None
        nxt = chapters[i + 1] if i + 1 < len(chapters) else None
        body = ''.join(f'<p>{E(p)}</p>\n' for p in c['paras'])
        if s == 'epilogue':
            rate = f'<div class="rate-box"><h2>You finished the book</h2><p>Rate the chapters you remember, and get the next book early.</p><a class="btn" data-track="epilogue_rate" href="{rate_base}">Rate the book</a> {"<a class=\"arrow\" href=\"../../" + coming[0]["slug"] + "/\">" + E(coming[0]["title"]) + " updates</a>" if coming else ""}</div>'
        else:
            rate = f'<div class="rate-box"><h2>How was {E(c["title"])}?</h2><p>Give it a score and see how other readers rated it.</p><a class="btn" data-track="chapter_rate" href="{rate_base}&amp;chapter={s}">Rate {E(c["title"])}</a></div>'
        pager = (f'<a class="arrow" rel="prev" href="../{chapter_slug(prev)}/">← {E(prev["title"])}</a>' if prev else '<a class="arrow" href="../">All chapters</a>') + \
                (f'<a class="btn" data-track="chapter_next" rel="next" href="../{chapter_slug(nxt)}/">{E(nxt["title"])}</a>' if nxt else '')
        page = head(f'{c["title"]} · {full(b)} · ChillyMZ', f'Read {c["title"]} of {full(b)} by Martin E. Zoller, free. ' + c['paras'][0][:110], f'{base}/{s}/', 3, css=('site', 'reader'), image=b['cover']) + f'''
<body class="reader" data-book="{b["slug"]}" data-chapter="{s}" data-view="site-chapter" data-chapter-num="{i + 1}" data-ratings-book="{b["ratingsBook"]}"><div class="progress" aria-hidden="true"></div>{nav(3, tools=True)}
<main><article class="chapter"><p class="where"><a href="../">{E(full(b))}</a> · {minutes(c)} min read</p><h1>{E(c["title"])}</h1><div class="prose">
{body}</div></article><div class="after">{rate}<nav class="pager" aria-label="Chapters">{pager}</nav></div></main>
<script src="../../../assets/reader.js"></script><script src="../../../assets/track.js" defer></script></body></html>'''
        write(f'{base}/{s}/index.html', page)

# ---------- Old /read/ links (shared before the books/ pages existed) ----------
if first:
    chapters = json.load(open(first['chapters'], encoding='utf8'))
    for target, depth in [('', 1)] + [(chapter_slug(c), 2) for c in chapters]:
        dest = f'{SITE}/books/{first["slug"]}/{target + "/" if target else ""}'
        write(f'read/{target + "/" if target else ""}index.html',
              f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{dest}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={dest}"><a href="{dest}">Continue</a>')

# ---------- Sitemap ----------
today = datetime.date.today().isoformat()
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      ''.join(f'<url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('built home,', len(books), 'books,', len(urls), 'urls')
