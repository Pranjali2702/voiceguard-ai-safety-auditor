import json
from pathlib import Path
import urllib.request

payload = json.loads(Path("examples/sample_calls.json").read_text(encoding="utf-8"))
req = urllib.request.Request(
    "http://127.0.0.1:8000/audit/batch",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req) as response:
    print(response.read().decode())
