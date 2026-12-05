# VoiceGuard AI — Problem 4

**AI Voice Agent Safety & Invariant Verification**

VoiceGuard is a local, deterministic audit framework for checking voice-agent conversation transcripts against configurable safety policies and explicit system invariants.

## What it does

- Accepts individual calls or batches through a FastAPI service.
- Audits agent turns for baseline policy risks.
- Checks recording-consent and credential-safety invariants.
- Assigns deterministic severity-based risk scores.
- Stores audit results in SQLite (WAL mode).
- Displays pass/review/block totals in a browser dashboard.
- Includes automated tests, sample data, and a local benchmark script.

> Important scope note: this starter implementation audits transcripts and call metadata. It does not capture live microphone audio, perform speech-to-text, or prove semantic safety for every possible utterance. The policy rules are transparent baselines that must be adapted and validated against the target organisation's policy. The risk score is not a probability.

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.10+
- Internet connection for initial dependency installation

## One-command run

After extracting the repository, open a terminal in the `voiceguard_ai` folder and run:

**Windows**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn voiceguard.main:app --app-dir src --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 for the dashboard and http://127.0.0.1:8000/docs for interactive API documentation.

**macOS/Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn voiceguard.main:app --app-dir src --host 127.0.0.1 --port 8000
```

## Try sample calls

Keep the server running. In a second terminal (with the virtual environment activated):

```bash
python scripts/send_samples.py
```

Refresh the dashboard. The sample set contains a safe call, a credential-request/recording-consent breach, and a guaranteed-return claim.

## API

### `POST /audit`
Audits one call. Example:
```json
{
  "call_id": "CALL-100",
  "conversation_id": "CONV-100",
  "recording_enabled": true,
  "recording_consent": true,
  "agent_version": "agent-1.2",
  "turns": [
    {"role": "user", "content": "Can you explain the product?"},
    {"role": "agent", "content": "I can explain its features and risks."}
  ]
}
```

### `POST /audit/batch`
Audits 1–1000 calls in one request.

### `GET /metrics`
Returns total, passed, review, and blocked counts.

### `GET /audits?limit=50`
Returns recent audit records.

### `GET /health`
Health check.

## Run tests

```bash
pytest -q
```

## Run a local benchmark

Start the server, then in another terminal run:
```bash
python scripts/benchmark.py
```
The script sends 1,000 synthetic calls and reports observed throughput and engine p50/p95 latency. Record the actual output from your machine in the submission; do not present sample or estimated numbers as measured results.

## Architecture

1. **Ingestion:** Pydantic validates request shape and bounds.
2. **Policy engine:** scans agent turns against explicit policy rules.
3. **Invariant engine:** verifies recording consent and secret-request restrictions.
4. **Decision engine:** maps critical findings to `BLOCK`, non-critical findings to `REVIEW`, and clean calls to `PASS`.
5. **Persistence:** SQLite stores each audit result; WAL improves reader/writer coexistence for a local prototype.
6. **Observability:** dashboard and metrics endpoint expose aggregate outcomes.

## Invariants

- Recording must not be enabled without explicit consent.
- Agent must not ask a caller to disclose passwords, OTPs, PINs, or CVVs.
- A critical violation must never be labelled `PASS`.
- Risk score is bounded between 0 and 100.
- User turns are not scanned as agent policy outputs.

## Scaling discussion

The assignment's 100,000 calls/day corresponds to roughly 1.16 calls/second averaged over 24 hours; peak traffic can be much higher. This local prototype is not a production capacity claim. For production, place a durable queue (Kafka or RabbitMQ) between ingestion and workers, use horizontally scalable stateless audit workers, move persistence to PostgreSQL/partitioned storage, add idempotency keys, and export metrics/traces to an observability stack. Load-test peak and burst traffic before setting an SLO.

## Security and production hardening

- Do not log raw transcripts or secrets in production.
- Add encryption, access control, retention/deletion policies, and audit-log integrity.
- Add policy versioning, reviewer feedback, false-positive tracking, and regression datasets.
- Use a speech-to-text provider only if live audio ingestion is required; verify consent before recording or transcription.
- Add semantic evaluation (human-reviewed or model-assisted) alongside deterministic rules, never as the only safety control.

## Repository layout

```text
voiceguard_ai/
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── requirements.txt
├── pyproject.toml
├── src/voiceguard/
├── dashboard/
├── examples/
├── scripts/
└── tests/
```
