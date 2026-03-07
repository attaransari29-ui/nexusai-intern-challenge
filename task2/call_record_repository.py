import asyncio
import aiomysql
from typing import List, Dict


class CallRecordRepository:
    def __init__(self, host: str, user: str, password: str, db: str, port: int = 3306):
        self.host = host
        self.user = user
        self.password = password
        self.db = db
        self.port = port
        self.pool = None

    async def connect(self):
        self.pool = await aiomysql.create_pool(
            host=self.host,
            user=self.user,
            password=self.password,
            db=self.db,
            port=self.port,
            autocommit=True
        )

    # ----------------------------------------
    # Save Call Record
    # ----------------------------------------
    async def save(self, call_data: Dict):
        query = """
        INSERT INTO call_records
        (customer_phone, channel, transcript, ai_response,
         intent_type, outcome, confidence_score, csat_score, duration)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    query,
                    (
                        call_data["customer_phone"],
                        call_data["channel"],
                        call_data["transcript"],
                        call_data["ai_response"],
                        call_data.get("intent_type"),
                        call_data["outcome"],
                        call_data["confidence_score"],
                        call_data.get("csat_score"),
                        call_data.get("duration", 0)
                    )
                )

    # ----------------------------------------
    # Get Recent Calls
    # ----------------------------------------
    async def get_recent(self, phone: str, limit: int = 5) -> List[Dict]:
        query = """
        SELECT *
        FROM call_records
        WHERE customer_phone = %s
        ORDER BY created_at DESC
        LIMIT %s
        """
        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (phone, limit))
                result = await cur.fetchall()
                return result


# ============================================
# Example usage
# ============================================
async def main():
    repo = CallRecordRepository(
        host="localhost",
        user="root",
        password="@ttar29",
        db="telecom_support"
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


if __name__ == "__main__":
    asyncio.run(main())