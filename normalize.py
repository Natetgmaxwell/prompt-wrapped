"""Prompt Wrapped 2026 — build turns.jsonl, sessions.jsonl, summary_stats.json.

Sources
  1) /Users/nathanmaxwell/.gbrain/session-corpus/*.md   (2026-04-16 .. 2026-12-02)
  2) /Users/nathanmaxwell/.hermes/state.db              (2026-12-04 .. 2026-12-24)
"""
import sys, os, re, json, glob, sqlite3, statistics, collections, datetime, random, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clean
importlib.reload(clean)

CORPUS = os.environ.get('WRAPPED_CORPUS', os.path.expanduser('~/.gbrain/session-corpus'))
STATE = os.environ.get('WRAPPED_STATE_DB', os.path.expanduser('~/.hermes/state.db'))
OUT = os.path.dirname(os.path.abspath(__file__))
TZ = datetime.timezone(datetime.timedelta(hours=10))

HUMAN_SOURCES = ('local', 'desktop', 'telegram', 'telegram', 'gui', 'cli', 'tool', 'oneshot')

# text-level drops: injected prompts that arrive as role=user but are not human
NON_HUMAN_TEXT = [
    (re.compile(r"^You've reached the maximum number of tool-calling iterations allowed\."), 'max_iterations_prompt'),
    (re.compile(r"^You just executed tool calls but returned an empty response\."), 'empty_response_prompt'),
    (re.compile(r"^Cronjob Response:"), 'cron_response_prompt'),
    (re.compile(r"^\[Cron delivery:"), 'cron_delivery'),
    (re.compile(r"^\[Cron "), 'cron_bracket'),
    (re.compile(r"^This is an automated (message|notification)"), 'automated_notice'),
    (re.compile(r"^\[INTERNAL NOTIFICATION"), 'internal_notification'),
    (re.compile(r"^\[SYSTEM"), 'system_bracket'),
    (re.compile(r"^You are \S+ \(@[A-Za-z0-9_.-]+\), a Talvan (agent )?seat"), 'talvan_seat_dispatch'),
    (re.compile(r"^You are TARS, a Talvan agent seat"), 'talvan_seat_dispatch'),
    (re.compile(r"^You are running as a scheduled cron job"), 'cron_prompt'),
    (re.compile(r"^\[IMPORTANT: You are running as a scheduled cron job"), 'cron_prompt'),
]


def unpack_multimodal(content):
    """state.db stores vision turns as '\x00json:[{type:text|image_url,...}]'."""
    if not content:
        return content
    c = content
    if c[:1] == '\x00' and c[1:6] == 'json:':
        body = c[6:]
    elif c[:5] == 'json:' and c[5:6] in '[{':
        body = c[5:]
    else:
        return content
    try:
        arr = json.loads(body)
    except Exception:
        return content
    if not isinstance(arr, list):
        return content
    parts = [x.get('text', '') for x in arr if isinstance(x, dict) and x.get('type') == 'text']
    return '\n'.join(p for p in parts if p).strip()

sec_re = re.compile(r'^### (User|Assistant)\s*$', re.M)


def words_of(t):
    return len(t.split())


def norm_word_count(t):
    return len(re.findall(r"[A-Za-z0-9’'\-]+", t))


drops = collections.Counter()
drop_samples = collections.defaultdict(list)


def log_drop(reason, raw):
    drops[reason] += 1
    if len(drop_samples[reason]) < 3:
        drop_samples[reason].append((raw or '')[:160].replace('\n', ' '))


def ts_local(dt):
    return dt.astimezone(TZ).isoformat()


# ---------- pass 1: parse corpus, collect raw records -------------------
sessions = {}          # session_id -> dict
turns = []             # list of dicts (without derived ts for fallback)
model_spellings = collections.Counter()

for path in sorted(glob.glob(os.path.join(CORPUS, '*.md'))):
    stem = os.path.basename(path)[:-3]
    txt = open(path, encoding='utf-8', errors='replace').read()
    head = txt.split('\n', 3)
    m = re.match(r'# Hermes conversation (\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})', txt[:200])
    if not m:
        log_drop('corpus_bad_header', stem)
        continue
    y, mo, d, hh, mm = map(int, m.groups())
    started = datetime.datetime(y, mo, d, hh, mm, 0, tzinfo=TZ)
    # model / source / profile line: first line starting with '_model:'
    model = source = profile = None
    for ln in txt[:600].split('\n'):
        s = ln.strip()
        if s.startswith('_model:'):
            inner = s[len('_model:'):].strip().rstrip('_').strip()
            parts = [p.strip() for p in inner.split('·')]
            model = clean.clean_model(parts[0]) if parts[0] else None
            for p in parts[1:]:
                if p.startswith('source:'):
                    source = p.split(':', 1)[1].strip() or None
                elif p.startswith('profile:'):
                    profile = p.split(':', 1)[1].strip() or None
            break
    if model:
        model_spellings[model] += 1

    parts = sec_re.split(txt)
    secs = list(zip(parts[1::2], parts[2::2]))
    srec = {'session_id': stem, 'started_at': started, 'model': model, 'source': source,
            'profile': profile, 'assistant_raw': 0, 'turns': []}
    local_idx = 0
    for role, body in secs:
        if role == 'Assistant':
            srec['assistant_raw'] += 1
            continue
        local_idx += 1
        r = clean.clean_user(body)
        if r.drop:
            log_drop(r.drop, body)
            continue
        t = r.text
        reason = None
        for pat, why in NON_HUMAN_TEXT:
            if pat.search(t):
                reason = why
                break
        if reason:
            log_drop(reason, t)
            continue
        # timestamp: per-turn marker when present, else session start (fallback)
        if r.ts_marker:
            tdt = datetime.datetime.strptime(r.ts_marker, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=TZ)
            ts_exact = True
        else:
            tdt = started
            ts_exact = False
        srec['turns'].append((tdt, ts_exact, local_idx, t))
    sessions[stem] = srec

# ---------- pass 2: state.db -------------------------------------------
conn = sqlite3.connect(STATE)
conn.row_factory = sqlite3.Row
cur = conn.cursor()
ss = {}
for row in cur.execute(
        "select id, source, model, profile_name, started_at from sessions"):
    if row['source'] not in HUMAN_SOURCES:
        continue
    ss[row['id']] = {'session_id': row['id'], 'started_at':
                     datetime.datetime.fromtimestamp(row['started_at'], TZ),
                     'model': clean.clean_model(row['model']) if row['model'] else None,
                     'source': row['source'], 'profile': row['profile_name'],
                     'assistant_raw': 0, 'turns': []}
    if row['model']:
        model_spellings[clean.clean_model(row['model'])] += 1

q = """select m.session_id, m.role, m.content, m.timestamp, m.display_kind
       from messages m join sessions s on s.id = m.session_id
       where m.active = 1 and s.source in ('local','desktop','telegram','gui','cli','tool','oneshot')
       order by m.timestamp, m.id"""
last_human = {}   # session -> (text, ts) for consecutive-duplicate removal
for row in cur.execute(q):
    sid = row['session_id']
    if sid not in ss:
        continue
    if row['role'] == 'assistant':
        ss[sid]['assistant_raw'] += 1
        continue
    if row['role'] != 'user':
        continue
    dk = row['display_kind']
    if dk in ('async_delegation_complete', 'internal_notification', 'model_switch',
              'process_complete', 'hidden'):
        log_drop('statedb_display_kind:' + dk, row['content'])
        continue
    r = clean.clean_user(unpack_multimodal(row['content']))
    if r.drop:
        log_drop('statedb:' + r.drop, row['content'])
        continue
    t = r.text
    reason = None
    for pat, why in NON_HUMAN_TEXT:
        if pat.search(t):
            reason = why
            break
    if reason:
        log_drop('statedb:' + reason, t)
        continue
    tdt = datetime.datetime.fromtimestamp(row['timestamp'], TZ)
    prev = last_human.get(sid)
    if prev and prev[0] == t and abs((tdt - prev[1]).total_seconds()) < 300:
        log_drop('statedb_consecutive_duplicate', t)
        continue
    last_human[sid] = (t, tdt)
    ss[sid]['turns'].append((tdt, True, len(ss[sid]['turns']) + 1, t))

sessions.update(ss)

# ---------- canonical model spellings -----------------------------------
canon = {}
buckets = collections.defaultdict(list)
for name, n in model_spellings.items():
    buckets[name.lower()].append((n, name))
for k, opts in buckets.items():
    opts.sort(key=lambda x: (-x[0], -sum(c.isupper() for c in x[1])))
    canon[k] = opts[0][1]


def maybe_canon(m):
    if not m or m.lower() == 'default':
        return None
    return canon.get(m.lower(), m)


# ---------- assemble chronological output -------------------------------
all_turns = []
for sid, srec in sessions.items():
    srec['model'] = maybe_canon(srec['model'])
    srec['turns'].sort(key=lambda x: (x[0], x[2]))
    for i, (tdt, exact, _idx, text) in enumerate(srec['turns'], start=1):
        all_turns.append({
            'ts': ts_local(tdt),
            'date': tdt.astimezone(TZ).strftime('%Y-%m-%d'),
            'month': tdt.astimezone(TZ).strftime('%Y-%m'),
            'day': tdt.astimezone(TZ).day,
            'hour': tdt.astimezone(TZ).hour,
            'weekday': tdt.astimezone(TZ).weekday(),
            'session_id': sid,
            'model': srec['model'],
            'source': srec['source'],
            'profile': srec['profile'],
            'turn_index': i,
            'text': text,
            'chars': len(text),
            'words': len(text.split()),
            'source_store': 'corpus' if sid in sessions and not sid.startswith('2026') else None,
            '_dt': tdt,
            '_exact': exact,
        })

# source_store: mark by whether the session came from corpus or state.db
corpus_ids = set()
for path in glob.glob(os.path.join(CORPUS, '*.md')):
    corpus_ids.add(os.path.basename(path)[:-3])
for t in all_turns:
    t['source_store'] = 'corpus' if t['session_id'] in corpus_ids else 'statedb'

all_turns.sort(key=lambda t: (t['_dt'], t['session_id'], t['turn_index']))

with open(os.path.join(OUT, 'turns.jsonl'), 'w', encoding='utf-8') as fh:
    for t in all_turns:
        out = {k: t[k] for k in ('ts', 'date', 'month', 'day', 'hour', 'weekday', 'session_id',
                                 'model', 'source', 'profile', 'turn_index', 'text', 'chars',
                                 'words', 'source_store')}
        fh.write(json.dumps(out, ensure_ascii=False) + '\n')

# sessions.jsonl
by_sess = collections.defaultdict(list)
for t in all_turns:
    by_sess[t['session_id']].append(t)
with open(os.path.join(OUT, 'sessions.jsonl'), 'w', encoding='utf-8') as fh:
    for sid in sorted(by_sess, key=lambda s: (by_sess[s][0]['_dt'], s)):
        ts = by_sess[sid]
        srec = sessions[sid]
        row = {
            'session_id': sid,
            'started_at': ts_local(srec['started_at']),
            'model': srec['model'],
            'source': srec['source'],
            'profile': srec['profile'],
            'human_turn_count': len(ts),
            'assistant_turn_count': srec['assistant_raw'],
            'chars_total': sum(x['chars'] for x in ts),
            'first_text': ts[0]['text'][:120],
        }
        fh.write(json.dumps(row, ensure_ascii=False) + '\n')

# ---------- summary stats ------------------------------------------------
def pct(sorted_vals, p):
    if not sorted_vals:
        return None
    k = max(0, min(len(sorted_vals) - 1, int(round(p * (len(sorted_vals) - 1)))))
    return sorted_vals[k]


words = sorted(t['words'] for t in all_turns)
longest = max(all_turns, key=lambda t: t['chars'])
months = sorted({t['month'] for t in all_turns})
dates = sorted({t['date'] for t in all_turns})
d0 = datetime.date.fromisoformat(dates[0]); d1 = datetime.date.fromisoformat(dates[-1])
gap_days = []
dcur = d0
while dcur <= d1:
    if dcur.isoformat() not in set(dates):
        gap_days.append(dcur.isoformat())
    dcur += datetime.timedelta(days=1)

stats = {
    'total_turns': len(all_turns),
    'total_sessions': len(by_sess),
    'total_words': sum(words),
    'total_chars': sum(t['chars'] for t in all_turns),
    'first_turn_ts': all_turns[0]['ts'],
    'last_turn_ts': all_turns[-1]['ts'],
    'longest_turn': {
        'ts': longest['ts'], 'chars': longest['chars'], 'words': longest['words'],
        'session_id': longest['session_id'], 'excerpt': longest['text'][:200],
    },
    'words_per_turn': {
        'mean': round(statistics.mean(words), 2),
        'median': statistics.median(words),
        'p90': pct(words, 0.90),
        'min': words[0], 'max': words[-1],
        'total': sum(words),
    },
    'by_month': dict(sorted(collections.Counter(t['month'] for t in all_turns).items())),
    'by_source': {(k if k is not None else 'unknown'): v for k, v in collections.Counter(
        t['source'] for t in all_turns).most_common()},
    'by_profile': {(k if k is not None else 'unknown'): v for k, v in collections.Counter(
        t['profile'] for t in all_turns).most_common()},
    'by_model': {(k if k is not None else 'unknown'): v for k, v in collections.Counter(
        t['model'] for t in all_turns).most_common()},
    'by_weekday': {str(i): collections.Counter(
        t['weekday'] for t in all_turns).get(i, 0) for i in range(7)},
    'by_hour': {str(i): collections.Counter(
        t['hour'] for t in all_turns).get(i, 0) for i in range(24)},
    'sessions_per_month': dict(sorted(collections.Counter(
        by_sess[s][0]['month'] for s in by_sess).items())),
    'turns_by_store': dict(collections.Counter(t['source_store'] for t in all_turns)),
    'turns_with_exact_ts': sum(1 for t in all_turns if t['_exact']),
    'turns_with_fallback_ts': sum(1 for t in all_turns if not t['_exact']),
    'coverage': {
        'min_month': months[0], 'max_month': months[-1],
        'months_covered': len(months),
        'first_date': dates[0], 'last_date': dates[-1],
        'days_with_turns': len(dates),
        'gap_days': gap_days,
        'dec_1_3_missing': [d for d in ('2026-12-01', '2026-12-02', '2026-12-03') if d not in set(dates)],
        'corpus_range': '2026-04-16 .. 2026-12-02',
        'statedb_range': '2026-12-04 .. 2026-12-24',
        'excluded_sources': ['cron', 'subagent (state.db sessions.source)'],
    },
    'drops': dict(drops.most_common()),
    'drops_total': sum(drops.values()),
}
with open(os.path.join(OUT, 'summary_stats.json'), 'w', encoding='utf-8') as fh:
    json.dump(stats, fh, ensure_ascii=False, indent=2)

with open(os.path.join(OUT, 'drops.json'), 'w', encoding='utf-8') as fh:
    json.dump({'counts': dict(drops.most_common()),
               'samples': {k: v for k, v in drop_samples.items()}}, fh,
              ensure_ascii=False, indent=2)

print(json.dumps({k: stats[k] for k in ('total_turns', 'total_sessions', 'total_words',
                                        'first_turn_ts', 'last_turn_ts', 'by_month',
                                        'turns_by_store', 'turns_with_exact_ts',
                                        'turns_with_fallback_ts', 'drops_total')},
                 indent=2, ensure_ascii=False))
print('\nTOP DROPS:')
for k, v in drops.most_common(25):
    print(f'  {v:5d}  {k}')
