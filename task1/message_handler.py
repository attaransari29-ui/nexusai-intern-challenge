import asyncio
import os
import re
import json
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from groq import AsyncGroq  # Official Groq async client :contentReference[oaicite:2]{index=2}

# -----------------------------
# Dataclass for response
# -----------------------------
@dataclass
class MessageResponse:
    response_text: str
    confidence: float
    suggested_action: str
    channel_formatted_response: str
    error: Optional[str]

# -----------------------------
# System Prompt
# -----------------------------
SYSTEM_PROMPT = """
You are a telecom support specialist. 
- Voice responses must be under 2 sentences.
- Chat/WhatsApp responses can be more detailed.
- If the issue relates to network problems → "network_check"
- If billing issues → "billing_review"
- If recharge/plan issues → "plan_assistance"
- If SIM issues → "sim_support"
- Otherwise → "general_support"

Respond ONLY in strict JSON:

{
  "response_text": "...",
  "confidence": 0.0-1.0,
  "suggested_action": "..."
}
"""

# -----------------------------
# Async Message Handler
# -----------------------------
async def handle_message(customer_message: str, customer_id: str, channel: str) -> MessageResponse:
    if not customer_message or customer_message.strip() == "":
        return MessageResponse(
            response_text="",
            confidence=0.0,
            suggested_action="none",
            channel_formatted_response="",
            error="Empty customer message"
        )

    model = AsyncGroq(api_key=os.getenv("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"))

    prompt = f"""
Customer ID: {customer_id}
Channel: {channel}
Customer Message: {customer_message}
"""

    async def call_api():
        return await model.chat.completions.create(
            model="openai/gpt-oss-20b",  # or another Groq‑supported model
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

    # -----------------------------
    # Rate limit retry (once) + timeout
    # -----------------------------
    for attempt in range(2):
        try:
            response = await asyncio.wait_for(call_api(), timeout=10)
            break
        except asyncio.TimeoutError:
            return MessageResponse(
                response_text="",
                confidence=0.0,
                suggested_action="none",
                channel_formatted_response="",
                error="API timeout after 10 seconds"
            )
        except Exception as e:
            if "rate" in str(e).lower() and attempt == 0:
                await asyncio.sleep(2)
            else:
                return MessageResponse(
                    response_text="",
                    confidence=0.0,
                    suggested_action="none",
                    channel_formatted_response="",
                    error=f"API error: {str(e)}"
                )

    # -----------------------------
    # Parse JSON from model response
    # -----------------------------
    try:
        raw = response.choices[0].message.content
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            raise ValueError("No JSON found")

        parsed = json.loads(match.group())
        resp_text = parsed.get("response_text", "")
        confidence = float(parsed.get("confidence", 0.0))
        suggested_action = parsed.get("suggested_action", "general_support")
    except Exception:
        return MessageResponse(
            response_text="",
            confidence=0.0,
            suggested_action="none",
            channel_formatted_response="",
            error="Invalid AI response format"
        )

    # -----------------------------
    # Channel formatting
    # -----------------------------
    if channel.lower() == "voice":
        formatted = resp_text[:200]
    elif channel.lower() == "whatsapp":
        formatted = f"📱 *Telecom Support*\n\n{resp_text}"
    else:
        formatted = resp_text

    return MessageResponse(
        response_text=resp_text,
        confidence=confidence,
        suggested_action=suggested_action,
        channel_formatted_response=formatted,
        error=None
    )

# -----------------------------
# Quick test block
# -----------------------------
if __name__ == "__main__":
    import asyncio

    async def main_test():
        test_msg = "My mobile data is not working properly."
        customer_id = "cust001"

        # Test single message (chat)
        print("\n--- Single Chat Test ---")
        response = await handle_message(test_msg, customer_id, "chat")
        print("Response Text:", response.response_text)
        print("Confidence:", response.confidence)
        print("Suggested Action:", response.suggested_action)
        print("Formatted Response:", response.channel_formatted_response)
        print("Error:", response.error)

        # Test all channels
        channels = ["voice", "chat", "whatsapp"]
        for channel in channels:
            print(f"\n--- Testing channel: {channel} ---")
            response = await handle_message(test_msg, customer_id, channel)
            print("Response Text:", response.response_text)
            print("Confidence:", response.confidence)
            print("Suggested Action:", response.suggested_action)
            print("Formatted Response:", response.channel_formatted_response)
            print("Error:", response.error)

    asyncio.run(main_test())