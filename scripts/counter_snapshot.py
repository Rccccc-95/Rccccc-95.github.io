"""Mirror the public visitor aggregates for readers who cannot reach the API."""
import json
import os
import unicodedata
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
SETTINGS = json.loads((ROOT / 'data/visitor-map.json').read_text())
AREAS = set(json.loads((ROOT / 'assets/visitor-atlas.json').read_text())['places']) | {'ZZ'}
PUBLISHED = 'https://rccccc-95.github.io/visitor-summary.json'
DATE_FORMAT = '%Y-%m-%dT%H:%M:%SZ'


def _name(value):
    # Restrict this public file to the same place-name alphabet as the counter.
    return (isinstance(value, str) and len(value) <= 80
            and (not value or value[0].isalpha())
            and all(c in " .,'’()-" or unicodedata.category(c)[0] in 'LM' for c in value))


def _count(n):
    return type(n) is int and 0 < n < 2**53


def _summary(data, *, live=False):
    """Check totals and copy only public fields. Ignore malformed map markers."""
    visits, areas, cities = data['visits'], data['byArea'], data['byCity']
    if (data['since'] != SETTINGS['since'] or not _count(visits)
            or not isinstance(areas, dict) or not isinstance(cities, list)
            or not areas.keys() <= AREAS or not all(map(_count, areas.values()))
            or sum(areas.values()) != visits):
        raise ValueError('Invalid country totals')

    as_of = datetime.now(timezone.utc).strftime(DATE_FORMAT) if live else data['asOf']
    if datetime.strptime(as_of, DATE_FORMAT).strftime(DATE_FORMAT) != as_of:
        raise ValueError('Invalid snapshot timestamp')
    remaining, rows = areas.copy(), []
    for row in cities:
        if not isinstance(row, dict):
            continue
        area, city, region = row.get('area'), row.get('city'), row.get('region', '')
        count, lat, lon = row.get('visits'), row.get('lat'), row.get('lon')
        if (not isinstance(area, str) or area == 'ZZ'
                or not _count(count) or count > remaining.get(area, 0)
                or not city or not _name(city) or not _name(region)
                or type(lat) not in (float, int) or type(lon) not in (float, int)
                or not -90 <= lat <= 90 or not -180 <= lon <= 180):
            continue
        remaining[area] -= count
        rows.append(dict(area=area, region=region, city=city, visits=count,
                         lat=round(lat, 1), lon=round(lon, 1)))
    rows.sort(key=lambda r: (-r['visits'], r['area'], r['region'], r['city']))
    return dict(since=SETTINGS['since'], visits=visits, byArea=dict(sorted(areas.items())),
                byCity=rows, asOf=as_of)


def _read(url, *, live=False):
    try:
        req = Request(url, headers={'Accept': 'application/json', 'Cache-Control': 'no-cache'})
        with urlopen(req, timeout=8) as response:
            return _summary(json.loads(response.read(2_000_000)), live=live)
    except (OSError, HTTPException, ValueError, KeyError, TypeError, RecursionError):
        # A transient problem with the counter must not block homepage updates.
        print('Could not read live totals.' if live else 'Could not read the published snapshot.')
        return None


def snapshot():
    """Use a checked-in aggregate for local or pull-request builds. Never POST."""
    baseline = _summary(json.loads((ROOT / 'data/visitor-baseline.json').read_text()))
    if os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('GITHUB_EVENT_NAME', '').startswith('pull_request'):
        return baseline

    published = _read(PUBLISHED)
    current = _read(SETTINGS['endpoint'], live=True)
    best = published if published and published['visits'] >= baseline['visits'] else baseline
    if current and current['visits'] >= best['visits']:
        best = current

    # The time of the check alone is not a change to the statistics. If either
    # read failed, wait for the next scheduled run instead of replacing the site.
    changed = bool(current and published and best == current and any(
        current[key] != published[key] for key in ('byArea', 'byCity', 'visits')))
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
            print('summary_changed=' + str(changed).lower(), file=output)
    return best


if __name__ == '__main__':
    target = ROOT / '_site/visitor-summary.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(snapshot(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
