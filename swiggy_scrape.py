from selenium import webdriver
import requests
from selenium.webdriver.chrome.options import Options 
import json
import time
import pandas as pd

# 1. Selenium session initialization
option = Options()
option.add_argument("--headless=new")
driver = webdriver.Chrome(options=option)
driver.get("https://www.swiggy.com/city/kolkata")
cookies = driver.get_cookies()
driver.quit()

# 2. Transfer cookies to requests session
session = requests.Session()
for c in cookies:
    session.cookies.set(c['name'], c['value'])

# Swiggy Kolkata listing API (using Kolkata coordinates)
URL = "https://www.swiggy.com/city/kolkata"
API_URL = "https://www.swiggy.com/dapi/restaurants/list/v5"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": URL,
}

def parse_card(card: dict) -> dict:
    info = card.get("info", {})
    rating_data = info.get("rating", {}) if isinstance(info.get("rating"), dict) else {}
    
    # Rating can be a float (delivery) or a dict with value & count (dineout)
    rating_val = info.get("avgRating") or rating_data.get("value")
    rating_cnt = info.get("totalRatingsString") or rating_data.get("count")
    
    return {
        "restaurant_name": info.get("name"),
        "cuisines": ", ".join(info.get("cuisines", [])),
        "rating": rating_val,
        "rating_count": rating_cnt,
        "average_price": info.get("costForTwo"),
        "locality": info.get("locality"),
    }

def s_scrape(n: int) -> pd.DataFrame:
    print(f"Fetching restaurants from {URL}...")
    
    # Coordinates for Kolkata (Central / Park Street area)
    params = {
        "lat": "22.5726",
        "lng": "88.3639",
        "is-seo-homepage-enabled": "true",
        "page_type": "DESKTOP_WEB_LISTING",
    }
    
    # Request the restaurant grid using the session with cookies
    res = session.get(API_URL, params=params, headers=headers)
    if res.status_code != 200:
        print(f"Failed to fetch data: HTTP {res.status_code}")
        return pd.DataFrame()
        
    data = res.json()
    items = []
    
    # Traverse Swiggy's widget cards to locate restaurant lists
    cards = data.get("data", {}).get("cards", [])
    for c in cards:
        grid = c.get("card", {}).get("card", {}).get("gridElements", {})
        restaurants = grid.get("infoWithStyle", {}).get("restaurants", [])
        for r in restaurants:
            items.append(parse_card(r))
            
    print(f"Extracted {len(items)} restaurants from primary grid.")
    
    # Save to CSV
    df = pd.DataFrame(items[:n])
    df.to_csv("Swiggy scraping workflow\swiggy_restaurants_kolkata.csv", index=False, encoding="utf-8")
    return df

if __name__ == "__main__":
    n = 100
    df = s_scrape(n)
    print(f"Scraped {len(df)} restaurants. Data saved to 'swiggy_restaurants_kolkata.csv'.")