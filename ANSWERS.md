# NexusAI Intern Challenge — Answers

## Task 3 — Parallel Data Fetcher

### Why Parallel Fetching Matters

In real-world customer support systems, data about a customer is often stored across multiple services such as CRM, billing, and ticketing systems. If these systems are queried sequentially, the total response time becomes the **sum of all request times**, which increases latency and delays responses to the customer.

Using asynchronous parallel fetching allows these requests to run **at the same time**, reducing the total wait time to approximately the **slowest individual request** rather than the sum of all requests.

This improves:

* System responsiveness
* Customer experience
* Throughput of the AI support system

### Sequential vs Parallel Performance

Sequential fetching waits for each system to respond before requesting the next one.

Example timing:

CRM fetch: 300 ms
Billing fetch: 250 ms
Ticket fetch: 200 ms

Total sequential time:

```
300 + 250 + 200 = 750 ms
```

Parallel fetching runs all requests simultaneously using `asyncio.gather()`.

Example timing:

CRM fetch: 300 ms
Billing fetch: 250 ms
Ticket fetch: 200 ms

Total parallel time:

```
≈ 300 ms
```

This results in roughly **2–3x faster performance** compared to sequential execution.

### Handling Failures

The billing system has a **10% random chance of raising a TimeoutError**.
To prevent the entire system from crashing, the parallel fetch uses:

```
asyncio.gather(..., return_exceptions=True)
```

If an exception occurs:

* The failed result is replaced with `None`
* A warning is logged
* The system continues with the remaining available data

The final result is stored in a `CustomerContext` dataclass which includes:

* CRM account information
* Billing status
* Ticket history
* `data_complete` flag indicating if all sources succeeded
* `fetch_time_ms` showing total fetch time

---

# Task 4 — Escalation Decision Engine

The escalation engine determines whether a customer interaction should be handled by the AI system or escalated to a human support agent.

The function:

```
should_escalate(context, confidence_score, sentiment_score, intent)
```

returns:

```
(bool, reason)
```

Where:

* `bool` indicates whether escalation is required
* `reason` explains why the escalation occurred

### Escalation Rules

The system implements the following six rules:

1. **Low Confidence**

If the AI confidence score is below **0.65**, the system escalates because the AI may not understand the request correctly.

Reason returned:

```
low_confidence
```

---

2. **Angry Customer**

If the sentiment score is below **-0.6**, the customer is considered highly dissatisfied. Escalation ensures a human agent can handle the situation more appropriately.

Reason returned:

```
angry_customer
```

---

3. **Repeat Complaint**

If the same intent appears **three or more times in the customer's ticket history**, it indicates the issue has not been resolved previously. Escalating allows a human agent to intervene.

Reason returned:

```
repeat_complaint
```

---

4. **Service Cancellation**

If the intent is **service_cancellation**, the issue is always escalated regardless of confidence or sentiment. Cancellation requests often involve retention strategies or sensitive account changes that require human involvement.

Reason returned:

```
service_cancellation
```

---

5. **VIP Customer with Overdue Billing**

If a **VIP customer** also has **overdue billing**, the system escalates the case so that a human agent can provide priority assistance and prevent potential customer churn.

Reason returned:

```
vip_billing_issue
```

---

6. **Incomplete Data with Low Confidence**

If `data_complete` is **False** and the confidence score is below **0.80**, the system escalates because the AI is operating with incomplete information and low confidence.

Reason returned:

```
insufficient_data
```

---

# Rule Conflict Handling

When multiple rules apply simultaneously, the escalation engine follows a **priority-based evaluation**.

Critical rules such as **service_cancellation** take precedence over confidence-based decisions. For example, even if the AI confidence score is high (0.90), the request will still escalate if the intent is service cancellation. This is because cancellation requests have significant business impact and may require negotiation or retention efforts that AI should not handle independently.

In general, rules that represent **higher business risk or customer dissatisfaction override less critical conditions**.
