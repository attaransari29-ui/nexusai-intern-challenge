from dataclasses import dataclass
from typing import Tuple


@dataclass
class CustomerContext:
    crm_data: dict | None
    billing_data: dict | None
    ticket_data: dict | None
    data_complete: bool
    fetch_time_ms: float


def should_escalate(
    context: CustomerContext,
    confidence_score: float,
    sentiment_score: float,
    intent: str
) -> Tuple[bool, str]:

    # Rule 4: service cancellation always escalates
    if intent == "service_cancellation":
        return True, "service_cancellation"

    # Rule 1: low confidence
    if confidence_score < 0.65:
        return True, "low_confidence"

    # Rule 2: angry customer
    if sentiment_score < -0.6:
        return True, "angry_customer"

    # Rule 3: repeat complaint
    if context.ticket_data and "last_complaints" in context.ticket_data:
        complaints = context.ticket_data["last_complaints"]
        if complaints.count(intent) >= 3:
            return True, "repeat_complaint"

    # Rule 5: VIP customer + overdue billing
    if context.crm_data and context.billing_data:
        if context.crm_data.get("vip") is True and context.billing_data.get("payment_status") == "overdue":
            return True, "vip_billing_issue"

    # Rule 6: incomplete data + low confidence
    if context.data_complete is False and confidence_score < 0.80:
        return True, "incomplete_data_low_confidence"

    return False, "handled_by_ai"