import asyncio
from message_handler import handle_message

async def test():

    result = await handle_message(
        customer_message="My internet is very slow since morning",
        customer_id="CUST102",
        channel="chat"
    )

    print(result)

asyncio.run(test())