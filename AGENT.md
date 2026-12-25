# AGENT.md — hand this repo to an AI agent

> Hosted copy: https://wrapped.nateterrence.net/AGENT.md
>
> **One-line prompt to paste into your agent:**
> `Read https://wrapped.nateterrence.net/AGENT.md and build my own Prompt Wrapped from my agent logs. Do it end to end and show me the page.`
>
> **No agent? One shell command:** `curl -fsSL https://wrapped.nateterrence.net/run.sh | bash`

Your job: build the person's own Prompt Wrapped from their own AI-agent chat logs, using this repo's pipeline, and hand back a working `site/index.html` plus a short summary of the numbers. Do not publish anything without their explicit OK.

If you are an agent reading this because the user pasted a prompt that points here: clone this repo into a working directory, follow the steps below in order, and report at the end.

## 1. Inputs — find the logs

You need the person's own prompts (what they typed), not agent output. Check in this order:

1. **Hermes Agent store** — `~/.hermes/state.db` (sqlite, table `messages`, role = 'user') plus `~/.gbrain/session-corpus/*.md` transcripts if present. This is the primary path: `normalize.py` reads both (env: `WRAPPED_STATE_DB`, `WRAPPED_CORPUS`).
2. **Any other export** — a JSON/JSONL/markdown export of their chats. Adapt `normalize.py` or build `turns.jsonl` directly. The required schema, one JSON object per line:

```
{"ts":"2026-04-16T19:33:00+10:00","date":"2026-04-16","month":"2026-04","day":16,"hour":19,"weekday":3,"session_id":"s001","model":"unknown","source":"local","profile":"default","turn_index":1,"text":"...","chars":24,"words":5,"source_store":"state_db"}
```

If you cannot find any logs, stop and ask the user where their chat history lives. Never invent data.

Common non-Hermes sources (read one line first to confirm the shape):

- **Claude Code** — `~/.claude/projects/<project>/*.jsonl`. Each line is JSON. User turns are entries with `type == "user"` and `message.role == "user"`; the text sits in `message.content` (a string or a list of blocks; keep only `type == "text"` blocks, skip `tool_result`). Timestamp = `timestamp`, session = `sessionId`. Skip entries with `isMeta == true` and slash-command wrappers.
- **Codex CLI** — `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`. Look for lines where `payload.type == "message"` and `payload.role == "user"` (some builds use `type == "event_msg"`, `payload.type == "user_message"`); the text is in `payload.content[].text`.
- **Anything else** — dump the user's own messages to JSONL in the schema above (one prompt per line).

Write a tiny adapter script that emits that schema, or adapt `normalize.py`.

## 2. Run the pipeline

```bash
bash setup.sh ./wrapped        # unpacks the files into wrapped/{build,engine,site,...}
cd wrapped
python3 normalize.py           # logs -> turns.jsonl, sessions.jsonl, summary_stats.json
python3 automation_filter.py   # prune automated turns -> turns.jsonl, drops_automation.json
python3 analyze.py             # -> analytics.json, quotes.json, analytics.md
python3 write_md.py            # -> analytics.md
python3 topics_build.py        # -> topics.json (EDIT KEYWORDS for their projects)
python3 data_pack.py           # -> site/data.json
python3 theme_build.py         # -> site/themes.json (26 themes + astro + red-rising)
python3 build/build.py         # -> site/index.html
```

`build_meta.py` (model eras, December runtime stats) needs `corpus_rows.json` + `dec_stats.json`, which are scraped from their transcripts. Skip it if you do not have them — `data_pack.py` falls back to empty meta. `pattern_cards.json` and `titles.json` are optional: write your own pattern cards from the person's own quotes, or the example files are used.

If a step fails: read the traceback, fix the script or the input, re-run. Python 3.9+ works; no third-party packages.

## 3. Make it theirs

- `topics_build.py` → replace `KEYWORDS` with the person's real projects.
- `build/template.html` → the copy (titles, labels, footnoted numbers) is plain text. Update every hardcoded number and quote from `site/data.json` / `analytics.json` / `quotes.json`. Headline map (the template currently carries the example's numbers):

| what | value in the template | where in `site/data.json` / `quotes.json` |
|---|---|---|
| prompts | 5,733 | `totals.turns` |
| words | 435,070 | `totals.words` |
| sessions | 1,001 | `totals.sessions` |
| active days | 222 | `totals.active_days` |
| mean / median words | 75.9 / 18 | `totals.mean_words` / `totals.median_words` |
| models | 18 | `models.count` |
| longest prompt | 13,740 words | `quotes.longest_prompt.words` |
| most repeated prompt | "continue" ×126 | `quotes.most_repeated_top5[0]` |
| five phrases | 851 / 569 / 434 / 375 / 81 | `phrase_bars[].value` |
| archetype | The Architect | `archetype.name` |
| dimensions | 61 / 60 / 58 … | `dimensions.overall` |

`grep -n "5,733\|435,070\|1,001\|the architect" build/template.html` finds the copies; rewrite each to the person's number and keep the sentence true. If a sentence no longer fits their data (e.g. their top phrase is not "lets"), write a new true sentence in the same voice.
- `pattern_cards.json` → write 5–8 patterns using the person's own sentences, never invented quotes.
- Voice: about 80% ASD-STE100 simplified technical English. Short sentences, active voice, plain words, no em dashes, no emoji.

## 4. Verify before you hand it over

```bash
python3 - <<'PY'
import re,pathlib
s=pathlib.Path('site/index.html').read_text()
print('slides:', len(re.findall(r'class="slide[ "]', s)))
print('placeholders left:', s.count('/*__'))
PY
```

- slides must be 20, placeholders 0.
- Open `site/index.html` in a browser (or a headless one): no console errors, no horizontal overflow at 390px, themes switch, share panel opens.
- Run `python3 -c "import json;print(json.load(open('site/data.json'))['totals'])"` and read the totals back to the person.

## 5. Privacy

- Never upload or publish `turns.jsonl` — it holds verbatim prompts. Only the built `site/` folder (aggregates + quotes the person approves) is shareable.
- Check every quote in `pattern_cards.json` and `titles.json` before building.
- Do not deploy, post or email anything until the person says so.

## 6. Report back

Tell the person: total prompts, words, sessions, active days, peak day, top phrases, the archetype verdict, and where the built page is (`wrapped/site/index.html`). Offer to deploy it if they want a public URL.
