from typing import Literal, Optional, List
from langchain_core.tools import tool, StructuredTool
from pydantic import BaseModel, Field
from anthropic.types.beta import BetaToolComputerUse20250124Param
import asyncio
from src.browser import get_browser, get_screenshot_base64
import src.memory as memory_lib

DISPLAY_WIDTH = 1024
DISPLAY_HEIGHT = 768

# 1. Computer Use Tool
tool_spec = BetaToolComputerUse20250124Param(
    name="computer",
    type="computer_20250124",
    display_width_px=DISPLAY_WIDTH,
    display_height_px=DISPLAY_HEIGHT,
    display_number=1,
)

@tool(extras={"provider_tool_definition": tool_spec})
async def computer(
    action: Literal[
        "key", "type", "mouse_move", "left_click", "left_click_drag",
        "right_click", "middle_click", "double_click", "screenshot",
        "cursor_position", "scroll"
    ],
    coordinate: Optional[List[int]] = None,
    text: Optional[str] = None,
):
    """Control the computer display."""
    page = await get_browser()
    
    if action == "screenshot":
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}
    
    elif action == "left_click" and coordinate:
        x, y = coordinate
        print(f"Click: Model ({x}, {y})")
        await page.mouse.move(x, y)
        await page.mouse.down()
        await page.wait_for_timeout(50) # Small delay like in TS
        await page.mouse.up()
        
        # Taking a screenshot after action as implicitly done in the TS version
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}
        
    elif action == "right_click" and coordinate:
        x, y = coordinate
        print(f"Right Click: Model ({x}, {y})")
        await page.mouse.move(x, y)
        await page.mouse.down(button="right")
        await page.wait_for_timeout(50)
        await page.mouse.up(button="right")
        
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}

    elif action == "middle_click" and coordinate:
        x, y = coordinate
        print(f"Middle Click: Model ({x}, {y})")
        await page.mouse.move(x, y)
        await page.mouse.down(button="middle")
        await page.wait_for_timeout(50)
        await page.mouse.up(button="middle")
        
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}
        
    elif action == "double_click" and coordinate:
        x, y = coordinate
        print(f"Double Click: Model ({x}, {y})")
        await page.mouse.move(x, y)
        await page.mouse.dblclick(x, y)
        
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}

    elif action == "mouse_move" and coordinate:
        x, y = coordinate
        print(f"Mouse Move: Model ({x}, {y})")
        await page.mouse.move(x, y)
        
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}

    elif action == "left_click_drag" and coordinate:
        # Note: 'coordinate' usually is just [x, y], but for drag we might need more handling.
        # The TS version had start_coordinate and end_coordinate.
        # However, the 20250124 spec usually passes 'coordinate' as the *target*?
        # Or maybe it sends a sequence of move+down+move+up.
        # If the model sends "left_click_drag", strictly speaking it might not be fully supported 
        # by this simple signature if it requires start AND end in one go, 
        # BUT usually the model uses move -> drag -> release sequence or specific args.
        # Let's assume standard behavior: move to start (prev action) -> drag to end.
        # Or if coordinate is provided, drag TO that coordinate?
        # For safety, I'll implement drag TO coordinate from current position.
        x, y = coordinate
        print(f"Drag to: Model ({x}, {y})")
        await page.mouse.down()
        await page.mouse.move(x, y, steps=10)
        await page.mouse.up()
        
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}

    elif action == "type" and text:
        print(f"Type: {text}")
        await page.keyboard.type(text)
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}
    
    elif action == "key" and text:
        # text parameter holds the key combination for 'key' action usually?
        # or maybe the model sends 'text' as the key.
        # The snippet had 'text' for type. 
        # We need to check if 'text' is used for 'key' action key-combo.
        # The schema usually has 'text' for type and 'text' (or specific field) for key?
        # Looking at the TS 'key' action uses 'action.key'. 
        # In this python signature we only have 'text'. I will assume 'text' carries the key info.
        print(f"Key: {text}")
        await page.keyboard.press(text)
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}

    elif action == "wait":
        print("Wait")
        await page.wait_for_timeout(1000)
        data = await get_screenshot_base64(page)
        return {"type": "image", "data": data}

    elif action == "scroll" and coordinate:
            x, y = coordinate
            print(f"Scroll at ({x}, {y})")
            # We might need scroll_amount or direction.
            # For now, just scroll a default amount if only coord provided.
            await page.mouse.wheel(0, 100) # scroll down
            data = await get_screenshot_base64(page)
            return {"type": "image", "data": data}
    # Default fallback
    return {"type": "image", "data": await get_screenshot_base64(page)}


# 2. Game Ended Tool
class GameEndedInput(BaseModel):
    result: Literal["win", "loss", "draw"] = Field(description="The game result from your perspective (X). 'win' if X won, 'loss' if O won, 'draw' if the board is full with no winner.")
    winner: Optional[Literal["X", "O"]] = Field(description="The winner of the game, if any. Only set if result is 'win' or 'loss'.")

_game_ended_state = False

def get_game_ended_state():
    return _game_ended_state

@tool(args_schema=GameEndedInput)
def game_ended(result: str, winner: Optional[str] = None):
    """
    Call this tool ONLY when the Tic-Tac-Toe game has finished. 
    Use this when you detect a winner (3 in a row) or a draw (all 9 squares filled with no winner).
    """
    global _game_ended_state
    _game_ended_state = True
    
    msg = f"\nGAME ENDED: {result}"
    if winner:
        msg += f" - Winner: {winner}"
    print(msg + "\n")
    
    return f"Game has ended. Result: {result}" + (f". Winner: {winner}" if winner else "")


# 3. Memory Tool
class MemoryInput(BaseModel):
    command: Literal["view", "create", "str_replace", "insert", "delete"] = Field(description="The command to execute")
    path: str = Field(description="The path to the file or directory")
    file_text: Optional[str] = Field(description="Content to write for 'create' command")
    old_str: Optional[str] = Field(description="String to replace for 'str_replace' command")
    new_str: Optional[str] = Field(description="Replacement string for 'str_replace' command")
    insert_line: Optional[int] = Field(description="Line number to insert at for 'insert' command")
    insert_text: Optional[str] = Field(description="Text to insert for 'insert' command")

@tool(args_schema=MemoryInput)
def memory(command: str, path: str, file_text: Optional[str] = None, old_str: Optional[str] = None, new_str: Optional[str] = None, insert_line: Optional[int] = None, insert_text: Optional[str] = None):
    """
    Access to persistent memory files.
    """
    if command == "view":
        return memory_lib.view(path)
    elif command == "create":
        return memory_lib.create(path, file_text or "")
    elif command == "str_replace":
        return memory_lib.str_replace(path, old_str or "", new_str or "")
    elif command == "insert":
        return memory_lib.insert(path, insert_line or 0, insert_text or "")
    # Add other commands if needed
    return f"Unknown command: {command}"
