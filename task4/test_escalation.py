import pytest
from escalation_engine import should_escalate, CustomerContext


def mock_context(crm=None, billing=None, tickets=None, complete=True):
    return CustomerContext(
        crm_data=crm,
        billing_data=billing,
        ticket_data=tickets,
        data_complete=complete,
        fetch_time_ms=200
    )


def test_rule1_low_confidence():
    """Rule 1: Escalate when AI confidence is below 0.65 because the system
    is not confident enough to handle the request safely."""
    ctx = mock_context()
    result = should_escalate(ctx, 0.60, 0.1, "network_issue")
    assert result == (True, "low_confidence")


def test_rule2_angry_customer():
    """Rule 2: Escalate when sentiment score indicates strong negative emotion
    (below -0.6) since angry customers should be handled by humans."""
    ctx = mock_context()
    result = should_escalate(ctx, 0.9, -0.8, "network_issue")
    assert result == (True, "angry_customer")


def test_rule3_repeat_complaint():
    """Rule 3: Escalate when the same complaint appears 3+ times in ticket
    history, indicating a persistent unresolved problem."""
    tickets = {"last_complaints": ["network_issue", "network_issue", "network_issue"]}
    ctx = mock_context(tickets=tickets)
    result = should_escalate(ctx, 0.9, 0.2, "network_issue")
    assert result == (True, "repeat_complaint")


def test_rule4_service_cancellation():
    """Rule 4: Service cancellation requests must always escalate to a human
    agent because they involve retention and policy decisions."""
    ctx = mock_context()
    result = should_escalate(ctx, 0.95, 0.0, "service_cancellation")
    assert result == (True, "service_cancellation")


def test_rule5_vip_overdue():
    """Rule 5: VIP customers with overdue payments should escalate so
    human agents can provide priority support."""
    crm = {"vip": True}
    billing = {"payment_status": "overdue"}
    ctx = mock_context(crm=crm, billing=billing)
    result = should_escalate(ctx, 0.9, 0.1, "billing_question")
    assert result == (True, "vip_billing_issue")


def test_rule6_incomplete_data():
    """Rule 6: If system data is incomplete and confidence is below 0.80,
    escalate because AI decisions may be unreliable."""
    ctx = mock_context(complete=False)
    result = should_escalate(ctx, 0.75, 0.0, "network_issue")
    assert result == (True, "incomplete_data_low_confidence")


def test_edge_high_confidence_no_escalation():
    """Edge Case: When confidence is high and no rule triggers,
    the AI should handle the request without escalation."""
    ctx = mock_context()
    result = should_escalate(ctx, 0.95, 0.1, "network_issue")
    assert result == (False, "handled_by_ai")


def test_edge_missing_ticket_data():
    """Edge Case: If ticket history is missing, repeat complaint rule
    should not trigger and the AI can proceed normally."""
    ctx = mock_context(tickets=None)
    result = should_escalate(ctx, 0.9, 0.1, "network_issue")
    assert result == (False, "handled_by_ai")