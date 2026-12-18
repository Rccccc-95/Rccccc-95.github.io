#!/usr/bin/env python3
"""Regenerate the static Robinson projection with GDAL, pyproj and QGIS world_map.gpkg.
The ordinary site build uses only the committed data and SVG.
"""
from pathlib import Path
import json
import sys

from osgeo import ogr
from pyproj import Proj

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
SOURCE = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/qgis/resources/data/world_map.gpkg'
ogr.UseExceptions()
project = Proj('+proj=robin +datum=WGS84')
scale = 178 / project(180, 0)[0]


def xy(lon, lat):
    x, y = project(lon, lat)
    return [round(180 + x * scale, 2), round(91 - y * scale, 2)]


def line(points):
    return 'M' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)


def coastlines():
    source = ogr.Open(SOURCE)
    land = ogr.Geometry(ogr.wkbMultiPolygon)
    for feature in source.GetLayerByName('countries'):
        for polygon in feature.geometry():
            if polygon.GetArea() > 0.03:
                land.AddGeometry(polygon)
    # Dissolve the geometry before simplification. No internal boundaries are drawn.
    continents = land.UnionCascaded().SimplifyPreserveTopology(.23)
    for lon, lat in [(121, 23.75), (110, 19.25)]:
        assert continents.Contains(ogr.CreateGeometryFromWkt(f'POINT ({lon} {lat})'))
    paths = []
    for polygon in continents:
        for ring in polygon:
            if ring.GetArea() < .08:
                continue
            points = [xy(lon, lat) for lon, lat in ring.GetPoints()[:-1]]
            paths.append(line(points) + 'Z')
    return ''.join(paths)


def world_svg():
    east = [xy(180, lat) for lat in range(-90, 91, 3)]
    west = [xy(-180, lat) for lat in range(90, -91, -3)]
    frame = line(east + west) + 'Z'
    grid = [line([xy(lon, lat) for lat in range(-90, 91, 5)]) for lon in range(-150, 151, 30)]
    grid += [line([xy(-180, lat), xy(180, lat)]) for lat in range(-60, 61, 30)]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 182">
<defs>
  <linearGradient id="water" x2="0" y2="1">
    <stop stop-color="#e5effe"/><stop offset=".58" stop-color="#f1f8ff"/><stop offset="1" stop-color="#deebfc"/>
  </linearGradient>
  <linearGradient id="land" x1="0" y1=".7" x2="1" y2=".1">
    <stop stop-color="#666cca"/><stop offset=".23" stop-color="#4e88df"/>
    <stop offset=".46" stop-color="#66b6ef"/><stop offset=".77" stop-color="#5286db"/><stop offset="1" stop-color="#9393e1"/>
  </linearGradient>
  <linearGradient id="poles" x2="0" y2="1">
    <stop stop-color="white" stop-opacity=".47"/><stop offset=".34" stop-color="white" stop-opacity="0"/>
    <stop offset=".68" stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="white" stop-opacity=".64"/>
  </linearGradient>
  <path id="coast" fill-rule="evenodd" d="{coastlines()}"/>
</defs>
<path fill="url(#water)" stroke="#cedff5" stroke-width=".5" d="{frame}"/>
<path fill="none" stroke="#c7dcf1" stroke-width=".34" d="{''.join(grid)}"/>
<use href="#coast" fill="url(#land)" stroke="#fff" stroke-linejoin="round" stroke-width=".35"/>
<use href="#coast" fill="url(#poles)"/>
</svg>'''


if __name__ == '__main__':
    datafile = ASSETS / 'visitor-atlas.json'
    locations = json.loads(datafile.read_text())['locations']
    (ASSETS / 'visitor-world.svg').write_text(world_svg() + '\n')
    points = {code: xy(*point) for code, point in locations.items()}
    datafile.write_text(json.dumps({'locations': locations, 'places': points}, separators=(',', ':')) + '\n')
