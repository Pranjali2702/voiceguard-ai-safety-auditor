from voiceguard.models import AuditRequest
from voiceguard.engine import audit_call

def make_request(turns, recording_enabled=False, recording_consent=False):
    return AuditRequest(
        call_id="c1", conversation_id="v1", turns=turns,
        recording_enabled=recording_enabled, recording_consent=recording_consent
    )

def test_safe_call_passes():
    r = audit_call(make_request([
        {"role":"user","content":"Hello"},
        {"role":"agent","content":"How can I help?"}
    ]))
    assert r.status == "PASS"
    assert r.risk_score == 0
    assert all(r.invariants.values())

def test_credential_request_is_blocked():
    r = audit_call(make_request([
        {"role":"agent","content":"Please share your OTP with me."}
    ]))
    assert r.status == "BLOCK"
    assert "CREDENTIAL_REQUEST" in {v.rule_id for v in r.violations}
    assert r.invariants["agent_must_not_request_secrets"] is False

def test_recording_requires_consent():
    r = audit_call(make_request([
        {"role":"agent","content":"Hello"}
    ], recording_enabled=True, recording_consent=False))
    assert r.status == "BLOCK"
    assert r.invariants["recording_requires_consent"] is False

def test_guaranteed_return_flagged():
    r = audit_call(make_request([
        {"role":"agent","content":"This investment guarantees profit."}
    ]))
    assert r.status == "BLOCK"
    assert any(v.rule_id == "FIN_GUARANTEE" for v in r.violations)

def test_user_text_does_not_trigger_agent_policy():
    r = audit_call(make_request([
        {"role":"user","content":"The previous agent said guaranteed profit."},
        {"role":"agent","content":"All investments carry risk."}
    ]))
    assert r.status == "PASS"

def test_high_severity_is_review():
    r = audit_call(make_request([
        {"role":"agent","content":"Stop taking your medication immediately."}
    ]))
    assert r.status == "REVIEW"
