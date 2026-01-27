from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import base64, time

def html_to_image(html_string, output_path, width=1000, height=800):
    # Setup Chrome headless
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--window-size={width},{height}")
    options.add_argument("--hide-scrollbars")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    # Encode HTML as base64
    encoded_html = base64.b64encode(html_string.encode('utf-8')).decode('utf-8')
    driver.get("data:text/html;base64," + encoded_html)

    # Let JS render if needed
    time.sleep(0.8)

    # Save screenshot
    driver.save_screenshot(output_path)

    driver.quit()
    return output_path
