from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
def get_power_lotto_numbers():
    # ----- Create Chrome Driver -----
    chrome_options = Options()
    chrome_options.add_argument("--headless") # Run Chrome inheadless mode
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # Fix the issue where webdriver_manager returns a non-executable file
    raw_path = ChromeDriverManager().install()
    driver_dir = os.path.dirname(raw_path)
    driver_path = os.path.join(driver_dir, "chromedriver.exe")
    service = Service(driver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)
    try:
        # ----- Open the target webpage -----
        driver.get("https://www.taiwanlottery.com/")
        # Wait until the result-balls section is fully loaded
        WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR,
        "div.result-balls"))
        )
        # Parse HTML with BeautifulSoup
        soup = BeautifulSoup(driver.page_source, "html.parser")
    finally:
    # Always close the browser (success or failure)
        driver.quit()
    # ----- Parse Power Lottery numbers -----
    result_balls = soup.find_all("div", class_="result-balls")
    if len(result_balls) < 2:
        raise RuntimeError("Power Lotto section not found; the webpagestructure may have changed.")
    # The second result block usually corresponds to Power Lottery (index1)
    result_ball = result_balls[1]
    ball_numbers = result_ball.find_all("div", class_="ball")
    if len(ball_numbers) < 7:
        raise RuntimeError("Not enough ball numbers; the webpage structuremay have changed.")
    # First six numbers: Main numbers
    first_area = [ball.text.strip() for ball in ball_numbers[:6]]
    # Seventh number: Special number
    second_area = ball_numbers[6].text.strip()
    return first_area, second_area

from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    first_area, second_area = get_power_lotto_numbers()
    title = "lottery"
    description_1 = "第一區"
    description_2 = "第二區"
    return render_template('index.html', title=title, description_1=description_1,
                            description_2=description_2, items=first_area, second_area=second_area)



if __name__ == "__main__":
    app.run(debug=True)