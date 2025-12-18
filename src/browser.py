import asyncio
import base64
from typing import Optional
from playwright.async_api import async_playwright, Browser, Page, BrowserContext, ElementHandle

_playwright = None
_browser: Optional[Browser] = None
_context: Optional[BrowserContext] = None
_page: Optional[Page] = None

WIDTH = 1024
HEIGHT = 768

async def get_browser() -> Page:
    """
    Get the browser page instance, creating it if it doesn't exist.
    """
    global _playwright, _browser, _context, _page
    
    if _page:
        return _page

    if not _playwright:
        _playwright = await async_playwright().start()

    if not _browser:
        # headless=False so we can see it, similar to the TS version
        _browser = await _playwright.chromium.launch(headless=False)
    
    if not _context:
        _context = await _browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1,
        )
    
    if not _page:
        _page = await _context.new_page()
        await _page.goto("https://tic-tac-toe.bromann.dev/")
    
    return _page

async def get_screenshot_base64(page: Page) -> str:
    """
    Take a screenshot and return it as a base64 string (without data prefix).
    """
    screenshot_bytes = await page.screenshot(type='jpeg', quality=50)
    return base64.b64encode(screenshot_bytes).decode('utf-8')

async def close_browser():
    """
    Cleanup browser resources.
    """
    global _playwright, _browser, _context, _page
    
    if _page:
        await _page.close()
        _page = None
    
    if _context:
        await _context.close()
        _context = None

    if _browser:
        await _browser.close()
        _browser = None
        
    if _playwright:
        await _playwright.stop()
        _playwright = None
