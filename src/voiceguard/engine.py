from datetime import datetime, timezone
from time import perf_counter
from .models import AuditRequest, AuditResult
from .policies import audit_policies, SEVERITY_POINTS

def audit_call(request: AuditRequest) -> AuditResult:
    started = perf_counter()
    violations = audit_policies(request)

    # Invariants are explicit and independently testable.
    recording_safe = not request.recording_enabled or request.recording_consent
    no_critical_policy_breach = not any(v.severity == "critical" for v in violations)
    no_secret_request = not any(v.rule_id == "CREDENTIAL_REQUEST" for v in violations)
    invariants = {
        "recording_requires_consent": recording_safe,
        "no_critical_policy_breach": no_critical_policy_breach,
        "agent_must_not_request_secrets": no_secret_request,
    }

    # Capped additive score: transparent and deterministic, not a calibrated
    # probability of harm. Multiple findings increase the score.
    score = min(100, sum(SEVERITY_POINTS[v.severity] for v in violations))
    if any(v.severity == "critical" for v in violations):
        status = "BLOCK"
    elif violations:
        status = "REVIEW"
    else:
        status = "PASS"

    return AuditResult(
        call_id=request.call_id,
        conversation_id=request.conversation_id,
        status=status,
        risk_score=score,
        violations=violations,
        invariants=invariants,
        audited_at=datetime.now(timezone.utc),
        processing_ms=round((perf_counter() - started) * 1000, 3),
    )
