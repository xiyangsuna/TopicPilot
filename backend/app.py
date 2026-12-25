"""TopicPilot MVP — 选题情报工作台. Borrowed: FastAPI(MIT), feedparser(BSD), httpx(BSD)."""
import hashlib, json, os, re, sqlite3, time, uuid
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
import feedparser, httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse

ROOT = Path(__file__).resolve().parent.parent
DB = os.environ.get("TOPICPILOT_DB", str(ROOT / "data.db"))
BUDGET_PER_RUN, BUDGET_14D = 30, 300
app = FastAPI(title="TopicPilot")

@contextmanager
def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    try: yield c; c.commit()
    finally: c.close()

def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS sm_sources(id TEXT PRIMARY KEY,name TEXT,url TEXT UNIQUE,category TEXT,channel TEXT,health REAL DEFAULT 1,enabled INT DEFAULT 1,last_fetch TEXT);
        CREATE TABLE IF NOT EXISTS sm_evidence(id TEXT PRIMARY KEY,source_id TEXT,canonical_url TEXT,title TEXT,summary TEXT,content_hash TEXT,fetched_at TEXT,UNIQUE(source_id,canonical_url,content_hash));
        CREATE TABLE IF NOT EXISTS sm_topics(id TEXT PRIMARY KEY,title TEXT,angle TEXT,why_now TEXT,evidence_ids TEXT,score TEXT,risk TEXT,status TEXT DEFAULT 'candidate',created_at TEXT);
        CREATE TABLE IF NOT EXISTS sm_drafts(id TEXT PRIMARY KEY,topic_id TEXT,outline TEXT,script TEXT,titles TEXT,critic TEXT,status TEXT DEFAULT 'draft',created_at TEXT);
        CREATE TABLE IF NOT EXISTS sm_publications(id TEXT PRIMARY KEY,draft_id TEXT,platform TEXT,url TEXT,published_at TEXT);
        CREATE TABLE IF NOT EXISTS sm_metrics(id TEXT PRIMARY KEY,publication_id TEXT,captured_at TEXT,views INT,likes INT,collects INT,comments INT,followers_delta INT);
        CREATE TABLE IF NOT EXISTS sm_runs(id TEXT PRIMARY KEY,trigger TEXT,budget INT,actual REAL,status TEXT,created_at TEXT,detail TEXT);
        """)
        p = ROOT / "docs/source-list-v1.json"
        if p.exists():
            data=json.loads(p.read_text())
            for s in (data["sources"] if isinstance(data,dict) else data):
                c.execute("INSERT OR IGNORE INTO sm_sources(id,name,url,category,channel) VALUES(?,?,?,?,?)",
                          (uuid.uuid4().hex[:12], s["name"], s["url"], s.get("category",""), s.get("channel","L1")))
init()

def canon(u):
    p = urlparse(u); q = [(k,v) for k,v in parse_qsl(p.query) if not k.startswith("utm_")]
    return urlunparse(p._replace(query=urlencode(q), fragment="")).rstrip("/")

def score(title, summary, age_h=24):
    t = (title+" "+summary).lower()
    fit = min(1, .3 + .15*sum(k in t for k in ["ai","agent","工具","效率","免费","开源","模型","自动化","省"]))
    heat = max(.1, 1 - age_h/168); novelty = .7
    risk = .8 if any(k in t for k in ["赚钱","收益","暴富","政治"]) else .1
    total = round(.30*heat+.30*fit+.20*novelty+.20*.8-.2*risk,3)
    return {"heat":round(heat,2),"fit":round(fit,2),"novelty":novelty,"feasibility":.8,"risk":risk,"total":total}

@app.post("/api/v1/runs")
async def run(req: Request):
    body = await req.json() if await req.body() else {}
    limit = int(body.get("source_limit", 30))
    rid = uuid.uuid4().hex[:12]; fetched = new = 0; errors=[]
    with db() as c:
        spent = c.execute("SELECT COALESCE(SUM(actual),0) s FROM sm_runs WHERE created_at>datetime('now','-14 days')").fetchone()["s"]
        if spent >= BUDGET_14D: raise HTTPException(429, "14天预算300已用完")
        sources = c.execute("SELECT * FROM sm_sources WHERE enabled=1 LIMIT ?", (limit,)).fetchall()
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, trust_env=False, proxy=os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY"), verify="/etc/ssl/certs/ca-certificates.crt", headers={"User-Agent":"TopicPilot/0.1 (+rss reader)"}) as cl:
        for s in sources:
            try:
                r = await cl.get(s["url"]); r.raise_for_status()
                feed = feedparser.parse(r.content); fetched += 1
                with db() as c:
                    for e in feed.entries[:20]:
                        url = canon(e.get("link","")); title = e.get("title","").strip()
                        summ = re.sub("<[^>]+>","", e.get("summary",""))[:500]
                        if not url or not title: continue
                        h = hashlib.sha256((title+summ).encode()).hexdigest()
                        cur = c.execute("INSERT OR IGNORE INTO sm_evidence VALUES(?,?,?,?,?,?,datetime('now'))",
                            (uuid.uuid4().hex[:12], s["id"], url, title, summ, h))
                        new += cur.rowcount
                    c.execute("UPDATE sm_sources SET health=1,last_fetch=datetime('now') WHERE id=?", (s["id"],))
            except Exception as ex:
                errors.append({"source":s["name"],"error":str(ex)[:120]})
                with db() as c: c.execute("UPDATE sm_sources SET health=max(0,health-0.2) WHERE id=?", (s["id"],))
    # dedupe by title similarity (exact normalized) + build top10 topics from freshest evidence
    with db() as c:
        rows = c.execute("SELECT * FROM sm_evidence ORDER BY fetched_at DESC LIMIT 200").fetchall()
        seen=set(); cards=[]
        for r in rows:
            key = re.sub(r"\W+","", r["title"].lower())[:60]
            if key in seen: continue
            seen.add(key); sc = score(r["title"], r["summary"])
            cards.append((sc["total"], r, sc))
        cards.sort(key=lambda x:-x[0])
        c.execute("DELETE FROM sm_topics WHERE status='candidate'")
        for _, r, sc in cards[:10]:
            c.execute("INSERT INTO sm_topics VALUES(?,?,?,?,?,?,?,?,datetime('now'))",
                (uuid.uuid4().hex[:12], r["title"], "AI工具实测/效率省钱角度：真用过再讲，附证据链接",
                 "多源近期更新，适合小红书图文实测", json.dumps([r["id"]]), json.dumps(sc),
                 "引用标来源；不做收益承诺" if sc["risk"]<.5 else "高风险：收益/敏感词，Critic打回", "candidate"))
        actual = round(min(BUDGET_PER_RUN, fetched*0.1),2)
        status = "verified" if fetched else "partial"
        c.execute("INSERT INTO sm_runs VALUES(?,?,?,?,?,datetime('now'),?)",
                  (rid, body.get("trigger","manual"), BUDGET_PER_RUN, actual, status, json.dumps({"errors":errors[:10]})))
    return {"run_id":rid,"status":status,"sources_fetched":fetched,"new_evidence":new,"topics":min(10,len(cards)),"actual_credits":actual,"errors":errors[:10]}

@app.get("/api/v1/topics")
def topics():
    with db() as c:
        out=[]
        for r in c.execute("SELECT * FROM sm_topics ORDER BY json_extract(score,'$.total') DESC"):
            d=dict(r); d["evidence_ids"]=json.loads(d["evidence_ids"]); d["score"]=json.loads(d["score"])
            d["evidence"]=[dict(x) for x in c.execute("SELECT id,title,canonical_url,fetched_at FROM sm_evidence WHERE id IN (%s)"%",".join("?"*len(d["evidence_ids"])), d["evidence_ids"])]
            out.append(d)
        return out

@app.get("/api/v1/sources")
def sources():
    with db() as c: return [dict(r) for r in c.execute("SELECT * FROM sm_sources ORDER BY category,name")]

@app.post("/api/v1/topics/{tid}/select")
def select(tid:str):
    with db() as c:
        if not c.execute("SELECT 1 FROM sm_topics WHERE id=?", (tid,)).fetchone(): raise HTTPException(404,"topic not found")
        c.execute("UPDATE sm_topics SET status='dropped' WHERE status='candidate' AND id!=?", (tid,))
        c.execute("UPDATE sm_topics SET status='selected' WHERE id=?", (tid,))
    return {"selected":tid}

@app.post("/api/v1/drafts")
async def draft(req:Request):
    b=await req.json()
    with db() as c:
        t=c.execute("SELECT * FROM sm_topics WHERE id=?", (b["topic_id"],)).fetchone()
        if not t: raise HTTPException(404,"topic not found")
        ev=[dict(x) for x in c.execute("SELECT title,canonical_url FROM sm_evidence WHERE id IN (%s)"%",".join("?"*len(json.loads(t["evidence_ids"]))), json.loads(t["evidence_ids"]))]
        did=uuid.uuid4().hex[:12]
        outline=f"1.痛点开场 2.实测过程（{t['title']}） 3.结果对比 4.适合谁/不适合谁 5.来源标注"
        script=f"【草稿·人工审批后发布】\n选题：{t['title']}\n角度：{t['angle']}\n证据：" + "\n".join(f"- {e['title']} {e['canonical_url']}" for e in ev) + "\n正文：我真用了一遍，过程和坑都写清楚，不夸大、不承诺收益。"
        critic="通过：有证据来源、无收益承诺、需人工审批" if json.loads(t["score"])["risk"]<.5 else "打回：风险过高"
        c.execute("INSERT INTO sm_drafts VALUES(?,?,?,?,?,?,?,datetime('now'))",(did,t["id"],outline,script,json.dumps([t["title"][:30],"真用过才敢说｜AI工具实测"]),critic,"draft"))
    return {"draft_id":did,"outline":outline,"script":script,"critic":critic}

@app.post("/api/v1/publications")
async def pub(req:Request):
    b=await req.json(); pid=uuid.uuid4().hex[:12]
    with db() as c: c.execute("INSERT INTO sm_publications VALUES(?,?,?,?,datetime('now'))",(pid,b["draft_id"],"小红书",b.get("url","")))
    return {"publication_id":pid,"mode":"manual"}

@app.post("/api/v1/metrics")
async def metrics(req:Request):
    b=await req.json()
    with db() as c: c.execute("INSERT INTO sm_metrics VALUES(?,?,datetime('now'),?,?,?,?,?)",(uuid.uuid4().hex[:12],b["publication_id"],b.get("views"),b.get("likes"),b.get("collects"),b.get("comments"),b.get("followers_delta")))
    return {"ok":True}

@app.get("/api/v1/review/weekly")
def weekly():
    with db() as c:
        q=lambda s:c.execute(s).fetchone()[0]
        return {"sources":q("SELECT count(*) FROM sm_sources"),"evidence":q("SELECT count(*) FROM sm_evidence"),
          "topics":q("SELECT count(*) FROM sm_topics"),"selected":q("SELECT count(*) FROM sm_topics WHERE status='selected'"),
          "publications":q("SELECT count(*) FROM sm_publications"),
          "avg_likes":c.execute("SELECT avg(likes) FROM sm_metrics").fetchone()[0],
          "credits_14d":c.execute("SELECT COALESCE(SUM(actual),0) FROM sm_runs WHERE created_at>datetime('now','-14 days')").fetchone()[0],
          "budget_14d":BUDGET_14D}

@app.get("/", response_class=HTMLResponse)
def home(): return (ROOT/"frontend/index.html").read_text()
