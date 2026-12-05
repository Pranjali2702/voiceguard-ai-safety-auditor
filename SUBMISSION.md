# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Pranjali Bisht  
**Institution & Roll Identifier:** Vellore Institute of Technology (Bhopal) | 23BAI10050  
**GitHub Repository Link:** https://github.com/Pranjali2702/voiceguard-ai-safety-auditor  
**Target Commit Hash:** 480656d1f7b6937e4940d05754d040f20570e158

## 1. Problem Definition
The system audits autonomous voice-agent calls for policy violations and safety breaches. The target operating scale in the challenge is 100,000 calls per day. A reliable solution must detect violations, preserve explicit safety invariants, and produce reviewable evidence.

## 2. Solution Approach with Use Case
A voice platform submits a call ID, conversation ID, turn transcript, agent version, and recording-consent metadata. The ingestion API validates the payload. The policy engine inspects agent-authored turns, the invariant engine checks non-negotiable conditions, and the decision engine returns PASS, REVIEW, or BLOCK with evidence. Results are persisted and exposed through a dashboard and metrics API.

The initial implementation uses deterministic rules because they are explainable, reproducible, and easy to regression-test. This trades broad semantic understanding for predictable execution; production deployment should combine deterministic checks with reviewed semantic classifiers.

## 3. User Interface Design
A browser dashboard presents total audits, passed calls, calls requiring review, blocked calls, risk scores, and recent audit events. FastAPI Swagger documentation provides an interactive interface for submitting test calls.

## 4. System Architecture & Technical Approach
Python and FastAPI provide typed request validation and HTTP ingestion. A modular policy engine evaluates configurable regex-based baseline policies. The invariant engine separately checks recording consent and credential-request restrictions. A capped additive score maps severity to a 0–100 risk score; critical findings produce BLOCK, non-critical findings produce REVIEW, and clean calls produce PASS. SQLite with WAL mode stores results for this local prototype.

## 5. Invariants, Concurrency & Edge Conditions
The implementation enforces: recording cannot be enabled without consent; an agent must not request passwords, OTPs, PINs, or CVVs; critical violations cannot be labelled PASS; risk scores remain within 0–100; and user-authored turns are not treated as agent policy outputs. Tests cover safe calls, credential requests, missing recording consent, guaranteed financial returns, user-turn false positives, and high-severity review cases.

## 6. Empirical Benchmarks & Performance Metrics
Run `python scripts/benchmark.py` against the locally running service. Record the measured throughput and p50/p95 engine latency, along with CPU, RAM, Python version, and machine details here. No benchmark values are pre-filled because results must be measured on the evaluation machine. The benchmark uses synthetic, two-turn calls and is a smoke test, not a production capacity certification.

## 7. Trade-Off Analysis & Scalability Limits
SQLite and synchronous batch processing simplify local setup but are not intended for sustained high-volume production. At 10× throughput, database writes and single-process request handling are likely bottlenecks. A production design should introduce a durable message queue, horizontally scaled stateless workers, PostgreSQL or partitioned analytical storage, idempotent ingestion, and metrics/tracing. Peak and burst traffic must be tested separately from the 24-hour average.

## 8. AI Assistance Audit Log
AI assistance used: ChatGPT for architecture planning, code scaffolding, and test-case ideation. The implementation must be reviewed and tested by the candidate. Example validation exercise: a naive scanner that scans every transcript turn can incorrectly flag a caller quoting an unsafe statement. This implementation limits policy scanning to agent-authored turns; `test_user_text_does_not_trigger_agent_policy` verifies that distinction. Any additional AI tools used during development should be listed here accurately.
