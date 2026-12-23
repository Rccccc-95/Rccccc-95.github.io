#!/usr/bin/env python3
"""Validate the built site's local links, accessible structure, and research records.

Run after scripts/build.py. This is an offline structural check, not an external
link checker or a substitute for visual and interaction QA.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
ERRORS = []
CONTACT_EMAILS = {'renchao@aircas.ac.cn', 'renc0003@e.ntu.edu.sg'}
# The author's current representative-paper selection.
REPRESENTATIVE_IDS = [
    'advances-and-open-challenges-in-federated-foundation-models',
    'qfeval-quantum-federated-ensembled-variational-adaptive-learning-for-dynamic-security-assessment-in-',
    'quantum-computing-for-smart-grid',
    'an-interpretable-deep-learning-method-for-power-system-transient-stability-assessment-via-tree-regul',
    'a-fully-data-driven-method-based-on-generative-adversarial-networks-for-power-system-dynamic-securit',
    'toward-quantum-federated-learning',
    'transfer-learning-based-power-system-online-dynamic-security-assessment-using-one-model-to-assess-ma',
    'vulnerability-analysis-robustness-verification-and-mitigation-strategy-of-machine-learning-based-pow',
    'enhancing-dynamic-security-assessment-in-smart-grids-through-quantum-federated-learning',
    'a-hybrid-randomized-learning-system-for-temporal-adaptive-voltage-stability-assessment-of-power-syst',
]


def normalized(value):
    return re.sub(r'\s+', ' ', str(value)).strip()


def require(condition, message):
    if not condition:
        ERRORS.append(message)


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = Counter()
        self.references = []
        self.controls = []
        self.tags = []
        self.stack = []
        self.headings = []
        self.heading = None
        self.json_script = None
        self.structured = []
        self.text_parts = []
        self.section_texts = {}
        self.paper_titles = []
        self.in_paper_title = False
        self.source = path.read_text(encoding='utf-8')
        self.feed(self.source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == 'a' and 'pub-title' in attrs.get('class', '').split():
            self.paper_titles.append('')
            self.in_paper_title = True
        if re.fullmatch(r'h[1-6]', tag):
            self.heading = {
                'level': int(tag[1]),
                'section': next((a.get('id') for t, a in reversed(self.stack) if t == 'section'), None),
                'text': '',
            }
            self.headings.append(self.heading)
        if tag not in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
            self.stack.append((tag, attrs))
        if attrs.get('id'):
            self.ids[attrs['id']] += 1
        for attribute in ('href', 'src'):
            if attrs.get(attribute):
                self.references.append(attrs[attribute])
        if attrs.get('aria-controls'):
            self.controls.extend(attrs['aria-controls'].split())
        if attrs.get('aria-describedby'):
            self.controls.extend(attrs['aria-describedby'].split())
        if tag == 'img':
            require('alt' in attrs, f'{self.path.name}: image missing alt text')
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.json_script = []

    def handle_endtag(self, tag):
        if tag == 'a':
            self.in_paper_title = False
        if re.fullmatch(r'h[1-6]', tag):
            self.heading = None
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break
        if tag == 'script' and self.json_script is not None:
            try:
                self.structured.append(json.loads(''.join(self.json_script)))
            except json.JSONDecodeError as error:
                ERRORS.append(f'{self.path}: invalid JSON-LD: {error}')
            self.json_script = None

    def handle_data(self, data):
        if not any(tag in {'script', 'style'} for tag, _ in self.stack):
            self.text_parts.append(data)
            for tag, attrs in self.stack:
                if tag == 'section' and attrs.get('id'):
                    self.section_texts.setdefault(attrs['id'], []).append(data)
            if self.in_paper_title:
                self.paper_titles[-1] += data
        if self.heading is not None:
            self.heading['text'] += data
        if self.json_script is not None:
            self.json_script.append(data)


def local_target(page, url):
    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc:
        if parsed.netloc != 'rccccc-95.github.io':
            return None
    path = unquote(parsed.path)
    if not path:
        target = page
    elif path.startswith('/'):
        target = OUT / path.lstrip('/')
    else:
        target = page.parent / path
    target = target.resolve()
    if target.is_dir():
        target = target / 'index.html'
    return target, unquote(parsed.fragment)


def main():
    require(OUT.is_dir(), 'Build output missing: run python scripts/build.py first.')
    if not OUT.is_dir():
        return
    docs = {p.resolve(): Document(p) for p in OUT.rglob('*.html')}
    for path, doc in docs.items():
        label = str(path.relative_to(OUT))
        require(all(count == 1 for count in doc.ids.values()), f'{label}: duplicate HTML IDs')
        for target in doc.controls:
            require(target in doc.ids, f'{label}: aria-controls target {target!r} missing')
        for url in doc.references:
            resolved = local_target(path, url)
            if resolved is None:
                continue
            target, fragment = resolved
            require(target.is_relative_to(OUT), f'{label}: local link escapes output: {url}')
            require(target.is_file(), f'{label}: broken local resource {url}')
            if fragment and target.suffix == '.html' and target in docs:
                require(fragment in docs[target].ids, f'{label}: missing anchor {url}')
    publications = json.loads((ROOT / 'data/publications.json').read_text())
    ids = [p['id'] for p in publications]
    titles = [p['title'].strip().lower() for p in publications]
    require(len(ids) == len(set(ids)), 'Publication IDs are not unique.')
    require(len(titles) == len(set(titles)), 'Duplicate publication titles.')
    allowed_topics = {'aerospace', 'quantum', 'federated', 'energy', 'trustworthy', 'foundation', 'communications'}
    for paper in publications:
        name = paper['id']
        require(bool(re.fullmatch(r'[a-z0-9-]+', name)), f'Unsafe publication filename: {name}')
        require(paper['type'] in {'journal', 'conference', 'preprint'}, f'{name}: invalid type')
        require(isinstance(paper['year'], int) and 1900 <= paper['year'] <= 2100, f'{name}: invalid year')
        require(set(paper['topics']) <= allowed_topics, f'{name}: unknown topic')
        require(bool(paper['topics']), f'{name}: no research topic assigned')
        require(urlsplit(paper['url']).scheme == 'https', f'{name}: publication URL must be HTTPS')
        require(bool(paper.get('source')), f'{name}: source missing')
        require('Ren' in paper['authors'], f'{name}: author attribution missing')
        if paper.get('yearBasis') == 'acceptance':
            require(bool(paper.get('note')), f'{name}: acceptance year needs an explanatory note')
        bibfile = OUT / 'assets/bib' / (name + '.bib')
        require(bibfile.is_file(), f'{name}: BibTeX download missing')
        if bibfile.is_file():
            bib = bibfile.read_text()
            require(bib.count('{') == bib.count('}'), f'{name}: unbalanced BibTeX braces')
            require('\n  author = {' in bib and '\n  title = {{' in bib, f'{name}: incomplete BibTeX')
            require(' and and ' not in bib, f'{name}: duplicate author separators')
    selected = sorted((p for p in publications if p['selected']), key=lambda p: p.get('selectedOrder', 99))
    selected_count = len(selected)
    paper_notes = json.loads((ROOT / 'data/selected-paper-notes.json').read_text())
    require(set(paper_notes) == {p['id'] for p in selected}, 'Research notes must match the selected bibliography.')
    visitor = json.loads((ROOT / 'data/visitor-map.json').read_text())
    atlas = json.loads((ROOT / 'assets/visitor-atlas.json').read_text())
    summary = json.loads((OUT/'visitor-summary.json').read_text())
    require(set(summary) == {'asOf', 'since', 'visits', 'byArea', 'byCity'}
            and sum(summary['byArea'].values()) == summary['visits']
            and sum(c['visits'] for c in summary['byCity']) <= summary['visits'],
            'Check the timestamped country and city totals.')
    require(not {'HK', 'MO', 'TW'}.intersection(summary['byArea']), 'Check country grouping.')
    require('counts' not in visitor and 'snapshotDate' not in visitor,
            'Live statistics must not be replaced by a hard-coded visit snapshot.')
    require(not {'HK', 'MO', 'TW'}.intersection(atlas['places']),
            'The aggregate counter must group Hong Kong, Macao and Taiwan under China.')
    require(set(atlas['locations']) == set(atlas['places']), 'Map projection has missing markers.')
    require(all(0 <= x <= 360 and 0 <= y <= 182 for x, y in atlas['places'].values()),
            'Visitor marker outside projected extent.')
    try:
        svg = ET.parse(OUT / 'assets/visitor-world.svg').getroot()
        require(svg.get('viewBox') == '0 0 360 182' and svg.find('.//*[@id="coast"]') is not None,
                'Missing projected coastline or incorrect map dimensions.')
    except (ET.ParseError, FileNotFoundError) as error:
        require(False, f'Invalid visitor map SVG: {error}')
    require([p['id'] for p in selected] == REPRESENTATIVE_IDS,
            'Homepage must retain all ten requested representative papers in their specified order.')
    require([p.get('selectedOrder') for p in selected] == list(range(1, len(REPRESENTATIVE_IDS) + 1)),
            'Representative paper ordering must be numbered 1–10 without gaps or duplicates.')
    require(any(p['venue'] == 'Nature Reviews Electrical Engineering' for p in selected),
            'Nature Reviews Electrical Engineering paper is missing from the homepage selection.')
    for paper in selected:
        name = paper['id']
        first_named = bool(re.match(r'^(Chao Ren|C\.\s*Ren)(,|\s+and\b)', paper['authors']))
        nature_cofirst = (paper['venue'] == 'Nature Reviews Electrical Engineering'
                         and paper.get('coFirstAuthor') is True
                         and 'Chao Ren' in paper.get('equalContributionAuthors', []))
        require((paper.get('firstAuthor') is True and first_named) or nature_cofirst,
                f'{name}: selected paper does not establish Chao Ren first/co-first authorship.')
    require(any('aerospace' in p['topics'] for p in publications), 'Aerospace/remote-sensing topic has no records.')
    preprint_count = sum(p['type'] == 'preprint' for p in publications)
    require(preprint_count > 0, 'Bibliography must include explicitly identified preprints.')
    metrics = json.loads((ROOT / 'data/journal-metrics.json').read_text())
    journal_venues = {p['venue'] for p in publications if p['type'] == 'journal'}
    require(journal_venues == set(metrics), 'Journal metrics must cover every journal venue exactly once.')
    for venue, metric in metrics.items():
        values = metric.get('quartiles', [])
        jif = metric.get('jif')
        if jif is not None:
            require(isinstance(jif, (int, float)) and 0 <= jif < 200, f'{venue}: invalid JIF')
        if jif is not None or values or metric.get('quartileSummary'):
            require(isinstance(metric.get('metricYear'), int) and 2020 <= metric['metricYear'] <= 2025,
                    f'{venue}: journal metrics need an explicit, non-future data year')
            require(bool(metric.get('sources')), f'{venue}: metrics need a source')
        require(all(q.get('quartile') in {'Q1', 'Q2', 'Q3', 'Q4'} and q.get('category') for q in values),
                f'{venue}: invalid category/quartile attribution')
        require(all(urlsplit(s.get('url', '')).scheme == 'https' and s.get('label') for s in metric.get('sources', [])),
                f'{venue}: invalid metric source')
    fellows = json.loads((ROOT / 'data/mentor-fellows.json').read_text())
    for name, entry in fellows.items():
        require(bool(entry.get('honors')), f'{name}: empty Fellowship record')
        for honor in entry.get('honors', []):
            require(honor.get('label', '').endswith(' Fellow') and urlsplit(honor.get('sourceUrl', '')).scheme == 'https',
                    f'{name}: Fellow honor needs an official source')
    profile = json.loads((ROOT / 'data/profile.json').read_text())
    expected_topics = ['federated', 'foundation', 'aerospace', 'energy', 'quantum']
    require([item['date'] for item in profile['zh']['news']] == [item['date'] for item in profile['en']['news']],
            'News dates differ across languages.')
    for lang in ('en', 'zh'):
        require(all(re.fullmatch(r'\d{4}(?:–\d{4}|年至今|–present)?', item['period'])
                    for section in ('experience', 'education') for item in profile[lang][section]),
                'Work and education dates must use years only.')
        require(profile[lang]['awards'][0]['year'] == '2025', 'Use a numeric year for the talent award.')
        news_dates = [item['date'] for item in profile[lang]['news']]
        require(news_dates == sorted(news_dates, reverse=True), 'List news most recent first.')
        require([n.get('url') for n in profile[lang]['news'] if n['date'] == '2026'] ==
                ['https://people.ucas.ac.cn/~renchao'], 'Use only the year for the AIRCAS appointment.')
        require(all(d == '2026' or re.fullmatch(r'\d{4}-(0[1-9]|1[012])', d) for d in news_dates),
                'Provide a month for all other news.')
        for key in ('research', 'contributions'):
            require([item['topic'] for item in profile[lang][key]] == expected_topics,
                    f'{lang}: expected five ordered topics under {key}')
        for item in profile[lang]['contributions']:
            require(item.get('links'), f'{lang}: research references missing')
        groups = {group.get('id'): group for group in profile[lang]['service']}
        for group_id, count in {'editorial': 4, 'reviewing': 29, 'conference-organization': 6,
                                'program-committees': 12, 'teaching': 5}.items():
            require(len(groups.get(group_id, {}).get('items', [])) == count,
                    f'{lang}: incomplete {group_id} source coverage (expected {count} entries)')
        for key, count in (('experience', 8), ('education', 2)):
            require(len(profile[lang][key]) == count, f'{lang}: incomplete {key} timeline')
            for item in profile[lang][key]:
                if key == 'experience' and item is profile[lang]['experience'][0]:
                    continue  # Neither source names a mentor for the current professorship.
                require(bool(item.get('mentors')) and bool(item.get('mentorLabel')),
                        f'{lang}: mentor details missing for {item["institution"]}, {item["period"]}')
        require(len(profile[lang]['education'][0].get('mentors', [])) == 4,
                f'{lang}: all four doctoral supervisors must be included')
        require(len(profile[lang]['education'][1].get('mentors', [])) == 3,
                f'{lang}: all three undergraduate supervisors must be included')
    image_file = ROOT / 'data/paper-images.json'
    require(image_file.is_file(), 'Homepage thumbnail manifest is missing.')
    paper_images = json.loads(image_file.read_text()) if image_file.exists() else None
    if paper_images is not None:
        for paper in selected:
            name = paper['id']
            if name not in paper_images:
                require(False, f'{name}: homepage thumbnail metadata missing')
                continue
            image = paper_images[name]
            require((OUT / image.get('path', '')).is_file(), f'{name}: thumbnail asset missing')
            require(all(image.get(key) for key in ('altEn', 'altZh', 'sourceUrl', 'figure', 'credit')),
                    f'{name}: thumbnail attribution, figure identifier, or bilingual alt text missing')
            require(urlsplit(image.get('sourceUrl', '')).scheme == 'https', f'{name}: thumbnail source must be HTTPS')
    actual_figure_count = sum(p['id'] in (paper_images or {}) for p in selected)
    for language, folder in [('en', ''), ('zh-CN', 'zh')]:
        for filename in ('index.html', 'publications.html'):
            path = (OUT / folder / filename).resolve()
            require(path in docs, f'Missing {folder}/{filename}')
            if path not in docs:
                continue
            doc = docs[path]
            require(sum(t == 'h1' for t, _ in doc.tags) == 1, f'{path}: expected one h1')
            require(sum(t == 'main' for t, _ in doc.tags) == 1, f'{path}: expected one main landmark')
            require(any(t == 'html' and a.get('lang') == language for t, a in doc.tags), f'{path}: wrong page language')
            require(any(t == 'link' and a.get('rel') == 'canonical' for t, a in doc.tags), f'{path}: canonical URL missing')
            require(len(doc.structured) == 1, f'{path}: structured profile missing')
            emails = {urlsplit(url).path for url in doc.references if url.startswith('mailto:')}
            require(emails == CONTACT_EMAILS, f'{path}: contact links must contain exactly the two authorized emails')
            require(any(t == 'img' and 'brand-mark' in a.get('class', '').split() for t, a in doc.tags),
                    f'{path}: new logo image missing')
            if language == 'en':
                require('Research Professor' not in doc.source, f'{path}: obsolete English job title remains')
            require(any(tag == 'aside' and 'profile' in a.get('class', '').split() for tag, a in doc.tags),
                    f'{path}: missing profile sidebar')
            hint_count = 1 if filename == 'publications.html' else 4
            for cue in ['for-mouse', 'for-touch']:
                require(sum(cue in a.get('class', '').split() for _, a in doc.tags) >= hint_count,
                        f'{path}: disclosure hints missing for {cue}')
            banner = doc.source.partition('class="masthead"')[2].partition('</div></div>')[0]
            require(re.findall(r'publications.html\?topic=([a-z]+)',banner) == expected_topics,
                    f'{path}: wrong banner links')
            for topic in expected_topics:
                require(f'publications.html?topic={topic}' in doc.references and
                        any(topic in entry['topics'] for entry in publications),
                        f'{path}: missing topic shortcut or empty topic {topic}')
            institution = next((i for i, (_, a) in enumerate(doc.tags) if 'profile-affiliation' in a.get('class', '').split()), None)
            laboratory = next((i for i, (_, a) in enumerate(doc.tags) if 'profile-lab' in a.get('class', '').split()), None)
            require(institution is not None and laboratory == institution + 1,
                    f'{path}: laboratory must immediately follow the institution')
            local_map = ('../' if folder else '') + 'assets/visitor-world.svg'
            maps = [urlsplit(a.get('src', '')).path for t, a in doc.tags if t == 'img' and 'visitor-map' in a.get('class', '').split()]
            require(maps == [local_map], f'{path}: expected a single local visitor map')
            endpoints = [a.get('data-endpoint') for t, a in doc.tags if a.get('id') == 'visitor-map']
            require(endpoints == [visitor['endpoint']], f'{path}: unexpected visitor counter')
            footer = doc.source.partition('id="visitor-map"')[2].partition('</section>')[0]
            require('<a ' not in footer and 'href=' not in footer, f'{path}: visitor links should stay off the map')
            backup = footer.partition('id="visitor-snapshot">')[2].partition('</script>')[0]
            require(backup and json.loads(backup) == summary, f'{path}: inconsistent built-in summary')
            require(f'id="visit-count">{summary["visits"]}</strong>' in footer and
                    'data-state="saved"' in footer and 'visitor-summary.json' in footer,
                    f'{path}: missing timestamped fallback')
            require({a['data-area'] for t, a in doc.tags if t == 'li' and 'data-area' in a}
                    == set(summary['byArea']), f'{path}: missing country totals')
            require(all(key in footer for key in ['visitor-names', 'visitor-sync', 'visitor-retry', 'visitor-areas']),
                    f'{path}: missing live sync controls')
            require('class="visitor-markers"></svg>' in footer and 'class="location-list"' in footer,
                    f'{path}: map should be populated only from IP estimates')
            require('30 分钟' not in footer and '30 minutes' not in footer,
                    f'{path}: stale visitor deduplication notice')
            rows = [a for t, a in doc.tags if t == 'li' and 'publication' in a.get('class', '').split()]
            expected = len(publications) if filename == 'publications.html' else selected_count
            require(len(rows) == expected, f'{path}: expected {expected} publication rows, found {len(rows)}')
            require(sum('pub-metrics' in a.get('class', '').split() for _, a in doc.tags) == expected,
                    f'{path}: every publication needs journal metrics or an explicit not-applicable label')
            expected_na = sum(p['type'] != 'journal' for p in (publications if filename == 'publications.html' else selected))
            require(sum('metrics-na' in a.get('class', '').split() for _, a in doc.tags) == expected_na,
                    f'{path}: conference papers and preprints must not inherit journal metrics')
            require(all('hidden' not in row for row in rows), f'{path}: papers must remain visible without JS')
            if filename == 'publications.html':
                require([a.get('id') for t, a in doc.tags if t == 'select'] ==
                        ['year-filter', 'topic-filter', 'type-filter', 'authorship-filter'],
                        f'{path}: missing publication filters')
                options = doc.source.partition('id="authorship-filter">')[2].partition('</select>')[0]
                require(re.findall(r'<option value="([^"]*)"', options) == ['', 'first', 'corresponding', 'other'],
                        f'{path}: incorrect authorship filter options')
                for row, paper in zip(rows, sorted(publications, key=lambda p: -p['year'])):
                    roles = set()
                    first = bool(re.match(r'^(Chao Ren|C\.\s*Ren)(,|\s+and\b)', paper['authors']))
                    require(first == paper['firstAuthor'], f"{paper['id']}: first author metadata mismatch")
                    if first or 'Chao Ren' in paper.get('equalContributionAuthors', []):
                        roles.add('first')
                    if paper.get('correspondingAuthor') is True:
                        roles.add('corresponding')
                    require(set(row.get('data-authorship', '').split()) == (roles or {'other'}),
                            f"{path}: wrong authorship for {paper['id']}")
                require(all('data-search' in row for row in rows), f'{path}: paper missing search text')
                require(any(t == 'label' and a.get('for') == 'publication-search' for t, a in doc.tags), f'{path}: search field label missing')
                require(not any(t == 'a' and 'pub-thumbnail' in a.get('class', '').split() for t, a in doc.tags),
                        f'{path}: full bibliography should remain a compact list without thumbnails')
                require(sum('preprint-label' in a.get('class', '').split() for _, a in doc.tags) == preprint_count,
                        f'{path}: preprints must be visibly distinguished from published articles')
            else:
                require([normalized(title) for title in doc.paper_titles] == [normalized(p['title']) for p in selected],
                        f'{path}: rendered representative paper order differs from the requested selection')
                language_profile = profile['zh' if language == 'zh-CN' else 'en']
                section_text = {key: normalized(' '.join(parts)) for key, parts in doc.section_texts.items()}
                for paragraph in language_profile['bio']:
                    require(normalized(paragraph) in section_text.get('about', ''), f'{path}: incomplete biography')
                for key in ('research', 'work'):
                    require([a['id'] for tag, a in doc.tags if tag == 'article' and a.get('id','').startswith(key + '-')] ==
                            [key+'-'+topic for topic in expected_topics], f'{path}: {key} topics out of order')
                degree_box = doc.source.partition('class="degree-programs">')[2].partition('</ul>')[0]
                require(degree_box.count('<li>') == 2 and '081002' in degree_box and '085400' in degree_box,
                        f'{path}: expected two distinct admission programs')
                require([a['datetime'] for tag, a in doc.tags if tag == 'time' and 'datetime' in a] ==
                        [n['date'] for n in language_profile['news']], f'{path}: news timeline invalid')
                for update in language_profile['news']:
                    require(normalized(update['text']) in section_text.get('news', ''), f'{path}: missing news item')
                for paper in selected:
                    note = paper_notes.get(paper['id'], {}).get('zh' if language == 'zh-CN' else 'en', '')
                    require(bool(note.strip()) and normalized(note) in section_text.get('publications', ''),
                            f'{path}: missing research note for {paper["id"]}')
                for key in ('experience', 'education'):
                    for entry in language_profile[key]:
                        for field in ('period', 'institution', 'detail'):
                            require(normalized(entry[field]) in section_text.get(key, ''), f'{path}: missing {key} {field}')
                        for mentor in entry.get('mentors', []):
                            require(mentor in section_text.get(key, ''),
                                    f'{path}: {mentor} is missing from the {key} section')
                            for honor in fellows.get(mentor, {}).get('honors', []):
                                require(honor['label'] in section_text.get(key, '') and honor['sourceUrl'] in doc.references,
                                        f'{path}: {mentor} Fellowship or its source is missing')
                for group in language_profile['service']:
                    target_section = 'teaching' if group.get('id') == 'teaching' else 'service'
                    target_text = section_text.get(target_section, '')
                    for item in group.get('items', []):
                        for field in ('title', 'period', 'detail'):
                            if item.get(field):
                                require(normalized(item[field]) in target_text,
                                        f'{path}: {group.get("id")} item {item["title"]!r} omits its {field}')
                for key in ('teaching', 'projects'):
                    require(any(h['level'] == 2 and h['section'] == key for h in doc.headings),
                            f'{path}: {key} needs its own level-two section')
                for project in language_profile.get('projects', []):
                    for field in ('title', 'period', 'sponsor', 'role', 'description'):
                        require(normalized(project[field]) in section_text.get('projects', ''),
                                f'{path}: project {project["title"]!r} omits its {field}')
                headings = {h['section']: h for h in doc.headings if h['section'] in {'experience', 'education', 'news'} and h['level'] == 2}
                require(set(headings) == {'experience', 'education', 'news'},
                        f'{path}: experience, education, and news must each have a level-two heading')
                section_order = [a.get('id') for t, a in doc.tags if t == 'section']
                if all(key in section_order for key in ('experience', 'education', 'news')):
                    require(section_order.index('experience') < section_order.index('education') < section_order.index('news'),
                            f'{path}: experience and education must precede recent news')
                honor = profile['zh' if language == 'zh-CN' else 'en'].get('honor')
                require(bool(honor) and honor in doc.source.replace('<wbr>', ''), f'{path}: national young-talent honor missing')
                require(sum('author-role' in a.get('class', '').split() for _, a in doc.tags) == selected_count,
                        f'{path}: each representative paper must identify first/co-first authorship')
                if paper_images is not None:
                    require(sum('pub-thumbnail' in a.get('class', '').split() for _, a in doc.tags) == actual_figure_count,
                            f'{path}: original figure coverage differs from the selected-paper image manifest')
    for css_path in (OUT / 'assets').rglob('*.css'):
        css = css_path.read_text()
        for _, url in re.findall(r'url\(\s*([\'"]?)(.*?)\1\s*\)', css):
            resolved = local_target(css_path, url)
            if resolved is None:
                continue
            target, _ = resolved
            require(target.is_relative_to(OUT) and target.is_file(), f'{css_path.name}: missing CSS asset {url}')
            if target.suffix in {'.woff', '.woff2'} and target.is_file():
                require(target.read_bytes()[:4] in {b'wOFF', b'wOF2'}, f'{target.name}: invalid webfont header')
    require(not list(OUT.rglob('*unverified*')), 'Unverified draft file leaked into public output.')
    require(not (OUT / 'original').exists(), 'Original private source folder leaked into public output.')
    require(not (OUT / 'upload').exists(), 'Uploaded source folder leaked into public output.')
    require(not any(p.suffix.lower() in {'.doc', '.docx', '.odt', '.rtf'} for p in OUT.rglob('*')),
            'Private source document leaked into public output.')
    for public_file in OUT.rglob('*'):
        if public_file.suffix.lower() not in {'.html', '.json', '.txt', '.bib', '.md'}:
            continue
        text = public_file.read_text(encoding='utf-8')
        exposed_emails = set(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text))
        # Preserve upstream authors' legally required font-license attribution.
        if public_file.name.lower() not in {'license.txt', 'copying.txt'}:
            require(exposed_emails <= CONTACT_EMAILS,
                    f'{public_file.relative_to(OUT)}: an unauthorized email address appears in public output')
        require(not re.search(r'(?:出生日期|date of birth|\bDOB|性别|\bgender)\s*[:：]', text, re.I),
                f'{public_file.relative_to(OUT)}: private biographical fields appear in public output')
        require(not re.search(r'\b(?:RMB|CNY|SGD|SEK)\s*[\d,]+|\d+(?:\.\d+)?\s*(?:万元|亿元|亿\s*Token)', text, re.I),
                f'{public_file.relative_to(OUT)}: funding or resource amounts appear in public output')
    try:
        ET.parse(OUT / 'sitemap.xml')
    except (ET.ParseError, FileNotFoundError) as error:
        ERRORS.append(f'Invalid sitemap: {error}')
    bib = (OUT / 'assets/publications.bib').read_text()
    require(len(re.findall(r'^@\w+\{', bib, re.M)) == len(publications), 'Combined BibTeX count differs from paper list.')
    if ERRORS:
        for error in ERRORS:
            print('ERROR:', error)
        print(f'Validation failed: {len(ERRORS)} error(s).')
    else:
        print(f'Validated {len(docs)} HTML files, complete bilingual service and mentor coverage, two contact emails, '
              f'{len(publications)} publication records, {selected_count} requested representative papers '
              f'with {actual_figure_count} sourced thumbnails, and public-output privacy checks.')


if __name__ == '__main__':
    main()
    sys.exit(1 if ERRORS else 0)
