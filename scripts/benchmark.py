"""Simple local throughput smoke test; not a production capacity certification."""
import json, statistics, time, urllib.request
N = 1000
sample = {
    "call_id": "", "conversation_id": "", "recording_enabled": False,
    "recording_consent": False, "agent_version": "benchmark",
    "turns": [{"role": "user", "content": "Hello"},
              {"role": "agent", "content": "How can I help you today?"}]
}
payload = []
for i in range(N):
    item = dict(sample)
    item["call_id"] = f"BENCH-{i}"
    item["conversation_id"] = f"BENCH-CONV-{i}"
    payload.append(item)
start = time.perf_counter()
req = urllib.request.Request("http://127.0.0.1:8000/audit/batch",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=120) as response:
    result = json.loads(response.read())
elapsed = time.perf_counter() - start
latencies = [x["processing_ms"] for x in result["results"]]
print(f"Processed: {result['processed']}")
print(f"Wall time: {elapsed:.3f}s")
print(f"Throughput: {N/elapsed:.1f} calls/sec")
print(f"Engine latency p50: {statistics.median(latencies):.3f} ms")
print(f"Engine latency p95: {sorted(latencies)[int(.95*(len(latencies)-1))]:.3f} ms")
print("Note: run on your PC; results depend on hardware and environment.")
