import asyncio
import os
from dataclasses import dataclass
from typing import Optional
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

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
You are an AI telecom support specialist working for a mobile network provider.

Your job:
- Understand the customer's telecom issue
- Provide a helpful support response
- Suggest a possible internal action for the support team

Rules:

1. Voice responses must be VERY concise (maximum 2 sentences).
2. Chat and WhatsApp responses may contain detailed guidance.
3. If the issue relates to:
   - network problem → suggest_action = "network_check"
   - billing issue → suggest_action = "billing_review"
   - recharge or plan → suggest_action = "plan_assistance"
   - SIM issues → suggest_action = "sim_support"
   - unknown → suggest_action = "general_support"

Respond ONLY in JSON format like this:

{
"response_text": "...",
"confidence": 0.0-1.0,
"suggested_action": "..."
}

Confidence should represent how certain you are about the customer's intent.
"""

# -----------------------------
# Async Message Handler
# -----------------------------

async def handle_message(customer_message: str, customer_id: str, channel: str) -> MessageResponse:

    # -----------------------------
    # Case C: Empty input
    # -----------------------------
    if not customer_message or customer_message.strip() == "":
        return MessageResponse(
            response_text="",
            confidence=0.0,
            suggested_action="none",
            channel_formatted_response="",
            error="Empty customer message"
        )

    user_prompt = f"""
Customer ID: {customer_id}
Channel: {channel}
Customer Message: {customer_message}
"""

    # -----------------------------
    # API Call with timeout + retry
    # -----------------------------

    async def call_api():
        return await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2
        )

    try:
        response = await asyncio.wait_for(call_api(), timeout=10)

    except asyncio.TimeoutError:
        return MessageResponse(
            response_text="",
            confidence=0.0,
            suggested_action="none",
            channel_formatted_response="",
            error="API timeout after 10 seconds"
        )

    except Exception as e:

        # -----------------------------
        # Case B: Rate limit retry
        # -----------------------------
        if "rate" in str(e).lower():

            await asyncio.sleep(2)

            try:
                response = await asyncio.wait_for(call_api(), timeout=10)

            except Exception as retry_error:
                return MessageResponse(
                    response_text="",
                    confidence=0.0,
                    suggested_action="none",
                    channel_formatted_response="",
                    error=f"API rate limit retry failed: {retry_error}"
                )
        else:
            return MessageResponse(
                response_text="",
                confidence=0.0,
                suggested_action="none",
                channel_formatted_response="",
                error=str(e)
            )

    # -----------------------------
    # Parse AI response
    # -----------------------------

    import json

    ai_content = response.choices[0].message.content

    try:
        parsed = json.loads(ai_content)

        response_text = parsed.get("response_text", "")
        confidence = float(parsed.get("confidence", 0.5))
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
    # Channel Formatting
    # -----------------------------

    if channel == "voice":
        formatted = response_text[:200]

    elif channel == "whatsapp":
        formatted = f"📱 *Telecom Support*\n\n{response_text}"

    else:
        formatted = response_text

    # -----------------------------
    # Return structured response
    # -----------------------------

    return MessageResponse(
        response_text=response_text,
        confidence=confidence,
        suggested_action=suggested_action,
        channel_formatted_response=formatted,
        error=None
    )