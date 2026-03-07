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

## Task 5 — Written Design Questions

### Q1: Should we query the database on partial transcripts or wait until the customer finishes speaking?

In a real-time voice support system, I would use a hybrid approach rather than choosing only one option. The system should monitor partial transcripts from the Speech-to-Text (STT) service but delay expensive database queries until the customer’s intent becomes reasonably clear.

Partial transcripts arriving every 200ms can be useful for early intent detection. For example, if the customer begins saying something like “My internet hasn’t been working…”, the system can already start preparing relevant categories such as network outage or connection troubleshooting. However, partial transcripts are often incomplete or inaccurate, and acting on them too early could result in unnecessary database queries or incorrect suggestions.

To manage this, I would implement a confidence threshold and keyword trigger system. The AI can monitor partial text and only start querying the database when either:

The intent classifier reaches a high confidence level (for example ≥80%), or

Certain strong keywords appear (like “cancel service”, “payment failed”, or “no internet”).

This approach reduces latency because the system can prepare answers quickly while the customer is still talking, but it also avoids unnecessary database load caused by unstable partial transcripts. The tradeoff is slightly more system complexity, but it improves both speed and accuracy of responses.Paste your Q1 answer here

### Q2: Our system auto-adds any resolution with CSAT ≥ 4 to the knowledge base. Describe two ways this could go wrong.

Automatically adding resolutions with a CSAT score of 4 or higher into the knowledge base seems efficient, but over time it could introduce serious quality issues.

The first problem is incorrect or temporary fixes becoming permanent knowledge. A support agent might give a workaround that solves the issue for one customer but is not actually the correct long-term solution. If this gets automatically added to the knowledge base, future AI responses could repeatedly recommend an unreliable fix. Over six months, this could slowly pollute the knowledge base with inconsistent information. To prevent this, I would introduce a human review pipeline where new entries must be approved by a senior support reviewer or automated quality checker before becoming permanent.

The second issue is duplicate or slightly different versions of the same solution being added repeatedly. If multiple agents resolve similar problems in slightly different ways, the system could store many redundant entries. This would make the knowledge base messy and harder for the AI to retrieve the best answer. To prevent this, I would implement semantic similarity checks using embeddings. If a new resolution is very similar to an existing one, the system should merge or update the existing entry instead of creating a new one.

These safeguards help maintain a clean and reliable knowledge base over time.

### Q3: A customer says "I've been without internet for 4 days..."

When a customer says they have been without internet for four days, called multiple times, and want to cancel, the AI must prioritize empathy, quick assistance, and escalation.

First, the AI should detect high frustration and churn risk from the message. Keywords like “4 days”, “called 3 times”, and “cancel right now” indicate a serious service failure and an upset customer.

Second, the AI should immediately respond with an empathetic message such as:
"I'm really sorry you've been dealing with this for several days. I understand how frustrating it must be, especially after calling multiple times. Let me check your account and see what’s causing the issue so we can resolve it as quickly as possible."

Third, the AI should check internal systems for existing tickets, outages, or previous complaints related to the customer's account. If an unresolved issue already exists, the AI should reference it.

Fourth, the system should escalate the case to a human agent immediately, since cancellation risk is high. The AI should summarize the situation for the agent, including:

Customer without internet for 4 days

Customer called support 3 times already

Customer requesting cancellation

Any previous tickets or outage data

Finally, the AI should keep the customer engaged by saying something like:
"I'm connecting you to a senior support specialist right now who can help resolve this or discuss your options."

This ensures the customer feels heard while the human agent receives clear context to act quickly.

### Q4: What is the single most important thing you would add to improve this system?

The most important improvement I would add to this system is an intelligent conversation memory system that tracks a customer's previous interactions across calls or chats.

Many customer support problems occur because customers must repeatedly explain their issue to different agents. If the AI can automatically access a structured summary of previous interactions, it can immediately understand the context of the current conversation.

To build this, I would create a conversation history service that stores structured summaries after every support interaction. These summaries would include key details such as the problem category, troubleshooting steps attempted, resolution status, and customer sentiment. When a new call begins, the AI would automatically retrieve the most relevant summaries for that customer and use them to guide the conversation.

This feature would significantly improve both AI responses and human agent efficiency. Instead of starting from zero, the system would know the customer's history and avoid repeating the same troubleshooting steps.

To measure success, I would track metrics such as average resolution time, repeat call rate, and customer satisfaction scores. If customers need fewer repeat calls and issues are resolved faster, it would indicate that the conversation memory system is improving the support experience.
