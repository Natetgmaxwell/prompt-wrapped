#!/usr/bin/env python3
"""Build topics.json from turns.jsonl: monthly counts of prompts that mention a project.

Edit KEYWORDS for your own projects. A prompt can match several topics.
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

turns = [json.loads(l) for l in open(D / 'turns.jsonl')]
months = sorted(set(t['month'] for t in turns))
series = []
for m in months:
    tm = [t for t in turns if t['month'] == m]
    counts = {name: sum(1 for t in tm if re.search(pat, t['text'] or '', re.I)) for name, pat in KEYWORDS.items()}
    other = sum(1 for t in tm if not any(re.search(pat, t['text'] or '', re.I) for pat in KEYWORDS.values()))
    series.append({'month': m, 'turns': len(tm), 'counts': counts, 'other': other})
out = {'months': months, 'topics': list(KEYWORDS), 'series': series,
       'keywords': KEYWORDS, 'note': 'counts = prompts matching the regex; a prompt can match several topics.'}
json.dump(out, open(D / 'topics.json', 'w'), indent=1)
print('wrote topics.json', len(months), 'months')
