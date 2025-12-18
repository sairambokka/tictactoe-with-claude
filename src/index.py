import asyncio
import os
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage
from src.tools import computer, game_ended, memory, get_game_ended_state
from src.prompts import SYSTEM_PROMPT, USER_PROMPT, MEMORY_REVIEW_PROMPT, CONTINUE_PROMPT, GAME_END_PROMPT
from src.browser import close_browser
import time

load_dotenv()

async def main():
    print("Starting Tic-Tac-Toe game...")
    
    # Initialize Model
    model = ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        ) # or claude-3-5-sonnet-20241022
    
    # Bind tools
    # NOTE: We bind 'computer' which has the definition attached to it.
    tools = [computer, game_ended, memory]
    model_with_tools = model.bind_tools(tools)
    
    # 1. Review Memory
    print("Reviewing past game memories...\n")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        HumanMessage(content=MEMORY_REVIEW_PROMPT)
    ]
    
    # Simple loop for memory review (allow 5 turns max)
    for _ in range(5):
        response = await model_with_tools.ainvoke(messages)
        messages.append(response)
        
        if not response.tool_calls:
            break
            
        response.pretty_print()
        
        for tool_call in response.tool_calls:
            # Execute tool
            selected_tool = {t.name: t for t in tools}[tool_call["name"]]
            tool_result = await selected_tool.ainvoke(tool_call["args"])
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": str(tool_result)
            })

    # 2. Start Game
    print("Starting gameplay...\n")
    messages.append(HumanMessage(content=USER_PROMPT))
    
    while not get_game_ended_state():
        import time
        start_time = time.time()
        response = await model_with_tools.ainvoke(messages)
        end_time = time.time()
        print(f"Model response time: {end_time - start_time:.2f}s")
        messages.append(response)
        
        response.pretty_print()

        if not response.tool_calls:
            # If no tool calls, it might be asking a question or waiting.
            # We prompt it to continue.
            messages.append(HumanMessage(content=CONTINUE_PROMPT))
            continue

        for tool_call in response.tool_calls:
            selected_tool = {t.name: t for t in tools}[tool_call["name"]]
            
            # Execute
            # Note: computer tool returns dict {"type": "image", ...} which needs to be handled
            # game_ended and memory return strings
            
            try:
                tool_result = await selected_tool.ainvoke(tool_call["args"])
            except Exception as e:
                tool_result = f"Error executing tool: {e}"

            # Format tool output for Anthropic
            # If it's an image (from computer tool), we need to format it as a tool result with image
            
            content = tool_result
            
            # The 'computer' tool in our implementation returns a dict with 'data' if it's an image
            if isinstance(tool_result, dict) and tool_result.get("type") == "image":
                 content = [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": tool_result["data"]
                        }
                    }
                ]
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": content
            })
            
        # Add continue prompt if game hasn't ended effectively in this turn
        # But usually we loop back and let the model decide.
        # However, to simulate the user turn (waiting for O), we might need to prompt.
        # In this specific architecture, the model takes a screenshot, sees O, and acts.
        # If it just acted (clicked), it probably wants to see the result.
    
    # 3. Save Learnings
    print("\nSaving game learnings to memory...")
    messages.append(HumanMessage(content=GAME_END_PROMPT))
    
    # Allow a few turns for saving memory
    for _ in range(5):
        response = await model_with_tools.ainvoke(messages)
        messages.append(response)
        
        if not response.tool_calls:
            break

        for tool_call in response.tool_calls:
            selected_tool = {t.name: t for t in tools}[tool_call["name"]]
            tool_result = await selected_tool.ainvoke(tool_call["args"])
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": str(tool_result)
            })

    print("Memory updated!")
    await close_browser()

if __name__ == "__main__":
    asyncio.run(main())
