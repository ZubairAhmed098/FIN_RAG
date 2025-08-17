import selenium.webdriver as webdriver
from selenium.webdriver.chrome.service import Service
import time
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_website_old(wesite):
    print("Launching chrome browser...")

    chrome_driver_path = "./chromedriver.exe"
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # optional: remove to debug visibly
    driver = webdriver.Chrome(service=Service(chrome_driver_path), options=options)

    try:
        driver.get(wesite)
        print("Waiting for subscription table to load...")
        try:
            # Wait for the key table to load (contains text: 'Investor Category')
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//table[contains(., 'Investor Category')]"))
            )
            print("Table detected, collecting page source...")
        except:
            print("Timeout: Could not detect expected content.")
            with open("failed_page_dump.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            raise
        html = driver.page_source
        return html

    finally:
        driver.quit()


def scrape_website(wesite):
    print("Launcing chrome browser...")

    chrome_driver_path = "./chromedriver.exe"
    options = webdriver.ChromeOptions()
    #options.add_argument("--headless=new")  # Use new headless for better JS rendering
    #options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(service=Service(chrome_driver_path), options=options)

    try:
        driver.get(wesite)
        print("page loaded...")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)
        html = driver.page_source
        time.sleep(5)

        with open("failed_page_dump.html", "w", encoding="utf-8") as f:
            f.write(html)
        return html
    finally:
        driver.quit()

def extract_body_content(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    body_content = soup.body
    if body_content:
        return str(body_content)
    return ""

def clean_body_content_old(body_content):
    soup = BeautifulSoup(body_content, "html.parser")
    for script_or_style in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        script_or_style.extract()

    cleaned_content = soup.get_text(separator="\n")
    cleaned_content = "\n".join(line.strip() for line in cleaned_content.splitlines() if line.strip())

    return cleaned_content

def clean_body_content(body_content):
    soup = BeautifulSoup(body_content, "html.parser")

    # Remove noise
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        tag.decompose()

    # Extract readable text sections
    text_parts = []

    # 1. Append readable visible text
    visible_text = soup.get_text(separator="\n", strip=True)
    visible_text = "\n".join(line.strip() for line in visible_text.splitlines() if line.strip())
    text_parts.append("== Text Content ==\n" + visible_text)

    # 2. Append tables separately in readable form
    tables = soup.find_all("table")
    for idx, table in enumerate(tables, start=1):
        rows = []
        for row in table.find_all("tr"):
            cells = row.find_all(["td", "th"])
            cell_text = [cell.get_text(strip=True) for cell in cells]
            if cell_text:
                rows.append("\t".join(cell_text))
        if rows:
            text_parts.append(f"\n== Table {idx} ==\n" + "\n".join(rows))

    return "\n\n".join(text_parts)


def split_dom_content(dom_content, max_length=6000):
    return[
            dom_content[i:i+max_length] for i in range(0, len(dom_content), max_length)
    ]

