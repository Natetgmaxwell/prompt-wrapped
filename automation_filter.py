#!/usr/bin/env python3
"""Prompt Wrapped 2026 — weed out automated sessions.

Reads turns_v1.jsonl (the cleaned corpus+state.db turns) and the raw Talvan seat
dispatches in ~/.hermes/state.db (dropped before turns_v1), writes:

  turns.jsonl            — Nathan's prompts only (plus the human message text
                           quoted inside automated Talvan seat dispatches)
  sessions.jsonl         — rebuilt from turns.jsonl
  drops_automation.json  — every category dropped, with counts + samples

Automated things removed:
  * state.db `oneshot` / `tool` scripted turns ("Reply with exactly: OK", "pong", seat tests)
  * scheduled / backfill / queue prompts in the transcript corpus
    (Feynman monitor, zotero-daily-highlights backfills, extract_wisdom chunks,
     book-annotation ingest jobs, URL ingest templates, cron responses)
  * Talvan seat dispatch wrappers (already dropped from turns_v1) — but where the
    dispatch's task was a person's own message, that full message text is restored
    as a human prompt with source 'talvan' (choreography instructions excluded).
"""
import json, re, sqlite3, collections, hashlib, os, datetime

D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, 'turns_v1.jsonl')
if not os.path.exists(SRC):
    SRC = os.path.join(D, 'turns.jsonl')
DB = os.environ.get('WRAPPED_STATE_DB', os.path.expanduser('~/.hermes/state.db'))

AUTO = [
    r'Run the Feynman monitor skill',
    r'Run (the )?zotero-daily-highlights skill',
    r'Run Step \d+ of ',
    r'Run extract_wisdom on chunk',
    r'Run a quick health check\. Report back',
    r'Run the bash command: echo HERMES_HOME',
    r'Ingest .+\([A-Z0-9]{8}\) annotations',
    r'Ingest this URL (using the idea-ingest skillpack|into the .home. source)',
    r'Cronjob Response',
    r'You are .*Talvan agent seat',
    r'(Reply with exactly|Reply exactly|reply with exactly)',
    r'(say (hi|ok))\s*$',
    r'Reply with the single word',
    r'What is 17\*23',
    r'PUBLIC GATE\.',
    r'Use the gbrain MCP server tools \(find them with tool_search if they are not listed\)\. Question:',
    r'# Action: build the Underscored thin Handover kit',
    r'Call tool_call with name',
    r'Call tool_search with query',
    r'Use tool_search with query',
    r'List exactly the tool names',
    r'Capability probe',
    r'In one sentence: what is 2\+2',
]
AUTO_RX = re.compile('|'.join(AUTO))

turns = [json.loads(l) for l in open(SRC)]
keep, dropped = [], collections.defaultdict(list)
for t in turns:
    txt = (t['text'] or '').strip()
    if t['source'] in ('oneshot', 'tool'):
        dropped['source:' + t['source']].append(t)
    elif AUTO_RX.match(txt):
        m = AUTO_RX.match(txt).group(0)[:40]
        dropped['pattern:' + re.sub(r'\s+', ' ', m)].append(t)
    else:
        keep.append(t)

existing = set((t['text'] or '').strip().lower() for t in keep)

# ---- Restore the human message quoted inside automated Talvan seat dispatches ----
CHORE = re.compile(
    r'^(New task|Read |Probe|Reply |One call|Two calls|File one|File four|File exactly|File two|File three|'
    r'Do exactly|Do exactly one|Post exactly|Post one|Post a |Post the |Post three|Step \d|READ-ONLY|'
    r'Verification|Exactly two|Exactly one|Exactly three|List Tracker|Leave a comment|Work on this issue|'
    r'TARS |TARS$|Nathan asked:|Create |Update |Check |Call |Use |Find |Write |Make |Set a |Open |Fix |'
    r'Send |Prepare |Look |Tell |Draft |Save |Commit |Move |Delete |Run |Test |Review |Publish |Deploy |'
    r'Assign |Close |Tag |Record the|Comment on|Delegate |Capability probe|In one sentence|In one word|'
    r'Relay |Summarise|Summarize|Investigate|Say |Answer |Report |Give |Pick |Confirm |Approve |Mark |'
    r'Turn |Signal|Take |Go |Start |Finish |Archive |Notify |Remove |Rename |Apply |Wire |Register |'
    r'Set |Update |Edit |Add |Append |Change )', re.I)

def seat_rows():
    db = sqlite3.connect(DB)
    q = ("select timestamp, content, session_id from messages where role='user' and active=1 "
         "and content like '%Talvan agent seat%'")
    rows = db.execute(q).fetchall()
    db.close()
    return rows

def full_task(c):
    m = re.search(r'THE PERSON YOU WORK FOR: (.+?)\n\n', c, re.S)
    if m:
        t = m.group(1).strip()
    else:
        m = re.search(r'## The task\n(.+?)\n\n## ', c, re.S)
        t = m.group(1).strip() if m else ''
    return t

def clean_human(t):
    # drop tool-call dumps some dispatches append
    t = re.split(r'\s+(?:YOU CALLED|YOU CALLED:|RESULT OF|What\'s your next step)', t)[0].strip()
    return t

seat_added, seat_dropped = [], []
for ts, c, sid in seat_rows():
    raw = full_task(c)
    if not raw:
        continue
    # only dispatches asked by Nathan, never a teammate (Priya)
    if re.search(r'Priya asked you something', c):
        seat_dropped.append('teammate'); continue
    t = clean_human(raw)
    if len(t) < 10 or t.strip().lower() in ('@tars', '@tars:', 'tars'):
        seat_dropped.append('too_short'); continue
    if CHORE.match(t):
        seat_dropped.append('choreography'); continue
    if 'tracker_' in t or '```' in t or 'fenced' in t or 'Output only' in t:
        seat_dropped.append('tool_choreography'); continue
    if re.match(r'^ENG-\d+|^MONO\d*-|^[A-Z]{2,}-\d+:', t):
        seat_dropped.append('issue_ref'); continue
    if t.lower() in existing:
        seat_dropped.append('duplicate_of_existing'); continue
    if any(x['text'] == t for x in seat_added):
        continue
    seat_added.append({'ts': ts, 'text': t, 'session_id': sid})
    existing.add(t.lower())

# newest-of-same-text timestamp: keep earliest for stable ordering
for it in seat_added:
    dt = datetime.datetime.fromtimestamp(it['ts']).astimezone()
    sid = 'talvan-' + hashlib.sha1(it['text'].encode()).hexdigest()[:10]
    keep.append({
        'ts': dt.isoformat(timespec='seconds'),
        'date': dt.strftime('%Y-%m-%d'),
        'month': dt.strftime('%Y-%m'),
        'day': dt.day, 'hour': dt.hour, 'weekday': dt.weekday(),
        'session_id': sid,
        'model': None, 'source': 'talvan', 'profile': None,
        'turn_index': 1,
        'text': it['text'],
        'chars': len(it['text']),
        'words': len(it['text'].split()),
        'source_store': 'talvan-seat',
    })


# ---- Stage 2: drop automation/job-dispatch sessions (Hermes CLI/coding/queue runs) ----
JOB = [
    r'^#{1,2}\s',                                   # markdown-brief dispatch / task brief
    r'^(Task|TASK)\s*[:\-\u2014]',
    r'^Track [A-Z0-9]+\b',                          # parallel build track briefs
    r'^Execute \w+',
    r'^(work|Work) kanban task',
    r'^(CONTINUATION|FINISH-ONLY)\b',
    r'^V\d+\.\d+',
    r'^Dispatch\b',
    r'^Extract (wisdom|concept pages|concepts|entities)',
    r'^Read ~/\.hermes/',
    r'^cron$',
    r'^Feynman deep research:',
    r'^Catch-up scan:',
    r'^Process \d+ missing',
    r'^Research (swimming|underwater|fins)',
    r'^Send this exact message to me on Telegram',
    r'^List the available_skills categories',
    r'^What is the value of HERMES_HOME',
    r'^In one sentence: what is your primary domain',
    r'^From your brain cues, what is the first',
    r'^Use mcp_gbrain_put_page',
    r'^Call mcp_gbrain_whoami',
    r'^Triage a list of \d+ YouTube videos',
    r'^Two iPad fixes',
]
JOB_RX = re.compile('|'.join(JOB))
_jb = collections.defaultdict(list)
for t in keep:
    _jb[t['session_id']].append(t)
job_sessions = set()
for sid, ts in _jb.items():
    ts.sort(key=lambda x: x['turn_index'])
    if JOB_RX.search((ts[0]['text'] or '').strip()):
        job_sessions.add(sid)
job_turns = [t for t in keep if t['session_id'] in job_sessions]
keep = [t for t in keep if t['session_id'] not in job_sessions]

# ---- Stage 3: drop replay turns (rollover/compaction re-imports of the same message) ----
def _norm(x):
    return re.sub(r'\s+', ' ', x or '').strip().lower()

_seen = {}
keep.sort(key=lambda t: (t['ts'], t['session_id'], t['turn_index']))
_deduped, replay_turns = [], []
for t in keep:
    n = _norm(t['text'])
    d = datetime.date.fromisoformat(t['date'])
    if len(n) > 40 and n in _seen and (d - _seen[n]).days <= 10:
        replay_turns.append(t)
        continue
    _seen[n] = d
    _deduped.append(t)
keep = _deduped

# renumber turn_index per session (chronological)
by = collections.defaultdict(list)
for t in keep:
    by[t['session_id']].append(t)
for sid, ts in by.items():
    ts.sort(key=lambda x: (x['ts'], x['turn_index']))
    for i, t in enumerate(ts, 1):
        t['turn_index'] = i

with open(os.path.join(D, 'turns.jsonl'), 'w') as f:
    for t in keep:
        f.write(json.dumps(t, ensure_ascii=False) + '\n')

# sessions.jsonl rebuilt
sess = []
for sid, ts in sorted(by.items(), key=lambda kv: kv[1][0]['ts']):
    ts.sort(key=lambda x: x['turn_index'])
    sess.append({
        'session_id': sid,
        'started_at': ts[0]['ts'],
        'model': ts[0].get('model'),
        'source': ts[0].get('source'),
        'profile': ts[0].get('profile'),
        'human_turn_count': len(ts),
        'chars_total': sum(x['chars'] for x in ts),
        'first_text': (ts[0]['text'] or '')[:120],
    })
with open(os.path.join(D, 'sessions.jsonl'), 'w') as f:
    for s in sess:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')

report = {
    'generated': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    'before': {'turns': len(turns), 'sessions': len(set(t['session_id'] for t in turns)),
               'words': sum(t['words'] for t in turns)},
    'after': {'turns': len(keep), 'sessions': len(sess),
              'words': sum(t['words'] for t in keep)},
    'dropped_total': len(turns) - len(keep) + 0,
    'dropped_by_category': {k: len(v) for k, v in sorted(dropped.items(), key=lambda kv: -len(kv[1]))},
    'dropped_samples': {k: [(x['ts'][:16], (x['text'] or '')[:120].replace('\n', ' ')) for x in v[:3]]
                        for k, v in dropped.items()},
    'job_sessions_dropped': {'sessions': len(job_sessions), 'turns': len(job_turns),
                              'words': sum(x['words'] for x in job_turns),
                              'samples': [(x['date'], (x['text'] or '')[:110].replace('\n', ' ')) for x in job_turns[:12]]},
    'replay_turns_dropped': {'turns': len(replay_turns), 'words': sum(x['words'] for x in replay_turns),
                              'samples': [(x['date'], (x['text'] or '')[:110].replace('\n', ' ')) for x in replay_turns[:12]]},
    'talvan_context_restored': {
        'added': len(seat_added),
        'texts': [{'ts': datetime.datetime.fromtimestamp(x['ts']).astimezone().isoformat(timespec='seconds'),
                   'text': x['text']} for x in sorted(seat_added, key=lambda x: x['ts'])],
        'dropped_from_seat': dict(collections.Counter(seat_dropped)),
    },
}
with open(os.path.join(D, 'drops_automation.json'), 'w') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print('BEFORE', report['before'])
print('AFTER ', report['after'])
print('DROPPED BY CATEGORY:')
for k, v in report['dropped_by_category'].items():
    print(f'  {v:4d}  {k}')
print('TALVAN CONTEXT RESTORED:', len(seat_added), 'dropped from seat:', report['talvan_context_restored']['dropped_from_seat'])
for x in report['talvan_context_restored']['texts']:
    print('  +', x['ts'][:16], x['text'][:110].replace('\n', ' '))
