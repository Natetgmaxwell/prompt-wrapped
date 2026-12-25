# Prompt Wrapped 2026

A year-in-review deck for the prompts you send an AI agent. Spotify Wrapped for your own logs.

Live example: https://wrapped.nateterrence.net/ (mine: 5,733 prompts, 435,070 words, 1,001 sessions, 18 models, one brain).

It reads an agent's own session logs, counts what you actually typed, prunes the automation (cron runs, job dispatches, replay turns), and builds one self-contained HTML page with 20 animated slides, a switcher for 26 themes (Omarchy palettes + two custom ones), share-card PNG export and a copy-the-numbers block.

Built for Hermes Agent + gbrain. The pipeline and deck are in this gist in full.

## What you need

- Python 3.10+ (stdlib only).
- Your Hermes store: `~/.hermes/state.db` (sqlite) and, optionally, gbrain's `~/.gbrain/session-corpus/*.md` transcripts.
- A browser for QA screenshots (optional).
- No API keys.

**Giving this to an AI agent?** Point it at [`AGENT.md`](AGENT.md) — it has the full runbook, the input schema and the verification checks.

## Quick start

```bash
gh gist clone <this-gist-url> prompt-wrapped-src
cd prompt-wrapped-src && bash setup.sh ./wrapped && cd wrapped

python3 normalize.py          # -> turns.jsonl, sessions.jsonl, summary_stats.json
python3 automation_filter.py  # -> pruned turns.jsonl + drops_automation.json
python3 analyze.py            # -> analytics.json, quotes.json
python3 write_md.py           # -> analytics.md (headline stats)
python3 topics_build.py       # -> topics.json (edit KEYWORDS for your projects)
python3 build_meta.py         # -> meta.json (models, tokens, Dec runtime) [needs corpus_rows.json/dec_stats.json, see below]
python3 data_pack.py          # -> site/data.json
python3 theme_build.py        # -> site/themes.json (Omarchy palettes + astro + red-rising)
python3 build.py              # -> site/index.html
```

`build_meta.py` expects `corpus_rows.json` and `dec_stats.json` next to it (session metadata scraped from the transcripts / state.db — see the script's header; write a small scraper or skip that step and supply a minimal `meta.json` like `{"eras":[{"from":"2026-04","to":"2026-06","model":"Model A"}],"model_first_seen":{"Model A":"2026-04-16"},"tools_dec":[],"tokens_dec":{},"cost_dec":{},"brain_commits_monthly":[]}`).

Files `pattern_cards.json` / `titles.json` are optional. If missing, `data_pack.py` falls back to `pattern_cards.example.json` / `titles.example.json`. Write your own pattern cards from your own session history.

Open `site/index.html` in a browser. No server needed.

## Run it on your own logs

1. **`normalize.py`** reads `~/.gbrain/session-corpus/*.md` (transcripts) and `~/.hermes/state.db` (user turns), drops injected/system rows, emits one JSON object per human prompt:
   `{ts, date, month, day, hour, weekday, session_id, model, source, profile, turn_index, text, chars, words, source_store}`.
   Set `WRAPPED_CORPUS` / `WRAPPED_STATE_DB` to override paths.
2. **`automation_filter.py`** removes what is not yours: scripted `oneshot`/`tool` test prompts, scheduled/cron/backfill prompts, job-dispatch sessions (markdown task briefs, `work kanban task`, `Extract wisdom from: ...`), and replay turns (the same message re-imported when a session rolls over). It keeps your own words when an automated Talvan seat dispatch quotes them. Edit the `AUTO` / `JOB` patterns for your own tools. Output: `turns.jsonl`, `sessions.jsonl`, `drops_automation.json`.
3. **`analyze.py`** computes totals, monthly/daily counts, hour/weekday rhythm, length histogram, lexicon, top phrases, verbs, emoji, corrections, the Apr->Dec drift and eight archetype dimensions (architect, verifier, corrector, delegator, polisher, directive, companion, ambitious). Output: `analytics.json`, `analytics.md`, `quotes.json`.
4. **`topics_build.py`** maps prompts to your projects monthly. Edit `KEYWORDS`.
5. **`data_pack.py`** packs everything into `site/data.json` for the page.
6. **`theme_build.py`** turns Omarchy `colors.toml` palettes (24 bundled in `themes_source.json`) into CSS-variable themes and writes `site/themes.json`. Two custom themes live at the top: `astro` (matches my X profile) and `red-rising`.
7. **`build.py`** inlines `build/template.html` + `engine/engine.js` + `data.json` + `themes.json` -> `site/index.html`.

## Editing the deck for your numbers

The charts read `site/data.json`. The **copy** (big numbers, labels, footnotes) is plain text in `build/template.html`. After you run the pipeline, update those strings from `analytics.json` (grep for the numbers you saw). Copy voice used: about 80% ASD-STE100 simplified technical English — short sentences, active voice, plain words, dry telemetry tone.

Slides: cold open, total, year heatmap, monthly shape, clock dial, two registers (length), five phrases, word cloud, how you speak, verbs, the drift, dimension tracks, project stack, model timeline, the machine, 7 pattern cards, archetype verdict, the last prompt.

Interactive bits: scroll or arrow keys; progress rail; theme button in every header or `T`; share-card export (9:16 PNG) on four slides; copy-the-numbers; `?theme=tokyo-night` deep links; `prefers-reduced-motion` supported.

## Theming

`site/themes.json`: each theme is `{id, name, credit, mode, colors:{ink,ink2,ink3,bone,bone2,dim,acid,signal,olive,cMm27,cMm3,cGlm,cDs,cClaude,cUnknown,cOther}}`.
The page turns each into CSS custom properties on `html[data-theme="..."]`, persists your pick in `localStorage`, and exposes `window.__applyTheme(id)`. Add a theme by adding an entry to `site/themes.json` (or a `colors.toml` under `themes_src/omarchy/<id>/` and re-running `theme_build.py`).

Omarchy palettes: https://github.com/basecamp/omarchy/tree/master/themes (each `colors.toml`).

## Privacy check before you publish

- `turns.jsonl` holds verbatim prompts. Do not publish it. Publish only the built page (aggregates + a few short quotes you are happy with).
- `pattern_cards.json` quotes verbatim lines; check each one.
- `og.png` is the social card (1200x630). Put it next to `index.html`.
- Host: any static host (Cloudflare Workers static assets here: `wrangler.jsonc` with `assets.directory`).

## Files

| file | role |
|---|---|
| normalize.py | raw logs -> turns.jsonl, sessions.jsonl |
| clean.py | text cleaning helpers used by normalize |
| automation_filter.py | drop automated sessions, job dispatches, replay turns |
| analyze.py | all the statistics |
| write_md.py | analytics.md summary |
| topics_build.py | project mix per month |
| build_meta.py | model journey, December runtime stats |
| data_pack.py | site/data.json |
| theme_build.py | site/themes.json from Omarchy palettes |
| build.py | assemble site/index.html |
| template.html | the deck (copy, CSS, slide markup) |
| engine.js | deck navigation + chart components + canvas share card |
| themes_source.json | 24 Omarchy palettes |
| pattern_cards.example.json, titles.example.json | sample inputs |
| top_prompts_build.py | optional "Your Top Prompts 2026" txt playlist |

The build is the exact source of https://wrapped.nateterrence.net/. Built with Hermes Agent + gbrain and a swarm of subagents. Numbers are real; caveats are footnoted on the slides. MIT-style: use it, fork it, change it.

## Share kit

The deck has a Share button in every header (or press `S`). It opens a panel where anyone can edit the post text and send it to their own X composer, or download the stat cards (`x/x-*.png`, or `x/share-kit.zip` for all of them) and copy one to the clipboard to paste into the post. Drop your own cards in `site/x/` and list them in the `CARDS` array of the share script in `template.html`.
