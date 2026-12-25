import os, sys
os.environ["TOPICPILOT_DB"]="/tmp/topicpilot-test.db"
if os.path.exists("/tmp/topicpilot-test.db"): os.remove("/tmp/topicpilot-test.db")
sys.path.insert(0, "backend")
from fastapi.testclient import TestClient
from app import app, canon, score
c=TestClient(app)
def test_canon(): assert canon("https://a.com/x?utm_source=1&b=2#f")=="https://a.com/x?b=2"
def test_score_risk(): assert score("暴富赚钱","")["risk"]==.8
def test_home(): assert "TopicPilot" in c.get("/").text
def test_weekly(): assert c.get("/api/v1/review/weekly").json()["budget_14d"]==300
def test_select_404(): assert c.post("/api/v1/topics/nope/select").status_code==404
