import asyncio
from playwright.async_api import async_playwright

async def _html_to_image_async(html_content, output_path,
                               width=1200, height=900,
                               device_scale=1.5):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=device_scale
        )
        await page.set_content(html_content, wait_until="networkidle")
        await page.screenshot(path=output_path, full_page=True)
        await browser.close()

def html_to_image(html_content, output_path,
                  width=1200, height=900,
                  device_scale=1.5):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # Running inside async context -> schedule
            return asyncio.create_task(
                _html_to_image_async(html_content, output_path,
                                     width, height, device_scale)
            )
        else:
            # Normal synchronous call
            return loop.run_until_complete(
                _html_to_image_async(html_content, output_path,
                                     width, height, device_scale)
            )
    except RuntimeError:
        # No loop in this thread, create one:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(
            _html_to_image_async(html_content, output_path,
                                 width, height, device_scale)
        )
