'use strict';
// The HTML already contains a dated aggregate snapshot. A blocked or invalid
// response leaves it visible and never sends a reader to another statistics site.
function startVisitorMap(section) {
  const list = section.querySelector('.visitor-list');
  const markers = section.querySelector('.visitor-markers');
  const fallback = section.querySelector('.visitor-fallback');
  const tooltip = section.querySelector('.map-label');
  const total = section.querySelector('#visit-count');
  const places = JSON.parse(section.querySelector('#visitor-places').textContent);
  const locale = document.documentElement.lang;
  const names = new Map([...list.children].map(row => [row.dataset.area, row.firstChild.textContent]));
  names.set('ZZ', locale === 'zh-CN' ? '来源未知' : 'Unknown');
  const display = Intl.DisplayNames && new Intl.DisplayNames([locale], {type:'region'});
  const number = new Intl.NumberFormat(locale);
  const minVisits = Number(total.textContent);
  let last = '';
  const svg = tag => document.createElementNS('http://www.w3.org/2000/svg', tag);

  function show(data, archived = false) {
    if (!data.byArea || !Number.isSafeInteger(data.visits) || data.visits < minVisits) return;
    const merged = new Map();
    for (let [code, count] of Object.entries(data.byArea)) {
      if (!Number.isSafeInteger(count) || count < 1) return;
      if (['TW', 'HK', 'MO'].includes(code)) code = 'CN';
      if (!Object.hasOwn(places, code)) code = 'ZZ';
      merged.set(code, (merged.get(code) || 0) + count);
    }
    const entries = [...merged].sort(([a,m],[b,n]) => n-m || a.localeCompare(b));
    if (entries.reduce((sum, row) => sum + row[1], 0) !== data.visits) return;
    if (last === JSON.stringify(entries)) {
      fallback.hidden = !archived;
      return;
    }
    const peak = entries[0][1];
    const placed = [];
    const rows = document.createDocumentFragment();
    const dots = document.createDocumentFragment();
    for (const [code, count] of entries) {
      const name = names.get(code) || display?.of(code) || code;
      const row = document.createElement('li');
      const label = document.createElement('span');
      const bar = document.createElement('i');
      const value = document.createElement('b');
      label.textContent = name;
      value.textContent = number.format(count);
      bar.setAttribute('aria-hidden', 'true');
      bar.style.setProperty('--share', count / peak);
      row.dataset.area = code;
      row.dataset.level = Math.round(4 * Math.sqrt((count - 1) / Math.max(1, peak - 1)));
      row.append(label, bar, value);
      rows.append(row);
      if (!places[code]) continue;
      const [x,y] = places[code];
      const g = svg('g'), halo = svg('circle'), dot = svg('circle');
      const radius = 2.1 + 4.2 * Math.sqrt(count / peak);
      // Separate close markers while keeping a leader to the original position.
      let cx = x, cy = y;
      for (let i = 1; i <= 90; i++) {
        if (placed.every(p => Math.hypot(p.x - cx, p.y - cy) >= p.r + radius + 1.5) &&
            cx > radius && cy > radius && cx < 360 - radius && cy < 182 - radius) break;
        const distance = 2.2 * Math.sqrt(i);
        cx = x + distance * Math.cos(2.4 * i);
        cy = y + distance * Math.sin(2.4 * i);
      }
      placed.push({x:cx, y:cy, r:radius});
      g.dataset.area = code;
      g.dataset.level = row.dataset.level;
      g.setAttribute('transform', 'translate(' + cx + ' ' + cy + ')');
      if (cx !== x || cy !== y) {
        const leader = svg('line');
        leader.setAttribute('x2', x - cx);
        leader.setAttribute('y2', y - cy);
        g.append(leader);
      }
      halo.setAttribute('class','halo');
      halo.setAttribute('r', radius + 3.3);
      dot.setAttribute('r', radius);
      g.append(halo, dot);
      dots.append(g);
    }
    clear();
    list.replaceChildren(rows);
    markers.replaceChildren(dots);
    total.textContent = number.format(data.visits);
    fallback.hidden = !archived;
    last = JSON.stringify(entries);
  }

  // Highlight the same group on the map and in the accessible text list.
  let highlighted = [];
  function clear() {
    tooltip.hidden = true;
    highlighted.forEach(el => el.classList.remove('highlight'));
    highlighted = [];
  }
  function highlight(event) {
    const code = event.target.closest('[data-area]')?.dataset.area;
    if (code && highlighted[0]?.dataset.area === code) return;
    clear();
    if (!code) return;
    const row = list.querySelector('[data-area="' + code + '"]');
    const point = markers.querySelector('[data-area="' + code + '"]');
    highlighted = [row, point].filter(Boolean);
    highlighted.forEach(el => el.classList.add('highlight'));
    if (!point || !row) return;
    const rect = point.querySelector('circle:last-child').getBoundingClientRect();
    const box = markers.getBoundingClientRect();
    tooltip.textContent = row.firstChild.textContent + ' · ' + row.lastChild.textContent;
    tooltip.hidden = false;
    const edge = tooltip.offsetWidth / 2;
    const top = rect.top - box.top;
    const below = top < tooltip.offsetHeight + 9;
    tooltip.style.left = Math.max(edge, Math.min(box.width-edge, rect.left - box.left + rect.width/2)) + 'px';
    tooltip.style.top = (below ? top + rect.height + 7 : top - tooltip.offsetHeight - 7) + 'px';
  }
  section.addEventListener('pointerover', highlight);
  section.addEventListener('pointerleave', event => {
    if (event.pointerType !== 'touch') clear();
  });
  section.addEventListener('pointerdown', highlight);
  document.addEventListener('pointerdown', event => {
    if (!section.contains(event.target)) clear();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') clear();
  });
  window.addEventListener('resize', clear);
  // Resolve overlaps even if the network is offline.
  show({visits:minVisits, byArea:Object.fromEntries([...list.children].map(row =>
    [row.dataset.area, Number(row.lastChild.textContent)]))}, true);

  const storageKey = 'cr-visit-time';
  const interval = 30 * 60 * 1000;
  let busy = false;
  async function refresh(initial) {
    if (busy) return;
    busy = true;
    let record = initial && location.origin === 'https://rccccc-95.github.io' &&
      navigator.doNotTrack !== '1' && !navigator.globalPrivacyControl;
    const now = Date.now();
    if (record) {
      try {
        const age = now - Number(localStorage.getItem(storageKey));
        if (age >= 0 && age < interval) record = false;
      } catch { record = false; }
    }
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 9000);
    try {
      const response = await fetch(section.dataset.endpoint, {
        method: record ? 'POST' : 'GET',
        credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store', signal: controller.signal
      });
      if (!response.ok) return;
      show(await response.json());
      if (record && fallback.hidden) localStorage.setItem(storageKey, String(now));
    } catch {
      // Keep the last successful totals, or the dated HTML fallback.
    } finally {
      clearTimeout(timer);
      busy = false;
    }
  }
  function init() {
    if (document.hidden) return;
    document.removeEventListener('visibilitychange', init);
    refresh(true);
    window.setInterval(() => {
      const rect = section.getBoundingClientRect();
      if (!document.hidden && rect.top < innerHeight && rect.bottom >= 0) refresh(false);
    }, 120000);
  }
  if (document.hidden) document.addEventListener('visibilitychange', init);
  else init();
}

const visitorSection = document.getElementById('visitor-map');
if (visitorSection) startVisitorMap(visitorSection);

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
  const filters = ['year', 'topic', 'type', 'authorship'].map(key => [key, document.querySelector('#' + key + '-filter')]);
  const {year, topic, type, authorship} = Object.fromEntries(filters);
  const roleNote = document.querySelector('#role-note');
  const papers = [...document.querySelectorAll('[data-publication]')];
  const featuredTopics = [...document.querySelectorAll('.masthead .eyebrow a')];
  const status = document.querySelector('#results-status');
  const zh = document.documentElement.lang === 'zh-CN';
  const roleNotes = zh ? {
    first: '含共同第一作者论文。兼任通讯作者的论文也可在“通讯作者”中查到。',
    corresponding: '仅列出已确认通讯作者身份的论文，含同时担任第一作者的论文。',
    other: '收录现有资料中未标注任超为第一作者、共同第一作者或通讯作者的合作论文。'
  } : {
    first: 'This list includes papers with shared first authorship. Papers with both roles also appear under Corresponding author.',
    corresponding: 'This list includes papers on which Chao Ren is both a first and a corresponding author.',
    other: 'The available records do not list Chao Ren as a first, co-first or corresponding author on these papers.'
  };
  const params = new URLSearchParams(location.search);
  search.value = params.get('q') || '';
  for (const [key, el] of filters) {
    const value = params.get(key);
    if ([...el.options].some(option => option.value === value)) el.value = value;
  }
  function filter(updateUrl = true) {
    const terms = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    for (const link of featuredTopics) {
      if (new URL(link.href).searchParams.get('topic') === topic.value) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    let count = 0;
    for (const paper of papers) {
      const match = terms.every(term => paper.dataset.search.includes(term)) &&
        (!year.value || paper.dataset.year === year.value) &&
        (!topic.value || paper.dataset.topics.split(' ').includes(topic.value)) &&
        (!type.value || paper.dataset.type === type.value) &&
        (!authorship.value || paper.dataset.authorship.split(' ').includes(authorship.value));
      paper.hidden = !match;
      if (match) count++;
    }
    for (const group of document.querySelectorAll('.year-group')) {
      group.hidden = ![...group.querySelectorAll('[data-publication]')].some(paper => !paper.hidden);
    }
    status.textContent = zh ? `显示 ${count} / ${papers.length} 篇论文` : `Showing ${count} of ${papers.length} publications`;
    roleNote.textContent = roleNotes[authorship.value] || '';
    roleNote.hidden = !roleNote.textContent;
    document.querySelector('#no-results').hidden = count !== 0;
    if (updateUrl) {
      const next = new URL(location.href);
      for (const [key, value] of [['q', search.value.trim()], ...filters.map(([key, el]) => [key, el.value])]) {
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
  filters.forEach(([, el]) => el.addEventListener('change', () => filter()));
  document.querySelector('#reset-filters').addEventListener('click', () => {
    search.value = '';
    for (const [, el] of filters) el.value = '';
    filter(); search.focus();
  });
  filter(false);
}

const zhPage = document.documentElement.lang === 'zh-CN';
const sectionLinks = [...document.querySelectorAll('.header-nav a[href^="#"]')];
if (sectionLinks.length) {
  const links = new Map(sectionLinks.map(link => [link.hash.slice(1), link]));
  if (links.has('top')) links.set('about', links.get('top'));
  const archive = navigation.querySelector('a[href="publications.html"]');
  if (archive && !links.has('publications')) links.set('publications', archive);
  const groups = {education: 'experience', news: 'experience', projects: 'research',
    awards: 'experience', teaching: 'service'};
  // A dedicated link always takes priority over a broader section.
  const sections = [...document.querySelectorAll('main [id]')]
    .map(section => ({section, link: links.get(section.id) || links.get(groups[section.id])}))
    .filter(entry => entry.link);
  let active;
  let frame;
  function updateNav() {
    frame = null;
    const offset = navigation.closest('.site-header')?.getBoundingClientRect().bottom || 0;
    let current = sections[0]?.link;
    for (const {section, link} of sections) {
      if (section.getBoundingClientRect().top <= offset + 54) current = link;
    }
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) {
      current = sections.at(-1)?.link;
    }
    if (!current || active === current) return;
    active = current;
    for (const link of links.values()) {
      if (link === active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }
  function queueNav() {
    if (!frame) frame = requestAnimationFrame(updateNav);
  }
  updateNav();
  window.addEventListener('scroll', queueNav, {passive: true});
  window.addEventListener('resize', queueNav);
  document.addEventListener('toggle', queueNav, true);
}
function syncSection() {
  const id = location.hash.slice(1);
  const target = document.getElementById(id);
  if (target?.matches('details')) target.open = true;
  document.querySelectorAll('.language a').forEach(link => {
    link.hash = target ? location.hash : '';
  });
}
syncSection();
window.addEventListener('hashchange', syncSection);
document.addEventListener('click', event => {
  if (navigation?.classList.contains('open') && !event.target.closest('.site-header')) {
    navigation.classList.remove('open');
    menuButton.setAttribute('aria-expanded','false');
  }
});
if (navigator.clipboard?.writeText) {
  for (const button of document.querySelectorAll('.copy-citation')) {
    button.hidden = false;
    button.addEventListener('click', async () => {
      const content = button.closest('.citation-body');
      const message = content.querySelector('.copy-feedback');
      try {
        await navigator.clipboard.writeText(content.querySelector('pre').textContent);
        message.textContent = zhPage ? '已复制' : 'Copied';
      } catch {
        message.textContent = zhPage ? '请手动选择并复制引文。' : 'Select the citation text to copy it.';
      }
    });
  }
}
// Only the mouse previews a record. Native summary buttons handle touch,
// keyboard activation and browsing without JavaScript.
const records = [...document.querySelectorAll('main details')];
const timelines = records.filter(item => item.matches('.timeline-entry'));
const timelineToggle = document.querySelector('.timeline-toggle');
let pendingOpen;
let printing = false;
let printDetails = [];

function updateTimelineToggle() {
  if (!timelineToggle) return;
  const expanded = timelines.every(item => item.hasAttribute('data-pinned'));
  timelineToggle.textContent = expanded ? timelineToggle.dataset.collapse : timelineToggle.dataset.expand;
  timelineToggle.hidden = false;
}

function setMode(item, mode) {
  // A preview is transient. A pinned entry stays open while browsing others.
  if (mode === 'preview' || mode === 'pinned') {
    const actions = item.closest('.paper-actions');
    for (const sibling of actions?.querySelectorAll('details[data-preview]') || []) {
      if (sibling !== item && !sibling.querySelector(':focus-visible')) setMode(sibling, 'closed');
    }
  }
  item.toggleAttribute('data-preview', mode === 'preview');
  item.toggleAttribute('data-pinned', mode === 'pinned');
  const open = mode !== 'closed';
  if (item.open !== open) item.open = open;
  if (item.matches('.timeline-entry')) updateTimelineToggle();
}

function cancelOpen(item) {
  if (!pendingOpen || (item && pendingOpen.item !== item)) return;
  clearTimeout(pendingOpen.timer);
  pendingOpen = null;
}

timelineToggle?.addEventListener('click', () => {
  cancelOpen();
  const mode = timelines.every(item => item.hasAttribute('data-pinned')) ? 'closed' : 'pinned';
  for (const item of timelines) setMode(item, mode);
});

function enablePreview(item) {
  const summary = item.querySelector('summary');
  const region = item.closest('.timeline li, .service-group') || item;
  const targets = [region];
  const paper = item.matches('.paper-brief') ? item.closest('.featured-publication') : null;
  const figure = paper?.querySelector('.pub-visual');
  if (figure) targets.push(figure);
  let fromFigure = false;
  const hovered = () => targets.some(el => el.matches(':hover'));
  function onPointer(type, handler) {
    for (const target of targets) target.addEventListener(type, handler);
  }
  let closeTimer;
  let dismissed = false;

  function closePreview() {
    if (!item.hasAttribute('data-preview') || hovered() || printing) return;
    // Allow crossing the title and authors on the way from figure to note.
    if (fromFigure && paper.matches(':hover')) return;
    // Keyboard navigation should not be interrupted by mouse movement.
    if (item.contains(document.activeElement) && document.activeElement.matches(':focus-visible') &&
        !summary.contains(document.activeElement)) return;
    setMode(item, 'closed');
  }
  function scheduleClose() {
    clearTimeout(closeTimer);
    closeTimer = setTimeout(closePreview, 150);
  }
  paper?.addEventListener('pointerleave', scheduleClose);
  onPointer('pointerenter', event => {
    if (event.pointerType === 'mouse') clearTimeout(closeTimer);
  });
  // Actual motion is required. Layout changes and scrolling can fire
  // pointerenter on unrelated records under a stationary pointer.
  onPointer('pointermove', event => {
    if (event.pointerType !== 'mouse' || item.open || dismissed || printing) return;
    if (event.buttons || event.target.closest('.mentors a')) {
      cancelOpen(item);
      return;
    }
    if (pendingOpen?.item === item) return;
    cancelOpen();
    const viaFigure = event.currentTarget === figure;
    const timer = setTimeout(() => {
      pendingOpen = null;
      if (!item.open && !dismissed && hovered() && !printing) {
        fromFigure = viaFigure;
        setMode(item, 'preview');
      }
    }, 180);
    pendingOpen = {item, timer};
  });
  onPointer('pointerdown', () => cancelOpen(item));
  onPointer('pointerleave', event => {
    if (event.pointerType !== 'mouse') return;
    cancelOpen(item);
    dismissed = false;
    scheduleClose();
  });
  item.addEventListener('focusout', scheduleClose);
  summary.addEventListener('click', event => {
    cancelOpen(item);
    if (item.hasAttribute('data-preview')) {
      // The native click would close the preview instead of keeping it open.
      event.preventDefault();
      setMode(item, 'pinned');
    }
  });
  item.addEventListener('toggle', () => {
    if (printing) return;
    if (!item.open) {
      dismissed = hovered();
      setMode(item, 'closed');
    } else if (!item.hasAttribute('data-preview')) {
      setMode(item, 'pinned');
    }
  });
  if (item.open) setMode(item, 'pinned');
}

records.forEach(enablePreview);
updateTimelineToggle();
function dismissPreviews() {
  cancelOpen();
  for (const item of document.querySelectorAll('details[data-preview]')) setMode(item, 'closed');
}
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  cancelOpen();
  if (document.querySelector('details[data-preview]')) {
    dismissPreviews();
    return;
  }
  const focused = event.target.closest('details[open]');
  if (focused) {
    focused.querySelector('summary').focus({preventScroll: true});
    setMode(focused, 'closed');
  }
});
window.addEventListener('pagehide', dismissPreviews);
window.addEventListener('beforeprint', () => {
  if (printing) return;
  dismissPreviews();
  printing = true;
  printDetails = records.filter(item => !item.open && !item.matches('.citation-box, .metric-details'));
  for (const item of printDetails) item.open = true;
});
window.addEventListener('afterprint', () => {
  for (const item of printDetails) item.open = false;
  printDetails = [];
  printing = false;
});
