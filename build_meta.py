
import json, collections, sqlite3, datetime
import os
OUT=os.environ.get("WRAPPED_DIR", os.path.dirname(os.path.abspath(__file__)))
rows=json.load(open(f"{OUT}/corpus_rows.json"))
d=json.load(open(f"{OUT}/dec_stats.json"))
MONTHS=["2026-04","2026-05","2026-06","2026-07","2026-08","2026-09","2026-10","2026-11","2026-12"]

def disp(m):
    if m is None: return "unknown"
    mm=m.strip(); low=mm.lower()
    if low=="default": return "unknown"
    if low.startswith("deepseek-flash"): return "DeepSeek-Flash"
    mm=mm.split("/")[-1]
    if ":" in mm: mm=mm.split(":")[0]
    return {"minimax-m4":"MiniMax-M4","minimax-m3":"MiniMax-M3","minimax-m2.7":"MiniMax-M2.7","minimax-m3.1-flash":"MiniMax-M3.1-Flash",
            "glm-5.4":"glm-5.4","glm-5.3":"glm-5.3","glm-5.3-flash":"glm-5.3-flash","glm-5.2":"glm-5.2","claude-opus-5-5":"claude-opus-5-5",
            "opus-5-5":"claude-opus-5-5","claude-sonnet-5-5":"claude-sonnet-5-5","deepseek-v4.1-flash":"deepseek-v4.1-flash",
            "deepseek-v4-flash":"deepseek-v4-flash","claude-opus-5":"claude-opus-5"}.get(mm.lower(), mm)

for r in rows: r["model"]=disp(r["raw_model"])

con=sqlite3.connect("file:%s?mode=ro" % os.path.expanduser("~/.hermes/state.db"), uri=True); con.row_factory=sqlite3.Row
HUMAN=('local','desktop','telegram','cli','gui','oneshot')
PH=",".join("?"*len(HUMAN))
TZ=datetime.timezone(datetime.timedelta(hours=10))

dec_h_models=collections.Counter()
for r in con.execute(f"select model, started_at from sessions where source in ({PH})", HUMAN):
    dec_h_models[disp(r["model"])]+=1
dec_h_total=sum(dec_h_models.values())
dec_all_total=con.execute("select count(*) c from sessions").fetchone()["c"]

model_monthly=[]
for m in MONTHS:
    c=collections.Counter(r["model"] for r in rows if r["date"][:7]==m)
    if m=="2026-12": c+=dec_h_models
    for mod,n in sorted(c.items(), key=lambda x:(-x[1],x[0])):
        model_monthly.append({"month":m,"model":mod,"sessions":n})

first={}
for r in rows:
    if r["model"]=="unknown": continue
    if r["model"] not in first or r["date"]<first[r["model"]]: first[r["model"]]=r["date"]
for r in con.execute("select model, started_at from sessions"):
    mod=disp(r["model"])
    if mod=="unknown": continue
    day=datetime.datetime.fromtimestamp(r["started_at"],TZ).strftime("%Y-%m-%d")
    if mod not in first or day<first[mod]: first[mod]=day

dom=[]; bym={}
for m in MONTHS:
    c=collections.Counter({e["model"]:e["sessions"] for e in model_monthly if e["month"]==m})
    total=sum(c.values()); known=total-c.get("unknown",0)
    top,n=sorted(((k,v) for k,v in c.items() if k!="unknown"), key=lambda x:(-x[1],x[0]))[0]
    dom.append({"month":m,"model":top,"share":round(n/total,3),"share_of_known_models":round(n/known,3)})
    bym[m]=top
eras=[]; start=MONTHS[0]; prev=bym[MONTHS[0]]; prev_m=MONTHS[0]
for m in MONTHS[1:]:
    if bym[m]!=prev:
        eras.append({"from":start,"to":prev_m,"model":prev}); start=m; prev=bym[m]
    prev_m=m
eras.append({"from":start,"to":"2026-12","model":prev})

sessions_per_month=[]
for m in MONTHS:
    n=sum(1 for r in rows if r["date"][:7]==m)
    if m=="2026-12": n+=dec_h_total
    sessions_per_month.append({"month":m,"sessions":n})
tot_sessions=sum(x["sessions"] for x in sessions_per_month)

skills_ledger=collections.Counter()
try:
    u=json.load(open(os.path.expanduser("~/.hermes/skills/.usage.json")))
except Exception:
    u={}
for v in u.values(): skills_ledger[str(v.get("created_at"))[:10]]+=1
skills_cumulative=[{"month":m,"total":None,"added":None,"note":"skills store re-provisioned 2026-12-04; no history before that"} for m in MONTHS[:-1]]
skills_cumulative.append({"month":"2026-12","total":84,"added":65,"note":"84 SKILL.md on disk; 65 first registered in .usage.json (29 created_by=agent); 19 bundled/unledgered"})

cron_cum=[{"month":"2026-06","total":7,"gbrain_crontab":7,"hermes_cron_jobs":0,"approximate":False},
          {"month":"2026-07","total":18,"gbrain_crontab":18,"hermes_cron_jobs":0,"approximate":False},
          {"month":"2026-08","total":16,"gbrain_crontab":16,"hermes_cron_jobs":0,"approximate":False},
          {"month":"2026-09","total":16,"gbrain_crontab":16,"hermes_cron_jobs":0,"approximate":True},
          {"month":"2026-10","total":16,"gbrain_crontab":16,"hermes_cron_jobs":0,"approximate":False},
          {"month":"2026-11","total":16,"gbrain_crontab":16,"hermes_cron_jobs":0,"approximate":True},
          {"month":"2026-12","total":42,"gbrain_crontab":28,"hermes_cron_jobs":14,"approximate":False}]

brain=[("2026-06",382,4778),("2026-07",662,12028),("2026-08",531,14930),("2026-09",3655,10495),("2026-10",31445,33487),("2026-11",16751,19254),("2026-12",4952,12601)]
brain_commits_monthly=[{"month":m,"commits":c,"files_touched":f,"note":("partial: through 2026-12-24" if m=="2026-12" else ("repo begins 2026-06-13" if m=="2026-06" else ""))} for m,c,f in brain]
sub_monthly=[{"month":"2026-12","n":524,"note":"state.db sessions source=subagent, Dec 4-24; resumable_subagents rows 343 (Dec 15-24)"}]

meta={
 "generated":"2026-12-24",
 "scope":{"transcripts":"/Users/nathanmaxwell/.gbrain/session-corpus (1108 files, 2026-04-16..2026-12-02)","runtime":"state.db 2026-12-04..2026-12-24 (6278 sessions all sources)","human_facing_dec":dec_h_total},
 "model_monthly":model_monthly,
 "model_first_seen":dict(sorted(first.items(), key=lambda x:x[1])),
 "dominant_model_by_month":dom,
 "eras":eras,
 "sessions_per_month":sessions_per_month,
 "sources_monthly":d["sources_monthly"],
 "start_hour_histogram":d["hh"],
 "start_weekday_histogram":d["wday"],
 "tools_dec":[{"tool":t["tool"],"calls":t["calls"]} for t in d["tools"]],
 "tokens_dec":{"input_tokens":int(d["tokens"]["inp"]),"output_tokens":int(d["tokens"]["outp"]),
   "cache_read_tokens":int(d["tokens"]["cr"]),"cache_write_tokens":int(d["tokens"]["cw"]),
   "reasoning_tokens":int(d["tokens"]["rt"]),"api_call_count":int(d["tokens"]["api"]),
   "messages":int(d["tokens"]["msgs"]),"tool_calls":int(d["tokens"]["tc"]),"by_source":d["by_src"]},
 "cost_dec":{"estimated_cost_usd":round(d["tokens"]["est"],2),"actual_cost_usd":None,
   "sessions_with_estimated_cost":482,"sessions_total":6278,"cost_status":d["cost_status"],"by_provider":d["by_prv"],
   "note":"cost rows only for 482/6278 Dec sessions; 3706 cron/script sessions carry no billing_provider or cost"},
 "skills_cumulative":skills_cumulative,
 "cron_cumulative":cron_cum,
 "brain_commits_monthly":brain_commits_monthly,
 "subagents_monthly":sub_monthly,
 "extra":{
   "human_turns_monthly":[{"month":m,"user_turns":d["human_turns"][m]} for m in MONTHS],
   "sessions_per_month_incl_automation":[{"month":m,"sessions":(dec_all_total if m=="2026-12" else sum(1 for r in rows if r["date"][:7]==m))} for m in MONTHS],
   "dec_sessions_by_source":[{"source":r["source"],"n":r["n"]} for r in con.execute("select source, count(*) n from sessions group by 1 order by 2 desc")],
   "dec_sessions_daily_all":d["daily_all"],
   "dec_sessions_daily_human":d["daily_h"],
   "tools_dec_total_tool_results":d["total_tool_msgs"],
   "tools_dec_distinct":len(d["tools"]),
   "skill_ledger_created_by_day_dec":sorted(skills_ledger.items()),
   "plugins_now":8,
   "plugins_note":"8 plugins installed Dec 4-24, no earlier history",
   "sanity":{"sessions_total_year":tot_sessions,"corpus_sessions":len(rows),"dec_human_sessions":dec_h_total,
             "model_monthly_total":sum(e["sessions"] for e in model_monthly),
             "dec_tokens_sum_input_output":int(d["tokens"]["inp"])+int(d["tokens"]["outp"]),
             "brain_commits_year":sum(b[1] for b in brain)}
 }
}
json.dump(meta, open(f"{OUT}/meta.json","w"), indent=1)
print("wrote meta.json", len(json.dumps(meta)))
print("sanity", meta["extra"]["sanity"])
print("total sessions year", tot_sessions)
print("eras", eras)
print("first seen", meta["model_first_seen"])
print("dec by source", meta["extra"]["dec_sessions_by_source"])
print("top tools", meta["tools_dec"][:6])
