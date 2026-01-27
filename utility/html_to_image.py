import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import base64, time

def html_to_image(html_string, output_path, width=1000, height=900):
    # Automatically install & match chromedriver
    chromedriver_autoinstaller.install()

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--window-size={width},{height}")

    driver = webdriver.Chrome(options=options)

    encoded = base64.b64encode(html_string.encode('utf-8')).decode('utf-8')
    driver.get("data:text/html;base64," + encoded)

    time.sleep(1)
    driver.save_screenshot(output_path)
    driver.quit()
    return output_path
