#!/usr/bin/env python3
"""Build app/lights.htm and app/live.htm from sources and bump version.json.

Usage: python3 build.py          (bumps the version)
       python3 build.py --keep   (rebuilds at the current version)
"""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
p = lambda *a: os.path.join(here, *a)

vfile = p('version.json')
ver = json.load(open(vfile)) if os.path.exists(vfile) else {'v': 1}
if '--keep' not in sys.argv:
    ver['v'] += 1
ver['files'] = {'lights.htm': 'app/lights.htm', 'live.htm': 'app/live.htm'}

cells = open(p('app', 'cells.json')).read().strip()
for src, out in (('src.htm', 'lights.htm'), ('live_src.htm', 'live.htm')):
    s = open(p('app', src)).read().replace('__CELLS__', cells).replace('__VER__', str(ver['v']))
    open(p('app', out), 'w').write(s)

json.dump(ver, open(vfile, 'w'), indent=1)
print('built v%d' % ver['v'])
