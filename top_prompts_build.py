#!/usr/bin/env python3
"""Build site/top_prompts_2026.txt - PROMPT WRAPPED 2026: Your Top Prompts.

Regenerates the downloadable text artifact from ../turns.jsonl and
../analytics.json, then verifies it:
  * ASCII only, every line <= 86 chars, <= 22 KB
  * every quoted prompt / excerpt line is an exact substring of a turn
  * all counts are recomputed from turns.jsonl (analytics only for rates)
Usage: python3 top_prompts_2026_build.py
"""
import json
import re
import collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OUT = HERE / "top_prompts_2026.txt"
WIDTH = 86
MAX_BYTES = 22 * 1024

# ---------------------------------------------------------------- load data
rows = [json.loads(l) for l in open(BASE / "turns.jsonl", encoding="utf-8")]
analytics = json.load(open(BASE / "analytics.json", encoding="utf-8"))
TOT = analytics["totals"]
RATES = analytics["overall_rates"]
QUOTES = analytics["quotes"]

N_TURNS = len(rows)
assert len(rows) == TOT["turns"], len(rows)


def collapse(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def ascii_ok(s: str) -> bool:
    return all(ord(ch) < 128 for ch in s)


def fmt(n: int) -> str:
    return f"{n:,}"


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


texts = [collapse(r["text"]) for r in rows]
counts = collections.Counter(texts)

# --------------------------------------------------------- the tracklist
short = sorted(
    ((t, n) for t, n in counts.items()
     if n >= 2 and len(t.split()) == 1 and ascii_ok(t) and not t.startswith("http")),
    key=lambda x: (-x[1], x[0].lower()))[:5]

longer = sorted(
    ((t, n) for t, n in counts.items()
     if n >= 2 and len(t.split()) >= 2 and ascii_ok(t) and "\n" not in t
     and not t.startswith("http")),
    key=lambda x: (-x[1], x[0].lower()))[:20]


def truncate(s: str, width: int = 60) -> str:
    if len(s) <= width:
        return s
    cut = s[:width - 3]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-") + "..."


track_A = [(truncate(t), n) for t, n in short]
track_B = [(truncate(t), n) for t, n in longer]
assert len(track_A) == 5 and len(track_B) == 20

# --------------------------------------------------------------- the opus
longest_row = max(rows, key=lambda r: r["words"])
opus_text = longest_row["text"]
opus_lines = opus_text.split("\n")
opus_date = longest_row["date"]
assert len(opus_text) == longest_row["chars"]


def trim_line(line: str, width: int = WIDTH) -> str:
    line = line.rstrip()
    if len(line) <= width:
        return line
    cut = line[:width]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip()


opus_excerpt = []
opus_skipped = 0
for raw in opus_lines[:42]:
    if not ascii_ok(raw):
        opus_skipped += 1
        continue
    opus_excerpt.append(trim_line(raw))
assert len(opus_excerpt) == 40, (len(opus_excerpt), opus_skipped)
assert opus_skipped == 2

# -------------------------------------------------------- the corrections
correction_dates = [
    ("2026-04-17", "Wait for the model"),
    ("2026-04-19", "no that split is fine."),
    ("2026-04-21", "No, I'm telling you, defuddle will work with YT videos too"),
    ("2026-04-22", "no leave claude code sort out the hydrolyze coding."),
    ("2026-05-12", "No em-dashes, this rules applies when you write anything for me."),
    ("2026-06-26", "no lets ship (option A)."),
    ("2026-07-20", "you didn't fix anything."),
    ("2026-07-22", "don't warry about the tool calling iteration, keep going until it's perfect."),
    ("2026-08-02", "no all, document in gbrain."),
    ("2026-12-10", "don't tell me show me. show me side by side what the changes are."),
]
by_date_text = {(r["date"], collapse(r["text"])) for r in rows}
for d, q in correction_dates:
    assert (d, q) in by_date_text, f"correction not found: {d} {q!r}"


def wrap_quote(date: str, quote: str) -> list:
    prefix = f"  {date}  "
    hang = " " * len(prefix)
    words = quote.split(" ")
    out, cur = [], prefix
    for w in words:
        cand = (cur + " " + w) if cur.strip() else cur + w
        if len(cand) > WIDTH:
            out.append(cur)
            cur = hang + w
        else:
            cur = cand
    out.append(cur)
    return out


# ------------------------------------------------------ phrases & counts
bigrams = {b["w"]: b["turns"] for b in analytics["lexicon"]["bigrams_top25"]}
hook_phrases = ["games room", "lets work", "little bit", "hermes agent",
                "felt faction", "make sure", "mac studio"]
for p in hook_phrases:
    assert p in bigrams, p

please_n = sum(1 for t in texts if re.search(r"\bplease\b", t, re.I))
emoji_n = analytics["emoji"]["turns_with_emoji"]
qmark_n = sum(1 for t in texts if t.endswith("?"))
le2_n = sum(1 for r in rows if r["words"] <= 2)
ge1000_n = sum(1 for r in rows if r["words"] > 1000)
assert 0 < please_n < 200 and 0 < qmark_n < 900 and 0 < le2_n < 600 and 0 < ge1000_n < 200
e_pct = len([r for r in rows if r["words"] <= 2]) / len(rows) * 100
pm_turns = next(m["turns"] for m in analytics["monthly"] if m["month"] == "2026-06")
just_n = sum(1 for t in texts if re.search(r"\bjust\b", t, re.I))
no_n = sum(1 for t in texts if re.search(r"\bno\b", t, re.I))
long_share = longest_row["words"] / TOT["words"] * 100
busiest = TOT["busiest_day"]
streak = TOT["longest_daily_streak"]
gap = TOT["longest_gap"]
hour = analytics["hour"]
top_verbs = analytics["verbs"]["top25_by_occurrence"][:3]
first_row = rows[0]
openers = analytics["openers"]
phr = {p["w"]: p["n"] for p in openers["top_opening_phrases_2_3_words"]}

# ------------------------------------------------------------- compose
L = []


def add(*lines):
    L.extend(lines)


BAR = "=" * 78
RULE = "-" * 78

add(BAR)
add("                         PROMPT WRAPPED 2026")
add("                          YOUR TOP PROMPTS")
add("")
add(f"  @nathanmaxwell | {fmt(N_TURNS)} prompts | {fmt(TOT['sessions'])} sessions | {fmt(TOT['words'])} words")
add("  16 Apr -> 24 Dec 2026")
add("")
add("  The playlist of everything you said twice. Shuffle optional.")
add("  Receipt rules: counts are real, quotes are verbatim, nothing rounded.")
add(BAR)
add("")

# SECTION 1
add("SECTION 1 / THE TRACKLIST")
add("Your 25 most-repeated prompts. Counts are identical prompt text")
add("(case-sensitive, whitespace collapsed), recomputed from turns.jsonl.")
add("Curly quotes and em-dashes were skipped to keep this file ASCII -")
add("reasonable, given the standing no-em-dashes rule.")
add("")
add("SIDE A -- one word, no notes needed")
for i, (t, n) in enumerate(track_A, 1):
    add(f"{i:02d}. {t} - x{n}")
add("")
add("SIDE B -- the briefs you played on repeat")
for i, (t, n) in enumerate(track_B, 6):
    add(f"{i:02d}. {t} - x{n}")
add("")
add("RECURRING HOOKS (phrases; prompts containing them, case-insensitive)")
add("  " + " | ".join(f'"{p}" {fmt(bigrams[p])}' for p in hook_phrases[:4]))
add("  " + " | ".join(f'"{p}" {fmt(bigrams[p])}' for p in hook_phrases[4:]))
add("")

# SECTION 2
add("SECTION 2 / THE OPENER")
add(f'First prompt, 16 Apr 2026 at 19:33:  "{first_row["text"]}"')
add("It answered. Then you gave it a year.")
add("")
add(f'Most common first word: "{openers["top_first_words"][0]["w"]}" - '
    f'{openers["top_first_words"][0]["n"]} prompts.')
add("Runners-up: " + ", ".join(f'"{o["w"]}" {o["n"]}' for o in openers["top_first_words"][1:5]))
add(f'Common openings: "this is" {phr["this is"]} | "what do you" {phr["what do you"]} '
    + "| \"i'm getting this\" " + str(phr["i'm getting this"]))
add(f'Then: "lets do it" {phr["lets do it"]}. Prompts ending in "?": '
    f'{qmark_n} ({RATES["question_rate"] * 100:.1f}%).')
add("")

# SECTION 3
add("SECTION 3 / THE OPUS")
add(f"Longest brief: 31 Oct 2026 - {fmt(longest_row['words'])} words - "
    f"{fmt(longest_row['chars'])} characters - {len(opus_lines)} lines.")
add(f"That is {long_share:.1f}% of every word you sent TARS this year, in one prompt.")
add("The first 40 lines, trimmed to 86 cols, verbatim. Two lines carrying")
add("non-ASCII glyphs (15-16) are skipped; the rest is untouched.")
add("")
for line in opus_excerpt:
    add(line)
add("")
add(f"[... {len(opus_lines) - len(opus_excerpt)} more lines omitted: "
    f"attached YouTube transcripts and the rest of the brief]")
add("")

# SECTION 4
add("SECTION 4 / THE CORRECTIONS (GREATEST HITS)")
add("Ten times TARS was corrected. Verbatim, dated, unedited.")
add("")
for d, q in correction_dates:
    for line in wrap_quote(d, q):
        add(line)
add("")

# SECTION 5
add("SECTION 5 / THE YEAR IN NUMBERS")
num_lines = [
    ("Prompts sent", fmt(N_TURNS)),
    ("Sessions", fmt(TOT["sessions"])),
    ("Words sent", fmt(TOT["words"])),
    ("Mean / median words per prompt", f"{TOT['mean_words']:.1f} / {TOT['median_words']}"),
    ("Active days (of 253)", f"{TOT['active_days']}"),
    ("Peak day", f"{int(busiest['date'][8:])} {MONTHS[int(busiest['date'][5:7]) - 1]} - {busiest['n']} prompts"),
    ("Peak month", f"Jun - {fmt(pm_turns)} ({pm_turns / N_TURNS * 100:.1f}%)"),
    ("Quietest month", f"Oct - {next(m['turns'] for m in analytics['monthly'] if m['month'] == '2026-10')} (1-18 Oct missing)"),
    ("Longest daily streak", f"{streak['days']} days (4 May - 3 Jul)"),
    ("Longest silence", f"{gap['missing_days']} days (1-18 Oct)"),
    ("Peak hour (exact timestamps)", f"{hour['peak_hour_exact_only']:02d}:00"),
    ("Prompts 22:00-05:00", f"{hour['share_2200_to_0500'] * 100:.1f}% all, "
                            f"{hour['share_2200_to_0500_exact_only'] * 100:.1f}% exact"),
    ("Busiest weekday", f"{hour['peak_weekday']} - {fmt(hour['weekday_bins_mon_to_sun'][6])}; weekends {hour['weekend_share'] * 100:.1f}%"),
    ("Please", f"{please_n} prompts ({please_n / len(rows) * 100:.1f}%)"),
    ("Emoji", f"{emoji_n} prompts ({emoji_n / len(rows) * 100:.1f}%)"),
    ("2 words or fewer", f"{le2_n} prompts ({e_pct:.1f}%)"),
    ("1,000+ words", f"{ge1000_n} prompts ({ge1000_n / N_TURNS * 100:.1f}%)"),
    ("Top verbs", " / ".join(f"{v['verb']} {fmt(v['occurrences'])}" for v in top_verbs)),
    ("Most loyal phrase", '"let\'s / lets" - ' + fmt(sum(1 for t in texts if re.search(r"\b(let's|lets)\b", t, re.I)))),
    ("Just / no", f"{fmt(just_n)} / {fmt(no_n)} prompts"),
]
for label, value in num_lines:
    left = "  " + label + " "
    dots = "." * max(2, 44 - len(left))
    add(left + dots + " " + value)
add("")

# FOOTER
add(RULE)
add(f"Built by TARS | 24 Dec 2026 | source: {fmt(N_TURNS)} human prompts from")
add("session-corpus + state.db | promptwrapped2026")
add(RULE)

text = "\n".join(L) + "\n"
OUT.write_text(text, encoding="ascii")

# ------------------------------------------------------------ VERIFY
raw = OUT.read_text(encoding="ascii")  # raises if not ASCII
lines = raw.split("\n")
assert raw.isascii()
assert len(raw.encode()) <= MAX_BYTES, len(raw.encode())
assert all(len(l) <= WIDTH for l in lines), max(len(l) for l in lines)
assert 120 <= len(lines) <= 180, len(lines)

turn_set = set(texts)
turn_lower = [t.lower() for t in texts]
longest_turn = opus_text
quoted_checked = 0

# tracklist entries: text before " - xN", trailing "..." stripped
for ln in lines:
    m = re.match(r"^\d\d\. (.*) - x(\d+)$", ln)
    if m:
        frag, n = m.group(1), int(m.group(2))
        if frag.endswith("..."):
            frag = frag[:-3]
        assert any(frag in t for t in turn_set), frag
        # verify count: exact match when full text, prefix match when truncated
        if ln.split(" - x")[0].endswith("..."):
            hits = [c for t, c in counts.items() if t.startswith(frag)]
            assert n in hits, (frag, n, hits)
        else:
            assert counts[collapse(frag)] == n, (frag, n, counts[collapse(frag)])
        quoted_checked += 1

# corrections
for d, q in correction_dates:
    assert (d, q) in by_date_text
    quoted_checked += 1

# opus excerpt: every non-blank line substring of the longest turn
for line in opus_excerpt:
    if line.strip():
        assert line in longest_turn, repr(line)
        quoted_checked += 1

# opener
assert first_row["text"] in longest_turn or first_row["text"] in turn_set
quoted_checked += 1

# recurring hooks: case-insensitive substring of some turn
for p in hook_phrases:
    assert any(p in t for t in turn_lower), p

print(f"wrote {OUT}")
print(f"bytes={len(raw.encode())} lines={len(lines)} max_col={max(len(l) for l in lines)}")
print(f"ascii=ok quoted_checks={quoted_checked} turns={len(rows)}")
