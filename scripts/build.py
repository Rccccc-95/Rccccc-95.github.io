#!/usr/bin/env python3
"""Build the bilingual static site using Python's standard library only."""
from pathlib import Path
import html
import json
import re
import shutil
from counter_snapshot import snapshot

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
BASE = 'https://rccccc-95.github.io/'
SCHOLAR = 'https://scholar.google.com/citations?user=PqMIN74AAAAJ&hl=en&sortby=pubdate'
EMAILS = ['renchao@aircas.ac.cn', 'renc0003@e.ntu.edu.sg']
PROFILE = json.loads((ROOT / 'data/profile.json').read_text())
PAPERS = sorted(json.loads((ROOT / 'data/publications.json').read_text()), key=lambda p: -p['year'])
IMAGE_FILE = ROOT / 'data/paper-images.json'
PAPER_IMAGES = json.loads(IMAGE_FILE.read_text()) if IMAGE_FILE.exists() else {}
METRICS_FILE = ROOT / 'data/journal-metrics.json'
JOURNAL_METRICS = json.loads(METRICS_FILE.read_text()) if METRICS_FILE.exists() else {}
FELLOWS_FILE = ROOT / 'data/mentor-fellows.json'
MENTOR_FELLOWS = json.loads(FELLOWS_FILE.read_text()) if FELLOWS_FILE.exists() else {}
VISITOR_MAP = json.loads((ROOT / 'data/visitor-map.json').read_text())
ATLAS = json.loads((ROOT / 'assets/visitor-atlas.json').read_text())
E = lambda value: html.escape(str(value), quote=True)

PAPER_NOTES = json.loads((ROOT / 'data/selected-paper-notes.json').read_text())

TEXT = {
'en': {'home':'About','research':'Research','publications':'Publications','experience':'Experience','service':'Service','contact':'Join us','skip':'Skip to content','menu':'Menu','eyebrow':'Information science · Intelligent systems','news':'Recent updates','selected':'Selected publications','all':'All publications','education':'Education','awards':'Honors & awards','work':'Academic appointments','email':'Get in touch','opportunity':'Prospective students','invitation':'I welcome motivated students interested in information science and intelligent systems.','learn':'Explore opportunities','ucas':'UCAS profile','location':'Chinese Academy of Sciences','search':'Search publications','placeholder':'Title, author, venue, or keyword…','year':'Year','topic':'Research area','type':'Type','any':'All','reset':'Reset filters','none':'No publications match these filters. Try another keyword or reset the filters.','bib':'Download BibTeX','paper':'Paper','scholarsearch':'Scholar search','accepted':'Accepted','summary':'Work in federated learning, quantum computing, trustworthy AI, and intelligent energy systems.','scholarnote':'For the latest complete record, visit Google Scholar.','yearnote':'Journal issue years are used where verified; acceptance-year records are explicitly marked.','programs':'Graduate programs','updated':'Updated December 2026','top':'Back to top','publicnote':'Selected papers are highlighted on the homepage.','filtercount':'publications','nojs':'All publications are available below. Enable JavaScript to use search and filters.','early':'Online first','topics':{'quantum':'Quantum computing','federated':'Federated learning','energy':'Energy & smart grids','trustworthy':'Trustworthy AI','foundation':'Foundation models'},'types':{'journal':'Journal','conference':'Conference','preprint':'Preprint'}},
'zh': {'home':'关于我','research':'研究方向','publications':'学术论文','experience':'学术经历','service':'学术服务','contact':'招生信息','skip':'跳转至正文','menu':'菜单','eyebrow':'信息科学 · 智能系统','news':'近期动态','selected':'代表性论文','all':'全部论文','education':'教育背景','awards':'荣誉与奖励','work':'工作经历','email':'邮件联系','opportunity':'招生与交流','invitation':'欢迎对信息科学与智能系统感兴趣、积极主动的同学加入。','learn':'查看招生信息','ucas':'中国科学院大学','location':'中国科学院','search':'检索论文','placeholder':'输入论文标题、作者、期刊或关键词…','year':'年份','topic':'研究主题','type':'论文类型','any':'全部','reset':'重置筛选','none':'没有符合条件的论文，请尝试其他关键词或重置筛选。','bib':'下载 BibTeX','paper':'论文链接','scholarsearch':'学术搜索','accepted':'录用','summary':'研究涵盖空天地遥感、联邦学习、量子计算、可信人工智能，以及智能能源与通信系统。','scholarnote':'最新完整成果请参阅 Google Scholar。','yearnote':'已核实的期刊论文按正式卷期年份列出；仅确认录用年份的条目已单独标注。','programs':'招生专业','updated':'更新于 2026 年 12 月','top':'返回顶部','publicnote':'首页展示部分代表性论文。','filtercount':'篇论文','nojs':'以下展示全部论文，启用 JavaScript 后可使用检索与筛选。','early':'在线发表','topics':{'quantum':'量子计算','federated':'联邦学习','energy':'能源与智能电网','trustworthy':'可信人工智能','foundation':'大模型'},'types':{'journal':'期刊','conference':'会议','preprint':'预印本'}}}

RESEARCH_TOPICS = ('federated', 'foundation', 'aerospace', 'energy', 'quantum')
TEXT['en']['topics'] = {'federated': 'Distributed intelligence', 'foundation': 'Foundation models & agents',
                       'aerospace': 'Space–air–ground remote sensing', 'energy': 'Electrical engineering & smart grids',
                       'quantum': 'Quantum computing', 'trustworthy': 'Trustworthy AI', 'communications': 'Communications & information theory'}
TEXT['zh']['topics'] = {'federated': '分布式协同智能', 'foundation': '大模型与智能体', 'aerospace': '空天地遥感',
                       'energy': '电气工程与智能电网', 'quantum': '量子计算', 'trustworthy': '可信人工智能', 'communications': '通信与信息论'}
TEXT['en']['summary'] = 'These publications cover distributed intelligence, foundation models and agents, space–air–ground remote sensing, electrical engineering and smart grids, and quantum computing.'
TEXT['zh']['summary'] = '论文涵盖分布式协同智能、大模型与智能体、空天地遥感、电气工程与智能电网、量子计算等方向。'
for lang in TEXT:
    TEXT[lang]['preprint'] = '预印本' if lang == 'zh' else 'Preprint'
    TEXT[lang]['cofirst'] = '共同第一作者' if lang == 'zh' else 'Co-first author'
    TEXT[lang]['first'] = '第一作者' if lang == 'zh' else 'First author'
    TEXT[lang]['authorship'] = '作者身份' if lang == 'zh' else 'Authorship'
    TEXT[lang]['corresponding'] = '通讯作者' if lang == 'zh' else 'Corresponding author'
    TEXT[lang]['other'] = '其他作者' if lang == 'zh' else 'Other author'
    TEXT[lang]['figure'] = '原文配图' if lang == 'zh' else 'Article figure'
    TEXT[lang]['eyebrow'] = '分布式智能 · 基础模型 · 空天地 · 电气工程 · 量子计算' if lang == 'zh' else 'Distributed intelligence · Foundation models · Space–air–ground · Electrical engineering · Quantum computing'
    TEXT[lang]['projects'] = '科研项目' if lang == 'zh' else 'Research projects'
    TEXT[lang]['contributions'] = '相关研究工作' if lang == 'zh' else 'Related research'
    TEXT[lang]['teaching'] = '教学经历' if lang == 'zh' else 'Teaching'
    TEXT[lang]['viewlist'] = '查看条目' if lang == 'zh' else 'View entries'
    TEXT[lang]['invitation'] = '欢迎就相关研究与申请事宜邮件交流。' if lang == 'zh' else 'Please feel free to email me about research interests and study opportunities.'
    TEXT[lang]['scholarnote'] = '更多论文与更新请参阅 Google Scholar。' if lang == 'zh' else 'Further records and updates are available on Google Scholar.'

def metrics_note(lang):
    text = ('JIF 与 JCR 分区为所列年份的期刊指标，并非单篇论文的评价。展开各条指标可查看统计口径和来源；会议论文与预印本不适用。'
            if lang == 'zh' else
            'JIF and JCR quartiles describe the journal in the stated year, rather than the individual paper. Expand each entry for the reporting basis and sources. These metrics do not apply to conference papers or preprints.')
    return f'<p class="metrics-note">{text}</p>'

def journal_metrics_html(paper, lang):
    zh = lang == 'zh'
    if paper['type'] != 'journal':
        kind = ('会议论文' if paper['type'] == 'conference' else '预印本') if zh else ('conference paper' if paper['type'] == 'conference' else 'preprint')
        text = f'JIF / JCR：不适用（{kind}）' if zh else f'JIF / JCR: not applicable ({kind})'
        return f'<p class="pub-metrics metrics-na">{text}</p>'
    metric = JOURNAL_METRICS.get(paper['venue'], {})
    year = metric.get('metricYear')
    jif = metric.get('jif')
    quartiles = metric.get('quartiles', [])
    quartile = metric.get('quartileSummary') or ' / '.join(sorted({q['quartile'] for q in quartiles}))
    unavailable = '未核实' if zh else 'not verified'
    jif_label = f'JIF ({year}): {jif:.1f}' if jif is not None and year else f'JIF: {unavailable}'
    jcr_year = metric.get('quartileYear', year)
    jcr_label = f'JCR: {quartile}' if quartile and jcr_year else f'JCR: {unavailable}'
    detail = []
    if metric.get('jcrReleaseYear'):
        detail.append(f'<p>{metric["jcrReleaseYear"]} 年发布的 Journal Citation Reports。</p>' if zh else f'<p>Journal Citation Reports, {metric["jcrReleaseYear"]} release.</p>')
    if metric.get('yearBasis') == 'release-year-inference':
        detail.append('<p>该机构表按发布年命名；2025 统计年份依据其 2026 版 JCR 口径及与出版社记录的对照确定。</p>' if zh else '<p>The table is labelled by release year. The 2025 data year is inferred from its 2026 JCR release and cross-checks with publisher records.</p>')
    if quartiles:
        detail.append('<ul>' + ''.join(f'<li>{E(q["category"])}: {E(q["quartile"])}</li>' for q in quartiles) + '</ul>')
    elif quartile:
        detail.append('<p>分区按所链接来源中的 JCR 指标记录列出；该来源未逐一列出学科类别。</p>' if zh else '<p>The JCR quartile follows the linked metric record; the source does not list individual subject categories.</p>')
    if jif is None or not quartile:
        detail.append('<p>未列出的指标尚无可公开核实的数据。</p>' if zh else '<p>Metrics left unlisted have not been verified from a publicly accessible source.</p>')
    sources = metric.get('sources', [])
    if sources:
        detail.append('<ul class="metric-sources">' + ''.join(f'<li><a href="{E(s["url"])}">{E(s["label"])}</a></li>' for s in sources) + '</ul>')
    return f'<details class="pub-metrics metric-details" data-metric-year="{E(year or "")}"><summary aria-describedby="pub-{E(paper["id"])}">{E(jif_label)} <span aria-hidden="true">·</span> {E(jcr_label)}{icon("down")}</summary><div>{"".join(detail)}</div></details>'

def mentor_html(name):
    honors = MENTOR_FELLOWS.get(name, {}).get('honors', [])
    if not honors:
        return E(name)
    labels = ', '.join(f'<a href="{E(honor["sourceUrl"])}">{E(honor["label"])}</a>' for honor in honors)
    return f'{E(name)} <span class="mentor-honor">({labels})</span>'

def bibtex(p):
    kind = 'inproceedings' if p['type'] == 'conference' else 'article'
    authors = p['authors'].replace(', and ', ', ').replace(' & ', ', ').replace(', ', ' and ')
    fields = {'title': '{' + p['title'] + '}', 'author': authors, 'booktitle' if kind == 'inproceedings' else 'journal': p['venue'], 'year': p['year'], 'url': p['url']}
    for source, target in [('volume', 'volume'), ('issue', 'number'), ('pages', 'pages'), ('articleNumber', 'eid')]:
        if p.get(source): fields[target] = p[source]
    if p.get('doi'): fields['doi'] = p['doi']
    if p.get('note'): fields['note'] = p['note']
    return '@' + kind + '{ren-' + p['id'] + ',\n' + ',\n'.join('  ' + key + ' = {' + str(value).replace('&', r'\&') + '}' for key, value in fields.items()) + '\n}'

def icon(kind):
    shapes = {
        'mail': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m3 6 9 7 9-7"/>',
        'scholar': '<path d="m1 9 11-6 11 6-11 6-11-6Z M5 12v6c4 3 10 3 14 0v-6 M22 9v9"/>',
        'university': '<path d="M2 9h20L12 3 2 9Zm3 3v6m5-6v6m4-6v6m5-6v6M2 21h20"/>',
        'code': '<path d="m7 6-5 6 5 6M17 6l5 6-5 6m-3-15-4 18"/>',
        'arrow': '<path d="M4 12h16m-6-6 6 6-6 6"/>',
        'external': '<path d="M5 19 19 5M7 5h12v12"/>',
        'down': '<path d="m6 9 6 6 6-6"/>',
        'cursor': '<path d="M7 7 12 22l3-7 7-3L7 7Zm-3-3L2 2m6 1V1M3 8H1m11-4 2-2M4 12l-2 2"/>',
        'tap': '<path d="M8 12V6a2 2 0 0 1 4 0v6-2a2 2 0 0 1 4 0v2a2 2 0 0 1 4 0v3a7 7 0 0 1-7 7c-4 0-5-2-7-5l-3-5c0-2 2-3 5 0ZM4 7a6 6 0 0 1 12-1"/>',
        'pin': '<path d="m15 3 6 6-2 2-1-1-5 5v4l-8-8h4l5-5-1-1 2-2ZM9 15l-6 6"/>',
        'award': '<circle cx="12" cy="8" r="6"/><path d="m8 13-2 9 6-3 6 3-2-9"/>',
        'book': '<path d="M2 4q5-2 10 1 5-3 10-1v15q-5-2-10 1-5-3-10-1ZM12 5v15"/>',
        'list': '<path d="M8 5h13M8 12h13M8 19h13M3 5h1m-1 7h1m-1 7h1"/>',
        'folder': '<path d="M2 19V5h7l3 3h10v11H2ZM2 11h20"/>',
        'people': '<circle cx="9" cy="8" r="3.7"/><path d="M2 21v-2c0-7 14-7 14 0v2M16 5q6 3 0 6m1 4q5 0 5 5"/>',
        'learn': '<path d="M2 4h20v13H2ZM12 17v4M7 21h10M6 13l4-4 3 3 5-5"/>',
        'search': '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
    }
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{shapes[kind]}</svg>'


def hover_hint(lang):
    desktop = ('<b>鼠标悬停展开</b>，移开自动收起。点击箭头可固定。' if lang == 'zh'
               else '<b>Hover for details.</b> Move away to close. Click the arrow to keep open.')
    touch = '点按带箭头的条目展开或收起。' if lang == 'zh' else 'Tap an arrow to show or hide details.'
    return (f'<div class="interaction-key"><span class="for-mouse">{icon("cursor")}<span>{desktop}</span></span>'
            f'<span class="for-touch">{icon("tap")}{touch}</span></div>')


def preview_label(lang, label):
    zh = lang == 'zh'
    return (f'<span class="closed-label">{E(label)}</span>'
            f'<span class="preview-label">{icon("pin")}{"点击固定" if zh else "Keep open"}</span>'
            f'<span class="pinned-label">{"收起" if zh else "Close"}</span>{icon("down")}')


def masthead(lang, archive=False):
    t = TEXT[lang]
    name = '任超 <span lang="en">Chao Ren</span>' if lang == 'zh' else 'Chao Ren <span lang="zh-CN">任超</span>'
    fields = []
    for topic, label in zip(RESEARCH_TOPICS, t['eyebrow'].split(' · '), strict=True):
        description = f'{label}相关论文' if lang == 'zh' else f'{label} publications'
        fields.append(f'<a href="publications.html?topic={topic}" aria-label="{E(description)}">{E(label)}</a>')
    return (f'<div class="masthead"><h1>{t["publications"] if archive else name}</h1>'
            f'<div class="eyebrow">{"".join(fields)}</div></div>')


def sidebar(lang, prefix, archive):
    p, t = PROFILE[lang], TEXT[lang]
    zh = lang == 'zh'
    identity = '任超 <span>Chao Ren</span>' if zh else 'Chao Ren <span>任超</span>'
    lab, honor = E(p['lab']), E(p['honor'])
    if zh:
        lab = lab.replace('国家级重点实验室（TCAT）', '<span class="lab-term">国家级重点实验室（TCAT）</span>')
        honor = honor.replace('青年人才', '<wbr>青年人才')
    page_name = f'<a class="profile-name" href="index.html">{identity}</a>' if archive else ''
    emails = ''.join(f'<a class="email" href="mailto:{E(address)}">{icon("mail")}{E(address)}</a>' for address in EMAILS)
    links = [('scholar', SCHOLAR, 'Google Scholar'),
             ('university', 'https://people.ucas.ac.cn/~renchao', t['ucas']),
             ('code', 'https://github.com/Rccccc-95', 'GitHub')]
    profiles = ''.join(f'<a href="{E(url)}">{icon(glyph)}{label}{icon("external")}</a>' for glyph, url, label in links)
    return f'''<aside class="profile" aria-label="{'个人信息' if zh else 'Profile'}">
<div class="portrait-mat"><img class="portrait" src="{prefix}assets/portrait.jpg" alt="Chao Ren / 任超" width="180" height="224" fetchpriority="high"></div>
<div class="profile-text">{page_name}<p class="profile-role">{E(p['role'])}</p>
<div class="profile-institution"><p class="profile-affiliation">{E(p['affiliation'])}</p><p class="profile-lab">{lab}</p></div>
<p class="profile-honor">{icon("award")}<span>{honor}</span></p></div>
<div class="profile-links">{emails}<div class="networks">{profiles}</div></div>
</aside>'''


def citation_html(p, lang):
    prefix = '../' if lang == 'zh' else ''
    copy_label = '复制' if lang == 'zh' else 'Copy'
    return f'''<details class="citation-box"><summary aria-describedby="pub-{E(p['id'])}">BibTeX{icon("down")}</summary><div class="citation-body"><pre>{E(bibtex(p))}</pre><div class="citation-actions"><a href="{prefix}assets/bib/{E(p['id'])}.bib" download>{TEXT[lang]['bib']}</a><button type="button" class="copy-citation" hidden>{copy_label}</button><span class="copy-feedback" role="status"></span></div></div></details>'''


def authorship(p):
    roles = []
    if p.get('firstAuthor') or p.get('coFirstAuthor'):
        roles.append('first')
    if p.get('correspondingAuthor'):
        roles.append('corresponding')
    return roles or ['other']


def paper_html(p, lang, searchable=False):
    zh = lang == 'zh'
    t = TEXT[lang]
    prefix = '../' if zh else ''
    attrs = ''
    if searchable:
        keywords = ' '.join(TEXT[key]['topics'].get(topic, topic) for key in ['en', 'zh'] for topic in p['topics'])
        search_text = ' '.join([p['title'],p['authors'],p['venue'],p['shortVenue'],str(p['year']),p.get('doi',''),keywords, 'power energy systems 电力与能源系统' if 'energy' in p['topics'] else '', 'federated distributed learning 联邦与分布式学习' if 'federated' in p['topics'] else ''])
        attrs = f' data-publication data-year="{p["year"]}" data-topics="{E(" ".join(p["topics"]))}" data-type="{E(p["type"])}" data-authorship="{E(" ".join(authorship(p)))}" data-search="{E(search_text.lower())}"'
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
    citation = citation_html(p,lang)
    meta = f'<div class="pub-badge">{E(p["shortVenue"])}<span>{date}{p["year"]}</span></div>'
    thumb = brief = ''
    if not searchable and p['id'] in PAPER_IMAGES:
        fig = PAPER_IMAGES[p['id']]
        brief_label = '研究简述' if zh else 'Research note'
        brief = f'<details class="paper-brief"><summary aria-describedby="pub-{E(p["id"])}">{brief_label}{icon("down")}</summary><p class="paper-note">{E(PAPER_NOTES[p["id"]][lang])}</p></details>'
        alt = fig['altZh'] if lang == 'zh' else fig['altEn']
        thumb = f'<a class="pub-thumbnail" href="{E(fig["sourceUrl"])}" title="{E(fig["credit"])}"><img src="{prefix}{E(fig["path"])}" alt="{E(alt)}" width="160" height="112" loading="lazy" decoding="async"></a>'
    links = f'<a href="{E(p["url"])}">{label}</a>'
    preprint = p.get('arxivUrl') or p.get('preprintUrl')
    if preprint and preprint != p['url']:
        preprint_label = 'arXiv' if 'arxiv.org/' in preprint else ('作者版本' if lang == 'zh' else 'Manuscript')
        links += f'<a href="{E(preprint)}">{preprint_label}</a>'
    author_note = ''
    if searchable and p['type'] == 'preprint':
        author_note = f'<span class="author-role preprint-label">{t["preprint"]}</span>'
    for role in authorship(p):
        if role == 'other':
            continue
        key = 'cofirst' if role == 'first' and p.get('coFirstAuthor') else role
        author_note += f'<span class="author-role role-{role}">{t[key]}</span>'
    topic_tags = '<div class="pub-topics">'+''.join(f'<span>{E(t["topics"][topic])}</span>' for topic in p['topics'])+'</div>'
    venue = f'<em>{E(p["venue"])}</em>'
    if p.get('volume'):
        venue += f', <strong>{E(p["volume"])}</strong>'
        if p.get('issue'):
            venue += f'({E(p["issue"])})'
    locator = p.get('pages') or p.get('articleNumber')
    if locator:
        venue += f', {E(locator)}'
    cls = 'publication' if searchable else 'publication featured-publication'
    return f'''<li class="{cls}"{attrs}><div class="pub-visual">{thumb}{meta}</div><div class="pub-content"><a class="pub-title" id="pub-{p['id']}" href="{E(p['url'])}" lang="en">{E(p['title'])}</a><p class="pub-authors" lang="en">{authors}</p><p class="pub-venue" lang="en">{venue}</p>{author_note}{note}{topic_tags}<div class="paper-actions"><div class="pub-links">{links}</div>{brief}{citation}{journal_metrics_html(p, lang)}</div></div></li>'''

def timeline(items, lang):
    rows = []
    detail = preview_label(lang, '详情' if lang == 'zh' else 'Details')
    for item in items:
        mentors = ''
        if item.get('mentors'):
            names = ' · '.join(mentor_html(name) for name in item['mentors'])
            mentors = f'<p class="mentors"><span>{E(item["mentorLabel"])}</span> {names}</p>'
        position = E(item.get('role', item.get('degree')))
        key = ("work-" if "role" in item else "study-") + str(len(rows) + 1)
        rows.append(f'''<li><time>{E(item["period"])}</time><div class="record">
<h3 class="position" id="{key}">{position}</h3><p class="institution">{E(item["institution"])}</p>{mentors}
<details class="timeline-entry"><summary aria-describedby="{key}">{detail}</summary><p class="detail">{E(item["detail"])}</p></details></div></li>''')
    return '<ol class="timeline">' + ''.join(rows) + '</ol>'


def service_group(group, lang, heading=True):
    title = f'<h3 id="group-{E(group["id"])}">{E(group["title"])}</h3>' if heading else ''
    description = f'<p>{E(group["description"])}</p>' if group.get('description') else ''
    items = group.get('items', [])
    rows = []
    for item in items:
        period = f'<time>{E(item["period"])}</time>' if item.get('period') else ''
        detail = f'<p>{E(item["detail"])}</p>' if item.get('detail') else ''
        rows.append(f'<li><div class="service-item-heading"><strong>{E(item["title"])}</strong>{period}</div>{detail}</li>')
    compact = group.get('id') in {'reviewing', 'program-committees'}
    listing = '<ul class="service-items' + (' compact-service-items' if compact else '') + '">' + ''.join(rows) + '</ul>' if rows else ''
    if heading and items:
        listing = f'<details class="service-disclosure"><summary aria-describedby="group-{E(group["id"])}">{preview_label(lang, TEXT[lang]["viewlist"] + " (" + str(len(items)) + ")")}</summary>{listing}</details>'
    return f'<article class="service-group" id="service-{E(group.get("id", "other"))}">{title}{description}{listing}</article>'

def projects_html(profile):
    rows = []
    for project in profile.get('projects', []):
        rows.append(f'<li><time>{E(project["period"])}</time><div><h3>{E(project["title"])}</h3><p class="project-sponsor">{E(project["sponsor"])}</p><span class="project-role">{E(project["role"])}</span><p>{E(project["description"])}</p></div></li>')
    note = f'<p class="section-description">{E(profile["projectsNote"])}</p>' if profile.get('projectsNote') else ''
    return note + '<ul class="project-list">' + ''.join(rows) + '</ul>'

def section(id, title, content, extra=''):
    return f'<section class="section" id="{id}" aria-labelledby="heading-{id}"><div class="section-head"><h2 id="heading-{id}">{title}</h2>{extra}</div>{content}</section>'

def news_date(date, lang):
    if '-' not in date:
        year = int(date)
        return f'{year}年' if lang == 'zh' else str(year)
    year, month = map(int, date.split('-'))
    if lang == 'zh':
        return f'{year}年{month}月'
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return f'{names[month-1]} {year}'


def home(lang):
    p, t = PROFILE[lang], TEXT[lang]
    zh = lang == 'zh'
    content = f'<section class="intro" id="about">{masthead(lang)}'
    content += f'<div class="intro-head"><h2>{"个人简介" if zh else "Biography"}</h2></div>'
    content += ''.join(f'<p class="lead">{E(b)}</p>' for b in p['bio'])
    content += f'''<div class="opportunity-strip">{icon("scholar")}<div><strong>{t["opportunity"]}</strong> <span>{t["invitation"]}</span></div><a href="#contact">{t["learn"]}{icon("arrow")}</a></div></section>'''
    sections = [('publications','selected','book'),('projects','projects','folder'),('teaching','teaching','learn'),('service','service','people')]
    content += '<nav class="section-links" aria-label="'+('页面目录' if zh else 'Page sections')+'">'+''.join(f'<a href="#{key}">{icon(symbol)}{t[label]}</a>' for key, label, symbol in sections)+'</nav>'
    expand = '展开全部经历' if zh else 'Expand all entries'
    collapse = '收起全部经历' if zh else 'Collapse all entries'
    toggle = f'<button hidden type="button" class="timeline-toggle" data-expand="{expand}" data-collapse="{collapse}" aria-controls="experience education">{expand}</button>'
    content += section('experience',t['work'],hover_hint(lang) + timeline(p['experience'],lang),toggle)
    content += section('education',t['education'],hover_hint(lang) + timeline(p['education'],lang))


    news = '<ul class="news-list">' + ''.join(f'<li><time datetime="{E(n["date"])}">{news_date(n["date"],lang)}</time><div>'+ (f'<a href="{E(n["url"])}">{E(n["text"])}</a>' if n.get('url') else E(n['text'])) + '</div></li>' for n in p['news']) + '</ul>'
    content += section('news',t['news'],news)
    related = '相关论文' if lang == 'zh' else 'Related papers'
    cards = []
    for area in p['research']:
        topic = area['topic']
        tags = ''.join(f'<span class="tag">{E(tag)}</span>' for tag in area['tags'])
        cards.append(f'<article class="research-item" id="research-{topic}"><h3>{E(area["title"])}</h3><p>{E(area["description"])}</p><div class="tags">{tags}</div><a class="topic-link" href="publications.html?topic={topic}" aria-label="{E(area["title"])} · {related}">{related}</a></article>')
    research = '<div class="research-grid">' + ''.join(cards) + '</div>'
    if p.get('contributions'):
        research += f'<div class="contributions"><h3>{t["contributions"]}</h3><div class="contribution-list">'
        for item in p['contributions']:
            links = ''.join(f'<a href="{E(link["url"])}">{E(link["label"])}</a>' for link in item.get('links', []))
            research += f'<article id="work-{item["topic"]}"><h4>{E(item["title"])}</h4><p>{E(item["description"])}</p><div class="contribution-links">{links}</div></article>'
        research += '</div></div>'
    if p.get('applications'):
        application = p['applications']
        research += f'<div class="applications"><h3>{E(application["title"])}</h3><p>{E(application["description"])}</p><div class="tags">'+''.join(f'<span class="tag">{E(area)}</span>' for area in application['areas'])+'</div></div>'
    content += section('research',t['research'],research)
    content += section('publications',t['selected'],hover_hint(lang) + metrics_note(lang)+'<ul class="publication-list">'+''.join(paper_html(p,lang) for p in sorted((p for p in PAPERS if p['selected']), key=lambda p: p.get('selectedOrder', 99)))+'</ul>',f'<a href="publications.html">{t["all"]}</a>')
    if p.get('projects'):
        content += section('projects',t['projects'],projects_html(p))
    awards = '<ul class="award-list">'+''.join(f'<li><time>{E(a["year"])}</time><div><strong>{E(a["title"])}</strong><p>{E(a["detail"])}</p></div></li>' for a in p['awards'])+'</ul>'
    content += section('awards',t['awards'],awards)
    teaching_groups = [group for group in p['service'] if group.get('id') == 'teaching']
    if teaching_groups:
        content += section('teaching',t['teaching'],'<div class="service-list teaching-list">'+''.join(service_group(group,lang,group.get('id') != 'teaching') for group in teaching_groups)+'</div>')
    content += section('service',t['service'],hover_hint(lang) + '<div class="service-list">'+''.join(service_group(group,lang) for group in p['service'] if group not in teaching_groups)+'</div>')
    r=p['recruiting']
    contact_links = '<div class="contact-emails">'+''.join(f'<a class="button secondary" href="mailto:{E(address)}">{E(address)}</a>' for address in EMAILS)+'</div>'
    content += f'<section class="recruiting" id="contact"><div class="eyebrow">{t["opportunity"]}</div><h2>{E(r["title"])}</h2>'+''.join(f'<p>{E(v)}</p>' for v in r['paragraphs'])+f'<h3>{t["programs"]}</h3><ul class="degree-programs">'+''.join(f'<li><strong>{E(code)}</strong><span> · {E(name)}</span></li>' for code,name in (v.split(' · ',1) for v in r['programs']))+f'</ul>{contact_links}</section>'
    return content

def publications(lang):
    t = TEXT[lang]
    content=f'<section class="publications-heading">{masthead(lang,True)}<p>{t["summary"]} {t["scholarnote"]}</p><div class="archive-links"><a class="button secondary" href="{E(SCHOLAR)}">Google Scholar</a> <a class="button secondary" href="{("../" if lang=="zh" else "")}assets/publications.bib" download>{t["bib"]}</a></div></section>'
    content+=f'<div class="publication-tools"><div class="search-heading"><label class="search-label" for="publication-search">{t["search"]}</label><button type="button" id="reset-filters">{t["reset"]}</button></div><input class="search-field" type="search" id="publication-search" placeholder="{t["placeholder"]}" autocomplete="off"><div class="filter-row">'
    for key, options in [('year',[(str(y),str(y)) for y in sorted(set(p['year'] for p in PAPERS),reverse=True)]),('topic',list(t['topics'].items())),('type',list(t['types'].items())),
                         ('authorship', [(r,t[r]) for r in ('first', 'corresponding', 'other')])]:
        content+=f'<label>{t[key]}<select id="{key}-filter"><option value="">{t["any"]}</option>'+''.join(f'<option value="{v}">{label}</option>' for v,label in options)+'</select></label>'
    content+=f'</div></div><noscript><p class="no-js-note">{t["nojs"]}</p></noscript><p class="results-status" id="results-status" aria-live="polite">{len(PAPERS)} {t["filtercount"]}</p><p class="role-note" id="role-note" hidden></p><p class="section-intro">{t["yearnote"]}</p><p class="empty-state" id="no-results" hidden>{t["none"]}</p>'
    content += metrics_note(lang) + hover_hint(lang)
    for year in sorted(set(p['year'] for p in PAPERS),reverse=True):
        content+=f'<section class="year-group" id="year-{year}"><h2 class="year-heading">{year}</h2><ul class="publication-list">'+''.join(paper_html(p,lang,True) for p in PAPERS if p['year']==year)+'</ul></section>'
    return content

def visitor_map_html(lang, summary):
    zh = lang == 'zh'
    prefix = '../' if zh else ''
    title = '访客分布' if zh else 'Visitor map'
    label = '次访问' if zh else 'visits'
    source_label = '按国家汇总' if zh else 'Visits by country'
    since = '自 2026 年 12 月 9 日起' if zh else 'Since 9 December 2026'
    method = '统计说明' if zh else 'How visits are counted'
    note = ('每次打开或刷新页面均计一次。实时服务可用时，本栏每 3 秒同步一次。若服务无法访问，则显示带日期的站内汇总。未能送达的访问可能无法计入，自动同步和重试不会重复计数。中国的统计包含香港、澳门和台湾地区。'
            '浏览器向 GeoJS 查询 IP 所在的省、市或地区，结果可能受网络出口影响。统计库仅保存地区累计次数和粗略位置，不保存完整 IP。'
            '缺少定位信息的访问只计入国家汇总。浏览器发送 DNT 或 GPC 隐私信号时不参与统计。' if zh else
            'Each page load or reload counts once. While visible, this section checks the live counter every 3 seconds. If the service is unreachable, the page shows a dated copy of the totals. Visits that cannot reach the service may be missed. Automatic updates and retries do not add visits. '
            'Figures for China include Hong Kong, Macao and Taiwan. '
            'Your browser contacts GeoJS for a local IP estimate, which may reflect your network gateway. Only geographic totals and approximate locations are stored. '
            'Full IP addresses are never stored in the statistics database. Visits without a local estimate appear only in the country totals. We skip counting when your browser sends DNT or GPC signals.')
    fallback = '正在显示最近的汇总数据，连接恢复后将自动更新。' if zh else 'Showing saved totals. Live updates will resume when available.'
    retry = '立即重试' if zh else 'Retry now'
    private_note = '浏览器已发送隐私信号，本次访问不计入总数。' if zh else 'Your browser has opted out. This visit is not counted.'
    no_script = '请启用 JavaScript 查看实时访问统计。' if zh else 'Enable JavaScript to view live statistics.'
    synced = '数据更新时间' if zh else 'Time of last update'
    stamp = summary['asOf'][:16].replace('T', ' ') + ' UTC'
    saved = ('截至 ' if zh else 'As of ') + stamp
    snapshot_json = json.dumps(summary, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    labels = []
    peak = max(summary['byArea'].values())
    for code, count in sorted(summary['byArea'].items(), key=lambda kv: (-kv[1], kv[0])):
        name = E(VISITOR_MAP['names'][lang].get(code, code))
        level = int(4 * ((count - 1) / max(peak - 1, 1))**0.5 + 0.5)
        labels.append(f'<li data-area="{code}" data-level="{level}"><span>{name}</span><i aria-hidden="true" style="--share:{count/peak:.4f}"></i><b>{count}</b></li>')
    names = json.dumps(VISITOR_MAP['names'][lang], ensure_ascii=False, separators=(',',':'))
    low, high = ('较少', '较多') if zh else ('Fewer visits', 'More visits')
    legend = ''.join(f'<i data-level="{n}"></i>' for n in range(5))
    codes = json.dumps(sorted(ATLAS['places']),separators=(',',':'))
    locations_title = '省市及地区分布' if zh else 'Provinces, cities and regions'
    local_info = '仅显示可定位的访问' if zh else 'Only visits with local estimates are mapped'
    return f'''<section class="visitor-stats" id="visitor-map" aria-labelledby="visitor-heading" data-endpoint="{E(VISITOR_MAP['endpoint'])}" data-summary="{prefix}visitor-summary.json">
<div class="visitor-copy">
<div class="visitor-title"><h2 id="visitor-heading">{title}</h2><span aria-live="polite" aria-atomic="true"><strong id="visit-count">{summary['visits']}</strong> {label}</span><span class="visitor-sync" data-state="saved" title="{synced}">{saved}</span></div>
<p class="visitor-period">{source_label} · {since}</p>
<ol class="visitor-list" aria-label="{source_label}">{''.join(labels)}</ol>
<p class="visitor-period visitor-private" hidden>{private_note}</p>
<noscript><p class="visitor-period">{no_script}</p></noscript>
<p class="visitor-fallback" role="status" hidden>{fallback} <button type="button" class="visitor-retry" hidden>{retry}</button></p>
<details class="visitor-method"><summary>{method}{icon('down')}</summary><p>{note}</p></details>
</div>
<div class="visitor-world">
<div class="location-heading"><h3>{locations_title}</h3><span class="mapped-count">{local_info}</span></div>
<div class="visitor-plot" aria-hidden="true">
<img class="visitor-map" src="{prefix}assets/visitor-world.svg?v=20261221a" alt="" width="720" height="364" loading="lazy">
<svg viewBox="0 0 360 182" class="visitor-markers"></svg>
<span class="map-label" hidden></span>
</div>
<div class="visitor-legend" hidden><span>{low}</span>{legend}<span>{high}</span></div>
<details class="location-details" hidden><summary>{"查看省市明细" if zh else "View locations"}{icon("down")}</summary>
<ol class="location-list"></ol></details>
</div>
<script type="application/json" id="visitor-snapshot">{snapshot_json}</script>
<script type="application/json" id="visitor-names">{names}</script>
<script type="application/json" id="visitor-areas">{codes}</script>
</section>'''


def page(lang, is_pubs, summary):
    t, p = TEXT[lang], PROFILE[lang]
    prefix='../' if lang=='zh' else ''
    filename='publications.html' if is_pubs else 'index.html'
    path=('zh/' if lang=='zh' else '')+filename
    title=('学术论文 | 任超' if is_pubs else '任超 | 中国科学院空天信息创新研究院') if lang=='zh' else ('Publications | Chao Ren' if is_pubs else 'Chao Ren | Aerospace Information Research Institute, CAS')
    nav=''
    for key in ['home','experience','news','research','publications','service','contact']:
        href = 'publications.html' if key=='publications' else ('index.html' if is_pubs else '')+'#'+{'home':'top'}.get(key,key)
        active=' aria-current="page"' if (is_pubs and key=='publications') or (not is_pubs and key=='home') else ''
        cls=' class="secondary-nav"' if key in ['research','experience','service'] else ''
        label = ('News' if key == "news" and lang == "en" else t[key])
        nav+=f'<a href="{href}"{active}{cls}>{label}</a>'
    alt_en=prefix+filename
    alt_zh=filename if lang=='zh' else 'zh/'+filename
    schema={'@context':'https://schema.org','@type':'ProfilePage','mainEntity':{'@type':'Person','name':'Chao Ren','alternateName':'任超','jobTitle':p['role'],'affiliation':{'@type':'Organization','name':p['affiliation']},'email':EMAILS,'image':BASE+'assets/portrait.jpg','url':BASE,'sameAs':[SCHOLAR,'https://people.ucas.ac.cn/~renchao','https://github.com/Rccccc-95']}}
    return f'''<!doctype html>
<html lang="{'zh-CN' if lang=='zh' else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{E(p['bio'][0])}"><meta name="theme-color" content="#17385c"><link rel="canonical" href="{BASE+path}"><link rel="alternate" hreflang="en" href="{BASE+filename}"><link rel="alternate" hreflang="zh-CN" href="{BASE+'zh/'+filename}"><link rel="alternate" hreflang="x-default" href="{BASE+filename}"><meta property="og:title" content="{title}"><meta property="og:description" content="{E(p['bio'][0])}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}assets/portrait.jpg"><link rel="icon" type="image/png" href="{prefix}assets/brand-mark.png"><link rel="stylesheet" href="{prefix}assets/site.css?v=20261223b"><script src="{prefix}assets/site.js?v=20261223b" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head>
<body id="top"><noscript><style>.menu-toggle,.interaction-key,.publication-tools{{display:none}}@media(max-width:850px){{.site-header{{height:auto;position:static}}.header-inner{{flex-wrap:wrap;padding-top:16px;padding-bottom:16px}}.header-nav{{position:static;display:flex;order:4;width:100%;border:0;padding:8px 0 0}}.header-nav .secondary-nav{{display:block}}}}</style></noscript><a class="skip-link" href="#main">{t['skip']}</a><header class="site-header"><div class="header-inner"><a class="brand" href="index.html"><img class="brand-mark" src="{prefix}assets/brand-mark.png" alt="" width="46" height="46"><span>Chao Ren</span></a><nav class="header-nav" id="main-navigation" aria-label="{'主导航' if lang=='zh' else 'Main navigation'}">{nav}</nav><div class="language" aria-label="Language"><a href="{alt_en}" lang="en" hreflang="en"{' aria-current="true"' if lang=='en' else ''}>EN</a><span aria-hidden="true">/</span><a href="{alt_zh}" lang="zh-CN" hreflang="zh-CN"{' aria-current="true"' if lang=='zh' else ''}>中文</a></div><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-navigation">{t['menu']}</button></div></header>
<div class="cover" aria-hidden="true"><img src="{prefix}assets/remote-sensing.svg" alt="" width="640" height="200"></div>
<div class="shell">{sidebar(lang,prefix,is_pubs)}<main id="main">{publications(lang) if is_pubs else home(lang)}</main></div>
<footer class="page-footer"><div class="footer-meta"><div>© 2026 Chao Ren · 任超 &nbsp; <span>{t['updated']}</span></div><a class="back-top" href="#top">{t['top']}</a></div>{visitor_map_html(lang, summary)}</footer></body></html>'''

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT/'zh').mkdir(parents=True)
    summary = snapshot()
    (OUT/'visitor-summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    shutil.copytree(ROOT/'assets', OUT/'assets', ignore=shutil.ignore_patterns('bib', 'publications.bib'))
    (OUT/'assets/bib').mkdir(exist_ok=True)
    for p in PAPERS:
        (OUT/'assets/bib'/f'{p["id"]}.bib').write_text(bibtex(p)+'\n')
    (OUT/'assets/publications.bib').write_text('\n\n'.join(bibtex(p) for p in PAPERS)+'\n')
    for lang in ['en','zh']:
        for pub in [False,True]:
            target=OUT/('zh' if lang=='zh' else '')/('publications.html' if pub else 'index.html')
            target.write_text(page(lang,pub,summary))
    aliases={'publication.html':'publications.html','publication-simple.html':'index.html#publications','competitionAwards.html':'index.html#awards','professionalServices.html':'index.html#service','researchExperiences.html':'index.html#research','news.html':'index.html#news'}
    for old,new in aliases.items():
        (OUT/old).write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chao Ren</title><link rel="canonical" href="{BASE+new}"><meta http-equiv="refresh" content="0;url={new}"><p>This page has moved. <a href="{new}">Continue to Chao Ren’s website</a>.</p></html>')
    (OUT/'.nojekyll').touch()
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+p+'</loc><lastmod>2026-12-23</lastmod></url>' for p in ['index.html','publications.html','zh/index.html','zh/publications.html'])+'</urlset>')
    (OUT/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Chao Ren</title><style>body{max-width:600px;margin:15vh auto;padding:25px;font:18px/1.7 system-ui;color:#182d42}a{color:#174f79}</style><h1>Page not found</h1><p>页面未找到。</p><p><a href="/">English homepage</a> · <a href="/zh/">中文主页</a></p></html>')
    print(f'Built 4 bilingual pages, {len(PAPERS)} publications, {sum(p["selected"] for p in PAPERS)} selected papers.')

if __name__=='__main__': build()
