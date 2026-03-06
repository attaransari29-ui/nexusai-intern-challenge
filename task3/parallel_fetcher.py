import asyncio
import random
import time
from dataclasses import dataclass


# ==========================================
# Customer Context Dataclass
# ==========================================

@dataclass
class CustomerContext:
    crm_data: dict | None
    billing_data: dict | None
    ticket_data: dict | None
    data_complete: bool
    fetch_time_ms: float


# ==========================================
# Mock System 1 — CRM Fetch
# ==========================================

async def fetch_crm(phone: str):

    await asyncio.sleep(random.uniform(0.2, 0.4))  # 200–400ms

    return {
        "customer_phone": phone,
        "name": "Rahul Sharma",
        "plan": "5G Unlimited",
        "account_status": "active"
    }


# ==========================================
# Mock System 2 — Billing Fetch
# ==========================================

async def fetch_billing(phone: str):

    await asyncio.sleep(random.uniform(0.15, 0.35))  # 150–350ms

    # 10% chance of timeout
    if random.random() < 0.1:
        raise TimeoutError("Billing system timeout")

    return {
        "last_payment": "2026-02-28",
        "payment_status": "paid",
        "balance": 0
    }


# ==========================================
# Mock System 3 — Ticket History Fetch
# ==========================================

async def fetch_tickets(phone: str):

    await asyncio.sleep(random.uniform(0.1, 0.3))  # 100–300ms

    return {
        "last_complaints": [
            "slow internet",
            "network drop",
            "billing question",
            "SIM activation delay",
            "data speed issue"
        ]
    }


# ==========================================
# Sequential Fetch
# ==========================================

async def fetch_sequential(phone: str):

    start = time.perf_counter()

    crm = await fetch_crm(phone)
    billing = None
    tickets = None

    try:
        billing = await fetch_billing(phone)
    except TimeoutError:
        print("WARNING: Billing system timeout")

    tickets = await fetch_tickets(phone)

    end = time.perf_counter()

    fetch_time = (end - start) * 1000

    context = CustomerContext(
        crm_data=crm,
        billing_data=billing,
        ticket_data=tickets,
        data_complete=(crm and billing and tickets) is not None,
        fetch_time_ms=fetch_time
    )

    print(f"Sequential fetch time: {fetch_time:.2f} ms")

    return context


# ==========================================
# Parallel Fetch
# ==========================================

async def fetch_parallel(phone: str):

    start = time.perf_counter()

    results = await asyncio.gather(
        fetch_crm(phone),
        fetch_billing(phone),
        fetch_tickets(phone),
        return_exceptions=True
    )

    crm = None
    billing = None
    tickets = None

    if isinstance(results[0], Exception):
        print("WARNING: CRM fetch failed")
    else:
        crm = results[0]

    if isinstance(results[1], Exception):
        print("WARNING: Billing fetch failed")
    else:
        billing = results[1]

    if isinstance(results[2], Exception):
        print("WARNING: Ticket fetch failed")
    else:
        tickets = results[2]

    end = time.perf_counter()

    fetch_time = (end - start) * 1000

    context = CustomerContext(
        crm_data=crm,
        billing_data=billing,
        ticket_data=tickets,
        data_complete=(crm and billing and tickets) is not None,
        fetch_time_ms=fetch_time
    )

    print(f"Parallel fetch time: {fetch_time:.2f} ms")

    return context


# ==========================================
# Run Comparison
# ==========================================

async def main():

    phone = "9876543210"

    print("\nRunning Sequential Fetch...\n")
    sequential = await fetch_sequential(phone)

    print("\nRunning Parallel Fetch...\n")
    parallel = await fetch_parallel(phone)

    print("\nSpeed Improvement:")
    print(f"Sequential: {sequential.fetch_time_ms:.2f} ms")
    print(f"Parallel: {parallel.fetch_time_ms:.2f} ms")


asyncio.run(main())