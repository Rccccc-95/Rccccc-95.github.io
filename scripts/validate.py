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
        self.json_script = None
        self.structured = []
        self.feed(path.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if attrs.get('id'):
            self.ids[attrs['id']] += 1
        for attribute in ('href', 'src'):
            if attrs.get(attribute):
                self.references.append(attrs[attribute])
        if attrs.get('aria-controls'):
            self.controls.extend(attrs['aria-controls'].split())
        if tag == 'img':
            require('alt' in attrs, f'{self.path.name}: image missing alt text')
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.json_script = []

    def handle_endtag(self, tag):
        if tag == 'script' and self.json_script is not None:
            try:
                self.structured.append(json.loads(''.join(self.json_script)))
            except json.JSONDecodeError as error:
                ERRORS.append(f'{self.path}: invalid JSON-LD: {error}')
            self.json_script = None

    def handle_data(self, data):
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
    allowed_topics = {'quantum', 'federated', 'energy', 'trustworthy', 'foundation'}
    for paper in publications:
        name = paper['id']
        require(bool(re.fullmatch(r'[a-z0-9-]+', name)), f'Unsafe publication filename: {name}')
        require(paper['type'] in {'journal', 'conference', 'preprint'}, f'{name}: invalid type')
        require(isinstance(paper['year'], int) and 1900 <= paper['year'] <= 2100, f'{name}: invalid year')
        require(set(paper['topics']) <= allowed_topics, f'{name}: unknown topic')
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
    selected_count = sum(p['selected'] for p in publications)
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
            rows = [a for t, a in doc.tags if t == 'li' and 'publication' in a.get('class', '').split()]
            expected = len(publications) if filename == 'publications.html' else selected_count
            require(len(rows) == expected, f'{path}: expected {expected} publication rows, found {len(rows)}')
            require(all('hidden' not in row for row in rows), f'{path}: papers must remain visible without JS')
            if filename == 'publications.html':
                require(all('data-search' in row for row in rows), f'{path}: paper missing search text')
                require(any(t == 'label' and a.get('for') == 'publication-search' for t, a in doc.tags), f'{path}: search field label missing')
    require(not list(OUT.rglob('*unverified*')), 'Unverified draft file leaked into public output.')
    require(not (OUT / 'original').exists(), 'Original private source folder leaked into public output.')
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
        print(f'Validated {len(docs)} HTML files, bilingual navigation, local assets/anchors, {len(publications)} publication records and BibTeX downloads.')


if __name__ == '__main__':
    main()
    sys.exit(1 if ERRORS else 0)
