from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import pandas as pd
from bs4 import BeautifulSoup
import re

URL = "https://www.google.com/maps/search/restaurants+in+kolkata"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36"
}

# 1. Configure Chrome options for headless execution
option = Options()
option.add_argument("--headless=new")

def parse_card(card_soup) -> dict:
    #Parses restaurant details from a Google Maps place card HTML element.
    place_link  = card_soup.select_one("a.hfpxzc")
    name = place_link.get("aria-label")
    
    # Extract unique Google Place ID from the anchor href
    href = place_link.get("href", "")
    id_match = re.search(r"!19s(ChIJ[^?&!]+)", href) or re.search(r"!1s(0x[0-9a-fA-F]+:0x[0-9a-fA-F]+)", href)
    place_id = id_match.group(1) if id_match else None
    
    # Rating & reviews count
    rating_1 = card_soup.find("span", class_="MW4etd")
    rating = rating_1.get_text(strip=True)
    
    reviews_match = re.search(r"\(([\d,]+)\)", card_soup.get_text()) or re.search(r"()", "")
    reviews_count = reviews_match.group(1).replace(",", "")
    
    # Category, Price tier, and Address
    text_rows = card_soup.find_all("div", class_="W4Efsd")
    category = None
    price_tier = None
    address = None
    
    if len(text_rows) >= 2:
        parts = [p.strip() for p in text_rows[1].get_text(separator=" · ").split("·") if p.strip()]
        cleaned_parts = [p for p in parts if not re.search(r"^[\ue000-\uf8ff\s]+$", p) and p not in ["·", "•", ""]]
        
        category = cleaned_parts[0] if cleaned_parts else None
        address = cleaned_parts[1] if len(cleaned_parts) > 1 else None
        
        # Reduced block: removing the rupee sign if found
        for p in cleaned_parts:
            if "₹" in p:
                price_tier = p.replace("₹", "").strip()

    return {
        "id": place_id,
        "restaurant_name": name,
        "category": category,
        "rating": rating,
        "rating_count": reviews_count,
        "price_tier": price_tier,
        "address": address,
    }

def g_scrape(n: int = 50) -> pd.DataFrame:

    print(f"Opening Google Maps Places search: {URL}...")
    driver = webdriver.Chrome(options=option)
    # Apply headers via Chrome DevTools Protocol
    driver.execute_cdp_cmd("Network.setExtraHTTPHeaders", {"headers": headers})
    
    driver.get(URL)
    time.sleep(5)  # Allow Google Maps to load the map and feed

    try:
        feed = driver.find_element(By.XPATH, "//div[@role='feed']")
    except Exception:
        print("Error: Could not locate the Google Maps feed container.")
        driver.quit()
        return pd.DataFrame()

    seen_names = set()
    items = []
    step = 0
    max_steps = 40
    unchanged_streak = 0

    print("Beginning dynamic scroll pagination...")
    while len(items) < n and step < max_steps:
        step += 1
        prev_count = len(items)
        
        soup = BeautifulSoup(driver.page_source, "html.parser")
        card_elements = soup.select("div[class*='Nv2PK']")
        
        for card in card_elements:
            parsed = parse_card(card)
            name = parsed.get("restaurant_name")
            if name and name not in seen_names:
                seen_names.add(name)
                items.append(parsed)
                
        print(f"Step {step}: Collected {len(items)}/{n} unique restaurants.")
        
        if len(items) >= n:
            break
            
        if "You've reached the end of the list" in driver.page_source:
            print("Reached the end of Google Maps results.")
            break

        if len(items) == prev_count:
            unchanged_streak += 1
            if unchanged_streak >= 5:
                print("No new results streaming after repeated scrolls. Concluding scrape.")
                break
        else:
            unchanged_streak = 0

        # Scroll feed: scroll last card into view + send PAGE_DOWN
        cards_selenium = feed.find_elements(By.CSS_SELECTOR, "div[class*='Nv2PK']")
        if cards_selenium:
            driver.execute_script("arguments[0].scrollIntoView(true);", cards_selenium[-1])
            feed.send_keys(Keys.PAGE_DOWN)
            
        time.sleep(2.0)

    driver.quit()

    # Save directly via pandas without os module
    csv_path = "google_restaurants_kolkata.csv"
    df = pd.DataFrame(items[:n])
    df.to_csv(csv_path, index=False, encoding="utf-8")
    print(f"Successfully scraped {len(df)} restaurants. Saved directly to '{csv_path}'.")
    return df

if __name__ == "__main__":
    n = 50
    df = g_scrape(n)
