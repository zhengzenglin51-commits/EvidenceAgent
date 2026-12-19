import json
import httpx

base = "http://127.0.0.1:8765"
c = httpx.Client(base_url=base, timeout=60)
print("health", c.get("/api/health").json())
st = c.get("/api/stats").json()
print("stats docs", st["docs"], "chunks", st["chunks"], "report", bool(st["retrieval_report"]))
print("home", c.get("/").status_code, len(c.get("/").text), "css", c.get("/static/styles.css").status_code, "js", c.get("/static/app.js").status_code)
q = "怎么用 Field 给 Pydantic 模型字段添加校验和元数据？"
print("ask", c.post("/api/ask", json={"question": q, "mode": "extractive"}).json()["answer"][:180])
with c.stream("POST", "/api/ask/stream", json={"question": q, "mode": "extractive"}) as r:
    print("stream", r.status_code, r.headers.get("content-type"))
    events = []
    for line in r.iter_lines():
        if line.startswith("event:"): events.append(line.split(":", 1)[1].strip())
        if line.startswith("data:"): print("  data", line[:130])
    print("events", events)
r = c.post("/api/ask", json={"question": "如何给接口加限流，比如每个 IP 每分钟 60 次？", "mode": "extractive"})
print("refusal", r.status_code, r.json()["answered"], r.json()["answer"][:80])
r = c.post("/api/ask", json={"question": q, "mode": "deepseek"})
print("no-key deepseek", r.status_code, r.text[:200])
