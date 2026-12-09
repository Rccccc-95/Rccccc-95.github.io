#!/usr/bin/env python3
"""Refresh committed static output for optional branch-based Pages deployment."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
site=root/'_site'
if not (site/'index.html').is_file():
    raise SystemExit('Run python3 scripts/build.py first.')
for source in site.rglob('*'):
    if source.is_file():
        target=root/source.relative_to(site)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source,target)
print('Updated root HTML and static assets.')
