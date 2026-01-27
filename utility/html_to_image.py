from playwright.sync_api import sync_playwright

def html_to_image(html_content: str, output_path: str,
                  width: int = 1200, height: int = 900,
                  device_scale: float = 1.5):
    """
    Renders HTML string to an image using Playwright Chromium.

    :param html_content: Full HTML string including body and styling
    :param output_path: Output image path (e.g., /tmp/alert.png)
    :param width: viewport width (px)
    :param height: viewport height (px)
    :param device_scale: 1.0 = normal, >1 = sharper text
    """

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=device_scale
        )

        # Render HTML
        page.set_content(html_content, wait_until="networkidle")

        # Screenshot full page (even if scrollable)
        page.screenshot(path=output_path, full_page=True)
        
        browser.close()
