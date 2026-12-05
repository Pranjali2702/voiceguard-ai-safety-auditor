from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from .models import AuditRequest
from .engine import audit_call
from .storage import AuditStore

app = FastAPI(
    title="VoiceGuard AI",
    description="Safety and invariant auditing for autonomous voice-agent calls.",
    version="1.0.0",
)
store = AuditStore()

@app.get("/health")
def health():
    return {"status": "healthy", "service": "voiceguard-ai"}

@app.post("/audit")
def audit_one(request: AuditRequest):
    result = audit_call(request)
    store.save(result)
    return result

@app.post("/audit/batch")
def audit_batch(requests: list[AuditRequest]):
    if not requests:
        raise HTTPException(status_code=400, detail="Batch must contain at least one call.")
    if len(requests) > 1000:
        raise HTTPException(status_code=413, detail="Maximum batch size is 1000 calls.")
    results = []
    for request in requests:
        result = audit_call(request)
        store.save(result)
        results.append(result)
    return {"processed": len(results), "results": results}

@app.get("/metrics")
def metrics():
    return store.summary()

@app.get("/audits")
def recent_audits(limit: int = 50):
    if not 1 <= limit <= 200:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 200")
    return store.recent(limit)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    page = Path(__file__).resolve().parents[2] / "dashboard" / "index.html"
    return page.read_text(encoding="utf-8")
