import json, re
from collections import defaultdict

ALIAS = {
    'Matthew Tran': 'Matthew', 'SandiCommissioner': 'Sandi', 'Sandi': 'Sandi',
    'RyanCommissioner': 'Ryan', 'Ryan': 'Ryan', 'ky tran': 'Ky', 'JerryK': 'Jerry',
    'JAMES T': 'James', 'Casey Ledbetter': 'Casey', 'shawn.castillo97': 'Shawn',
    'N': 'Nate K', '--hidden--': None,
}
CURRENT = ['Matthew', 'Sandi', 'Ryan', 'Charl', 'Tuan', 'Nguyen', 'Dong', 'Ky', 'HP', 'Vera', 'Kenny', 'Rheymar']

def mgr(m):
    m = m.strip()
    return ALIAS.get(m, m)

seasons = []

# ---- 2012 ESPN (from league emails) ----
s2012 = [
    # rank, team, manager, W, L, approx
    (1, '50 Shades of Charger Blue', 'Joyce', 11, 2),
    (2, 'Los Pollos Hermanos', 'Alvin', 9, 4),
    (3, 'Victorious Secret', 'Amanda', 8, 5),
    (4, 'Cry me a RIVERS', 'Charl', 9, 4),
    (5, 'Team RORO UR BOAT', 'Rosine', 8, 5),
    (6, "Aaron Rodger's NeighborHOOD", 'Matthew', 8, 5),
    (7, 'Jackson Jacksoff', 'James', 7, 6),
    (8, 'RyAntonio Gates', 'Ryan', 6, 7),
    (9, 'The Joy Luck Colt', 'HP', 4, 9),
    (10, "Shaquille O'Bryant", 'Kristine', 3, 10),
    (11, 'The Titsburg Feelers', 'Tuan', 3, 10),
    (12, 'The Motto ROMO', 'Sandi', 2, 11),
]
seasons.append({
    'year': 2012, 'league': 'The Dark League Rises', 'platform': 'ESPN', 'teams': 12,
    'note': 'From ESPN league emails. Places 1–4 come from the playoffs; places 5–12 are ordered by regular-season record. Points weren\'t in the emails.',
    'standings': [{'rank': r, 'team': t, 'manager': m, 'w': w, 'l': l, 't': 0, 'pf': None, 'pa': None,
                   'playoff': r <= 4, 'seed': None} for r, t, m, w, l in s2012],
    'playoffs': [
        {'week': 'Semifinal', 'round': 'Semifinal', 'a': {'team': '50 Shades of Charger Blue', 'score': None, 'win': True}, 'b': {'team': 'Victorious Secret', 'score': None, 'win': False}},
        {'week': 'Semifinal', 'round': 'Semifinal', 'a': {'team': 'Los Pollos Hermanos', 'score': None, 'win': True}, 'b': {'team': 'Cry me a RIVERS', 'score': None, 'win': False}},
        {'week': 'Championship', 'round': 'Final', 'a': {'team': '50 Shades of Charger Blue', 'score': None, 'win': True}, 'b': {'team': 'Los Pollos Hermanos', 'score': None, 'win': False}},
        {'week': 'Championship', 'round': '3rd Place', 'a': {'team': 'Victorious Secret', 'score': None, 'win': True}, 'b': {'team': 'Cry me a RIVERS', 'score': None, 'win': False}},
    ],
})

# ---- Yahoo 2013-2025 ----
brackets = {}
for line in open('brackets.txt', encoding='utf-8').read().strip().split('\n'):
    y, rest = line.split('#', 1)
    games = []
    for g in rest.split('~'):
        wk, rnd, sides = g.split('/', 2)
        ss = []
        for sd in sides.split(','):
            seed, team, score = sd.split(':', 2)
            win = score.endswith('W')
            score = score[:-1] if win else score
            ss.append({'seed': int(seed), 'team': team, 'score': float(score) if score else None, 'win': win})
        games.append({'week': wk.replace('W', 'Week '), 'round': rnd, 'a': ss[0], 'b': ss[1]})
    brackets[int(y)] = games

for line in open('raw.txt', encoding='utf-8').read().strip().split('\n'):
    y, league, plat, rest = line.split('#', 3)
    y = int(y)
    rows = []
    for r in rest.split('~'):
        rank, team, m, wlt, pf, pa = r.split('|')
        w, l, t = map(int, wlt.split('-'))
        rows.append({'rank': int(rank.lstrip('p')), 'team': team, 'manager': mgr(m), 'w': w, 'l': l, 't': t,
                     'pf': float(pf), 'pa': float(pa), 'playoff': rank.startswith('p'), 'seed': None})
    # seeds from bracket
    seeds = {}
    for g in brackets.get(y, []):
        for sd in (g['a'], g['b']):
            seeds.setdefault(sd['team'], sd['seed'])
    nplay = sum(1 for r in rows if r['playoff'])
    for r in rows:
        r['seed'] = seeds.get(r['team'])
    # bye teams (seeds 1,2 in 6-team brackets) appear only from semis; fine
    for g in brackets.get(y, []):
        for sd in (g['a'], g['b']):
            row = next((r for r in rows if r['team'] == sd['team']), None)
            sd['manager'] = row['manager'] if row else None
    seasons.append({'year': y, 'league': league, 'platform': plat, 'teams': len(rows), 'note': None,
                    'standings': rows, 'playoffs': brackets.get(y, [])})

for s in seasons:
    if s['year'] == 2012:
        for g in s['playoffs']:
            for sd in (g['a'], g['b']):
                row = next(r for r in s['standings'] if r['team'] == sd['team'])
                sd['manager'] = row['manager']

# ---- 2026 in progress ----
cur = [
    (1, "Kelce's Wildest Cream Team", 'Ky', '10-3-0', 1575.38), (2, 'Chris Handsome', 'Dong', '9-4-0', 1548.78),
    (3, 'Bijan al-Gaib', 'Vera', '8-5-0', 1638.58), (4, 'Bands Emeka Dance', 'Sandi', '8-5-0', 1585.62),
    (5, "Baby won't stop Kyren", 'Matthew', '7-6-0', 1560.10), (6, 'Dezz lemons in your bowers', 'Nguyen', '7-6-0', 1436.58),
    (7, 'TurtleShellTCG', 'Tuan', '6-7-0', 1426.48), (8, "ME HOY JA'MAROY ✏️", 'Kenny', '5-8-0', 1439.00),
    (9, 'Crazy Rich Achanes', 'Rheymar', '5-8-0', 1423.16), (10, 'Maye Thy Knife Chip n Shatter', 'Ryan', '5-8-0', 1188.78),
    (11, 'What can Brown do for you?', 'HP', '4-9-0', 1434.70), (12, 'Catch Footballs not Feelings', 'Charl', '4-9-0', 1286.78),
]
live = {'year': 2026, 'league': 'The Gridiron Throne', 'asOf': 'after Week 14 (regular season)',
        'standings': [{'rank': r, 'team': t, 'manager': m, 'w': int(x.split('-')[0]), 'l': int(x.split('-')[1]), 'pf': pf, 'playoff': r <= 6} for r, t, m, x, pf in cur]}

# ---- Career aggregates ----
POINTS = {1: 15, 2: 10, 3: 7, 4: 5, 5: 3, 6: 2}
car = defaultdict(lambda: {'seasons': [], 'titles': [], 'runnerUps': [], 'thirds': [], 'playoffs': 0, 'w': 0, 'l': 0, 't': 0,
                           'pf': 0.0, 'pfSeasons': 0, 'hof': 0, 'finishes': [], 'lasts': [], 'pctiles': [], 'teamNames': []})
for s in seasons:
    n = s['teams']
    for r in s['standings']:
        m = r['manager']
        if not m:
            continue
        c = car[m]
        c['seasons'].append(s['year'])
        c['finishes'].append({'year': s['year'], 'rank': r['rank'], 'of': n, 'team': r['team']})
        c['teamNames'].append(r['team'])
        c['w'] += r['w']; c['l'] += r['l']; c['t'] += r['t']
        if r['pf'] is not None:
            c['pf'] += r['pf']; c['pfSeasons'] += 1
        if r['playoff']:
            c['playoffs'] += 1
        if r['rank'] == 1: c['titles'].append(s['year'])
        if r['rank'] == 2: c['runnerUps'].append(s['year'])
        if r['rank'] == 3: c['thirds'].append(s['year'])
        if r['rank'] == n: c['lasts'].append(s['year'])
        c['hof'] += POINTS.get(r['rank'], 0)
        c['pctiles'].append(1 - (r['rank'] - 1) / (n - 1))

managers = []
for m, c in car.items():
    ns = len(c['seasons'])
    managers.append({
        'name': m, 'current': m in CURRENT, 'seasons': c['seasons'], 'numSeasons': ns,
        'first': min(c['seasons']), 'last': max(c['seasons']),
        'titles': c['titles'], 'runnerUps': c['runnerUps'], 'thirds': c['thirds'], 'lasts': c['lasts'],
        'playoffs': c['playoffs'], 'w': c['w'], 'l': c['l'], 't': c['t'],
        'winPct': round(c['w'] / max(1, c['w'] + c['l']), 3),
        'ppg': round(c['pf'] / c['pfSeasons'], 1) if c['pfSeasons'] else None,
        'hof': c['hof'], 'hofPerSeason': round(c['hof'] / ns, 2),
        'avgFinish': round(sum(f['rank'] for f in c['finishes']) / ns, 2),
        'avgPctile': round(100 * sum(c['pctiles']) / ns, 1),
        'best': min(f['rank'] for f in c['finishes']),
        'finishes': c['finishes'],
    })
for m in CURRENT:
    if m not in car:
        managers.append({'name': m, 'current': True, 'seasons': [], 'numSeasons': 0, 'first': 2026, 'last': 2026, 'titles': [], 'runnerUps': [],
                         'thirds': [], 'lasts': [], 'playoffs': 0, 'w': 0, 'l': 0, 't': 0, 'winPct': None, 'ppg': None, 'hof': 0,
                         'hofPerSeason': None, 'avgFinish': None, 'avgPctile': None, 'best': None, 'finishes': [], 'rookie': True})
managers.sort(key=lambda x: (-x['hof'], -len(x['titles']), x['name']))

# ---- Superlatives ----
allrows = [(s['year'], s['teams'], r) for s in seasons for r in s['standings']]
yrows = [x for x in allrows if x[2]['pf'] is not None]
sup = []
best_rec = max(allrows, key=lambda x: (x[2]['w'] / (x[2]['w'] + x[2]['l']), x[2]['w']))
sup.append({'title': 'Best regular season', 'who': best_rec[2]['manager'], 'stat': f"{best_rec[2]['w']}-{best_rec[2]['l']}", 'detail': f"{best_rec[2]['team']} ({best_rec[0]}), and then won the title"})
hi = max(yrows, key=lambda x: x[2]['pf'])
sup.append({'title': 'Most points in a season', 'who': hi[2]['manager'], 'stat': f"{hi[2]['pf']:,.2f}", 'detail': f"{hi[2]['team']} ({hi[0]}), title-winning season"})
lo = min(yrows, key=lambda x: x[2]['pf'])
sup.append({'title': 'Fewest points in a season', 'who': lo[2]['manager'], 'stat': f"{lo[2]['pf']:,.2f}", 'detail': f"{lo[2]['team']} ({lo[0]}), {lo[2]['w']}-{lo[2]['l']}"})
# highest playoff score
pg = []
for s in seasons:
    for g in s['playoffs']:
        for sd in (g['a'], g['b']):
            if sd.get('score'):
                pg.append((sd['score'], s['year'], g['round'], sd))
top = max(pg, key=lambda x: x[0])
sup.append({'title': 'Biggest playoff game', 'who': top[3]['manager'], 'stat': f"{top[0]:.2f}", 'detail': f"{top[3]['team']}, {top[1]} {top[2].lower()}, on the way to a title"})
# worst-to-first
wtf = []
byyear = {s['year']: s for s in seasons}
for s in seasons:
    champ = s['standings'][0]
    prev = byyear.get(s['year'] - 1)
    if prev and champ['manager']:
        pr = next((r for r in prev['standings'] if r['manager'] == champ['manager']), None)
        if pr:
            wtf.append((pr['rank'], s['year'], champ['manager'], champ['team']))
wtf.sort(reverse=True)
w0 = wtf[0]
sup.append({'title': 'Worst to first', 'who': w0[2], 'stat': f"{w0[0]}th → 1st", 'detail': f"Finished {w0[0]}th in {w0[1]-1}, then won it all in {w0[1]}",
            'also': [f"{w[2]}: {w[0]}th → champ ({w[1]})" for w in wtf[1:3] if w[0] >= 9]})
# Cinderella: lowest seed to win
cind = []
for s in seasons:
    c = s['standings'][0]
    if c['seed']:
        cind.append((c['seed'], s['year'], c['manager'], c['team'], c['w'], c['l']))
cind.sort(reverse=True)
c0 = cind[0]
sup.append({'title': 'Cinderella run', 'who': c0[2], 'stat': f"#{c0[0]} seed", 'detail': f"{c0[3]} ({c0[1]}) went {c0[4]}-{c0[5]} and won the title as the last seed in"})
# heartbreak: best record not to win
hb = [x for x in allrows if x[2]['rank'] != 1]
hb.sort(key=lambda x: (-(x[2]['w'] / (x[2]['w'] + x[2]['l'])), x[0]))
h0 = hb[0]
sup.append({'title': 'Heartbreak Hotel', 'who': h0[2]['manager'], 'stat': f"{h0[2]['w']}-{h0[2]['l']}", 'detail': f"{h0[2]['team']} ({h0[0]}) was the #1 seed and finished {h0[2]['rank']}th",
            'also': [f"{x[2]['manager']}: {x[2]['w']}-{x[2]['l']} in {x[0]}, finished {x[2]['rank']}{'rd' if x[2]['rank']==3 else 'th'}" for x in hb[1:3]]})
# bridesmaid
mg = {m['name']: m for m in managers}
bm = max(managers, key=lambda m: len(m['runnerUps']))
sup.append({'title': 'Always the bridesmaid', 'who': bm['name'], 'stat': f"{len(bm['runnerUps'])}× runner-up", 'detail': 'Lost the championship game in ' + ', '.join(map(str, bm['runnerUps']))})
# unluckiest: most PA season
pa = max(yrows, key=lambda x: x[2]['pa'])
sup.append({'title': 'Unluckiest schedule', 'who': pa[2]['manager'], 'stat': f"{pa[2]['pa']:,.2f} against", 'detail': f"{pa[2]['team']} ({pa[0]}), the most points ever scored against one team"})
# most playoff appearances
mp = max(managers, key=lambda m: (m['playoffs'], -m['numSeasons']))
sup.append({'title': 'Playoff regular', 'who': mp['name'], 'stat': f"{mp['playoffs']} playoff trips", 'detail': f"in {mp['numSeasons']} seasons"})
# toilet bowl
tb = max(managers, key=lambda m: len(m['lasts']))
sup.append({'title': 'Toilet Bowl king', 'who': tb['name'], 'stat': f"{len(tb['lasts'])}× last place", 'detail': 'Finished dead last in ' + ', '.join(map(str, tb['lasts']))})
# ironmen
iron = [m['name'] for m in managers if m['numSeasons'] == len(seasons)]
sup.append({'title': 'Iron managers', 'who': ' · '.join(iron), 'stat': f"all {len(seasons)} seasons", 'detail': 'Never missed a season, ESPN through Yahoo'})

# droughts (current members, no titles)
drought = sorted([m for m in managers if m['current'] and not m['titles'] and m['numSeasons'] > 0],
                 key=lambda m: (-m['numSeasons'], m['first']))

data = {'seasons': seasons, 'live': live, 'managers': managers, 'superlatives': sup, 'drought': drought,
        'pointsKey': POINTS, 'current': CURRENT, 'unknownNote': 'A few teams have no manager name because Yahoo shows them as hidden or the old ESPN emails didn\'t name the owner.'}
json.dump(data, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for m in managers:
    print(f"{m['name']:9} cur={m['current']!s:5} n={m['numSeasons']:2} titles={m['titles']} ru={m['runnerUps']} hof={m['hof']} avg={m['avgFinish']} pct={m['avgPctile']} po={m['playoffs']} rec={m['w']}-{m['l']} last={m['lasts']}")
print()
for s in sup: print(s)
print('drought', [(d['name'], d['numSeasons'], d['first']) for d in drought])
