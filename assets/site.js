'use strict';
const visitorMap = document.querySelector('.visitor-map');
if (visitorMap) {
  const mapLink = visitorMap.closest('.visitor-map-link');
  const unavailable = document.querySelector('.visitor-unavailable');
  function updateMapAvailability() {
    const failed = visitorMap.complete && visitorMap.naturalWidth === 0;
    mapLink.hidden = failed;
    unavailable.hidden = !failed;
  }
  visitorMap.addEventListener('load', updateMapAvailability);
  visitorMap.addEventListener('error', updateMapAvailability);
  if (visitorMap.complete) updateMapAvailability();
}
const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.header-nav');
menuButton?.addEventListener('click', () => {
  const open = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(open));
  navigation.classList.toggle('open', open);
});
navigation?.addEventListener('click', event => {
  if (event.target.closest('a')) {
    navigation.classList.remove('open');
    menuButton?.setAttribute('aria-expanded', 'false');
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navigation?.classList.contains('open')) {
    navigation.classList.remove('open');
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.focus();
  }
});
const search = document.querySelector('#publication-search');
if (search) {
  const year = document.querySelector('#year-filter');
  const topic = document.querySelector('#topic-filter');
  const type = document.querySelector('#type-filter');
  const papers = [...document.querySelectorAll('[data-publication]')];
  const status = document.querySelector('#results-status');
  const zh = document.documentElement.lang === 'zh-CN';
  const params = new URLSearchParams(location.search);
  search.value = params.get('q') || '';
  for (const [key, el] of [['year', year], ['topic', topic], ['type', type]]) {
    const value = params.get(key);
    if ([...el.options].some(option => option.value === value)) el.value = value;
  }
  function filter(updateUrl = true) {
    const terms = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const paper of papers) {
      const match = terms.every(term => paper.dataset.search.includes(term)) &&
        (!year.value || paper.dataset.year === year.value) &&
        (!topic.value || paper.dataset.topics.split(' ').includes(topic.value)) &&
        (!type.value || paper.dataset.type === type.value);
      paper.hidden = !match;
      if (match) count++;
    }
    for (const group of document.querySelectorAll('.year-group')) {
      group.hidden = ![...group.querySelectorAll('[data-publication]')].some(paper => !paper.hidden);
    }
    status.textContent = zh ? `显示 ${count} / ${papers.length} 篇论文` : `Showing ${count} of ${papers.length} publications`;
    document.querySelector('#no-results').hidden = count !== 0;
    if (updateUrl) {
      const next = new URL(location.href);
      for (const [key, value] of [['q', search.value.trim()], ['year', year.value], ['topic', topic.value], ['type', type.value]]) {
        if (value) next.searchParams.set(key, value); else next.searchParams.delete(key);
      }
      history.replaceState(null, '', next);
    }
    for (const link of document.querySelectorAll('.language a')) {
      const target = new URL(link.href);
      target.search = location.search;
      link.href = target.href;
    }
  }
  search.addEventListener('input', () => filter());
  [year, topic, type].forEach(el => el.addEventListener('change', () => filter()));
  document.querySelector('#reset-filters').addEventListener('click', () => {
    search.value = year.value = topic.value = type.value = '';
    filter(); search.focus();
  });
  filter(false);
}
