'use strict';
// Robinson projection. Half-width and northing at 5° intervals match the local SVG.
function mapPoint(lon, lat) {
  const table = [[178,0],[177.7508,5.5973],[177.1812,11.1947],[176.22,16.792],
    [174.8316,22.3893],[173.194,27.9866],[170.88,33.584],[167.8006,39.1813],
    [164.0448,44.7606],[159.5236,50.2947],[154.4862,55.7566],[148.63,61.1102],
    [142.1508,66.3193],[135.2266,71.3479],[127.9108,76.1507],[119.8296,80.6737],
    [110.5914,84.8085],[101.8516,88.1218],[94.7316,90.2795]];
  const band = Math.abs(lat) / 5;
  const i = Math.min(17, Math.floor(band));
  const value = axis => table[i][axis] + (band - i) * (table[i+1][axis] - table[i][axis]);
  return [180 + lon * value(0) / 180, 91 - Math.sign(lat) * value(1)];
}

// Request only the current connection's coarse location. Never forward the
// provider's response, network address, ISP or network identifiers.
async function estimatePlace(signal) {
  const response = await fetch('https://get.geojs.io/v1/ip/geo.json', {
    signal, credentials:'omit', referrerPolicy:'no-referrer', cache:'no-store', redirect:'error'
  });
  if (!response.ok) return;
  const {country_code:country, region, city, latitude, longitude} = await response.json();
  if (!/^[A-Z]{2}$/.test(country) || (!region && !city) ||
      !String(latitude ?? '').trim() || !String(longitude ?? '').trim()) return;
  const lat = Number(latitude), lon = Number(longitude);
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat)>90 || Math.abs(lon)>180) return;
  return {country, region, city, lat10:Math.round(lat*10), lon10:Math.round(lon*10)};
}

function startVisitorMap(section) {
  const list = section.querySelector('.visitor-list');
  const markers = section.querySelector('.visitor-markers');
  const fallback = section.querySelector('.visitor-fallback');
  const sync = section.querySelector('.visitor-sync');
  const retry = section.querySelector('.visitor-retry');
  const tooltip = section.querySelector('.map-label');
  const total = section.querySelector('#visit-count');
  const mappedCount = section.querySelector('.mapped-count');
  const breakdown = section.querySelector('.location-details');
  const locations = section.querySelector('.location-list');
  const legend = section.querySelector('.visitor-legend');
  const areas = new Set(JSON.parse(section.querySelector('#visitor-areas').textContent));
  const locale = document.documentElement.lang;
  const zh = locale === 'zh-CN';
  const names = new Map(Object.entries(JSON.parse(section.querySelector('#visitor-names').textContent)));
  let display;
  try {
    if (Intl.DisplayNames) display = new Intl.DisplayNames([locale], {type:'region'});
  } catch { /* Country codes remain usable on browsers without region labels. */ }
  const number = new Intl.NumberFormat(locale);
  let latestTotal = -1;
  let last = '';
  const svg = tag => document.createElementNS('http://www.w3.org/2000/svg', tag);
  const country = code => ['TW', 'HK', 'MO'].includes(code) ? 'CN' : areas.has(code) ? code : 'ZZ';
  const nameOf = code => names.get(code) || display?.of(code) || code;
  const level = (n, max) => Math.round(4 * Math.sqrt((n-1) / Math.max(1, max-1)));
  const localNames = {
    'Hong Kong':'香港', 'Macao':'澳门', 'Macau':'澳门', 'Taiwan':'台湾', 'Taipei':'台北', 'New Taipei':'新北',
    'Beijing':'北京','Shanghai':'上海','Tianjin':'天津','Chongqing':'重庆','Guangdong':'广东','Guangzhou':'广州',
    'Shenzhen':'深圳','Zhejiang':'浙江','Hangzhou':'杭州','Jiangsu':'江苏','Nanjing':'南京','Suzhou':'苏州',
    'Hubei':'湖北','Wuhan':'武汉','Hunan':'湖南','Changsha':'长沙','Sichuan':'四川','Chengdu':'成都',
    'Anhui':'安徽','Hefei':'合肥','Fujian':'福建','Xiamen':'厦门','Fuzhou':'福州','Shandong':'山东',
    'Jinan':'济南','Qingdao':'青岛','Liaoning':'辽宁','Dalian':'大连','Shenyang':'沈阳','Jilin':'吉林',
    'Heilongjiang':'黑龙江','Harbin':'哈尔滨','Guizhou':'贵州','Hainan':'海南','Shaanxi':'陕西',"Xi'an":'西安',
    'Shanxi':'山西','Henan':'河南','Zhengzhou':'郑州','Jiangxi':'江西','Hebei':'河北','Xinjiang':'新疆',
    'Inner Mongolia':'内蒙古','Ningxia':'宁夏','Gansu':'甘肃','Qinghai':'青海','Tibet':'西藏','Guangxi':'广西',
    'Yunnan':'云南','Tokyo':'东京','Singapore':'新加坡','Seoul':'首尔','London':'伦敦',
    'Stockholm':'斯德哥尔摩','California':'加利福尼亚州','New York':'纽约','Washington':'华盛顿',
    'Virginia':'弗吉尼亚州','Oregon':'俄勒冈州','Texas':'得克萨斯州'
  };
  function placeLabel(point) {
    const parts = [nameOf(point.area), point.region, point.city].filter(Boolean)
      .map(name => zh && Object.prototype.hasOwnProperty.call(localNames, name) ? localNames[name] : name);
    return [...new Set(parts)].join(' · ');
  }

  function replace(target, fragment) {
    target.textContent = '';
    target.appendChild(fragment);
  }

  function show(data) {
    if (!data.byArea || !Number.isSafeInteger(data.visits) || data.visits < latestTotal) return;
    const merged = new Map();
    for (const [key,count] of Object.entries(data.byArea)) {
      if (!Number.isSafeInteger(count) || count < 1) return;
      const code = country(key);
      merged.set(code, (merged.get(code) || 0) + count);
    }
    const entries = [...merged].sort(([a,m],[b,n]) => n-m || a.localeCompare(b));
    if (entries.reduce((sum, row) => sum + row[1], 0) !== data.visits) return;
    const points = [];
    const remaining = new Map(merged);
    // A missing city estimate is never replaced with a country centroid.
    for (const item of Array.isArray(data.byCity) ? data.byCity : []) {
      if (!item || typeof item.city !== 'string' || !item.city.trim() ||
          !Number.isFinite(item.lon) || !Number.isFinite(item.lat) ||
          Math.abs(item.lon)>180 || Math.abs(item.lat)>90 ||
          !Number.isSafeInteger(item.visits) || item.visits<1) continue;
      const area = country(item.area);
      if (area === 'ZZ' || (remaining.get(area) || 0) < item.visits) continue;
      remaining.set(area,remaining.get(area)-item.visits);
      points.push({...item,area,region:typeof item.region === 'string' ? item.region : ''});
    }
    const signature = JSON.stringify([entries,points]);
    if (last === signature) return true;
    // Do not let a map rendering problem freeze the country totals.
    latestTotal = data.visits;
    total.textContent = number.format(data.visits);
    const peak = entries[0][1];
    const rows = document.createDocumentFragment();
    for (const [code, count] of entries) {
      const row = document.createElement('li');
      const label = document.createElement('span');
      const bar = document.createElement('i');
      const value = document.createElement('b');
      label.textContent = nameOf(code);
      value.textContent = number.format(count);
      bar.setAttribute('aria-hidden', 'true');
      bar.style.setProperty('--share', count / peak);
      row.dataset.area = code;
      row.dataset.level = level(count,peak);
      row.append(label, bar, value);
      rows.append(row);
    }
    replace(list, rows);
    try {
      drawMap(points);
      last = signature;
    } catch {
      markers.textContent = '';
      legend.hidden = breakdown.hidden = tooltip.hidden = true;
      mappedCount.textContent = zh ? '地图暂时无法显示' : 'Map unavailable';
    }
    return true;
  }

  function drawMap(points) {
    const placed = [];
    const dots = document.createDocumentFragment();
    const details = document.createDocumentFragment();
    const localPeak = points.reduce((peak,p) => Math.max(peak,p.visits),1);
    for (const [index, point] of points.entries()) {
      const [x,y] = mapPoint(point.lon,point.lat);
      const g = svg('g'), halo = svg('circle'), dot = svg('circle');
      const radius = 2.1 + 4.2 * Math.sqrt(point.visits / localPeak);
      // Separate close places. Leader lines still end at the projected location.
      let cx = x, cy = y;
      for (let i = 1; i <= 180; i++) {
        if (placed.every(p => Math.hypot(p.x - cx, p.y - cy) >= p.r + radius + 1.5) &&
            cx > radius && cy > radius && cx < 360 - radius && cy < 182 - radius) break;
        const distance = 2.35 * Math.sqrt(i);
        cx = x + distance * Math.cos(2.4 * i);
        cy = y + distance * Math.sin(2.4 * i);
      }
      placed.push({x:cx, y:cy, r:radius});
      const row = document.createElement('li');
      const label = document.createElement('span');
      const value = document.createElement('b');
      label.textContent = placeLabel(point);
      value.textContent = number.format(point.visits);
      row.append(label,value);
      row.tabIndex = 0;
      details.append(row);
      for (const el of [row,g]) {
        el.dataset.area = point.area;
        el.dataset.point = index;
        el.dataset.level = level(point.visits,localPeak);
      }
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
    replace(markers, dots);
    replace(locations, details);
    const covered = number.format(points.reduce((sum,p)=>sum+p.visits,0));
    mappedCount.textContent = points.length
      ? (zh ? 'IP 估算 · 已定位 ' + covered + ' 次访问' : 'IP estimates · ' + covered + ' visits mapped')
      : (zh ? '暂无可定位的访问' : 'No local estimates yet');
    legend.hidden = breakdown.hidden = points.length === 0;
  }

  let highlighted = [];
  function clear() {
    tooltip.hidden = true;
    highlighted.forEach(el => el.classList.remove('highlight'));
    highlighted = [];
  }
  function highlight(event) {
    const target = event.target.closest('[data-area]');
    clear();
    if (!target) return;
    const {area,point} = target.dataset;
    const countryRow = list.querySelector('[data-area="' + area + '"]');
    const group = [...markers.children].filter(el => el.dataset.area === area &&
      (point === undefined || el.dataset.point === point));
    const rows = group.map(g=>locations.children[g.dataset.point]);
    highlighted = [countryRow,...group,...rows].filter(Boolean);
    highlighted.forEach(el => el.classList.add('highlight'));
    if (group.length !== 1) return;
    const rect = group[0].querySelector('circle:last-child').getBoundingClientRect();
    const box = markers.getBoundingClientRect();
    tooltip.textContent = rows[0].firstChild.textContent + ' · ' + rows[0].lastChild.textContent;
    tooltip.hidden = false;
    const edge = tooltip.offsetWidth / 2;
    const top = rect.top - box.top;
    const below = top < tooltip.offsetHeight + 9;
    tooltip.style.left = Math.max(edge, Math.min(box.width-edge, rect.left - box.left + rect.width/2)) + 'px';
    tooltip.style.top = (below ? top + rect.height + 7 : top - tooltip.offsetHeight - 7) + 'px';
  }
  locations.addEventListener('focusin',highlight);
  locations.addEventListener('focusout',clear);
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

  // A POST represents a page view. All sync triggers and retries are GET-only.
  const privateMode = navigator.doNotTrack === '1' || navigator.globalPrivacyControl;
  if (privateMode) section.querySelector('.visitor-private').hidden = false;
  const localTime = new Intl.DateTimeFormat(locale, {
    hour:'2-digit', minute:'2-digit', second:'2-digit', hour12:false
  });
  // Keep a timestamped copy of public totals, independent of the external counter.
  const cacheKey = 'public-visitor-summary-v1';
  const savedTime = new Intl.DateTimeFormat(locale, {
    year:'numeric', month:'2-digit', day:'2-digit', hour:'2-digit', minute:'2-digit', hourCycle:'h23'
  });
  let mirrorReading = false;
  let nextMirror = 0;
  let nextPoll = 0;
  let failures = 0;
  let reading = false;
  let lastSuccess = 0;
  let sequence = 0;
  let committed = 0;
  let channel;
  const visible = () => {
    if (document.hidden) return false;
    const rect = section.getBoundingClientRect();
    return rect.top < window.innerHeight && rect.bottom > 0;
  };
  function readVisible() {
    if (!visible()) return;
    if (Date.now() >= nextPoll) refresh(false);
    if (sync.dataset.state !== 'live') readMirror();
  }
  function markSaved() {
    sync.dataset.state = 'saved';
    sync.textContent = lastSuccess
      ? (zh ? '截至 ' : 'As of ') + savedTime.format(lastSuccess)
      : (zh ? '正在重试' : 'Retrying');
  }
  function applySummary(data) {
    if (!data || sync.dataset.state === 'live' || data.since !== '2026-12-09') return;
    const stamp = Date.parse(data.asOf);
    if (!Number.isFinite(stamp) || data.visits < latestTotal ||
        (data.visits === latestTotal && stamp <= lastSuccess) || !show(data)) return;
    lastSuccess = stamp;
    markSaved();
  }
  async function readMirror() {
    if (mirrorReading || Date.now() < nextMirror || !section.dataset.summary) return;
    mirrorReading = true;
    nextMirror = Date.now() + 60000;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 6500);
    try {
      const response = await fetch(section.dataset.summary, {
        cache:'no-cache', credentials:'omit', mode:'same-origin', signal:controller.signal
      });
      if (response.ok) applySummary(await response.json());
    } catch {
      // The page already contains the last published country and city totals.
    } finally {
      clearTimeout(timer);
      mirrorReading = false;
    }
  }
  function disconnected() {
    markSaved();
    fallback.hidden = retry.hidden = false;
    // A repeatedly unreachable host should not keep the network busy.
    nextPoll = Date.now() + Math.min(60000, 3000 * 2 ** Math.min(failures++, 5));
    readMirror();
  }
  function synced(data) {
    nextPoll = failures = 0;
    lastSuccess = Date.now();
    sync.dataset.state = 'live';
    sync.textContent = (zh ? '已同步 ' : 'Synced ') + localTime.format(lastSuccess);
    fallback.hidden = retry.hidden = true;
    // Session-only, public aggregates. Do not store a visitor ID or request details.
    if (!privateMode) {
      try {
        const {since, visits, byArea, byCity} = data;
        sessionStorage.setItem(cacheKey, JSON.stringify({
          since, visits, byArea, byCity, asOf:new Date(lastSuccess).toISOString()
        }));
      } catch { /* Storage can be disabled. */ }
    }
  }
  try {
    applySummary(JSON.parse(section.querySelector('#visitor-snapshot').textContent));
    if (!privateMode) applySummary(JSON.parse(sessionStorage.getItem(cacheKey)));
  } catch { /* A damaged cache cannot prevent a live request. */ }
  // Tell other visible tabs to read the new total, without sending location data.
  try {
    if (window.BroadcastChannel) {
      channel = new BroadcastChannel('homepage-visit-updates');
      channel.onmessage = readVisible;
    }
  } catch { /* Polling works without cross-tab messaging. */ }
  async function refresh(record, place) {
    if (!record && (reading || document.hidden)) return;
    if (!record) reading = true;
    const ticket = ++sequence;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), record ? 9000 : 6000);
    const endpoint = section.dataset.endpoint;
    try {
      const response = await fetch(record ? endpoint : endpoint + '?t=' + Date.now(), {
        method: record ? 'POST' : 'GET',
        credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store',
        body: record && place ? JSON.stringify(place) : undefined,
        keepalive: record, signal: controller.signal
      });
      if (!response.ok) throw new Error('Statistics unavailable');
      const data = await response.json();
      if (Number.isSafeInteger(data.visits) && data.visits < latestTotal) return;
      if (!show(data)) throw new Error('Incomplete statistics');
      committed = Math.max(committed, ticket);
      synced(data);
      if (record && channel) channel.postMessage('updated');
    } catch {
      if (ticket >= committed) disconnected();
    } finally {
      clearTimeout(timer);
      if (!record) reading = false;
    }
  }
  function init() {
    if (document.hidden) return;
    document.removeEventListener('visibilitychange', init);
    if (location.origin !== 'https://rccccc-95.github.io' || privateMode) {
      refresh(false);
      return;
    }
    // Commit one page view even when geolocation times out or the user leaves early.
    const lookup = new AbortController();
    const flush = () => finish();
    const onVisibility = () => { if (document.hidden) flush(); };
    const timer = setTimeout(flush, 3000);
    function finish(place) {
      if (lookup.signal.aborted) return;
      clearTimeout(timer);
      window.removeEventListener('pagehide', flush);
      document.removeEventListener('visibilitychange', onVisibility);
      lookup.abort();
      if (navigator.onLine === false) {
        // No POST has been sent. Submit exactly once when the browser reconnects.
        window.addEventListener('online', () => refresh(true), {once:true});
        disconnected();
      } else {
        refresh(true, place);
      }
    }
    window.addEventListener('pagehide', flush);
    document.addEventListener('visibilitychange', onVisibility);
    estimatePlace(lookup.signal).then(finish, flush);
  }
  window.addEventListener('pageshow', event => {
    if (!event.persisted) return;
    if (document.hidden) document.addEventListener('visibilitychange', init);
    else init();
  });
  retry.addEventListener('click', () => {
    nextMirror = 0;
    readMirror();
    refresh(false);
  });
  window.addEventListener('online', () => refresh(false));
  window.addEventListener('offline', disconnected);
  window.addEventListener('focus', readVisible);
  document.addEventListener('visibilitychange', readVisible);
  if (window.IntersectionObserver) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) readVisible();
    });
    observer.observe(section);
  }
  window.setInterval(readVisible, 3000);
  sync.hidden = false;
  if (!lastSuccess) sync.textContent = zh ? '同步中…' : 'Syncing…';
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
      current = sections[sections.length - 1]?.link;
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
