#!/usr/bin/env python3
"""Build app/lights.htm and app/live.htm from sources and make a new release.

Usage: python3 build.py "What changed"   (new release)
       python3 build.py --keep            (rebuild at the current version)

Versions are date-based (CalVer): YYYY.MM.DD.N, where N counts releases that day
(Sydney time), e.g. 2026.12.20.4. version.json also keeps "v", a plain counter that
the app uses to compare versions (older app builds only understand "v").
"""
import json, os, sys, datetime
from zoneinfo import ZoneInfo

here = os.path.dirname(os.path.abspath(__file__))
p = lambda *a: os.path.join(here, *a)

vfile = p('version.json')
ver = json.load(open(vfile)) if os.path.exists(vfile) else {'v': 1}
args = [a for a in sys.argv[1:] if not a.startswith('--')]

if '--keep' not in sys.argv:
    if not args:
        sys.exit('Give a short note: python3 build.py "What changed"')
    today = datetime.datetime.now(ZoneInfo('Australia/Sydney')).strftime('%Y.%m.%d')
    prev = ver.get('ver', '2026.12.20.%d' % (ver['v'] - 1))
    n = int(prev.rsplit('.', 1)[1]) + 1 if prev.rsplit('.', 1)[0] == today else 1
    ver['v'] += 1
    ver['ver'] = '%s.%d' % (today, n)
    ver['notes'] = args[0]
    log = p('CHANGELOG.md')
    old = open(log).read() if os.path.exists(log) else '# Changelog\n'
    head, _, rest = old.partition('\n')
    open(log, 'w').write('%s\n\n- **%s** – %s\n%s' % (head, ver['ver'], args[0], rest.lstrip('\n') and '\n' + rest.lstrip('\n') or ''))

ver['files'] = {'lights.htm': 'app/lights.htm', 'live.htm': 'app/live.htm'}
cells = open(p('app', 'cells.json')).read().strip()
for src, out in (('src.htm', 'lights.htm'), ('live_src.htm', 'live.htm')):
    s = (open(p('app', src)).read().replace('__CELLS__', cells)
         .replace('__VERSTR__', ver.get('ver', str(ver['v']))).replace('__VER__', str(ver['v'])))
    open(p('app', out), 'w').write(s)

json.dump(ver, open(vfile, 'w'), indent=1)
print('built %s (v%d)' % (ver.get('ver'), ver['v']))
