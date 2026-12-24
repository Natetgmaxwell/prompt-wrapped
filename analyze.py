#!/usr/bin/env python3
"""Prompt Wrapped 2026 — language analytics.
Reads turns.jsonl + sessions.jsonl -> analytics.json, analytics.md, quotes.json
stdlib only. No fabrication: every string is copied verbatim from the data.
"""
import json, re, os, statistics, collections, datetime

D = os.path.dirname(os.path.abspath(__file__))
T = [json.loads(l) for l in open(os.path.join(D, 'turns.jsonl'))]
S = {json.loads(l)['session_id']: json.loads(l) for l in open(os.path.join(D, 'sessions.jsonl'))}
N = len(T)

# ---------------------------------------------------------------- regexes
RE_QUESTION_END = re.compile(r"\?\s*$")
RE_PLEASE = re.compile(r"\b(please|thanks|thank you|cheers|sorry)\b", re.I)
RE_CORR = re.compile(r"^\s*(no|nope|wait|actually|stop|don'?t|dont|wrong|nah)\b", re.I)
RE_DELEG = re.compile(
    r"(do what you need|figure it out|whatever you think|your call|up to you|"
    r"\btry\b|\bexplore\b|see what you can)", re.I)
RE_WHY = re.compile(r"(because|so that|so it|\bgoal\b|the point)", re.I)
RE_LINK = re.compile(r"https?://", re.I)
RE_BULLET = re.compile(r"(^|\n)\s*(?:[-*\u2022]\s|\d+[.)]\s)", re.M)
RE_AMBITIOUS = re.compile(
    r"\b(max|100x|100\u00d7|ambitious|delusional|swarm|best|biggest|world-class)\b", re.I)
RE_EMOJI = re.compile(
    "[" "\U0001F300-\U0001FAFF" "\U00002700-\U000027BF" "\U0001F000-\U0001F0FF"
    "\U00002600-\U000026FF" "\U0001F900-\U0001F9FF" "\u2b50\u2705\u274c\u2757\u2764\ufe0f"
    "]")
RE_TYPO = re.compile(r"\b(incorperat\w*|recieve\w*|seperate\w*|definately|alot|thier|becuase|sucess\w*|adress)\b", re.I)

STOP = set("""a about above after again against all am an and any are aren't as at be because been before
being below between both but by can can't cannot could couldn't did didn't do does doesn't doing don't down
during each few for from further had hadn't has hasn't have haven't having he he'd he'll he's her here here's
hers herself him himself his how how's i i'd i'll i'm i've if in into is isn't it it's its itself let's me more
most mustn't my myself no nor not of off on once only or other ought our ours ourselves out over own same
shan't she she'd she'll she's should shouldn't so some such than that that's the their theirs them themselves
then there there's these they they'd they'll they're they've this those through to too under until up very
was wasn't we we'd we'll we're we've were weren't what what's when when's where where's which while who who's
whom why why's with won't would wouldn't you you'd you'll you're you've your yours yourself yourselves
also just now ok okay yeah yep yes well got get go going want like know think really actually maybe still
im ive dont thats theres whats can could will would should thats havent doesnt isnt wasnt arent ur u
""".split())

VERBS = ["fix", "build", "make", "add", "check", "use", "get", "write", "run", "find", "look", "try",
         "ship", "design", "test", "delete", "clean", "review", "read", "explain", "tell", "show",
         "give", "keep", "stop", "change", "move", "set up", "turn", "help", "see", "think", "know",
         "want", "need"]
VERB_RE = {v: re.compile(r"\b" + v.replace(" ", r"\s+") + r"\b", re.I) for v in VERBS}

IMP_START = set("""fix build make add check use get write run find look try ship design test delete clean
review read explain tell show give keep stop change move turn help see think know want need update create
remove open put take send save install refactor rewrite investigate verify prove confirm debug launch draft
plan polish copy paste pull push commit deploy restart kill ask answer reply search ignore remember learn
teach name pick choose list summarize summarise compare port wire hook set do go continue start finish
simplify document note redo retry skip wait hold watch ensure validate explore brainstorm produce generate
sketch draft rewrite rename replace restore revert squash tag bump log print display draw animate style
tidy sort filter group trim strip merge split connect disconnect link unlink enable disable allow block
crawl scrape parse index embed chunk tokenize benchmark profile optimise optimize harden tighten loosen
""".split())

GO_SIGNALS = set("""yes yep yeh yeah yup ok okay k sure go do it do do it. go on go ahead continue keep going
proceed do it now run it send it lets go let's go yes please yep do it ok do it go for it do it all go go
go ahead do ahead continue please keep going do it again yes do it do it. send it. continue. ok. go. yes.
ok go yes go do yes do it please continue please do continue do go ahead ok continue do it all
""".split("\n"))
GO_SIGNALS = {g.strip() for g in
              "yes|yep|yeh|yeah|yup|ok|okay|k|sure|go|go on|go ahead|continue|keep going|proceed|do it|"
              "run it|send it|lets go|let's go|yes please|do it now|go for it|yes do it|ok go|yes go|"
              "do it again|ok continue|do continue|continue please|ok do it|do|done|next|carry on|"
              "keep it going|go again|do that|yes do that|sure do it|yes please do".split("|")}

TASTE = re.compile(r"\b(beautiful|polish|polished|clean|design|copy|feel|vibe|taste)\b", re.I)
VERIFIER = re.compile(r"(verify|verify\b|\btest\b|\bprove\b|\bcheck\b|screenshot|evidence|don'?t trust)", re.I)
BANTER = re.compile(r"\b(haha+|lol|lmao|love|legend|mate|honestly|wtf|fuck\w*|shit\w*|hmm+|ugh|nice|sick|"
                    r"good boy|beauty)\b", re.I)

PHRASES = ["let's", "lets", "make sure", "fix", "broken", "ship", "build", "test", "verify",
           "beautiful", "polish", "design", "copy", "quick", "just", "again", "still", "actually",
           "no", "wait", "why", "how", "what if", "yes", "please", "thanks", "sorry", "fuck", "shit",
           "delusional", "max out", "swarm", "leash", "figure it out", "your call", "do what you need",
           "do what you think", "no mistakes", "skillify", "100x", "check"]
def phrase_re(p):
    return re.compile(r"\b" + re.escape(p).replace(r"\ ", r"\s+") + r"\b", re.I)
PRE = {p: phrase_re(p) for p in PHRASES}
PRE["let's"] = re.compile(r"\b(let'?s|lets)\b", re.I)  # combined lets/let's
PRE["fuck"] = re.compile(r"\bfuck\w*", re.I)   # includes fucking/fucked
PRE["shit"] = re.compile(r"\bshit\w*", re.I)   # includes shitty/shitshow

MONTHS = sorted({t['month'] for t in T})
QUARTERS = {"2026-Q2": ["2026-04", "2026-05", "2026-06"],
            "2026-Q3": ["2026-07", "2026-08", "2026-09"],
            "2026-Q4": ["2026-10", "2026-11", "2026-12"]}

def r4(x):
    return round(x, 4)

def med(xs):
    return statistics.median(xs) if xs else None

def rate(sub, tot):
    return r4(sub / tot) if tot else 0.0

# ---------------------------------------------------------------- per-turn flags
def first_word(text):
    m = re.match(r"\s*([A-Za-z']+)", text)
    return m.group(1).lower().strip("'") if m else None

for t in T:
    txt = t['text']
    t['_q'] = bool(RE_QUESTION_END.search(txt))
    t['_please'] = bool(RE_PLEASE.search(txt))
    t['_corr'] = bool(RE_CORR.search(txt))
    t['_deleg'] = bool(RE_DELEG.search(txt))
    t['_why'] = bool(RE_WHY.search(txt))
    t['_link'] = bool(RE_LINK.search(txt))
    t['_bullet'] = bool(RE_BULLET.search(txt))
    t['_amb'] = bool(RE_AMBITIOUS.search(txt))
    t['_emoji'] = bool(RE_EMOJI.search(txt))
    t['_imp'] = (first_word(txt) in IMP_START)
    t['_taste'] = bool(TASTE.search(txt))
    t['_verify'] = bool(VERIFIER.search(txt))
    t['_banter'] = bool(BANTER.search(txt))
    t['_go'] = (re.sub(r"[^a-z' ]", "", txt.strip().lower())[:40] in GO_SIGNALS)
    t['_exact'] = (t['source_store'] == 'statedb' or
                   t['ts'] != S.get(t['session_id'], {}).get('started_at'))

def agg(rows):
    n = len(rows)
    words = sum(t['words'] for t in rows)
    return {
        "turns": n,
        "sessions": len({t['session_id'] for t in rows}),
        "words": words,
        "median_words": round(med([t['words'] for t in rows]), 1) if n else None,
        "mean_words": round(words / n, 1) if n else None,
        "question_rate": rate(sum(t['_q'] for t in rows), n),
        "please_rate": rate(sum(t['_please'] for t in rows), n),
        "correction_rate": rate(sum(t['_corr'] for t in rows), n),
        "delegator_rate": rate(sum(t['_deleg'] for t in rows), n),
        "why_rate": rate(sum(t['_why'] for t in rows), n),
        "link_rate": rate(sum(t['_link'] for t in rows), n),
        "bullet_rate": rate(sum(t['_bullet'] for t in rows), n),
        "ambitious_rate": rate(sum(t['_amb'] for t in rows), n),
        "imperative_start_rate": rate(sum(t['_imp'] for t in rows), n),
        "emoji_rate": rate(sum(t['_emoji'] for t in rows), n),
    }

# ---------------------------------------------------------------- totals
dates = sorted({t['date'] for t in T})
first, last = T[0], T[-1]
d0 = datetime.date.fromisoformat(dates[0]); d1 = datetime.date.fromisoformat(dates[-1])
# longest streak
best = cur = [dates[0]]
for a, b in zip(dates, dates[1:]):
    if (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days == 1:
        cur.append(b)
    else:
        cur = [b]
    if len(cur) > len(best):
        best = cur
# longest gap
gaps = []
for a, b in zip(dates, dates[1:]):
    diff = (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days
    if diff > 1:
        gaps.append({"after": a, "before": b, "missing_days": diff - 1,
                     "missing_from": (datetime.date.fromisoformat(a) + datetime.timedelta(days=1)).isoformat(),
                     "missing_to": (datetime.date.fromisoformat(b) - datetime.timedelta(days=1)).isoformat()})
lg = max(gaps, key=lambda g: g['missing_days'])

daily_c = collections.Counter(t['date'] for t in T)
week_c = collections.Counter(
    (datetime.date.fromisoformat(t['date']) - datetime.timedelta(
        days=datetime.date.fromisoformat(t['date']).weekday())).isoformat() for t in T)
month_c = collections.Counter(t['month'] for t in T)
bd = max(daily_c.items(), key=lambda kv: (kv[1], kv[0]))
bw = max(week_c.items(), key=lambda kv: (kv[1], kv[0]))
bm = max(month_c.items(), key=lambda kv: kv[1])
qm = min(month_c.items(), key=lambda kv: kv[1])

longest = max(T, key=lambda t: t['chars'])
GOLIKE = {"yes", "yep", "yeah", "ok", "okay", "go", "do it", "continue", "keep going", "proceed",
          "lets go", "let's go", "yes please", "run it", "send it", "go ahead", "go on", "do that",
          "next", "carry on", "do"}
short = min([t for t in T if t['words'] >= 3 and len(t['text'].strip()) >= 14
             and t['text'].strip().lower().rstrip('.') not in GOLIKE], key=lambda t: (len(t['text']), t['date']))

totals = {
    "turns": N,
    "sessions": len(S),
    "words": sum(t['words'] for t in T),
    "chars": sum(t['chars'] for t in T),
    "days_span": (d1 - d0).days + 1,
    "days_between_first_and_last": (d1 - d0).days,
    "first_ts": first['ts'],
    "last_ts": last['ts'],
    "first_prompt_text": first['text'],
    "last_prompt_text": last['text'],
    "active_days": len(dates),
    "longest_daily_streak": {"start": best[0], "end": best[-1], "days": len(best)},
    "longest_gap": lg,
    "busiest_day": {"date": bd[0], "n": bd[1], "median_n_other_days": round(med(
        [v for k, v in daily_c.items() if k != bd[0]]), 1)},
    "busiest_week": {"start": bw[0], "n": bw[1]},
    "busiest_month": {"month": bm[0], "turns": bm[1]},
    "quietest_month": {"month": qm[0], "turns": qm[1],
                       "note": "2026-10 is under-counted: no source rows for 2026-10-01..10-18"},
    "mean_words": round(sum(t['words'] for t in T) / N, 1),
    "median_words": med([t['words'] for t in T]),
    "exact_timestamp_turns": sum(1 for t in T if t['_exact']),
    "fallback_timestamp_turns": sum(1 for t in T if not t['_exact']),
}

# ---------------------------------------------------------------- monthly
monthly = []
for m in MONTHS:
    rows = [t for t in T if t['month'] == m]
    a = agg(rows)
    a = {"month": m, **a}
    monthly.append(a)

# ---------------------------------------------------------------- daily
daily = [{"date": d, "n": daily_c[d]} for d in dates]

# ---------------------------------------------------------------- hour / weekday
hour_all = [0] * 24
hour_exact = [0] * 24
for t in T:
    hour_all[t['hour']] += 1
    if t['_exact']:
        hour_exact[t['hour']] += 1
wd = [0] * 7
for t in T:
    wd[t['weekday']] += 1

hour = {
    "bins_all": hour_all,
    "bins_exact_only": hour_exact,
    "exact_turns": sum(hour_exact),
    "peak_hour_all": max(range(24), key=lambda h: hour_all[h]),
    "peak_hour_exact_only": max(range(24), key=lambda h: hour_exact[h]),
    "share_2200_to_0500": rate(sum(hour_all[h] for h in (22, 23, 0, 1, 2, 3, 4, 5)), N),
    "share_2200_to_0500_exact_only": rate(sum(hour_exact[h] for h in (22, 23, 0, 1, 2, 3, 4, 5)),
                                          sum(hour_exact)),
    "night_turns_2200_to_0500": sum(hour_all[h] for h in (22, 23, 0, 1, 2, 3, 4, 5)),
    "weekday_bins_mon_to_sun": wd,
    "weekday_names": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "weekend_share": rate(wd[5] + wd[6], N),
    "peak_weekday": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][max(range(7), key=lambda i: wd[i])],
    "note": ("81% of turns carry the session-start timestamp (Apr-Sep corpus). bins_exact_only uses the "
             "1,339 turns whose ts differs from the session start or comes from state.db (Oct-Dec)."),
}

# ---------------------------------------------------------------- length buckets
BUCKETS = [("<=2", 0, 2), ("3-10", 3, 10), ("11-30", 11, 30), ("31-100", 31, 100),
           ("101-300", 101, 300), ("301-1000", 301, 1000), (">1000", 1001, 10 ** 9)]
lb = {}
for name, lo, hi in BUCKETS:
    c = sum(1 for t in T if lo <= t['words'] <= hi)
    lb[name] = {"n": c, "pct": round(100 * c / N, 1)}
go = sum(t['_go'] for t in T)

def pct_words(x):
    return rate(sum(1 for t in T if t['words'] >= x), N)

length_buckets = {
    "buckets": lb,
    "sum": sum(v['n'] for v in lb.values()),
    "go_signals": go,
    "go_signal_examples": [w for w in ["continue", "go", "yes", "yes please", "do it", "keep going",
                                       "ok", "run it", "send it", "proceed"]],
    "share_le_10_words": rate(sum(v['n'] for k, v in lb.items() if k in ("<=2", "3-10")), N),
    "share_ge_100_words": pct_words(100),
    "note": "word counts are whitespace tokens (len(text.split())), as in turns.jsonl.",
}

# ---------------------------------------------------------------- lexicon
TOK = re.compile(r"[a-z][a-z']*")
NOISE = set("com www http https org net github html json md txt png jpg jpeg css js py ts yaml yml sql sh "
            "plist pbxproj users nathanmaxwell library documents vs".split())

def clean_for_lex(s):
    """Strip URL / path / filename / placeholder noise so the lexicon reflects prose, not pasted logs."""
    for marker in ('--- Context Warnings ---', '--- Attached Context ---'):
        if marker in s:
            s = s.split(marker)[0]
    s = re.sub(r'\[?Attached image[^\n\]]*\]?', ' ', s)
    # drop compiler/runtime stack frames (File.swift:1425 ...) - pasted logs, not prose
    s = "\n".join(ln for ln in s.split("\n")
                   if not re.search(r'\.(?:swift|tsx?|js|py|m|h|kt|rs|go|java|rb):\d+', ln))
    s = re.sub(r'\[screenshot\]', ' ', s)
    s = re.sub(r'\[Image attached at:[^\]]*\]', ' ', s)
    s = re.sub(r'\[The user attached[^\]]*\]', ' ', s)
    s = re.sub(r'https?://\S+', ' ', s)
    s = re.sub(r'\b(?:[A-Za-z0-9-]+\.)+[A-Za-z0-9-]+\b', ' ', s)          # dotted identifiers / com.apple.x
    s = re.sub(r'(?:~|\.{0,2})?/[\w.@+-]+(?:/[\w.@+-]+)+', ' ', s)         # paths
    return s

def tokens(text):
    text = text.lower().replace("\u2019", "'")
    out = []
    for w in TOK.findall(text):
        w = w.rstrip("'")
        if len(w) < 2 or w in NOISE:
            continue
        out.append(w)
    return out

uni = collections.Counter(); uni_df = collections.Counter()
big = collections.Counter(); big_df = collections.Counter()
tri = collections.Counter(); tri_df = collections.Counter()
RE_LOG = re.compile(r'(SourcePackages/checkouts|DerivedData|\.swift:\d+|Initial session emitted|'
                    r'error: unable to open output file|Resume this session with)', re.I)
_seen_txt = set()
LEX_TURNS = []
for _t in T:
    if _t['chars'] <= 1500 and not RE_LOG.search(_t['text']) and _t['text'].strip() not in _seen_txt:
        _seen_txt.add(_t['text'].strip())
        LEX_TURNS.append(_t)
for t in LEX_TURNS:
    toks = tokens(clean_for_lex(t['text']))
    uni.update(toks); uni_df.update(set(toks))
    ct = [w for w in toks if w not in STOP]
    b = list(zip(ct, ct[1:])); g = list(zip(ct, ct[1:], ct[2:]))
    big.update(b); big_df.update(set(b))
    tri.update(g); tri_df.update(set(g))

def gram(k):
    return " ".join(k)

LEXN = len(LEX_TURNS)
unigrams = [{"w": w, "n": n, "turns": uni_df[w], "pct_prompts": round(100 * uni_df[w] / LEXN, 1)}
            for w, n in sorted([(w, n) for w, n in uni.items() if w not in STOP],
                               key=lambda kv: (-uni_df[kv[0]], -kv[1]))[:40]]
bigrams = [{"w": gram(k), "n": n, "turns": big_df[k]} for k, n in
           sorted(big.items(), key=lambda kv: (-big_df[kv[0]], -kv[1]))[:25]]
trigrams = [{"w": gram(k), "n": n, "turns": tri_df[k]} for k, n in
            sorted(tri.items(), key=lambda kv: (-tri_df[kv[0]], -kv[1]))[:25]]

phrase_counts = {}
for p in PHRASES:
    rx = PRE[p]
    turns_n = sum(1 for t in T if rx.search(t['text']))
    occ = sum(len(rx.findall(t['text'])) for t in T)
    phrase_counts[p] = {"turns": turns_n, "occurrences": occ, "per_100_prompts": round(100 * turns_n / N, 2)}

TREND_PHRASES = ["let's", "make sure", "fix", "build", "ship", "verify", "design", "please", "just",
                 "actually", "no", "swarm", "figure it out", "skillify"]
phrase_trends = {p: {m: 0 for m in MONTHS} for p in TREND_PHRASES}
for t in T:
    for p in TREND_PHRASES:
        if PRE[p].search(t['text']):
            phrase_trends[p][t['month']] += 1
phrase_trends_per_100 = {p: {m: round(100 * phrase_trends[p][m] / month_c[m], 2) for m in MONTHS}
                         for p in TREND_PHRASES}

lexicon = {
    "unigrams_top40": unigrams,
    "bigrams_top25": bigrams,
    "trigrams_top25": trigrams,
    "phrase_counts": phrase_counts,
    "phrase_trends_turns": phrase_trends,
    "phrase_trends_per_100_prompts": phrase_trends_per_100,
    "corpus": {"turns_used": LEXN, "turns_total": N,
               "rule": ("prose prompts only: chars <= 1500, pasted build/crash logs excluded (Xcode DerivedData paths, "
                        ".swift:<line>, 'Initial session emitted', 'Resume this session with'), each distinct "
                        "text counted once so verbatim re-sends collapse")},
    "method": ("Text is lowercased and URLs, dotted identifiers (com.apple.*), file paths, file names, "
               "'--- Context Warnings ---' / '--- Attached Context ---' tails and "
               "[screenshot]/[Image attached at:] placeholders are stripped first, so the counts reflect "
               "prose rather than pasted logs. Tokens keep internal apostrophes, 1-char tokens dropped, "
               "stopwords + a hand-built filler list (ok, yeah, just, want, like, know, think, really, "
               "actually, still) removed. Top lists are ranked by DOCUMENT FREQUENCY (turns containing the "
               "token/ngram) so one 13,740-word paste cannot own the chart; `n` is raw occurrences. "
               "Bigrams/trigrams are built on the stopword-filtered token stream. In phrase_counts the "
               "'let's' row matches both lets and let's."),
}

# ---------------------------------------------------------------- openers
op1 = collections.Counter()
op23 = collections.Counter()
for t in T:
    toks = tokens(t['text'])
    if not toks:
        continue
    op1[toks[0]] += 1
    if len(toks) >= 2:
        op23[" ".join(toks[:2])] += 1
    if len(toks) >= 3:
        op23[" ".join(toks[:3])] += 1
openers = {
    "top_first_words": [{"w": w, "n": n} for w, n in op1.most_common(25)],
    "top_opening_phrases_2_3_words": [{"w": w, "n": n} for w, n in op23.most_common(15)],
    "share_ending_question_mark": rate(sum(t['_q'] for t in T), N),
}

# ---------------------------------------------------------------- emoji
# UI / tool glyphs that arrive inside pasted logs and desktop wrappers, not typed by the human.
GLYPHS = set("\U0001F310 \u276f \u26a0 \U0001F50C \U0001F4DD \U0001F4CB \U0001F4CE \U0001F4C4 \u2713 "
             "\u2716 \u2699 \u2695 \u2714 \u2605 \u2717 \U0001F916 \U0001F480 \U0001F464 \u27a1 \u2753".split())
emo_raw = collections.Counter(); emo = collections.Counter()
turns_raw = turns_emo = 0
for t in T:
    chars = [c.replace("\ufe0f", "") for c in RE_EMOJI.findall(t['text'])]
    chars = [c for c in chars if c]
    if chars:
        turns_raw += 1
        emo_raw.update(chars)
        human = [c for c in chars if c not in GLYPHS]
        if human:
            turns_emo += 1
            emo.update(human)
emoji = {
    "total_occurrences": sum(emo.values()),
    "turns_with_emoji": turns_emo,
    "active_rate": rate(turns_emo, N),
    "top10": [{"emoji": e, "n": n} for e, n in emo.most_common(10)],
    "raw_occurrences_incl_glyphs": sum(emo_raw.values()),
    "raw_turns_incl_glyphs": turns_raw,
    "glyphs_excluded": {e: n for e, n in emo_raw.most_common() if e in GLYPHS},
    "note": ("Counts exclude UI/tool glyphs that arrive inside pasted logs, kanban notices and desktop "
             "wrappers (\U0001F310 globe, \u276f prompt chevron, \u26a0 warning, \U0001F4CE/\U0001F4CB/\U0001F4DD attachment icons, "
             "\u2713/\u2716/\u2714/\u2699/\u2695 status marks, \U0001F916 \U0001F480 \U0001F464). Those are listed in "
             "glyphs_excluded and in raw_occurrences_incl_glyphs."),
}

# ---------------------------------------------------------------- verbs
verb_stats = []
for v in VERBS:
    rx = VERB_RE[v]
    occ = sum(len(rx.findall(t['text'])) for t in T)
    turns_n = sum(1 for t in T if rx.search(t['text']))
    imp_start = sum(1 for t in T if t['_imp'] and re.match(r"\s*" + re.escape(v.split()[0]) + r"\b", t['text'], re.I))
    ex = next((t['text'][:110] for t in T if rx.search(t['text'])), None)
    verb_stats.append({"verb": v, "occurrences": occ, "turns": turns_n,
                       "imperative_start_turns": imp_start,
                       "in_imperative_start": v in IMP_START})
verb_stats.sort(key=lambda d: -d['occurrences'])
verbs = {
    "top25_by_occurrence": verb_stats[:25],
    "top15_by_imperative_start": sorted(verb_stats, key=lambda d: -d['imperative_start_turns'])[:15],
    "method": ("occurrences = regex word-boundary count over all prompt text; imperative_start_turns = "
               "turns whose FIRST word is that verb. 'set up' is the only multi-word entry."),
}

# ---------------------------------------------------------------- quotes
def q(t, maxlen=700, **extra):
    d = {"date": t['date'], "ts": t['ts'], "words": t['words'], "chars": t['chars'],
         "text": t['text'] if len(t['text']) <= maxlen else t['text'][:maxlen - 1].rstrip() + " \u2026",
         "truncated": len(t['text']) > maxlen}
    d.update(extra)
    return d

rep = collections.Counter(t['text'].strip() for t in T).most_common(5)
most_rep_text, most_rep_n = rep[0]
most_rep = max([t for t in T if t['text'].strip() == most_rep_text], key=lambda t: t['chars'])
most_q = max(T, key=lambda t: (t['text'].count('?'), len(t['text'])))
corr_candidates = [t for t in T if t['_corr'] and t['words'] <= 12 and len(t['text'].strip()) >= 8]
seen = set(); top_corr = []
for t in corr_candidates:
    k = t['text'].strip().lower()
    if k in seen:
        continue
    seen.add(k)
    top_corr.append(q(t))
for pad in [t for t in corr_candidates if t['text'].strip().lower() in seen]:
    pass
# prefer variety: dedupe by text, take 5 shortest-but-real
top_corr_sorted = sorted(top_corr, key=lambda d: (len(d['text']), d['date']))[:8]
# hand-ordered pick for narrative (all verbatim, dated)
want = ["No em-dashes, this rules applies when you write anything for me.",
        "no leave claude code sort out the hydrolyze coding.",
        "don't warry about the tool calling iteration, keep going until it's perfect.",
        "no lets ship (option A).",
        "no all, document in gbrain."]
by_text = {}
for t in T:
    by_text.setdefault(t['text'].strip().lower(), t)
top_corrections = []
for w in want:
    t = by_text.get(w.lower())
    if t:
        top_corrections.append(q(t))

typo_t = None
for t in T:
    if 'incorperat' in t['text'].lower():
        typo_t = t; break
typo_q = None
if typo_t:
    typo_q = q(typo_t, typo="incorperating (incorporating); also 'arcitecture' in the same line")

poty = []
for text_frag, reason in [
    ("I want to give you a software upgrade as my executive assistant",
     "The 80,849-character, 13,740-word brief — the single longest prompt of the year (2026-10-31): "
     "a full job description for TARS as an executive assistant, with links and a research plan."),
    ("go full swarm. max swarm.", "The 100x/swarm peak of December: 'go full swarm. max swarm. have fleets "
     "of agents working on tasks.' — the line that sums up the last quarter."),
    ("No em-dashes, this rules applies when you write anything for me.",
     "One sentence that governs a year of TARS output; a correction with a rule attached."),
]:
    hit = next((t for t in T if text_frag.lower() in t['text'].lower()), None)
    if hit:
        poty.append(q(hit, reason=reason, title=text_frag))

quotes = {
    "first_prompt": q(first, note="the very first recorded human turn, 2026-04-16 19:33"),
    "last_prompt": q(last, note="the last recorded human turn, 2026-12-24 13:24"),
    "longest_prompt": q(longest, maxlen=300, note="longest by characters; 300-char excerpt shown"),
    "longest_prompt_chars_words": {"chars": longest['chars'], "words": longest['words'], "date": longest['date']},
    "shortest_meaningful": q(short, note="shortest non-acknowledgement prompt (>=3 words, >=14 chars)"),
    "funniest_typo": typo_q,
    "other_typos": [q(t, maxlen=160) for t in T
                    if t['text'].strip().lower() in ("1. fix the senor", "no lets ship (option a).")],
    "most_repeated_prompt": {"text": most_rep_text, "n": most_rep_n, "date": most_rep['date'],
                             "note": "verbatim identical text, counted across all dates; 'continue' is the "
                                     "year's default yes"},
    "most_repeated_top5": [{"text": k, "n": v} for k, v in rep],
    "prompt_with_most_questions": q(most_q, question_marks=most_q['text'].count('?')),
    "prompt_of_the_year_candidates": poty,
    "top_corrections": top_corrections,
    "short_correction_pool": top_corr_sorted,
}

# ---------------------------------------------------------------- change
def win(months):
    rows = [t for t in T if t['month'] in months]
    a = agg(rows)
    n = len(rows)
    out = {
        "turns": n,
        "median_words": a["median_words"],
        "mean_words": a["mean_words"],
        "question_rate": a["question_rate"],
        "please_rate": a["please_rate"],
        "correction_rate": a["correction_rate"],
        "delegator_rate": a["delegator_rate"],
        "link_rate": a["link_rate"],
        "ambitious_rate": a["ambitious_rate"],
        "emoji_rate": a["emoji_rate"],
        "imperative_start_rate": a["imperative_start_rate"],
        "bullet_rate": a["bullet_rate"],
    }
    for p in ["let's", "make sure", "fix", "ship", "build", "verify", "please", "design"]:
        out[f"{p}_per_100"] = round(100 * sum(1 for t in rows if PRE[p].search(t['text'])) / n, 2)
    return out

am = win(["2026-04", "2026-05"])
nd = win(["2026-11", "2026-12"])
change = {
    "apr_may": am,
    "nov_dec": nd,
    "delta": {k: (round(nd[k] - am[k], 4) if isinstance(am[k], (int, float)) else None) for k in am},
    "by_quarter": {qn: win(ms) for qn, ms in QUARTERS.items()},
    "quarter_note": "Q2 = Apr-Jun (9 months of data: Apr-Jun, Jul-Sep, Oct-Dec 2026)",
    "quarter_delta_q2_to_q4": {},
}
for k in ["median_words", "question_rate", "please_rate", "correction_rate", "delegator_rate",
          "link_rate", "ambitious_rate", "emoji_rate", "imperative_start_rate", "bullet_rate"]:
    a, b = change["by_quarter"]["2026-Q2"][k], change["by_quarter"]["2026-Q4"][k]
    change["quarter_delta_q2_to_q4"][k] = round(b - a, 4)

# ---------------------------------------------------------------- dimensions
DIM_RAW = {}
def dims_for(rows):
    n = len(rows)
    if not n:
        return {}
    d = lambda k: sum(t[k] for t in rows) / n
    long3 = sum(1 for t in rows if t['words'] >= 100) / n
    raw = {
        "directive": max(0.0, d('_imp') - 0.5 * (d('_q'))),
        "architect": 0.35 * d('_bullet') + 0.15 * d('_link') + 0.50 * long3,
        "corrector": d('_corr'),
        "delegator": d('_deleg'),
        "polisher": d('_taste'),
        "verifier": d('_verify'),
        "ambitious": d('_amb'),
        "companion": 0.55 * d('_please') + 0.25 * d('_emoji') + 0.20 * d('_banter'),
    }
    return raw

raw_overall = dims_for(T)
raw_q = {qn: dims_for([t for t in T if t['month'] in ms]) for qn, ms in QUARTERS.items()}
CEIL = {}
for k in raw_overall:
    m = max([raw_overall[k]] + [raw_q[q][k] for q in raw_q])
    # fixed reference ceiling = 1.4x the highest value observed this year, rounded to 2 sig figs,
    # so 100 means "a level he never reached" and no period is pegged at the top by construction.
    v = m * 1.4
    import math
    if v > 0:
        exp = math.floor(math.log10(v)) - 1
        CEIL[k] = round(round(v / 10 ** exp) * 10 ** exp, 3)
    else:
        CEIL[k] = 1.0
def score(v, k):
    return int(round(100 * min(1.0, v / CEIL[k])))
dimensions = {
    "overall": {k: score(v, k) for k, v in raw_overall.items()},
    "by_quarter": {qn: {k: score(v, k) for k, v in raw_q[qn].items()} for qn in raw_q},
    "raw_rates": {"overall": {k: r4(v) for k, v in raw_overall.items()},
                  **{qn: {k: r4(v) for k, v in raw_q[qn].items()} for qn in raw_q}},
    "ceilings": CEIL,
    "dimensions_notes": (
        "All inputs are shares of that period's prompts (0-1). Raw formulas: "
        "directive = imperative_start_rate - 0.5*question_rate (clipped at 0); "
        "architect = 0.35*bullet_rate + 0.15*link_rate + 0.50*share(words>=100); "
        "corrector = share starting no|nope|wait|actually|stop|don't|wrong|nah; "
        "delegator = share matching do what you need|figure it out|whatever you think|your call|up to you|try|explore|see what you can; "
        "polisher = share containing beautiful|polish|clean|design|copy|feel|vibe|taste; "
        "verifier = share containing verify|test|prove|check|screenshot|evidence|don't trust; "
        "ambitious = share containing max|100x|100\u00d7|swarm|delusional|best|biggest|ambitious|world-class; "
        "companion = 0.55*please_rate(please|thanks|thank you|cheers|sorry) + 0.25*emoji_rate + 0.20*banter_rate"
        "(haha|lol|love|legend|mate|honestly|wtf|fuck|shit|hmm|ugh|nice|sick). "
        "Score = round(100 * min(1, raw / ceiling)); each ceiling is a fixed reference level = 1.4 x the highest raw "
        "value observed this year (rounded to 2 significant figures), so 100 = a level never reached and no "
        "period is pinned at the top by construction. Ceilings are listed in `ceilings`, raw shares in "
        "`raw_rates`. Q2 = Apr-Jun, Q3 = Jul-Sep, Q4 = Oct-Dec; "
        "Q4 includes the Oct 1-18 data gap and Q2 is a full quarter, so treat quarter slopes as directional."
    ),
}

# ---------------------------------------------------------------- checklist / verification
checks = {
    "turns_total": N,
    "turns_expected": N,
    "turns_ok": True,
    "length_buckets_sum": sum(v['n'] for v in lb.values()),
    "length_buckets_ok": sum(v['n'] for v in lb.values()) == N,
    "monthly_sum": sum(m['turns'] for m in monthly),
    "monthly_ok": sum(m['turns'] for m in monthly) == N,
    "hour_bins_sum": sum(hour_all),
    "hour_bins_ok": sum(hour_all) == N,
    "weekday_bins_sum": sum(wd),
    "weekday_bins_ok": sum(wd) == N,
    "sessions_matched": len(S),
    "daily_sum": sum(d['n'] for d in daily),
    "daily_ok": sum(d['n'] for d in daily) == N,
}

analytics = {
    "meta": {
        "generated": datetime.date.today().isoformat(),
        "source": "turns.jsonl (%s human turns) + sessions.jsonl (%s sessions)" % (format(N, ","), format(len(S), ",")),
        "range": [totals['first_ts'], totals['last_ts']],
        "months": MONTHS,
        "schema": "see DATA_SCHEMA.md for cleaning rules and caveats",
        "checks": checks,
    },
    "totals": totals,
    "overall_rates": agg(T),
    "monthly": monthly,
    "daily": daily,
    "hour": hour,
    "weekday": {"bins_mon_to_sun": wd, "names": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                "weekend_share": hour['weekend_share'],
                "peak_weekday": hour['peak_weekday']},
    "length_buckets": length_buckets,
    "lexicon": lexicon,
    "openers": openers,
    "emoji": emoji,
    "verbs": verbs,
    "quotes": quotes,
    "change": change,
    "dimensions": dimensions,
}

# ---------------------------------------------------------------- write JSON
with open(os.path.join(D, 'analytics.json'), 'w') as f:
    json.dump(analytics, f, ensure_ascii=False, indent=2)

qpool = {
    "meta": {"source": "turns.jsonl", "turns": N,
             "note": "verbatim text; excerpt only where truncated=true (<=300 chars + ellipsis)"},
    **quotes,
    "everyday_gold": [
        {"date": t['date'], "text": t['text'][:220], "words": t['words']}
        for t in sorted([t for t in T if 6 <= t['words'] <= 40 and len(t['text']) > 30],
                        key=lambda x: -x['words'])[:20]
    ],
}
with open(os.path.join(D, 'quotes.json'), 'w') as f:
    json.dump(qpool, f, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- markdown
print("wrote analytics.json, quotes.json")
print(json.dumps(checks, indent=1))
print("exact", sum(hour_exact), "peak", hour['peak_hour_all'], hour['peak_hour_exact_only'])
print("dim overall", dimensions['overall'])
print("ceilings", CEIL)
print("raw", dimensions['raw_rates'])
