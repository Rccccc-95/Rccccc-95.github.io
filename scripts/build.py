#!/usr/bin/env python3
"""Build the bilingual static site using Python's standard library only."""
from pathlib import Path
import html
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
BASE = 'https://rccccc-95.github.io/'
SCHOLAR = 'https://scholar.google.com/citations?user=PqMIN74AAAAJ&hl=en&sortby=pubdate'
PROFILE = json.loads((ROOT / 'data/profile.json').read_text())
PAPERS = sorted(json.loads((ROOT / 'data/publications.json').read_text()), key=lambda p: -p['year'])
IMAGE_FILE = ROOT / 'data/paper-images.json'
PAPER_IMAGES = json.loads(IMAGE_FILE.read_text()) if IMAGE_FILE.exists() else {}
E = lambda value: html.escape(str(value), quote=True)

TEXT = {
'en': {'home':'About','research':'Research','publications':'Publications','experience':'Experience','service':'Service','contact':'Join us','skip':'Skip to content','menu':'Menu','eyebrow':'Information science · Intelligent systems','news':'Recent updates','selected':'Selected publications','all':'All publications','education':'Education','awards':'Honors & awards','work':'Academic appointments','email':'Get in touch','opportunity':'Prospective students','invitation':'I welcome motivated students interested in information science and intelligent systems.','learn':'Explore opportunities','ucas':'UCAS profile','location':'Chinese Academy of Sciences','search':'Search publications','placeholder':'Title, author, venue, or keyword…','year':'Year','topic':'Research area','type':'Type','any':'All','reset':'Reset filters','none':'No publications match these filters. Try another keyword or reset the filters.','bib':'Download BibTeX','paper':'Paper','scholarsearch':'Scholar search','accepted':'Accepted','summary':'Work in federated learning, quantum computing, trustworthy AI, and intelligent energy systems.','scholarnote':'For the latest complete record, visit Google Scholar.','yearnote':'Journal issue years are used where verified; acceptance-year records are explicitly marked.','programs':'Graduate programs','updated':'Updated December 2026','top':'Back to top','publicnote':'Selected papers are highlighted on the homepage.','filtercount':'publications','nojs':'All publications are available below. Enable JavaScript to use search and filters.','early':'Online first','topics':{'quantum':'Quantum computing','federated':'Federated learning','energy':'Energy & smart grids','trustworthy':'Trustworthy AI','foundation':'Foundation models'},'types':{'journal':'Journal','conference':'Conference','preprint':'Preprint'}},
'zh': {'home':'关于我','research':'研究方向','publications':'学术论文','experience':'学术经历','service':'学术服务','contact':'招生信息','skip':'跳转至正文','menu':'菜单','eyebrow':'信息科学 · 智能系统','news':'近期动态','selected':'代表性论文','all':'全部论文','education':'教育背景','awards':'荣誉与奖励','work':'工作经历','email':'邮件联系','opportunity':'招生与交流','invitation':'欢迎对信息科学与智能系统感兴趣、积极主动的同学加入。','learn':'查看招生信息','ucas':'国科大主页','location':'中国科学院','search':'检索论文','placeholder':'输入论文标题、作者、期刊或关键词…','year':'年份','topic':'研究主题','type':'论文类型','any':'全部','reset':'重置筛选','none':'没有符合条件的论文，请尝试其他关键词或重置筛选。','bib':'下载 BibTeX','paper':'论文链接','scholarsearch':'学术搜索','accepted':'录用','summary':'研究涵盖空天地遥感、联邦学习、量子计算、可信人工智能，以及智能能源与通信系统。','scholarnote':'最新完整成果请参阅 Google Scholar。','yearnote':'已核实的期刊论文按正式卷期年份列出；仅确认录用年份的条目已单独标注。','programs':'招生专业','updated':'更新于 2026 年 12 月','top':'返回顶部','publicnote':'首页展示部分代表性论文。','filtercount':'篇论文','nojs':'以下展示全部论文，启用 JavaScript 后可使用检索与筛选。','early':'在线发表','topics':{'quantum':'量子计算','federated':'联邦学习','energy':'能源与智能电网','trustworthy':'可信人工智能','foundation':'大模型'},'types':{'journal':'期刊','conference':'会议','preprint':'预印本'}}}

TEXT['en']['topics'] = {'aerospace': 'Space–air–ground remote sensing', 'quantum': 'Quantum computing', 'federated': 'Federated & distributed learning', 'foundation': 'Foundation models & agents', 'energy': 'Power & energy systems', 'trustworthy': 'Trustworthy AI', 'communications': 'Communications & information theory'}
TEXT['zh']['topics'] = {'aerospace': '空天地遥感', 'quantum': '量子计算', 'federated': '联邦与分布式学习', 'foundation': '大模型与智能体', 'energy': '电力与能源系统', 'trustworthy': '可信人工智能', 'communications': '通信与信息论'}
TEXT['en']['summary'] = 'Research in space–air–ground remote sensing, federated learning, quantum computing, trustworthy AI, and intelligent energy and communication systems.'
for lang in TEXT:
    TEXT[lang]['preprint'] = '预印本' if lang == 'zh' else 'Preprint'
    TEXT[lang]['cofirst'] = '共同第一作者' if lang == 'zh' else 'Co-first author'
    TEXT[lang]['first'] = '第一作者' if lang == 'zh' else 'First author'
    TEXT[lang]['figure'] = '原文配图' if lang == 'zh' else 'Article figure'

def bibtex(p):
    kind = 'inproceedings' if p['type'] == 'conference' else 'article'
    authors = p['authors'].replace(', and ', ', ').replace(' & ', ', ').replace(', ', ' and ')
    fields = {'title': '{' + p['title'] + '}', 'author': authors, 'booktitle' if kind == 'inproceedings' else 'journal': p['venue'], 'year': p['year'], 'url': p['url']}
    if p.get('doi'): fields['doi'] = p['doi']
    if p.get('note'): fields['note'] = p['note']
    return '@' + kind + '{ren-' + p['id'] + ',\n' + ',\n'.join('  ' + key + ' = {' + str(value).replace('&', r'\&') + '}' for key, value in fields.items()) + '\n}'

def icon(kind):
    shapes = {'mail':'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m3 6 9 7 9-7"/>','scholar':'<path d="m2 9 10-6 10 6-10 6-10-6Z M6 12v6c4 3 8 3 12 0v-6 M22 9v9"/>','globe':'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18Z"/>','code':'<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-3-15-2 18"/>'}
    return '<svg viewBox="0 0 24 24" aria-hidden="true">'+shapes[kind]+'</svg>'

def sidebar(lang, prefix):
    p, t = PROFILE[lang], TEXT[lang]
    return f'''<aside class="profile" aria-label="{'个人信息' if lang=='zh' else 'Profile'}">
<img class="portrait" src="{prefix}assets/portrait.jpg" alt="Chao Ren / 任超" width="180" height="224" fetchpriority="high">
<div class="profile-name">{'任超' if lang=='zh' else 'Chao Ren'}</div><div class="profile-chinese">{'Chao Ren' if lang=='zh' else '任 超'}</div>
<p class="profile-role">{E(p['role'])}</p><div class="profile-institution"><p class="profile-affiliation">{E(p['affiliation'])}</p><p class="profile-lab">{E(p['lab'])}</p></div>
<div class="profile-links"><a class="email" href="mailto:renchao@aircas.ac.cn">{icon('mail')}renchao@aircas.ac.cn</a><a href="{E(SCHOLAR)}">{icon('scholar')}Google Scholar</a><a href="https://people.ucas.ac.cn/~renchao">{icon('globe')}{t['ucas']}</a><a href="https://github.com/Rccccc-95">{icon('code')}GitHub</a></div>
</aside>'''

def paper_html(p, lang, searchable=False):
    t = TEXT[lang]
    prefix = '../' if lang == 'zh' else ''
    attrs = ''
    if searchable:
        keywords = ' '.join(t['topics'].get(topic, topic) for topic in p['topics'])
        attrs = f' data-publication data-year="{p["year"]}" data-topics="{E(" ".join(p["topics"]))}" data-type="{E(p["type"])}" data-search="{E((p["title"]+" "+p["authors"]+" "+p["venue"]+" "+p["shortVenue"]+" "+keywords).lower())}"'
    authors = re.sub(r'\b(Chao Ren|C\.\s?Ren)\b', r'<strong>\1</strong>', E(p['authors']))
    date = (t['accepted'] + ' ') if p.get('yearBasis') == 'acceptance' else ''
    label = t['scholarsearch'] if 'scholar.google' in p['url'] else t['paper']
    note = ''
    if p.get('note'):
        n = p.get('noteZh', p['note']) if lang == 'zh' else p['note']
        if lang == 'zh':
            n = re.sub(r'Online publication: (\d+); volume (\d+) issue year: (\d+)\.', r'在线发表：\1；第 \2 卷正式出版年份：\3。', n)
            if p.get('yearBasis') == 'acceptance': n = '年份为原主页记录的录用年份。'
        note = f'<p class="pub-venue">{E(n)}</p>'
    citation = f'<details class="citation-box"><summary>BibTeX</summary><pre>{E(bibtex(p))}</pre><a href="{prefix}assets/bib/{E(p["id"])}.bib" download>{t["bib"]}</a></details>'
    meta = f'<div class="pub-badge">{E(p["shortVenue"])}<span>{date}{p["year"]}</span></div>'
    thumb = ''
    if not searchable and p['id'] in PAPER_IMAGES:
        fig = PAPER_IMAGES[p['id']]
        alt = fig['altZh'] if lang == 'zh' else fig['altEn']
        thumb = f'<a class="pub-thumbnail" href="{E(fig["sourceUrl"])}" title="{E(fig["credit"])}"><img src="{prefix}{E(fig["path"])}" alt="{E(alt)}" width="160" height="112" loading="lazy" decoding="async"></a>'
    links = f'<a href="{E(p["url"])}">{label}</a>'
    preprint = p.get('arxivUrl') or p.get('preprintUrl')
    if preprint and preprint != p['url']:
        preprint_label = 'arXiv' if 'arxiv.org/' in preprint else ('作者版本' if lang == 'zh' else 'Manuscript')
        links += f'<a href="{E(preprint)}">{preprint_label}</a>'
    author_note = ''
    if not searchable:
        author_note = f'<span class="author-role">{t["cofirst"] if p.get("coFirstAuthor") else t["first"]}</span>'
    elif p['type'] == 'preprint':
        author_note = f'<span class="author-role preprint-label">{t["preprint"]}</span>'
    topic_tags = '<div class="pub-topics">'+''.join(f'<span>{E(t["topics"][topic])}</span>' for topic in p['topics'])+'</div>'
    cls = 'publication' if searchable else 'publication featured-publication'
    return f'''<li class="{cls}"{attrs}><div class="pub-visual">{thumb}{meta}</div><div class="pub-content"><a class="pub-title" href="{E(p['url'])}" lang="en">{E(p['title'])}</a><p class="pub-authors" lang="en">{authors}</p><p class="pub-venue" lang="en"><em>{E(p['venue'])}</em></p>{author_note}{note}{topic_tags}<div class="pub-links">{links}</div>{citation}</div></li>'''

def timeline(items):
    return '<ol class="timeline">' + ''.join(f'<li><time>{E(i["period"])}</time><div><h3>{E(i.get("role",i.get("degree")))}</h3><p>{E(i["institution"])}</p><p class="detail">{E(i["detail"])}</p></div></li>' for i in items) + '</ol>'

def section(id, title, content, extra=''):
    return f'<section class="section" id="{id}"><div class="section-head"><h2>{title}</h2>{extra}</div>{content}</section>'

def home(lang):
    p, t = PROFILE[lang], TEXT[lang]
    name = '任超 <span>Chao Ren</span>' if lang=='zh' else 'Chao Ren <span>任超</span>'
    content = f'<section class="intro" id="about"><div class="eyebrow">{t["eyebrow"]}</div><h1>{name}</h1><p class="intro-honor">{E(p["honor"])}</p>' + ''.join(f'<p class="lead">{E(b)}</p>' for b in p['bio']) + f'<div class="opportunity-strip"><div><strong>{t["opportunity"]}.</strong> {t["invitation"]} <a href="#contact">{t["learn"]}</a></div></div></section>'
    content += section('experience',t['work'],timeline(p['experience']))
    content += section('education',t['education'],timeline(p['education']))
    news = '<ul class="news-list">' + ''.join(f'<li><time>{E(n["date"])}</time><div>'+ (f'<a href="{E(n["url"])}">{E(n["text"])}</a>' if n.get('url') else E(n['text'])) + '</div></li>' for n in p['news']) + '</ul>'
    content += section('news',t['news'],news)
    research = '<div class="research-grid">' + ''.join('<article class="research-item"><h3>'+E(r['title'])+'</h3><p>'+E(r['description'])+'</p><div class="tags">'+''.join('<span class="tag">'+E(tag)+'</span>' for tag in r['tags'])+'</div></article>' for r in p['research']) + '</div>'
    content += section('research',t['research'],research)
    content += section('publications',t['selected'],'<ul class="publication-list">'+''.join(paper_html(p,lang) for p in sorted((p for p in PAPERS if p['selected']), key=lambda p: p.get('selectedOrder', 99)))+'</ul>',f'<a href="publications.html">{t["all"]}</a>')
    awards = '<ul class="award-list">'+''.join(f'<li><time>{E(a["year"])}</time><div><strong>{E(a["title"])}</strong><p>{E(a["detail"])}</p></div></li>' for a in p['awards'])+'</ul>'
    content += section('awards',t['awards'],awards)
    content += section('service',t['service'],'<div class="service-list">'+''.join(f'<div><h3>{E(s["title"])}</h3><p>{E(s["description"])}</p></div>' for s in p['service'])+'</div>')
    r=p['recruiting']
    content += f'<section class="recruiting" id="contact"><div class="eyebrow">{t["opportunity"]}</div><h2>{E(r["title"])}</h2>'+''.join(f'<p>{E(v)}</p>' for v in r['paragraphs'])+f'<h3>{t["programs"]}</h3><ul>'+''.join(f'<li>{E(v)}</li>' for v in r['programs'])+f'</ul><a class="button" href="mailto:renchao@aircas.ac.cn">{t["email"]}</a></section>'
    return content

def publications(lang):
    t = TEXT[lang]
    content=f'<section class="publications-heading"><div class="eyebrow">{t["eyebrow"]}</div><h1>{t["publications"]}</h1><p>{t["summary"]} {t["scholarnote"]}</p><a class="button secondary" href="{E(SCHOLAR)}">Google Scholar</a> <a class="button secondary" href="{("../" if lang=="zh" else "")}assets/publications.bib" download>{t["bib"]}</a></section>'
    content+=f'<div class="publication-tools"><label class="search-label" for="publication-search">{t["search"]}</label><input class="search-field" type="search" id="publication-search" placeholder="{t["placeholder"]}" autocomplete="off"><div class="filter-row">'
    for key, options in [('year',[(str(y),str(y)) for y in sorted(set(p['year'] for p in PAPERS),reverse=True)]),('topic',list(t['topics'].items())),('type',list(t['types'].items()))]:
        content+=f'<label>{t[key]}<select id="{key}-filter"><option value="">{t["any"]}</option>'+''.join(f'<option value="{v}">{label}</option>' for v,label in options)+'</select></label>'
    content+=f'<button type="button" id="reset-filters">{t["reset"]}</button></div></div><noscript><p class="no-js-note">{t["nojs"]}</p></noscript><p class="results-status" id="results-status" aria-live="polite">{len(PAPERS)} {t["filtercount"]}</p><p class="section-intro">{t["yearnote"]}</p><p class="empty-state" id="no-results" hidden>{t["none"]}</p>'
    for year in sorted(set(p['year'] for p in PAPERS),reverse=True):
        content+=f'<section class="year-group" id="year-{year}"><h2 class="year-heading">{year}</h2><ul class="publication-list">'+''.join(paper_html(p,lang,True) for p in PAPERS if p['year']==year)+'</ul></section>'
    return content

def page(lang, is_pubs=False):
    t, p = TEXT[lang], PROFILE[lang]
    prefix='../' if lang=='zh' else ''
    filename='publications.html' if is_pubs else 'index.html'
    path=('zh/' if lang=='zh' else '')+filename
    title=('学术论文 | 任超' if is_pubs else '任超 | 中国科学院空天信息创新研究院') if lang=='zh' else ('Publications | Chao Ren' if is_pubs else 'Chao Ren | Aerospace Information Research Institute, CAS')
    nav=''
    for key in ['home','experience','research','publications','service','contact']:
        href = 'publications.html' if key=='publications' else ('index.html' if is_pubs else '')+'#'+{'home':'about'}.get(key,key)
        active=' aria-current="page"' if (is_pubs and key=='publications') or (not is_pubs and key=='home') else ''
        cls=' class="secondary-nav"' if key in ['research','experience','service'] else ''
        nav+=f'<a href="{href}"{active}{cls}>{t[key]}</a>'
    alt_en=prefix+filename
    alt_zh=filename if lang=='zh' else 'zh/'+filename
    schema={'@context':'https://schema.org','@type':'ProfilePage','mainEntity':{'@type':'Person','name':'Chao Ren','alternateName':'任超','jobTitle':p['role'],'affiliation':{'@type':'Organization','name':p['affiliation']},'email':'renchao@aircas.ac.cn','image':BASE+'assets/portrait.jpg','url':BASE,'sameAs':[SCHOLAR,'https://people.ucas.ac.cn/~renchao','https://github.com/Rccccc-95']}}
    return f'''<!doctype html>
<html lang="{'zh-CN' if lang=='zh' else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{E(p['bio'][0])}"><meta name="theme-color" content="#182d42"><link rel="canonical" href="{BASE+path}"><link rel="alternate" hreflang="en" href="{BASE+filename}"><link rel="alternate" hreflang="zh-CN" href="{BASE+'zh/'+filename}"><link rel="alternate" hreflang="x-default" href="{BASE+filename}"><meta property="og:title" content="{title}"><meta property="og:description" content="{E(p['bio'][0])}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}assets/portrait.jpg"><link rel="icon" type="image/png" href="{prefix}assets/brand-mark.png"><link rel="stylesheet" href="{prefix}assets/site.css"><script src="{prefix}assets/site.js" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head>
<body id="top"><noscript><style>.menu-toggle,.publication-tools{{display:none}}@media(max-width:640px){{.site-header{{height:auto;position:static}}.header-inner{{flex-wrap:wrap;padding-top:16px;padding-bottom:16px}}.header-nav{{position:static;display:flex;order:4;width:100%;border:0;padding:8px 0 0}}.header-nav .secondary-nav{{display:block}}}}</style></noscript><a class="skip-link" href="#main">{t['skip']}</a><header class="site-header"><div class="header-inner"><a class="brand" href="index.html"><img class="brand-mark" src="{prefix}assets/brand-mark.png" alt="" width="46" height="46"><span>Chao Ren</span></a><nav class="header-nav" id="main-navigation" aria-label="{'主导航' if lang=='zh' else 'Main navigation'}">{nav}</nav><div class="language" aria-label="Language"><a href="{alt_en}" lang="en" hreflang="en"{' aria-current="true"' if lang=='en' else ''}>EN</a><span aria-hidden="true">/</span><a href="{alt_zh}" lang="zh-CN" hreflang="zh-CN"{' aria-current="true"' if lang=='zh' else ''}>中文</a></div><button class="menu-toggle" aria-expanded="false" aria-controls="main-navigation">{t['menu']}</button></div></header>
<div class="shell">{sidebar(lang,prefix)}<main id="main">{publications(lang) if is_pubs else home(lang)}</main></div>
<footer class="page-footer"><div>© 2026 Chao Ren · 任超 &nbsp; <span>{t['updated']}</span></div><a class="back-top" href="#top">{t['top']}</a></footer></body></html>'''

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT/'zh').mkdir(parents=True)
    shutil.copytree(ROOT/'assets', OUT/'assets', ignore=shutil.ignore_patterns('bib', 'publications.bib'))
    (OUT/'assets/bib').mkdir(exist_ok=True)
    for p in PAPERS:
        (OUT/'assets/bib'/f'{p["id"]}.bib').write_text(bibtex(p)+'\n')
    (OUT/'assets/publications.bib').write_text('\n\n'.join(bibtex(p) for p in PAPERS)+'\n')
    for lang in ['en','zh']:
        for pub in [False,True]:
            target=OUT/('zh' if lang=='zh' else '')/('publications.html' if pub else 'index.html')
            target.write_text(page(lang,pub))
    aliases={'publication.html':'publications.html','publication-simple.html':'index.html#publications','competitionAwards.html':'index.html#awards','professionalServices.html':'index.html#service','researchExperiences.html':'index.html#research','news.html':'index.html#news'}
    for old,new in aliases.items():
        (OUT/old).write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chao Ren</title><link rel="canonical" href="{BASE+new}"><meta http-equiv="refresh" content="0;url={new}"><p>This page has moved. <a href="{new}">Continue to Chao Ren’s website</a>.</p></html>')
    (OUT/'.nojekyll').touch()
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+p+'</loc><lastmod>2026-12-09</lastmod></url>' for p in ['index.html','publications.html','zh/index.html','zh/publications.html'])+'</urlset>')
    (OUT/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Chao Ren</title><style>body{max-width:600px;margin:15vh auto;padding:25px;font:18px/1.7 system-ui;color:#182d42}a{color:#174f79}</style><h1>Page not found</h1><p>页面未找到。</p><p><a href="/">English homepage</a> · <a href="/zh/">中文主页</a></p></html>')
    print(f'Built 4 bilingual pages, {len(PAPERS)} publications, {sum(p["selected"] for p in PAPERS)} selected papers.')

if __name__=='__main__': build()
