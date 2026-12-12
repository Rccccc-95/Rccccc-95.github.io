#!/usr/bin/env python3
"""Optional maintainer utility: refresh bundled Chinese sans-serif subsets.
Requires fonttools and local Noto Sans CJK TTC fonts. Not required by CI.
"""
from pathlib import Path
from fontTools.ttLib import TTFont, TTCollection
from fontTools import subset
ROOT = Path(__file__).resolve().parents[1]
text = ''.join(path.read_text() for path in [ROOT/'scripts/build.py', ROOT/'assets/site.js', *sorted((ROOT/'data').glob('*.json'))] if 'unverified' not in path.name)
chars = {ord(c) for c in text if ord(c) >= 0x2000}
for weight in ['Regular', 'Bold']:
    source = Path(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc')
    collection = TTCollection(source, lazy=True)
    index = next(i for i,font in enumerate(collection.fonts) if font['name'].getDebugName(1) == 'Noto Sans CJK SC')
    font = TTFont(source, fontNumber=index)
    options = subset.Options()
    options.flavor = 'woff'
    sub = subset.Subsetter(options=options)
    sub.populate(unicodes=chars)
    sub.subset(font)
    font.flavor='woff'
    target=ROOT/'assets/fonts'/f'chinese-{weight.lower()}.woff'
    target.parent.mkdir(exist_ok=True)
    font.save(target)
    print(target.name, target.stat().st_size, 'bytes;', len(chars), 'requested characters')
