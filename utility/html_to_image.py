import asyncio
from playwright.sync_api import sync_playwright

def html_to_image(html_content: str, output_path: str,
                  width: int = 1200, height: int = 900,
                  device_scale: float = 1.5):

    # 🔹 FIX: ensure a valid event loop exists (thread-safe)
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=device_scale
        )

        page.set_content(html_content, wait_until="networkidle")
        page.screenshot(path=output_path, full_page=True)
        browser.close()
