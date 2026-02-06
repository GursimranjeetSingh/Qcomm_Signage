import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import tempfile
import time
import os


def html_to_image(html_string, output_path, width=1000, height=900):
    # Ensure matching chromedriver
    chromedriver_autoinstaller.install()

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--window-size={width},{height}")

    # Optional but helpful for HTTPS assets
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--ignore-ssl-errors")

    driver = webdriver.Chrome(options=options)

    # Write HTML to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as f:
        f.write(html_string.encode("utf-8"))
        temp_html_path = f.name

    try:
        driver.get(f"file://{temp_html_path}")

        # Wait for images to load
        time.sleep(2)

        # DEBUG: check image load status
        images = driver.execute_script("""
            return Array.from(document.images).map(img => ({
                src: img.src,
                complete: img.complete,
                naturalWidth: img.naturalWidth
            }))
        """)
        print("Image load status:", images)

        driver.save_screenshot(output_path)

    finally:
        driver.quit()
        os.remove(temp_html_path)

    return output_path


# -------------------------
# QUICK TEST
# -------------------------
if __name__ == "__main__":
    test_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body { font-family: Arial; }
            img { width: 400px; border: 2px solid #ccc; }
        </style>
    </head>
    <body>
        <h2>HTML → Image Test</h2>
        <p>Image from beds.fnrc.gov.ae:</p>
        <img src="https://beds.fnrc.gov.ae/static/images/logo.png">
    </body>
    </html>
    """

    output = html_to_image(test_html, "output.png")
    print("Saved screenshot:", output)
