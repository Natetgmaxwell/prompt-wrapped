#!/usr/bin/env python3
"""Write pattern_cards.json from the person's own quotes, if none exists.

Uses quotes.json (written by analyze.py). Generic, data-driven, no invented quotes.
"""
import json, pathlib

D = pathlib.Path(__file__).resolve().parent
out = D / 'pattern_cards.json'
if out.exists():
    raise SystemExit(0)

try:
    Q = json.loads((D / 'quotes.json').read_text())
    A = json.loads((D / 'analytics.json').read_text())
except Exception:
    raise SystemExit(0)


def clip(t, n=220):
    t = (t or '').strip().replace('\r', '')
    return t if len(t) <= n else t[:n - 1].rstrip() + '…'


cards = []


def add(id_, kicker, title, body, quote, note, sig):
    cards.append({
        'id': id_, 'index': str(len(cards) + 1).zfill(2), 'kicker': kicker, 'title': title,
        'body': body, 'quote': clip(quote), 'quote_note': note, 'brain_slug': 'your logs',
        'support': [], 'stat_signature': sig,
    })


fp = Q.get('first_prompt') or {}
if fp.get('text'):
    add('first-words', 'THE FIRST PROMPT', 'It starts with hello',
        'Before the system prompts, before the agents, before the loops, there is one small line typed into an empty box. Everything that follows is an answer to it.',
        fp['text'], f"first prompt · {fp.get('date','')}", 'the earliest prompt in the logs')

mr = Q.get('most_repeated_prompt') or {}
if mr.get('text'):
    n = (Q.get('most_repeated_top5') or [{}])[0].get('count') if isinstance(Q.get('most_repeated_top5'), list) else None
    add('said-most', 'THE MOST REPEATED LINE', 'The word you said most',
        'Strip the year down to one line and it is this one. Repetition is not failure here; it is the shape of the work.',
        mr['text'], f"most repeated prompt · {mr.get('date','')}", 'the most frequent prompt text')

lp = Q.get('longest_prompt') or {}
if lp.get('text'):
    add('the-longest-brief', 'THE LONGEST PROMPT', 'One prompt, a whole brief',
        'One day you stopped asking and started writing the spec: context, constraints, links, what done looks like. The longest prompt is the clearest map of what you actually wanted.',
        lp['text'], f"longest prompt · {lp.get('date','')} · {lp.get('words',0):,} words", 'the longest single prompt')

sm = Q.get('shortest_meaningful') or {}
if sm.get('text'):
    add('the-shortest', 'THE SHORTEST PROMPT', 'Two words can be a whole instruction',
        'The opposite end of the same habit. Once the context is set, the shortest possible line still moves the work forward.',
        sm['text'], f"shortest meaningful prompt · {sm.get('date','')}", 'the shortest prompt that still did work')

ty = Q.get('funniest_typo') or {}
if ty.get('text'):
    add('typed-fast', 'YOU TYPE FAST', 'No spellcheck, no hesitation',
        'The exact spelling is the fingerprint. You typed fast, in your own words, and the agent worked it out.',
        ty['text'], f"an early prompt · {ty.get('date','')}", 'a prompt with a typo')

try:
    lx = A.get('lexicon') or {}
    freq = lx.get('unigrams') or lx.get('top') or []
    if isinstance(freq, dict):
        freq = [{'word': k, 'count': v} for k, v in freq.items()]
    top = freq[0] if freq else None
    if top:
        add('your-favourite-word', 'YOUR WORD', 'The word you reach for',
            'Beyond the filler, this is the one word that shows up again and again in your prompts. It is your default tool in a sentence.',
            top.get('word', ''), 'most common word in your prompts', 'most frequent unigram')
except Exception:
    pass

last = Q.get('last_prompt') or {}
if last.get('text'):
    add('the-last-one', 'THE LAST PROMPT', 'How the year ends',
        'The last prompt is the one in front of you now. Read it back next December; it will be the start of the next loop.',
        last['text'], f"last prompt · {last.get('date','')}", 'the most recent prompt')

out.write_text(json.dumps(cards[:7], indent=1))
print('wrote pattern_cards.json with', len(cards[:7]), 'cards')
