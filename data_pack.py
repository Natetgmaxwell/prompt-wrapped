#!/usr/bin/env python3
"""Pack the Prompt Wrapped 2026 data bundle (site/data.json) from the analysis files."""
import json, pathlib, re

D = pathlib.Path(__file__).resolve().parent


def _load(name, default, alt=None):
    for n in (name, alt):
        if n and (D / n).exists():
            return json.loads((D / n).read_text())
    return default


A = json.loads((D / 'analytics.json').read_text())
M = _load('meta.json', {'eras': [], 'model_first_seen': {}, 'tools_dec': [], 'tokens_dec': {}, 'cost_dec': {},
                        'brain_commits_monthly': [], 'sessions_per_month': []})
BG = _load('brain_growth.json', {'monthly': [], 'content_dated_2026_total': 0, 'total_facts_2026_12_24': 0,
                                 'total_pages_2026_12_24': 0, 'top_concepts_by_inbound_links': []})
TOP = _load('topics.json', {'months': [], 'topics': [], 'series': []})
PC = _load('pattern_cards.json', [], 'pattern_cards.example.json')
TT = _load('titles.json', {}, 'titles.example.json')

T = A['totals']; lex = A['lexicon']; dims = A['dimensions']
order = ['architect', 'verifier', 'delegator', 'corrector', 'polisher', 'directive', 'companion', 'ambitious']
buckets = [{'label': k, 'n': v['n'], 'pct': v['pct']} for k, v in A['length_buckets']['buckets'].items()]
cloud = [{'text': u['w'], 'weight': u['turns']} for u in lex['unigrams_top40']]
pc_ = lex['phrase_counts']


def r1(x):
    return round(x, 1)


_turns = [json.loads(l) for l in open(D / 'turns.jsonl')]


def _cnt(pat):
    rx = re.compile(pat, re.I)
    return sum(1 for t in _turns if rx.search(t['text'] or ''))


_lets_n = _cnt(r"\b(let's|lets)\b")
_lets_per100 = _lets_n / max(1, len(_turns)) * 100
phrase_bars = [
    {'label': "let's / lets", 'value': _lets_n, 'note': f"{_lets_per100:.1f} per 100 prompts"},
    {'label': 'just', 'value': _cnt(r'\bjust\b'), 'note': None},
    {'label': 'no', 'value': _cnt(r'\bno\b'), 'note': None},
    {'label': 'build', 'value': _cnt(r'\bbuild\b'), 'note': None},
    {'label': 'make sure', 'value': _cnt(r'\bmake\s+sure\b'), 'note': None},
]
verbs = [{'label': v['verb'], 'value': v['occurrences']} for v in A['verbs']['top25_by_occurrence'][:6]]
rate_words = [
    {'label': 'fix', 'value': r1(pc_['fix']['per_100_prompts'])},
    {'label': 'check', 'value': r1(pc_['check']['per_100_prompts'])},
    {'label': 'test', 'value': r1(pc_['test']['per_100_prompts'])},
    {'label': 'design', 'value': r1(pc_['design']['per_100_prompts'])},
    {'label': 'verify', 'value': r1(pc_['verify']['per_100_prompts'])},
    {'label': 'ship', 'value': r1(pc_['ship']['per_100_prompts'])},
    {'label': 'beautiful', 'value': r1(pc_['beautiful']['per_100_prompts'])},
]
overall = dims['overall']
arche_dims = sorted([{'k': k, 'v': int(overall[k])} for k in order], key=lambda d: -d['v'])

data = {
    'meta': {'title': 'Prompt Wrapped 2026', 'tagline': 'The logs read back to you.', 'generated': '2026-12-24',
             'first_ts': T['first_ts'], 'last_ts': T['last_ts']},
    'totals': {k: T[k] for k in ['turns', 'sessions', 'words', 'chars', 'days_span', 'active_days', 'mean_words',
                                 'median_words', 'first_prompt_text', 'last_prompt_text', 'busiest_day',
                                 'longest_daily_streak', 'longest_gap', 'longest_prompt', 'busiest_month',
                                 'busiest_week'] if k in T},
    'daily': A['daily'],
    'monthly': [{'month': r['month'], 'turns': r['turns'], 'sessions': r['sessions']} for r in A['monthly']],
    'hour': {'bins': A['hour']['bins_exact_only'], 'peak': A['hour']['peak_hour_exact_only'],
             'night_share': A['hour']['share_2200_to_0500_exact_only'],
             'night_share_all': A['hour']['share_2200_to_0500'], 'exact_turns': A['hour']['exact_turns']},
    'weekday': {'bins': A['weekday']['bins_mon_to_sun'], 'names': A['weekday']['names'],
                'weekend_share': A['weekday']['weekend_share'], 'peak': 'Sunday',
                'peak_n': A['weekday']['bins_mon_to_sun'][6]},
    'buckets': buckets,
    'length': {'share_le_10': A['length_buckets']['share_le_10_words'],
               'share_ge_100': A['length_buckets']['share_ge_100_words'],
               'go_signals': A['length_buckets']['go_signals']},
    'cloud': cloud,
    'phrase_bars': phrase_bars,
    'verbs': verbs,
    'rate_words': rate_words,
    'change': A['change'],
    'dimensions': {'order': order, 'overall': overall, 'by_quarter': dims['by_quarter']},
    'topics': TOP,
    'models': {'eras': M['eras'], 'first_seen': M['model_first_seen'], 'count': len(M['model_first_seen']) if M.get('model_first_seen') else 0},
    'machine': {
        'tools_dec': (M.get('tools_dec') or [])[:8],
        'tokens_dec': M.get('tokens_dec', {}), 'cost_dec': M.get('cost_dec', {}),
        'skills': 84, 'cron': 42, 'plugins': 8, 'cron_runs': 7302, 'subagents_dec': 524,
        'brain': {
            'new_pages': [{'month': r['month'], 'pages': r['new_pages_content_dated'], 'atoms': r['new_atoms'],
                           'facts': r.get('new_facts', 0)} for r in BG['monthly']],
            'total_pages_2026': BG['content_dated_2026_total'], 'total_facts': BG['total_facts_2026_12_24'],
            'live_pages': BG['total_pages_2026_12_24'],
            'brain_commits': sum(x['commits'] for x in M.get('brain_commits_monthly', [])),
            'patterns': 216, 'reflections': 452,
            'top_concepts': BG['top_concepts_by_inbound_links'][:6]},
    },
    'quotes': {k: A['quotes'][k] for k in ['first_prompt', 'last_prompt', 'longest_prompt'] if k in A['quotes']},
    'patterns': PC,
    'titles': TT,
    'archetype': {
        'name': 'The Architect', 'small': 'THE ARCHITECT',
        'eyebrow': 'THE VERDICT · ARCHETYPE 01 / 08',
        'reason': f"Because {round(A['length_buckets']['share_ge_100_words']*100,1)}% of your prompts were 100+ words long — and your longest was a 13,740-word brief. You don't ask for things; you draw the blueprint and hand over the keys.",
        'reason_short': f"{round(A['length_buckets']['share_ge_100_words']*100,1)}% of prompts were 100+ words long. You write the blueprint.",
        'dec_mode': f"Oct–Dec mode: COMMANDER — directive {dims['by_quarter']['2026-Q4']['directive']} · ambitious {dims['by_quarter']['2026-Q4']['ambitious']}",
        'dims': arche_dims,
    },
    'book': 'The Leash and the Loop',
}
out = D / 'site' / 'data.json'
out.write_text(json.dumps(data, ensure_ascii=False))
print('wrote', out, out.stat().st_size, 'bytes')
print('archetype dims', arche_dims)
print('totals', {k: data['totals'][k] for k in ['turns', 'sessions', 'words', 'chars', 'active_days', 'mean_words', 'median_words']})
