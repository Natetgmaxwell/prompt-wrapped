"""Cleaning + normalisation for Prompt Wrapped 2026."""
import re, datetime

TZ = datetime.timezone(datetime.timedelta(hours=10))  # Australia/Brisbane, no DST

# ---- wrapper / boilerplate patterns -------------------------------------

TS_COMMENT = re.compile(r'<!--\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\s*-->')

# blocks that must be dropped whole (system / cron / auto continuations)
DROP_WHOLE_PREFIXES = (
    '[CONTEXT COMPACTION',
    '[kanban]',
    '[SYSTEM: Background process',
    '[Swim coaching session report',
    '[SYSTEM: Background process proc_',
    '[Content of ',
    '[IMPORTANT:',
    '[ASYNC DELEGATION',
    '[INTERNAL NOTIFICATION',
    '[Continuing toward',
    '[Your active task list was preserved',
    '[STILL IN PROGRESS',
    '[PRIOR CONTEXT',
    '[END OF PRIOR CONTEXT',
    '[Coding]',
)

# single-line leading wrappers (bracket ends on the same line)
LINE_PREFIXES = (
    '[Note: model was just switched',
    '[System note:',
    '[System:',
    '[Triggering message id:',
    '[Recent channel messages]',
    '[screenshot]',
    '[Image attached at:',
    '[Attached image',
    '[SKILL_PRUNED:',
    '[You can examine it with vision_analyze',
    '[If you need a closer look',
    '[New message]',
    '[Now]',
)

# multi-line leading wrappers, terminated by the first ']\n' or ']\n\n'
MULTILINE_PREFIXES = (
    '[The user sent a document',
    '[The user sent a text document',
    '[User sent an image',
    '[Replying to: "',
    '[The user attached an image',
    '[The user sent an image',
    '[The user attached an image~',
    '[Replying',
)

OOB_START = '[OUT-OF-BAND USER MESSAGE'
OOB_END = '[/OUT-OF-BAND USER MESSAGE]'


class CleanResult:
    __slots__ = ('text', 'ts_marker', 'drop', 'stripped')

    def __init__(self, text='', ts_marker=None, drop=None, stripped=None):
        self.text = text
        self.ts_marker = ts_marker
        self.drop = drop
        self.stripped = stripped or []


def _strip_leading_bracket_block(s):
    """Strip one leading '[...]' block (depth aware). Returns None if no block."""
    if not s.startswith('['):
        return None
    depth = 0
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '[':
            depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0:
                return s[i + 1:]
        i += 1
    return None  # unbalanced: not a clean block


def clean_user(raw):
    """Clean one raw user message body (corpus section or state.db row)."""
    res = CleanResult()
    if raw is None:
        res.drop = 'null'
        return res
    text = raw.replace('\r\n', '\n')

    # 1. trailing per-turn timestamp comment (corpus, Oct-Dec only)
    marks = TS_COMMENT.findall(text)
    if marks:
        res.ts_marker = marks[-1]
        text = TS_COMMENT.sub('', text)

    s = text.strip()
    if not s:
        res.drop = 'empty'
        return res

    # memory-injection block (injected by the memory provider, not typed)
    if '<memory-context>' in s:
        new = re.sub(r'<memory-context>.*?</memory-context>', '', s, flags=re.S)
        if new != s:
            res.stripped.append('memory_context')
            s = new.strip()

    # 2. gateway framing that ends with [New message] + the real human text
    if re.search(r'^\[New message\]\s*$', s, re.M):
        idx = s.rfind('[New message]')
        s = s[idx + len('[New message]'):].strip()
        # drop leading speaker tag e.g. [Nate.Terrence]
        s = re.sub(r'^\[[^\]\n]{1,40}\]\s*', '', s)
        res.stripped.append('new_message_frame')

    # 3. OUT-OF-BAND user message: keep inner text
    if s.startswith(OOB_START):
        start = s.find('\n')
        s = s[start + 1:] if start != -1 else ''
        if OOB_END in s:
            s = s[:s.index(OOB_END)]
        # strip gateway origin preamble lines
        lines = s.split('\n')
        keep = []
        skip_json = False
        for ln in lines:
            t = ln.strip()
            if t.startswith('Gateway message origin'):
                skip_json = True
                continue
            if skip_json and (t.startswith('{') or t.startswith('Do not guess')):
                if t.startswith('{') and t.endswith('}'):
                    skip_json = False
                continue
            skip_json = False
            keep.append(ln)
        s = '\n'.join(keep).strip()
        res.stripped.append('out_of_band')

    # 4. drop-only system blocks
    for p in DROP_WHOLE_PREFIXES:
        if s.startswith(p):
            res.drop = 'system_block:' + p.strip('[').split(':')[0].split(']')[0][:30]
            return res

    # 5. strip leading wrappers iteratively
    for _ in range(20):
        s = s.lstrip()
        if not s:
            res.drop = 'empty_after_strip'
            return res
        # discord speaker tag
        if s.startswith('[Nate.Terrence]'):
            s = s[len('[Nate.Terrence]'):].lstrip()
            res.stripped.append('speaker_tag')
            continue
        if not s.startswith('['):
            break
        for pfx in DROP_WHOLE_PREFIXES:
            if s.startswith(pfx):
                res.drop = 'system_block:' + pfx.strip('[').split(':')[0].split(']')[0][:30]
                return res
        matched = False
        for p in LINE_PREFIXES:
            if s.startswith(p):
                nl = s.find('\n')
                if p in ('[Recent channel messages]', '[New message]', '[screenshot]'):
                    s = s[len(p):] if nl == -1 else s[nl + 1:]
                else:
                    # find the line that closes the wrapper
                    block = _strip_leading_bracket_block(s)
                    if block is None:
                        nl = s.find('\n')
                        s = s[len(p):] if nl == -1 else s[nl + 1:]
                    else:
                        s = block
                res.stripped.append(p.strip('[]:').split()[0])
                matched = True
                break
        if matched:
            continue
        for p in MULTILINE_PREFIXES:
            if s.startswith(p):
                block = _strip_leading_bracket_block(s)
                if block is None:
                    res.drop = 'unbalanced_bracket:' + p[:20]
                    return res
                s = block
                res.stripped.append(p.strip('[').split(':')[0].strip('" ')[:25])
                matched = True
                break
        if matched:
            continue
        # discord speaker tag / unknown bracket construct: leave as human text, log it
        res.stripped.append('unknown_bracket')
        break

    # 6. residual boilerplate lines inside otherwise-human text
    s = re.sub(r'^\[(INTERNAL NOTIFICATION[^\]]*)\]\s*$', '', s, flags=re.M)
    s = re.sub(r'^\[(You can examine it with vision_analyze[^\]]*)\]\s*$', '', s, flags=re.M)
    # --- post-pass: composite user messages (gateway appends extra blocks) ---
    # leading residual system wrappers
    for _ in range(10):
        s = s.lstrip()
        if not s.startswith('['):
            break
        if s.startswith('[If you need a closer look') or s.startswith('[You can examine it with') \
                or s.startswith('[screenshot]') or s.startswith('[Attached image') \
                or s.startswith('[Image attached at:'):
            blk = _strip_leading_bracket_block(s)
            if blk is None:
                nl = s.find('\n')
                s = s[nl + 1:] if nl != -1 else ''
            else:
                s = blk
            res.stripped.append('post:' + s[:0] + 'syswrapper')
            continue
        break
    s = re.sub(r'^\[Nate\.Terrence\]\s*', '', s)

    # drop gateway preamble lines
    lines = []
    for ln in s.split('\n'):
        t = ln.strip()
        if t.startswith('Gateway message origin') or t.startswith('Do not guess a reply destination'):
            continue
        if t.startswith('{"platform":') and '"user_id"' in t:
            continue
        lines.append(ln)
    s = '\n'.join(lines)

    # cut at appended non-human blocks that arrived mid-message
    cuts = ['\n[IMPORTANT:', '\n[ASYNC DELEGATION', '\n[SYSTEM', '\n[System: The active model',
            '\n[System: The skills available', '\n[System note:', '\n[System',
            '\n[INTERNAL NOTIFICATION', '\n[Recent channel messages]', '\n[Replying to',
            '\n[The user sent an image', '\n[The user attached an image', '\n[New message]',
            '\n[OUT-OF-BAND USER MESSAGE']
    while True:
        best = None
        for c in cuts:
            i = s.find(c)
            if i > 0 and (best is None or i < best):
                best = i
        if best is None:
            break
        s = s[:best]
        res.stripped.append('mid_cut')

    s = s.strip('\n').strip()
    for pfx in DROP_WHOLE_PREFIXES:
        if s.startswith(pfx):
            res.drop = 'system_block_tail:' + pfx.strip('[').split(':')[0].split(']')[0][:25]
            return res
    # collapse 3+ blank lines
    s = re.sub(r'\n{3,}', '\n\n', s)

    if not s:
        res.drop = 'empty_after_strip'
        return res
    if re.fullmatch(r'\(?The user sent a message with no text content\)?', s):
        res.drop = 'no_text_placeholder'
        return res
    res.text = s
    return res


def clean_model(m):
    if not m:
        return None
    m = m.strip()
    m = m.split('/')[-1]          # drop provider prefix e.g. MiniMax/
    m = re.sub(r':[A-Za-z0-9._-]+$', '', m)   # drop build/tier tag e.g. :1017, :cloud
    return m


def canon_model(m, spellings):
    if not m:
        return None
    return spellings.get(m.lower(), m)


def iso_local(dt):
    return dt.astimezone(TZ).isoformat()
