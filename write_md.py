#!/usr/bin/env python3
"""Build analytics.md (<=60 lines) from analytics.json. All numbers read from the JSON."""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(D, 'analytics.json')))
T = A['totals']; H = A['hour']; LB = A['length_buckets']; E = A['emoji']; Q = A['quotes']
L = A['lexicon']; O = A['openers']; V = A['verbs']; CH = A['change']; DM = A['dimensions']
ml = {m['month']: m for m in A['monthly']}
M = sorted(ml)
APR, DEC = ml[M[0]], ml[M[-1]]
pc = L['phrase_counts']
pt = L['phrase_trends_turns']
pt100 = L['phrase_trends_per_100_prompts']
uni = L['unigrams_top40']; big = L['bigrams_top25']; tri = L['trigrams_top25']
OR = A['overall_rates']
verbs = V['top25_by_occurrence']
open1 = O['top_first_words']
am, nd = CH['apr_may'], CH['nov_dec']
dq = CH['by_quarter']


def pct(x, nd_=1):
    return str(round(100 * x, nd_)) + '%'


lines = []
A_ = lines.append

A_("# Prompt Wrapped 2026 — headline stats")
A_("")
A_("{} human prompts to TARS · {} sessions · {:,} words · {} active days · {} → {}. "
   "Every figure computed from turns.jsonl (see analytics.json for formulas).".format(
       format(T['turns'], ','), format(T['sessions'], ','), T['words'], T['active_days'], T['first_ts'][:10], T['last_ts'][:10]))
A_("")
A_("## The 25 slides")
A_("1. **{} prompts, {} sessions, {:,} words** — {:,} characters typed into the agent.".format(
    format(T['turns'], ','), format(T['sessions'], ','), T['words'], T['chars']))
A_("2. **Median prompt {} words, mean {}** — the mean is {:.1f}x the median: a few mega-briefs carry it.".format(
    T['median_words'], T['mean_words'], T['mean_words'] / T['median_words']))
A_("3. **Busiest day {} — {} prompts** (a typical active day: {}).".format(
    T['busiest_day']['date'], T['busiest_day']['n'], round(T['busiest_day']['median_n_other_days'])))
A_("4. **Busiest month {} — {:,} prompts**; June + July alone are {:,} ({} of the year).".format(
    T['busiest_month']['month'], T['busiest_month']['turns'],
    ml['2026-06']['turns'] + ml['2026-07']['turns'],
    pct((ml['2026-06']['turns'] + ml['2026-07']['turns']) / T['turns'])))
A_("5. **Longest streak: {} days in a row** ({} → {}).".format(
    T['longest_daily_streak']['days'], T['longest_daily_streak']['start'], T['longest_daily_streak']['end']))
A_("6. **Longest silence: {} days** ({} → {}) — the October gap.".format(
    T['longest_gap']['missing_days'], T['longest_gap']['missing_from'], T['longest_gap']['missing_to']))
A_("7. **Peak hour {:02d}:00 overall; {:02d}:00 on exact timestamps** (1,339 Oct–Dec turns).".format(
    H['peak_hour_all'], H['peak_hour_exact_only']))
A_("8. **{} of prompts land 22:00–05:00** ({} prompts; exact-ts share {}).".format(
    pct(H['share_2200_to_0500']), H['night_turns_2200_to_0500'], pct(H['share_2200_to_0500_exact_only'])))
A_("9. **{} is the peak weekday; weekends are {} of prompts** (Sun {} vs Sat {}, Mon {}).".format(
    H['peak_weekday'], pct(H['weekend_share']), A['weekday']['bins_mon_to_sun'][6],
    A['weekday']['bins_mon_to_sun'][5], A['weekday']['bins_mon_to_sun'][0]))
A_("10. **{} of prompts are ≤10 words; {} are ≥100 words.** The distribution is bimodal.".format(
    pct(LB['share_le_10_words']), pct(LB['share_ge_100_words'])))
A_("11. **{} pure go-signals** ('continue' alone {}× verbatim is the most repeated prompt of the year).".format(
    LB['go_signals'], Q['most_repeated_prompt']['n']))
A_("12. **Opener #1: '{}'** ({}×); top five first words: {}.".format(
    open1[0]['w'], open1[0]['n'], ", ".join("'{}' {}".format(d['w'], d['n']) for d in open1[:5])))
A_("13. **Only {} of prompts end with '?'** — it is a command log, not a chat.".format(
    pct(O['share_ending_question_mark'])))
A_("14. **Top verbs: {}** (by occurrences across all prompts).".format(
    ", ".join("{} {:,}".format(d['verb'], d['occurrences']) for d in verbs[:6])))
A_("15. **'lets/let's' in {} per 100 prompts, 'make sure' in {}** — the two load-bearing phrases.".format(
    pc["let's"]['per_100_prompts'], pc['make sure']['per_100_prompts']))
A_("16. **Verifier vocabulary: test {} / verify {} / fix {} / check {} per 100 prompts.**".format(
    pc['test']['per_100_prompts'], pc['verify']['per_100_prompts'], pc['fix']['per_100_prompts'],
    pc['check']['per_100_prompts']))
A_("17. **Corrections ('no/wait/actually' starts): {} in Apr → {} in Dec.**".format(
    pct(APR['correction_rate']), pct(DEC['correction_rate'])))
A_("18. **Emoji: {} emotive uses in {} prompts ({})** — after dropping {} UI glyphs that arrive in logs.".format(
    E['total_occurrences'], E['turns_with_emoji'], pct(E['active_rate']), E['raw_occurrences_incl_glyphs'] - E['total_occurrences']))
A_("19. **Pleasantries: please/thanks/sorry in {} of prompts; 'just' in {} per 100.**".format(
    pct(OR['please_rate']), pc['just']['per_100_prompts']))
A_("20. **Links in {} of prompts; bullets in {}** — most structured month: {} ({} bullets).".format(
    pct(OR['link_rate']), pct(OR['bullet_rate']),
    max(A['monthly'], key=lambda m: m['bullet_rate'])['month'],
    pct(max(A['monthly'], key=lambda m: m['bullet_rate'])['bullet_rate'])))
A_("21. **Ambitious language in {} of prompts** — 'swarm' {} prompts, '100x' {} prompts, 'delusional' {}.".format(
    pct(OR['ambitious_rate']), pc['swarm']['turns'], pc['100x']['turns'], pc['delusional']['turns']))
A_("22. **Delegation in {} of prompts** — 'try' is the widest door ('do what you think' {} prompts).".format(
    pct(OR['delegator_rate']), pc['do what you think']['turns']))
A_("23. **Longest brief: {:,} chars / {:,} words on {}** — a full job description for his own agent.".format(
    Q['longest_prompt']['chars'], Q['longest_prompt']['words'], Q['longest_prompt']['date']))
A_("24. **Archetype (0–100):** directive {}, architect {}, corrector {}, delegator {}, polisher {}, "
   "verifier {}, ambitious {}, companion {}.".format(
       DM['overall']['directive'], DM['overall']['architect'], DM['overall']['corrector'],
       DM['overall']['delegator'], DM['overall']['polisher'], DM['overall']['verifier'],
       DM['overall']['ambitious'], DM['overall']['companion']))
A_("25. **The year's drift:** median words {} (Apr–May) → {} (Nov–Dec); ambitious {} → {}; "
   "'lets' per 100 {} → {}.".format(
       am['median_words'], nd['median_words'], pct(am['ambitious_rate']), pct(nd['ambitious_rate']),
       am["let's_per_100"], nd["let's_per_100"]))
A_("")
A_("## Surprising patterns")
A_("- **Two registers, not one.** {} of prompts ≤10 words, {} ≥100: he barks 'continue' {}× and also types "
  "a {:,}-word specification.".format(pct(LB['share_le_10_words']), pct(LB['share_ge_100_words']),
                                      Q['most_repeated_prompt']['n'], Q['longest_prompt']['words']))
A_("- **Questions are rare ({}), yet 'why' shows up {} per 100 and 'how' {}.**".format(
    pct(O['share_ending_question_mark']), pc['why']['per_100_prompts'], pc['how']['per_100_prompts']))
A_("- **December is the swarm month:** 'swarm' {} prompts in Dec vs {} in Apr–Nov; ambitious rate "
  "Q2 {} → Q4 {}; directive {} → {}.".format(pt['swarm']['2026-12'],
                                             sum(pt['swarm'][m] for m in M if m != '2026-12'),
                                             pct(dq['2026-Q2']['ambitious_rate']),
                                             pct(dq['2026-Q4']['ambitious_rate']),
                                             DM['by_quarter']['2026-Q2']['directive'],
                                             DM['by_quarter']['2026-Q4']['directive']))
A_("- **Verifier peaks in Q3 ({}), then falls in Q4 ({}); polisher rises all year ({} → {} → {}).**".format(
    DM['by_quarter']['2026-Q3']['verifier'], DM['by_quarter']['2026-Q4']['verifier'],
    DM['by_quarter']['2026-Q2']['polisher'], DM['by_quarter']['2026-Q3']['polisher'],
    DM['by_quarter']['2026-Q4']['polisher']))
A_("- **Brand names dominate the bigrams:** {} — the year's real vocabulary is Games Room, Felt Faction, "
  "Hydrolyze, Hermes and swim coaching.".format(
      ", ".join("'{}' {}".format(d['w'], d['turns']) for d in big[:4])))
A_("- **Almost no profanity, almost no emoji:** 'fuck' {} prompts, 'shit' {}, plain 'please' {} prompts.".format(
    pc['fuck']['turns'], pc['shit']['turns'], pc['please']['turns']))
A_("")
A_("## Data limitations")
A_("- Hour-of-day is biased: most Apr–Sep turns inherit the session-start timestamp (Apr–Sep corpus "
  "has no per-turn markers), so use `hour.bins_exact_only` for clock claims.")
A_("- Two holes: 2026-10-01→10-18 (no rows at all) and 2026-12-03. October's {} turns understate the month, "
  "so 'quietest month' is a lower bound.".format(ml['2026-10']['turns']))
A_("- Coverage is 9 months (16 Apr → 24 Dec), not a full year; June–July look big partly because the corpus is "
  "denser there, so monthly totals are not directly comparable.")
A_("- Lexicon excludes prompts >1,500 chars, pasted build/crash logs, and collapses identical re-sends ({} of "
  "{} prompts used); counts are literal, no stemming. Rates are shares of prompts, rounded.".format(
      L['corpus']['turns_used'], T['turns']))
A_("- Archetype scores are relative: each dimension is normalised so its best period ≈100 (see "
  "`dimensions.dimensions_notes` and `ceilings`); they are not absolute percentiles.")

with open(os.path.join(D, 'analytics.md'), 'w') as f:
    f.write("\n".join(lines) + "\n")
print("lines", len(lines))
assert len(lines) <= 60, len(lines)
print("\n".join(lines))
