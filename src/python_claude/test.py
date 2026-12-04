import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    options = ClaudeAgentOptions(
        system_prompt="Ban la chuyen gia review code. Tra loi bang tieng Viet.",
        allowed_tools=["Read", "Grep", "Glob"],   # chi cho doc, khong cho sua
    )

    async for message in query(
        prompt="Tim cac ham trong thu muc src chua xu ly loi",
        options=options,
    ):
        print(message)   # moi buoc Claude lam deu hien ra o day

asyncio.run(main())