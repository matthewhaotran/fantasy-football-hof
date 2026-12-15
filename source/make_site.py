"""Regenerate public/data.js and public/index.html from the raw season files.
Run from repo root:  python3 source/make_site.py
"""
import json, subprocess, os
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run(['python3', 'build.py'], cwd=here, check=True, stdout=subprocess.DEVNULL)
d = json.load(open(os.path.join(here, 'data.json'), encoding='utf-8'))
d.pop('drought', None)
for s in d['seasons']:
    s['standings'] = [[r['rank'], r['team'], r['manager'], r['w'], r['l'], r['t'], r['pf'], r['pa'], 1 if r['playoff'] else 0, r['seed']] for r in s['standings']]
    s['playoffs'] = [[g['week'], g['round'], [g['a'].get('seed'), g['a']['team'], g['a'].get('score'), 1 if g['a']['win'] else 0],
                      [g['b'].get('seed'), g['b']['team'], g['b'].get('score'), 1 if g['b']['win'] else 0]] for g in s['playoffs']]
for m in d['managers']:
    m.pop('finishes', None)
d['live']['standings'] = [[r['rank'], r['team'], r['manager'], r['w'], r['l'], r['pf']] for r in d['live']['standings']]
pub = os.path.join(here, '..', 'public')
open(os.path.join(pub, 'data.js'), 'w', encoding='utf-8').write('window.FFDATA=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')
expand = open(os.path.join(here, 'expand.js'), encoding='utf-8').read()
h = open(os.path.join(here, 'app.html'), encoding='utf-8').read().replace('const D = /*DATA*/null;', expand)
h = h.replace('<script>\nconst D', '<script src="data.js"></script>\n<script>\nconst D', 1)
open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(h)
print('built public/index.html + public/data.js')
