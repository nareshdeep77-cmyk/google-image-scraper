import os
import re
import time
import base64
import requests
import pandas as pd
from PIL import Image
from io import BytesIO
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver


def scrape_images(query, num_images=10):
    folder_name = f"images_{query.replace(' ', '_')}"
    os.makedirs(folder_name, exist_ok=True)

    driver = setup_driver()

    # Step 1: Google Images try karein (anti-detection ke saath)
    search_url = f"https://www.google.com/search?q={query}&tbm=isch&hl=en"
    driver.get(search_url)
    time.sleep(3)

    # Agar Google consent popup aaye toh Accept karein
    try:
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for btn in buttons:
            if "accept" in btn.text.lower() or "agree" in btn.text.lower():
                btn.click()
                time.sleep(2)
                break
    except Exception:
        pass

    for _ in range(3):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1.5)

    all_imgs = driver.find_elements(By.TAG_NAME, "img")
    print(f"Google par total img tags mile: {len(all_imgs)}")

    # Step 2: Agar Google CAPTCHA/block kare (img tags < 5), toh Bing Images use karein
    source_engine = "Google Images"
    if len(all_imgs) < 5:
        print("Google ne CAPTCHA/block lagaya hai — Bing Images par switch kar rahe hain...")
        source_engine = "Bing Images"
        bing_url = f"https://www.bing.com/images/search?q={query}&form=HDRSC2"
        driver.get(bing_url)
        time.sleep(3)
        for _ in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
        all_imgs = driver.find_elements(By.TAG_NAME, "img")
        print(f"Bing par total img tags mile: {len(all_imgs)}")

    records = []
    count = 0
    seen_urls = set()

    for img in all_imgs:
        if count >= num_images:
            break
        try:
            src = img.get_attribute("src") or img.get_attribute("data-src")
            if not src or src in seen_urls:
                continue
            seen_urls.add(src)

            image_obj = None
            source_url = ""

            if src.startswith("data:image/"):
                header, encoded = src.split(",", 1)
                img_bytes = base64.b64decode(encoded)
                image_obj = Image.open(BytesIO(img_bytes))
                source_url = "base64_inline"

            elif src.startswith("http") and not any(x in src for x in ["google.com/images", "gstatic.com/images", "bing.com/rp"]):
                response = requests.get(src, timeout=6, headers={"User-Agent": "Mozilla/5.0"})
                image_obj = Image.open(BytesIO(response.content))
                source_url = src

            if image_obj:
                width, height = image_obj.size
                if width < 100 or height < 100:
                    continue

                count += 1
                file_name = f"{query.replace(' ', '_')}_{count}.jpg"
                file_path = os.path.join(folder_name, file_name)
                image_obj.convert("RGB").save(file_path, "JPEG")

                records.append({
                    "image_id": count,
                    "keyword": query,
                    "engine": source_engine,
                    "file_name": file_name,
                    "width": width,
                    "height": height,
                    "aspect_ratio": round(width / height, 2),
                    "source_url": source_url
                })
                print(f"[{count}/{num_images}] Saved: {file_name} ({width}x{height})")

        except Exception:
            continue

    driver.quit()

    df = pd.DataFrame(records)
    csv_path = os.path.join(folder_name, "image_metadata.csv")
    df.to_csv(csv_path, index=False)
    print(f"\nSuccess! {count} images aur metadata CSV '{folder_name}' folder mein save ho gayi hain.")


if __name__ == "__main__":
    search_term = input("Kaunsi images download karni hain? Keyword likhein: ")
    total = int(input("Kitni images chahiye? (e.g., 10): "))
    scrape_images(search_term, total)