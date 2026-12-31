#!/usr/bin/env python3
"""Rebuild library/library.json from the GIFs in library/.

Names come from NAMES below, else from the file name. Run after adding or removing GIFs.
"""
import json, os

here = os.path.dirname(os.path.abspath(__file__))
lib = os.path.join(here, 'library')
NAMES = {
    'xmas_tree.gif': 'Christmas tree', 'tree_snow.gif': 'Tree in snow', 'snow_blue.gif': 'Snow, blue sky',
    'santa.gif': 'Santa’s sleigh', 'hohoho.gif': 'Hohoho', 'noel.gif': 'Noel', 'joy.gif': 'Joy',
    'fx_candy_spiral.gif': 'Candy spiral', 'fx_colour_wave.gif': 'Colour wave', 'fx_glow_pulse.gif': 'Glow pulse',
    'fx_meteors.gif': 'Meteors', 'fx_starfield.gif': 'Starfield', 'fx_twinkle.gif': 'Twinkle (animation)',
    'xmas_tree_twinkle.gif': 'Twinkling tree', 'new_year.gif': 'Happy New Year', 'happy_new_year_2027.gif': 'Happy New Year 2027', 'fireworks.gif': 'Fireworks', 'nye_countdown.gif': 'NYE countdown (30 s)', 'nye_finale.gif': 'NYE finale',
    'ringing_bells.gif': 'Ringing bells', 'night_stars.gif': 'Night stars',
    'merry_christmas.gif': 'Merry Christmas', 'happy_birthday_steph.gif': 'Happy Birthday Steph',
    'santa_presents.gif': 'Santa’s presents', 'nutcracker_ballet.gif': 'Ballerina and nutcracker', 'shelf_elf.gif': 'Cheeky shelf elf', 'santas_dog.gif': 'Santa’s dog', 'birthday_cake.gif': 'Birthday cake', 'fireworks_29.gif': '29 fireworks',
    **{'sleeps_%d.gif' % n: '%d sleep%s to go' % (n, '' if n == 1 else 's') for n in range(1, 8)},
}
old = {}
p = os.path.join(lib, 'library.json')
if os.path.exists(p):
    old = {i['f']: i for i in json.load(open(p))['items']}
items = []
for f in sorted(os.listdir(lib)):
    if not f.endswith('.gif'):
        continue
    it = old.get(f, {})
    it.update(f=f, s=os.path.getsize(os.path.join(lib, f)))
    it.setdefault('n', NAMES.get(f, f[:-4].replace('_', ' ').capitalize()))
    items.append(it)
json.dump({'items': items}, open(p, 'w'), ensure_ascii=False, indent=0)
print(len(items), 'items,', sum(i['s'] for i in items), 'bytes')
