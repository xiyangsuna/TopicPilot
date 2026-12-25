# TopicPilot（选题领航）
AI工具实测/效率省钱 · 小红书单平台选题情报工作台。每天08:00出10卡，30cr/轮、14天≤300。
闭环：RSS/公开源抓取→去重→选题卡(证据溯源)→人工选1→脚本草稿+Critic→人工发布→回填→周复盘。
红线：不绕反爬/验证码、不刷量、不搬运洗稿、发布必人工、证据先行。
借用：FastAPI(MIT)/feedparser(BSD)/httpx(BSD)；RSSHub AGPL仅自托管调用、Crawl4AI Apache-2.0后续接入。
运行：python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/uvicorn backend.app:app --port 8810
测试：.venv/bin/pytest tests -q
