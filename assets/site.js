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

// Native details keep every record reachable even without JavaScript.
const zhPage = document.documentElement.lang === 'zh-CN';
const sectionLinks = [...document.querySelectorAll('.header-nav a[href^="#"]')];
if (sectionLinks.length) {
  const publicationLink = navigation.querySelector('a[href="publications.html"]');
  const sections = [...document.querySelectorAll('main section[id]')];
  const groups = {about: 'about', research: 'research', experience: 'experience',
    education: 'experience', news: 'experience', publications: 'publications',
    projects: 'research', awards: 'experience', teaching: 'service', service: 'service', contact: 'contact'};
  let active;
  const updateNav = () => {
    const previous = active;
    active = 'about';
    for (const section of sections) {
      if (section.getBoundingClientRect().top <= 130) active = groups[section.id] || active;
    }
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) active = 'contact';
    if (active === previous) return;
    [...sectionLinks, publicationLink].filter(Boolean).forEach(link => {
      if (link.hash === '#' + active || (link === publicationLink && active === 'publications')) {
        link.setAttribute('aria-current', 'location');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  };
  updateNav();
  window.addEventListener('scroll', updateNav, {passive:true});
  window.addEventListener('resize', updateNav);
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
let printDetails = [];
window.addEventListener('beforeprint', () => {
  printDetails = [...document.querySelectorAll('main details:not([open]):not(.citation-box):not(.metric-details)')];
  for (const item of printDetails) item.open = true;
});
window.addEventListener('afterprint', () => {
  for (const item of printDetails) item.open = false;
  printDetails = [];
});

// The record, including its date or description, is the hover target.
// Native <details> keeps touch, keyboard and no-script navigation available.
const timelines = [...document.querySelectorAll('.timeline-entry')];
const timelineToggle = document.querySelector('.timeline-toggle');
const previews = new Set();
function updateTimelineToggle() {
  if (!timelineToggle) return;
  const expanded = timelines.every(item => item.open && !previews.has(item));
  timelineToggle.textContent = expanded ? timelineToggle.dataset.collapse : timelineToggle.dataset.expand;
  timelineToggle.hidden = false;
}
timelineToggle?.addEventListener('click', () => {
  const openAll = !timelines.every(item => item.open && !previews.has(item));
  for (const item of timelines) {
    previews.delete(item);
    item.open = openAll;
  }
  updateTimelineToggle();
});
updateTimelineToggle();

function enablePreview(item) {
  const summary = item.querySelector('summary');
  const region = item.closest('.timeline li, .service-group, .pub-visual') || item;
  let openTimer, closeTimer;
  let inside = false;
  let dismissed = false;
  let leaveY = 0;

  function closePreview() {
    if (!previews.has(item) || inside || item.matches(':focus-within')) return;
    previews.delete(item);
    // Keep the next row under the cursor when a long list above it closes.
    const bottom = region.getBoundingClientRect().bottom;
    item.open = false;
    if (bottom <= leaveY + 1) {
      const offset = region.getBoundingClientRect().bottom - bottom;
      if (offset) window.scrollBy({top: offset, behavior: 'instant'});
    }
  }
  region.addEventListener('pointerenter', event => {
    if (event.pointerType !== 'mouse' || event.buttons) return;
    inside = true;
    clearTimeout(closeTimer);
  });
  // Wait for a real mouse movement. Scrolling past rows under a stationary
  // cursor must not trigger a cascade of expanding and collapsing lists.
  region.addEventListener('pointermove', event => {
    if (dismissed || !inside || item.open || openTimer || event.buttons || event.pointerType !== 'mouse') return;
    if (event.target.closest('.mentors a')) return;
    openTimer = setTimeout(() => {
      openTimer = null;
      if (!inside || item.open || !region.matches(':hover')) return;
      previews.add(item);
      item.open = true;
    }, 180);
  });
  region.addEventListener('pointerleave', event => {
    if (event.pointerType !== 'mouse') return;
    inside = false;
    dismissed = false;
    leaveY = event.clientY;
    clearTimeout(openTimer);
    openTimer = null;
    closeTimer = setTimeout(closePreview, 150);
  });
  item.addEventListener('focusout', () => setTimeout(closePreview, 0));
  summary.addEventListener('click', event => {
    clearTimeout(openTimer);
    openTimer = null;
    if (previews.delete(item)) {
      // A click on a preview keeps it visible after the pointer leaves.
      event.preventDefault();
      updateTimelineToggle();
    }
  });
  item.addEventListener('toggle', () => {
    if (!item.open) {
      previews.delete(item);
      dismissed = inside;
    }
    if (item.classList.contains('timeline-entry')) updateTimelineToggle();
  });
}
document.querySelectorAll('main details').forEach(enablePreview);
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const focused = event.target.closest('details[open]');
  if (focused) {
    focused.querySelector('summary').focus({preventScroll: true});
    focused.open = false;
  }
  for (const item of previews) item.open = false;
  previews.clear();
});
