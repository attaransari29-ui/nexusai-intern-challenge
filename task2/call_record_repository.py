import asyncpg
from typing import List, Dict


class CallRecordRepository:

    def __init__(self, database_url: str):
        self.database_url = database_url
        self.pool = None


    async def connect(self):
        self.pool = await asyncpg.create_pool(self.database_url)


    # ----------------------------------------
    # Save Call Record
    # ----------------------------------------
    async def save(self, call_data: Dict):

        query = """
        INSERT INTO call_records
        (customer_phone, channel, transcript, ai_response,
        intent_type, outcome, confidence_score, csat_score, duration)

        VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)
        """

        async with self.pool.acquire() as conn:
            await conn.execute(
                query,
                call_data["customer_phone"],
                call_data["channel"],
                call_data["transcript"],
                call_data["ai_response"],
                call_data.get("intent_type"),
                call_data["outcome"],
                call_data["confidence_score"],
                call_data.get("csat_score"),
                call_data["duration"]
            )


    # ----------------------------------------
    # Get Recent Calls
    # ----------------------------------------
    async def get_recent(self, phone: str, limit: int = 5) -> List[Dict]:

        query = """
        SELECT *
        FROM call_records
        WHERE customer_phone = $1
        ORDER BY created_at DESC
        LIMIT $2
        """

        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, phone, limit)
            return [dict(row) for row in rows]


# ============================================
# Analytics Query Function
# ============================================

async def get_low_resolution_intents(pool):

    query = """
    SELECT
        intent_type,

        COUNT(*) AS total_calls,

        SUM(CASE WHEN outcome = 'resolved' THEN 1 ELSE 0 END)::float
        / COUNT(*) AS resolution_rate,

        AVG(csat_score) AS avg_csat

    FROM call_records

    WHERE created_at >= NOW() - INTERVAL '7 days'

    GROUP BY intent_type

    ORDER BY resolution_rate ASC

    LIMIT 5
    """

    async with pool.acquire() as conn:
        rows = await conn.fetch(query)
        return [dict(row) for row in rows]


# ============================================
# Example Usage
# ============================================

import asyncio

async def main():

    repo = CallRecordRepository(
        "postgresql://username:password@localhost:5432/your_database"
    )

    await repo.connect()

    # Example save
    await repo.save({
        "customer_phone": "9876543210",
        "channel": "chat",
        "transcript": "My internet is slow",
        "ai_response": "Please restart your router and try again.",
        "intent_type": "network_issue",
        "outcome": "resolved",
        "confidence_score": 0.91,
        "csat_score": 4,
        "duration": 120
    })

    # Get recent calls
    recent_calls = await repo.get_recent("9876543210")

    print(recent_calls)

asyncio.run(main())