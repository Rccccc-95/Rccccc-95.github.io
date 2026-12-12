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
E = lambda value: html.escape(str(value), quote=True)

PAPER_NOTES = json.loads((ROOT / 'data/selected-paper-notes.json').read_text())

TEXT = {'en': {'home': 'About',
        'research': 'Research',
        'publications': 'Publications',
        'experience': 'Experience',
        'service': 'Service',
        'contact': 'Contact',
        'skip': 'Skip to content',
        'menu': 'Menu',
        'news': 'Recent updates',
        'selected': 'Selected publications',
        'all': 'All publications',
        'education': 'Education',
        'awards': 'Honors and awards',
        'work': 'Appointments',
        'ucas': 'UCAS profile',
        'search': 'Search publications',
        'placeholder': 'Title, author, DOI or keyword',
        'year': 'Year',
        'topic': 'Research area',
        'type': 'Type',
        'any': 'All',
        'reset': 'Clear filters',
        'none': 'No publications match these filters. Try another keyword or reset the filters.',
        'bib': 'Download BibTeX',
        'paper': 'Paper',
        'scholarsearch': 'Scholar search',
        'accepted': 'Accepted',
        'summary': 'Publications on remote sensing, distributed learning, foundation models, quantum computing, '
                   'trustworthy AI, and intelligent energy and communication systems.',
        'yearnote': 'Entries use the journal issue year when available. Acceptance dates are marked '
                    'separately.',
        'programs': 'Graduate programs',
        'updated': 'Updated December 2026',
        'top': 'Back to top',
        'filtercount': 'publications',
        'nojs': 'All publications are available below. Enable JavaScript to use search and filters.',
        'early': 'Online first',
        'topics': {'aerospace': 'Space–air–ground remote sensing',
                   'quantum': 'Quantum computing',
                   'federated': 'Federated & distributed learning',
                   'foundation': 'Foundation models & agents',
                   'energy': 'Power & energy systems',
                   'trustworthy': 'Trustworthy AI',
                   'communications': 'Communications & information theory'},
        'types': {'journal': 'Journal', 'conference': 'Conference', 'preprint': 'Preprint'},
        'preprint': 'Preprint',
        'cofirst': 'Co-first author',
        'first': 'First author',
        'projects': 'Research projects',
        'teaching': 'Teaching'},
 'zh': {'home': '个人简介',
        'research': '研究方向',
        'publications': '学术论文',
        'experience': '学术经历',
        'service': '学术服务',
        'contact': '招生与联系',
        'skip': '跳转至正文',
        'menu': '菜单',
        'news': '近期动态',
        'selected': '代表性论文',
        'all': '全部论文',
        'education': '教育背景',
        'awards': '荣誉与奖励',
        'work': '工作经历',
        'ucas': '中国科学院大学',
        'search': '检索论文',
        'placeholder': '题名、作者、DOI 或关键词',
        'year': '年份',
        'topic': '研究主题',
        'type': '论文类型',
        'any': '全部',
        'reset': '重置筛选',
        'none': '没有符合条件的论文，请尝试其他关键词或重置筛选。',
        'bib': '下载 BibTeX',
        'paper': '论文链接',
        'scholarsearch': '学术搜索',
        'accepted': '录用',
        'summary': '空天地遥感、分布式学习、大模型、量子计算和电力与通信系统相关论文。',
        'yearnote': '论文按正式卷期年份排列。仅有录用记录的条目单独注明。',
        'programs': '招生专业',
        'updated': '更新于 2026 年 12 月',
        'top': '返回顶部',
        'filtercount': '篇论文',
        'nojs': '以下展示全部论文，启用 JavaScript 后可使用检索与筛选。',
        'early': '在线发表',
        'topics': {'aerospace': '空天地遥感',
                   'quantum': '量子计算',
                   'federated': '联邦与分布式学习',
                   'foundation': '大模型与智能体',
                   'energy': '电力与能源系统',
                   'trustworthy': '可信人工智能',
                   'communications': '通信与信息论'},
        'types': {'journal': '期刊', 'conference': '会议', 'preprint': '预印本'},
        'preprint': '预印本',
        'cofirst': '共同第一作者',
        'first': '第一作者',
        'projects': '科研项目',
        'teaching': '教学经历'}}

def metrics_note(lang):
    text = ('JIF 和 JCR 分区均为所列年份的期刊指标。展开可查看学科分类与来源。会议论文和预印本不适用。'
            if lang == 'zh' else
            'Journal metrics refer to the stated year. Expand a metric to see the subject category and source. Conference papers and preprints are excluded.')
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
    return f'<details class="pub-metrics metric-details" data-metric-year="{E(year or "")}"><summary>{E(jif_label)} <span aria-hidden="true">·</span> {E(jcr_label)}</summary><div>{"".join(detail)}</div></details>'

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
        'mail': '<rect x="2" y="4.5" width="20" height="15" rx="2"/><path d="m3.5 6 8.5 6.5L20.5 6"/>',
        'scholar': '<path d="m1.5 8.5 10.5-5 10.5 5L12 14 1.5 8.5ZM5 11v6c5 3.6 9 3.6 14 0v-6m3-2v8"/>',
        'university': '<path d="M2 9 12 3l10 6H2Zm3 3v7m4-7v7m6-7v7m4-7v7M2 21h20"/>',
        'code': '<path d="m7 6-6 6 6 6m10-12 6 6-6 6M14 3l-4 18"/>',
        'book': '<path d="M12 6c-3-2-6-2.5-10-1.5v14c4-1 7-.5 10 1.5 3-2 6-2.5 10-1.5v-14C18 3.5 15 4 12 6Zm0 0v14"/>',
        'search': '<circle cx="10.5" cy="10.5" r="6.8"/><path d="m16 16 5 5"/>',
        'download': '<path d="M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5"/>',
    }
    return f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{shapes[kind]}</svg>'


def affiliation(lang):
    p = PROFILE[lang]
    suffix = '（中科院空天院）' if lang == 'zh' else ' (AIRCAS)'
    return (f'<div class="profile-institution"><p class="profile-affiliation">{E(p["affiliation"])}{suffix}</p>'
            f'<p class="profile-lab">{E(p["lab"])}</p></div>')


def email_links():
    return ''.join(f'<a class="email" href="mailto:{E(address)}">{icon("mail")}{E(address)}</a>' for address in EMAILS)


def introduction(lang):
    p, t = PROFILE[lang], TEXT[lang]
    zh = lang == 'zh'
    prefix = '../' if zh else ''
    name = '任超 <span lang="en">Chao Ren</span>' if zh else 'Chao Ren <span lang="zh-CN">任超</span>'
    prose = ''.join(f'<p class="lead">{E(paragraph)}</p>' for paragraph in p['bio'])
    links = [
        ('scholar', SCHOLAR, 'Google Scholar'),
        ('university', 'https://people.ucas.ac.cn/~renchao', t['ucas']),
        ('code', 'https://github.com/Rccccc-95', 'GitHub'),
        ('book', '#publications', t['selected']),
    ]
    resources = ''.join(f'<a href="{E(url)}">{icon(glyph)}{label}</a>' for glyph, url, label in links)
    return f'''<section class="intro" id="about" aria-labelledby="person">
<div class="correspondence"><div class="portrait-column"><img class="portrait" src="{prefix}assets/portrait.jpg" alt="{'任超' if zh else 'Chao Ren'}" width="196" height="240" fetchpriority="high"></div><div class="intro-emails">{email_links()}</div></div>
<div class="identity"><div class="identity-text"><h1 id="person">{name}</h1><p class="profile-role">{E(p['role'])}</p>{affiliation(lang)}</div><img class="observation-plate" src="{prefix}assets/observation.svg" alt="" width="360" height="164"></div>
<div class="biography">{prose}</div>
<div class="profile-links">{resources}</div>
</section>'''


def citation_html(p, lang):
    prefix = '../' if lang == 'zh' else ''
    copy_label = '复制' if lang == 'zh' else 'Copy'
    return f'''<details class="citation-box"><summary>BibTeX</summary><div class="citation-body"><pre>{E(bibtex(p))}</pre><div class="citation-actions"><a href="{prefix}assets/bib/{E(p['id'])}.bib" download>{TEXT[lang]['bib']}</a><button type="button" class="copy-citation" hidden>{copy_label}</button><span class="copy-feedback" role="status"></span></div></div></details>'''


def paper_html(p, lang, searchable=False):
    zh = lang == 'zh'
    t = TEXT[lang]
    prefix = '../' if zh else ''
    attrs = ''
    if searchable:
        keywords = ' '.join(TEXT[key]['topics'].get(topic, topic) for key in ['en', 'zh'] for topic in p['topics'])
        search_text = ' '.join([p['title'],p['authors'],p['venue'],p['shortVenue'],str(p['year']),p.get('doi',''),keywords])
        attrs = f' data-publication data-year="{p["year"]}" data-topics="{E(" ".join(p["topics"]))}" data-type="{E(p["type"])}" data-search="{E(search_text.lower())}"'
    authors = re.sub(r'\b(Chao Ren|C\.\s?Ren)\b', r'<strong>\1</strong>', E(p['authors']))
    extra = ''
    if p.get('note'):
        note = p.get('noteZh', p['note']) if zh else p['note']
        if zh:
            note = re.sub(r'Online publication: (\d+); volume (\d+) issue year: (\d+)\.', r'在线发表于 \1 年，第 \2 卷出版于 \3 年。', note)
            if p.get('yearBasis') == 'acceptance':
                note = '年份为原主页所列的录用年份。'
        extra = f'<span class="publication-note">{E(note)}</span>'
    year = str(p['year'])
    if p.get('yearBasis') == 'acceptance':
        year = t['accepted'] + ' ' + year
    venue_parts = [E(p['venue'])]
    if p.get('volume'):
        volume = str(p['volume']) + (f"({p['issue']})" if p.get('issue') else '')
        venue_parts.append(E(volume))
    if p.get('pages'):
        venue_parts.append(E(str(p['pages']).replace('--','–')))
    venue_parts.append(E(year))
    venue = ', '.join(venue_parts)
    thumb = summary = role = ''
    if not searchable:
        fig = PAPER_IMAGES[p['id']]
        alt = fig['altZh'] if zh else fig['altEn']
        thumb = f'<a class="pub-thumbnail" href="{E(fig["sourceUrl"])}" title="{E(fig["credit"])}"><img src="{prefix}{E(fig["path"])}" alt="{E(alt)}" width="160" height="112" loading="lazy" decoding="async"></a>'
        role = f'<span class="author-role">{t["cofirst"] if p.get("coFirstAuthor") else t["first"]}</span>'
        summary = f'<p class="paper-note">{E(PAPER_NOTES[p["id"]][lang])}</p>'
    elif p['type'] == 'preprint':
        role = f'<span class="author-role preprint-label">{t["preprint"]}</span>'
    label = t['scholarsearch'] if 'scholar.google' in p['url'] else ('arXiv' if 'arxiv.org/' in p['url'] else t['paper'])
    links = f'<a href="{E(p["url"])}">{label}</a>'
    preprint = p.get('arxivUrl') or p.get('preprintUrl')
    if preprint and preprint != p['url']:
        label = 'arXiv' if 'arxiv.org/' in preprint else ('作者版本' if zh else 'Manuscript')
        links += f'<a href="{E(preprint)}">{label}</a>'
    cls = 'publication' if searchable else 'publication featured-publication'
    return f'''<li class="{cls}"{attrs}>{thumb}<div class="pub-content"><a class="pub-title" href="{E(p['url'])}" lang="en">{E(p['title'])}</a>
<p class="pub-authors" lang="en">{authors}</p>
<p class="pub-venue"><em lang="en">{venue}</em>{role}</p>{summary}
<div class="pub-links">{links}{citation_html(p, lang)}{journal_metrics_html(p, lang)}</div>{extra}</div></li>'''


def timeline(items, lang):
    rows = []
    for item in items:
        mentors = ''
        if item.get('mentors'):
            separator = '、' if lang == 'zh' else ', '
            mentors = f'<p class="mentors"><span>{E(item["mentorLabel"])}{"：" if lang == "zh" else ": "}</span>{separator.join(mentor_html(name) for name in item["mentors"])}</p>'
        role = E(item.get('role', item.get('degree')))
        rows.append(f'''<li><details class="timeline-entry"><summary><time>{E(item["period"])}</time><span class="timeline-title">{role}</span><span class="timeline-institution">{E(item["institution"])}</span><span class="disclosure-mark" aria-hidden="true"></span></summary><div class="timeline-body"><p class="detail">{E(item["detail"])}</p>{mentors}</div></details></li>''')
    return '<ol class="timeline">' + ''.join(rows) + '</ol>'


def disclosure(label, content, ident='', css='more'):
    attribute = f' id="{ident}"' if ident else ''
    return f'<details class="{css}"{attribute}><summary>{E(label)}<span class="disclosure-mark" aria-hidden="true"></span></summary><div>{content}</div></details>'


def service_group(group, lang, heading=True):
    description = f'<p>{E(group["description"])}</p>' if group.get('description') else ''
    rows = []
    for item in group.get('items', []):
        period = f'<time>{E(item["period"])}</time>' if item.get('period') else ''
        detail = f'<p>{E(item["detail"])}</p>' if item.get('detail') else ''
        rows.append(f'<li><div class="service-item-heading"><strong>{E(item["title"])}</strong>{period}</div>{detail}</li>')
    compact = group['id'] in {'reviewing', 'program-committees'}
    listing = '<ul class="service-items' + (' compact-service-items' if compact else '') + '">' + ''.join(rows) + '</ul>' if rows else ''
    ident = 'service-' + group['id']
    if not heading:
        return f'<div class="service-group" id="{ident}">{description}{listing}</div>'
    return disclosure(group['title'], description + listing, ident, 'service-group record-group')


def projects_html(profile, lang):
    rows = []
    for proj in profile['projects']:
        rows.append(f'''<li><time>{E(proj['period'])}</time><div><h3>{E(proj['title'])}</h3><p class="project-sponsor">{E(proj['sponsor'])} · {E(proj['role'])}</p><p>{E(proj['description'])}</p></div></li>''')
    note = f'<p class="section-description">{E(profile["projectsNote"])}</p>' if profile.get('projectsNote') else ''
    return ('<ul class="project-list">' + ''.join(rows[:2]) + '</ul>' +
            disclosure('其他科研项目' if lang == 'zh' else 'More research projects',
                       '<ul class="project-list">' + ''.join(rows[2:]) + '</ul>' + note))


def section(ident, title, content, extra=''):
    return f'<section class="section" id="{ident}" aria-labelledby="heading-{ident}"><div class="section-head"><h2 id="heading-{ident}">{title}</h2>{extra}</div>{content}</section>'


def research_html(p, lang):
    zh = lang == 'zh'
    areas = []
    for item, topic in zip(p['research'], ('aerospace', 'federated', 'foundation'), strict=True):
        link = '相关论文' if zh else 'Related papers'
        areas.append(f'''<article class="research-item"><h3>{E(item['title'])}</h3><p>{E(item['description'])}</p><a href="publications.html?topic={topic}" aria-label="{E(item['title'])} · {link}">{link}</a></article>''')
    content = '<div class="research-grid">' + ''.join(areas) + '</div>'
    work = []
    for item in p['contributions']:
        links = ''.join(f'<a href="{E(link["url"])}">{E(link["label"])}</a>' for link in item.get('links', []))
        work.append(f'<article><h3>{E(item["title"])}</h3><p>{E(item["description"])}</p><div class="contribution-links">{links}</div></article>')
    application = p['applications']
    work.append(f'<article><h3>{E(application["title"])}</h3><p>{E(application["description"])}</p></article>')
    return content + disclosure('相关工作与工程应用' if zh else 'Earlier work and applications',
                                '<div class="contribution-list">' + ''.join(work) + '</div>', 'earlier-research')


def news_list(items):
    rows = []
    for item in items:
        label = E(item['text'])
        if item.get('url'):
            fragment = item.get('linkedText') or item['text']
            before, match, after = item['text'].partition(fragment)
            if not match:
                raise ValueError(f"Missing link text in update: {fragment}")
            label = f'{E(before)}<a href="{E(item["url"])}">{E(match)}</a>{E(after)}'
        rows.append(f'<li><time>{E(item["date"])}</time><div>{label}</div></li>')
    return '<ul class="news-list">' + ''.join(rows) + '</ul>'


def home(lang):
    p, t = PROFILE[lang], TEXT[lang]
    zh = lang == 'zh'
    full_link = f'<a class="all-papers" href="publications.html">{t["all"]}</a>'
    content = introduction(lang)
    content += section('research', t['research'], research_html(p, lang), full_link)
    work = timeline(p['experience'][:3], lang) + disclosure(
        '早期工作经历' if zh else 'Earlier appointments', timeline(p['experience'][3:], lang), 'earlier-appointments')
    content += '<div class="paired background">' + section('experience', t['work'], work) + section('education', t['education'], timeline(p['education'], lang)) + '</div>'
    news = news_list(p['news'][:4]) + disclosure('往期动态' if zh else 'Earlier updates', news_list(p['news'][4:]), 'earlier-updates')
    content += section('news',t['news'],news)
    selected = sorted((paper for paper in PAPERS if paper['selected']),key=lambda paper: paper['selectedOrder'])
    papers = '<ol class="publication-list selected-list">' + ''.join(paper_html(paper,lang) for paper in selected) + '</ol>'
    content += section('publications', t['selected'], papers + '<div class="publication-end">' + metrics_note(lang) + full_link + '</div>', full_link)
    award_items = []
    for award in p['awards']:
        note = f'<p>{E(award["detail"])}</p>' if award['detail'] else ''
        award_items.append(f'<li><time>{E(award["year"])}</time><div><h3>{E(award["title"])}</h3>{note}</div></li>')
    awards = '<ul class="award-list">' + ''.join(award_items[:3]) + '</ul>' + disclosure(
        '早期荣誉与奖励' if zh else 'Earlier honors', '<ul class="award-list">' + ''.join(award_items[3:]) + '</ul>')
    content += '<div class="paired records">' + section('projects', t['projects'], projects_html(p,lang)) + section('awards',t['awards'],awards) + '</div>'
    courses = next(group for group in p['service'] if group['id'] == 'teaching')
    service = ''.join(service_group(group,lang) for group in p['service'] if group['id'] != 'teaching')
    content += '<div class="paired records">' + section('teaching', t['teaching'], service_group(courses,lang,False)) + section('service',t['service'],service) + '</div>'
    r = p['recruiting']
    messages = ''.join(f'<p>{E(v)}</p>' for v in r['paragraphs'])
    programs = ''.join(f'<li>{E(v)}</li>' for v in r['programs'])
    content += section('contact',E(r['title']),f'<div class="contact-grid"><div class="recruiting">{messages}</div><div class="programs"><h3>{t["programs"]}</h3><ul>{programs}</ul><div class="contact-emails">{email_links()}</div></div></div>')
    return content


def publications(lang):
    t = TEXT[lang]
    zh = lang == 'zh'
    prefix = '../' if zh else ''
    author = '任超' if zh else 'Chao Ren'
    full_bib = '下载完整 BibTeX' if zh else 'Download all BibTeX entries'
    content = f'''<section class="publications-heading"><div><h1>{t['publications']}</h1><a class="pub-person" href="index.html">{author}</a>{affiliation(lang)}</div>
<div class="collection-resources"><a href="{E(SCHOLAR)}">{icon('scholar')}Google Scholar</a><a href="{prefix}assets/publications.bib" download>{icon('download')}{full_bib}</a></div></section>'''
    content += '<div class="collection-body"><aside class="collection-aside">'
    content += f'<div class="publication-tools"><label class="search-label" for="publication-search">{t["search"]}</label><div class="search-box">{icon("search")}<input class="search-field" type="search" id="publication-search" placeholder="{t["placeholder"]}" autocomplete="off"></div><div class="filter-row">'
    years = sorted(set(p['year'] for p in PAPERS),reverse=True)
    for key, options in [('year',[(str(y),str(y)) for y in years]),('topic',list(t['topics'].items())),('type',list(t['types'].items()))]:
        content += f'<label>{t[key]}<select id="{key}-filter"><option value="">{t["any"]}</option>' + ''.join(f'<option value="{v}">{label}</option>' for v,label in options) + '</select></label>'
    content += f'<button type="button" id="reset-filters">{t["reset"]}</button></div></div><noscript><p>{t["nojs"]}</p></noscript>'
    about = '论文年份与期刊指标说明' if zh else 'Publication dates and metrics'
    content += disclosure(about, f'<p class="section-intro">{t["yearnote"]}</p>' + metrics_note(lang), css='more archive-info')
    content += f'</aside><div class="collection-results"><p class="results-status" id="results-status" aria-live="polite">{len(PAPERS)} {t["filtercount"]}</p><p class="empty-state" id="no-results" hidden>{t["none"]}</p>'
    for year in years:
        content += f'<section class="year-group" id="year-{year}"><h2 class="year-heading">{year}</h2><ol class="publication-list">' + ''.join(paper_html(p,lang,True) for p in PAPERS if p['year']==year) + '</ol></section>'
    return content + f'</div></div><div class="archive-emails">{email_links()}</div>'



def visitor_map_html(lang):
    zh = lang == 'zh'
    title = '访客地图' if zh else 'Visitor map'
    description = 'Flag Counter 根据 IP 地址估算访客所在的国家或地区。完整 IP 地址不公开显示。' if zh else 'Flag Counter estimates countries and regions from IP addresses. Full addresses are not displayed.'
    details = '国家或地区明细' if zh else 'Countries and regions'
    privacy = '隐私说明' if zh else 'Privacy'
    note = '自 2026 年 12 月起累计，中英文页面共享统计。' if zh else 'Both language versions · Since December 2026'
    fallback = '地图暂时无法加载，可通过上方链接查看访问统计。' if zh else 'The map is currently unavailable. View visitor statistics using the link above.'
    alt = '访客国家或地区分布地图，由 Flag Counter 提供' if zh else 'Map of visitor countries and regions, provided by Flag Counter'
    return f'''<section class="visitor-stats" id="visitor-map" aria-labelledby="visitor-heading"><div class="visitor-copy"><h2 id="visitor-heading">{title}</h2><p>{description}</p><p class="visitor-links"><a href="{E(VISITOR_MAP['countriesUrl'])}" target="_blank" rel="noopener noreferrer">{details}</a><a href="{E(VISITOR_MAP['privacyUrl'])}" target="_blank" rel="noopener noreferrer">{privacy}</a></p><p class="visitor-note">{note}</p></div><a class="visitor-map-link" href="{E(VISITOR_MAP['statisticsUrl'])}" target="_blank" rel="noopener noreferrer"><img class="visitor-map" src="{E(VISITOR_MAP['imageUrl'])}" alt="{alt}" width="{VISITOR_MAP['width']}" height="{VISITOR_MAP['height']}" loading="eager" decoding="async" referrerpolicy="origin"></a><p class="visitor-unavailable" role="status" hidden>{fallback}</p></section>'''


def page(lang, is_pubs=False):
    t, p = TEXT[lang], PROFILE[lang]
    zh = lang == 'zh'
    prefix = '../' if zh else ''
    filename = 'publications.html' if is_pubs else 'index.html'
    path = ('zh/' if zh else '') + filename
    if zh:
        title = '学术论文 | 任超' if is_pubs else '任超 | 中国科学院空天信息创新研究院'
    else:
        title = 'Publications | Chao Ren' if is_pubs else 'Chao Ren | Aerospace Information Research Institute, CAS'
    nav = ''
    for key in ['home', 'research', 'experience', 'publications', 'service', 'contact']:
        target = {'home':'about'}.get(key,key)
        href = 'publications.html' if key == 'publications' else ('index.html' if is_pubs else '') + '#' + target
        active = ' aria-current="page"' if (is_pubs and key=='publications') or (not is_pubs and key=='home') else ''
        nav += f'<a href="{href}"{active}>{t[key]}</a>'
    alt_en = prefix + filename
    alt_zh = filename if zh else 'zh/' + filename
    schema = {'@context':'https://schema.org','@type':'CollectionPage' if is_pubs else 'ProfilePage',
              'mainEntity':{'@type':'Person','name':'Chao Ren','alternateName':'任超','jobTitle':p['role'],
              'affiliation':{'@type':'Organization','name':p['affiliation']},'email':EMAILS,
              'image':BASE+'assets/portrait.jpg','url':BASE,'sameAs':[SCHOLAR,'https://people.ucas.ac.cn/~renchao','https://github.com/Rccccc-95']}}
    label = '任超' if zh else 'Chao Ren'
    description = f'{label} · {p["affiliation"]} · ' + (t['summary'] if is_pubs else p['bio'][0])
    return f'''<!doctype html>
<html lang="{'zh-CN' if zh else 'en'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{E(description)}"><meta name="theme-color" content="#142f50">
<link rel="canonical" href="{BASE+path}"><link rel="alternate" hreflang="en" href="{BASE+filename}"><link rel="alternate" hreflang="zh-CN" href="{BASE+'zh/'+filename}"><link rel="alternate" hreflang="x-default" href="{BASE+filename}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{E(description)}"><meta property="og:type" content="{'website' if is_pubs else 'profile'}"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}assets/portrait.jpg">
<link rel="icon" type="image/png" href="{prefix}assets/brand-mark.png"><link rel="stylesheet" href="{prefix}assets/site.css?v=20261212">
<script src="{prefix}assets/site.js?v=20261212" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head>
<body id="top" class="{'archive-page' if is_pubs else 'home-page'}">
<noscript><style>.menu-toggle,.publication-tools{{display:none}}@media(max-width:840px){{.site-header{{position:static}}.header-inner{{flex-wrap:wrap;height:auto;padding:12px 0}}.header-nav{{position:static;display:flex;flex-wrap:wrap;order:4;width:100%;padding:8px 0;gap:12px;border:0}}}}</style></noscript>
<a class="skip-link" href="#main">{t['skip']}</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="index.html"><img class="brand-mark" src="{prefix}assets/brand-mark.png" alt="" width="44" height="44"><span>Chao Ren</span></a>
<nav class="header-nav" id="main-navigation" aria-label="{'主导航' if zh else 'Main navigation'}">{nav}</nav>
<div class="language" aria-label="{'语言' if zh else 'Language'}"><a href="{alt_en}" lang="en" hreflang="en"{' aria-current="true"' if not zh else ''}>EN</a><span aria-hidden="true">/</span><a href="{alt_zh}" lang="zh-CN" hreflang="zh-CN"{' aria-current="true"' if zh else ''}>中文</a></div>
<button class="menu-toggle" aria-expanded="false" aria-label="{t['menu']}" aria-controls="main-navigation"><span></span><span></span><span></span></button></div></header>
<main id="main">{publications(lang) if is_pubs else home(lang)}</main>
<footer class="page-footer"><div class="footer-meta"><div>© 2026 Chao Ren · 任超 <span>{t['updated']}</span></div><a class="back-top" href="#top">{t['top']}</a></div>{visitor_map_html(lang)}</footer>
</body></html>'''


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
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+p+'</loc><lastmod>2026-12-12</lastmod></url>' for p in ['index.html','publications.html','zh/index.html','zh/publications.html'])+'</urlset>')
    (OUT/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Chao Ren</title><style>body{max-width:600px;margin:15vh auto;padding:25px;font:18px/1.7 system-ui;color:#182d42}a{color:#174f79}</style><h1>Page not found</h1><p>页面未找到。</p><p><a href="/">English homepage</a> · <a href="/zh/">中文主页</a></p></html>')
    print(f'Built 4 bilingual pages, {len(PAPERS)} publications, {sum(p["selected"] for p in PAPERS)} selected papers.')

if __name__=='__main__': build()
