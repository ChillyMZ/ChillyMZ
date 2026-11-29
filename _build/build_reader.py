"""Builds read/ (contents + one page per chapter) from _build/chapters.json.
Run from the repo root: python3 _build/build_reader.py"""
import json,html,os,shutil
SITE='https://chillymz.github.io/ChillyMZ'
RATE='https://chillymz.github.io/IMDb-website/?book=5c40fe49-ab8c-44ef-be2f-1da5cadf256e'
BOOK='Jace Halloway: When Shadows Stir'
chapters=json.load(open('_build/chapters.json',encoding='utf8'))
def slug(c):return 'epilogue' if c['title']=='Epilogue' else c['title'].split()[-1]
def mins(c):return max(1,round(sum(len(p.split()) for p in c['paras'])/230))
FONTS='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..500&display=swap">'
def head(title,desc,url,depth):
    up='../'*depth
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="book"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/book-cover.jpeg">
<meta name="theme-color" content="#2f6f78"><link rel="icon" href="{up}img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{up}img/apple-touch-icon.png">
{FONTS}<link rel="stylesheet" href="{up}assets/site.css"><link rel="stylesheet" href="{up}assets/reader.css"></head>'''
def topbar(depth,toc_link):
    up='../'*depth
    return f'''<header class="top"><div class="wrap"><a class="brand" href="{up}"><img src="{up}img/icon-192.png" alt="" width="28" height="28"><span>ChillyMZ</span></a>
<div class="tools"><a href="{toc_link}" style="font-size:14px;margin-right:6px">Chapters</a><button type="button" data-size="-1" aria-label="Smaller text">A−</button><button type="button" data-size="1" aria-label="Bigger text">A+</button><button type="button" data-night aria-pressed="false" aria-label="Night mode">Night</button></div></div></header>'''
shutil.rmtree('read',ignore_errors=True);os.makedirs('read')
# Chapter pages
for i,c in enumerate(chapters):
    s=slug(c);os.makedirs(f'read/{s}',exist_ok=True)
    prev=chapters[i-1] if i>0 else None;nxt=chapters[i+1] if i+1<len(chapters) else None
    paras=''.join(f'<p{" class=\"first\"" if j==0 else ""}>{html.escape(p)}</p>\n' for j,p in enumerate(c['paras']))
    title=f"{c['title']} · {BOOK}"
    desc=f"Read {c['title']} of {BOOK} by Martin E. Zoller, free. "+c['paras'][0][:120]
    rate=(f'''<div class="rate-box"><h2>How was {c['title']}?</h2><p>Give it a score and see how other readers rated it.</p><a class="btn btn-main" href="{RATE}&chapter={s}">Rate {c['title']} →</a></div>''' if s!='epilogue' else
          f'''<div class="rate-box"><h2>You finished the book.</h2><p>Rate the chapters you remember, and get Book 2 news and early chapters by email.</p><a class="btn btn-main" href="{RATE}">Rate the book →</a> <a class="btn btn-quiet" href="../../#book-2">Book 2 updates</a></div>''')
    pager=(f'<a class="btn btn-quiet" rel="prev" href="../{slug(prev)}/">← {prev["title"]}</a>' if prev else '<a class="btn btn-quiet" href="../">← Chapters</a>')+(f'<a class="btn btn-main" rel="next" href="../{slug(nxt)}/">{nxt["title"]} →</a>' if nxt else '')
    page=head(title,desc,f'{SITE}/read/{s}/',2)+f'''
<body class="reader" data-chapter="{s}"><div class="progress" aria-hidden="true"></div>
{topbar(2,'../')}
<main><article class="chapter"><p class="where">{BOOK} · {mins(c)} min read</p><h1>{c['title']}</h1><div class="prose">
{paras}</div></article>
<div class="after">{rate}<nav class="pager" aria-label="Chapters">{pager}</nav></div></main>
<script src="../../assets/reader.js"></script></body></html>'''
    open(f'read/{s}/index.html','w',encoding='utf8').write(page)
# Contents page
items=''.join(f'<li><a href="{slug(c)}/" data-id="{slug(c)}"><span>{c["title"]}</span><small>{mins(c)} min</small></a></li>' for c in chapters)
total=sum(mins(c) for c in chapters)
toc=head(f'Read {BOOK} free · ChillyMZ',f'Read {BOOK} by Martin E. Zoller free, chapter by chapter. Dark fantasy, 31 chapters and an epilogue.',f'{SITE}/read/',1)+f'''
<body class="reader">{topbar(1,'./')}
<main class="toc"><div class="toc-head"><img src="../img/cover.webp" width="600" height="900" alt="Cover of {BOOK}"><div><p class="where" style="color:var(--soft);font-size:14px;margin:0">Free to read · Martin E. Zoller</p><h1>{BOOK}</h1><p class="meta">31 chapters and an epilogue · about {round(total/60)} hours</p></div></div>
<p class="continue"><a class="btn btn-main" href="1/">Continue reading</a></p>
<p><a class="btn btn-main" href="1/">Start with Chapter 1 →</a></p>
<ol>{items}</ol>
<p class="small" style="margin-top:26px">© 2025 Martin E. Zoller. All rights reserved.</p></main>
<script src="../assets/reader.js"></script></body></html>'''
open('read/index.html','w',encoding='utf8').write(toc)
print('built',len(chapters),'chapters,',total,'min total')
