#!/usr/bin/env python3
"""Build topics.json from turns.jsonl: monthly counts of prompts that mention a project.

Edit KEYWORDS for your own projects. If nothing matches (<3% of prompts), it auto-picks
the most common distinctive words so the chart still works out of the box.
"""
import json, re, pathlib, collections

D = pathlib.Path(__file__).resolve().parent
KEYWORDS = {
    'Games Room': r'games? room|gamesroom|felt ?faction|feltfaction|felt faction',
    'Talvan': r'\btalvan\b|\bpatch\b|tracker issue|eng-\d|mono\b',
    'Brain / memory': r'gbrain|\bbrain\b|obsidian|daily note|memory|dream cycle',
    'Hermes / infra': r'hermes|gateway|cron|skill|plugin|mcp|mac studio|mac mini|tailscale',
    'Hydrolyze': r'hydrolyze',
    'Underscored': r'underscored',
    'Swim coaching': r'\bswim|squad|coach|set for|session plan|invoice',
    'Websites': r'nateterrence|website|landing page|almanack',
}
STOP = set('the a an and or but if then that this these those to of in on for with at by from as is are was were be been being it its it\'s i you your my me we our they them he she his her not no yes so do does did done have has had can could would should will just like get got make made not what when how why who which there here out up down over about into than too very also more most some any all one two use used using want need know think see look'.split())

turns = [json.loads(l) for l in open(D / 'turns.jsonl')]


def match_counts(turns, month, kws):
    tm = [t for t in turns if t['month'] == month]
    counts = {name: sum(1 for t in tm if re.search(pat, t['text'] or '', re.I)) for name, pat in kws.items()}
    other = sum(1 for t in tm if not any(re.search(pat, t['text'] or '', re.I) for pat in kws.values()))
    return counts, other


months = sorted(set(t['month'] for t in turns))
total_hits = sum(sum(match_counts(turns, m, KEYWORDS)[0].values()) for m in months)
if not turns or total_hits / max(1, len(turns)) < 0.03:
    # auto topics: most common distinctive words
    words = collections.Counter()
    for t in turns:
        for w in re.findall(r"[a-zA-Z][a-zA-Z0-9_-]{3,}", t.get('text') or ''):
            wl = w.lower()
            if wl in STOP or len(wl) < 4:
                continue
            words[wl] += 1
    top = [w for w, _ in words.most_common(24)][:8]
    auto = {w.capitalize(): r'\b' + re.escape(w) + r'\b' for w in top}
    if auto:
        KEYWORDS = auto

series = []
for m in months:
    counts, other = match_counts(turns, m, KEYWORDS)
    series.append({'month': m, 'turns': sum(1 for t in turns if t['month'] == m), 'counts': counts, 'other': other})
out = {'months': months, 'topics': list(KEYWORDS), 'series': series,
       'keywords': KEYWORDS, 'note': 'counts = prompts matching the regex; a prompt can match several topics.'}
json.dump(out, open(D / 'topics.json', 'w'), indent=1)
print('wrote topics.json', len(months), 'months', len(KEYWORDS), 'topics')
