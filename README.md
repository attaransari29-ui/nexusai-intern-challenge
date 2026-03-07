# NexusAI Intern Challenge
This repository contains my solution for the NexusAI Backend Intern Technical Challenge.

The project demonstrates:

Async AI message handling

Database schema design

Parallel API fetching using asyncio

Escalation rule engine with automated tests

All tasks are implemented in Python with a clean modular structure.


## How to Run the Project

### 1. Clone the repository

```
git clone https://github.com/attaransari29-ui/nexusai-intern-challenge.git
cd nexusai-intern-challenge
```

### 2. Install dependencies

```
pip install -r requirements.txt
```

### 3. Run Task 4 tests

```
python -m pytest task4 -v
```

Expected output:

```
8 passed
```

### 4. Run async parallel fetcher (Task 3)

```
python task3/parallel_fetcher.py
```

This demonstrates sequential vs parallel data fetching.

### 5. Run AI message handler (Task 1)

```
python task1/message_handler.py
```

## Project Structure

nexusai-intern-challenge
│
├── task1
│   ├── message_handler.py
│   └── test_handler.py
│
├── task2
│   ├── call_record_repository.py
│   └── schema.sql
│
├── task3
│   └── parallel_fetcher.py
│
├── task4
│   ├── escalation_engine.py
│   └── test_escalation.py
│
├── ANSWERS.md
├── README.md
└── requirements.txt
```

# Installation

Clone the repository:

```
git clone https://github.com/attaransari29-ui/nexusai-intern-challenge.git
cd nexusai-intern-challenge
```

Install dependencies:

```
pip install -r requirements.txt
```

---

# How to Run Each Task

---

# Task 1 — AI Message Handler

This task implements an **async function that processes a customer message using an AI model and returns a structured response**.

Run:

```
python task1/message_handler.py
```

Features implemented:

* Async AI API call
* Telecom support system prompt
* Channel-based formatting (voice, whatsapp, chat)
* Error handling:

  * API timeout after 10 seconds
  * API rate limit retry
  * Empty input validation

---

# Task 2 — Database Schema

This task defines a **PostgreSQL schema for storing customer interactions** and a Python repository class for database operations.

Run the SQL schema in PostgreSQL:

```
psql -U postgres -d telecom_ai -f task2/schema.sql
```

The Python repository (`call_record_repository.py`) contains:

* `save(call_data)`
* `get_recent(phone, limit)`

Features:

* Proper SQL types
* CHECK constraints
* Indexed columns for performance
* Parameterized queries for security

---

# Task 3 — Parallel Data Fetcher

This task demonstrates **async parallelism using asyncio** to fetch data from multiple systems simultaneously.

Run:

```
python task3/parallel_fetcher.py
```

It simulates three systems:

* CRM system
* Billing system
* Ticket history system

Two approaches are compared:

* `fetch_sequential()` → sequential calls
* `fetch_parallel()` → concurrent calls using `asyncio.gather()`

Expected result:

Parallel execution is significantly faster because all requests run simultaneously instead of waiting for each one to finish.

---

# Task 4 — Escalation Decision Engine

This task implements a **decision engine that determines when a customer issue should be escalated to a human agent**.

Run the engine:

```
python task4/escalation_engine.py
```

Rules implemented:

1. Low confidence (<0.65)
2. Angry customer sentiment (< -0.6)
3. Repeat complaints
4. Service cancellation request
5. VIP customer with overdue billing
6. Incomplete data with low confidence

---

# Running Tests

Task 4 includes **pytest unit tests**.

Run tests:

```
python -m pytest task4 -v
```

Expected output:

```
8 passed
```

---

# Technologies Used

* Python
* Asyncio
* PostgreSQL
* Pytest
* Git & GitHub

---

# Author

Attar Ansari
