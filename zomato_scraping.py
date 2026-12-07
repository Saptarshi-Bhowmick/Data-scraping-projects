from selenium import webdriver
import requests #importing the requests library to make HTTP requests to web pages and APIs.
from selenium.webdriver.chrome.options import Options 
import json
import time
import pandas as pd

#importing the Options class from selenium.webdriver.chrome.options to configure Chrome WebDriver options for headless browsing and other settings.

#assigning the Options class to a variable for easier reference
option = Options()
option.add_argument("--headless=new")  # Run Chrome in headless mode.
driver=webdriver.Chrome(options=option)  # Initialize the Chrome WebDriver with the specified options.
driver.get("https://www.zomato.com/kolkata/restaurants")  # Navigate to the Zomato Kolkata restaurants page.
cookies = driver.get_cookies()  # Retrieve cookies from the current session for later use in requests.
html_page = driver.page_source  # Get the HTML source of the current page.
driver.quit()  # Close the WebDriver and free memory.

session = requests.Session()  # Create a new requests session to maintain cookies and headers.
for c in cookies:
    session.cookies.set(c['name'], c['value'])  # Set each cookie in the requests session.

URL="https://www.zomato.com/kolkata/restaurants"  
API_URL="https://www.zomato.com/webroutes/search/home" #Found from network tab in inspect -> network tab ->filter by fetch/xhr ->clicking on the fetch called home and looking at it's header
headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36" #found in inspect -> network tab ->header of the fetch called home
}

def parse_card(card: dict) -> dict:
    info, order = card.get("info", {}), card.get("order", {})
    return {
        "restaurant_name": info.get("name"),
        "category": ", ".join(c.get("name") for c in info.get("cuisine", []) if c.get("name")),
        "rating": info.get("rating", {}).get("aggregate_rating"),
        "average_price": info.get("cft", {}).get("text"),
        "expected_delivery_time": order.get("deliveryTime") if isinstance(order, dict) else None,
    } 
#function created to parse the restaurant card and extract relevant information such as restaurant name, category, rating, average price, and expected delivery time.
#As a function it will be easier to call it multiple times in the code when needed.

def z_scrape(n: int)->pd.DataFrame:
    print(f"Fetching restaurants from {URL}...")
    session=requests.Session()  # Create a new requests session to maintain cookies and headers.
    res = session.get(URL, headers=headers)
    marker = 'JSON.parse("'
    start = res.text.find(marker) + len(marker)
    end=res.text.find('");',start)
    state=json.loads(json.loads('"' + res.text[start:end] + '"'))  # Extract and parse the JSON data embedded in the HTML response.

    search_page = next(iter(state["pages"]["search"].values()))
    sections = search_page["sections"]
    meta = sections.get("SECTION_SEARCH_META_INFO", {}).get("searchMetaData", {}) #searchMetaData contains information about the search results, including pagination details and applied filters.
    sub_type = state.get("pages", {}).get("current", {}).get("subType", "")
    loc = {k: v for k, v in state["location"]["currentLocation"].items() if k not in ("locationPrompt", "addressBlocker")}
    

    items = [parse_card(c) for c in sections.get("SECTION_SEARCH_RESULT", []) if c.get("type") == "restaurant"]
    #Cursor-based Pagination Loop
    while len(items)< n and meta.get("hasMore"):
        time.sleep(5) #delay to mimic human behaviour and avoid anti-scraping mechanism.
        payload = {"context": sub_type,
            "filters": json.dumps({"searchMetadata": meta, "dineoutAdsMetaData": {}, "appliedFilter": [], "urlParamsForAds": {}}),
            **loc
        }
        api_headers = {**headers, "Content-Type": "application/json", "Referer": URL, "x-zomato-csrft": session.cookies.get("csrf", "")}
        res=session.post(API_URL, json=payload, headers=api_headers)
        if res.status_code != 200:
            break
        data=res.json().get("sections", {})
        new_cards=[parse_card(c) for c in data.get("SECTION_SEARCH_RESULT", []) if c.get("type") == "restaurant"]
        if not new_cards:
            break
        items.extend(new_cards)
        meta=data.get("SECTION_SEARCH_META_INFO", {}).get("searchMetaData",{})

    df=pd.DataFrame(items[:n])
    df.to_csv("zomato_restaurants.csv", index=False,encoding="utf-8")  # Convert the list of restaurant data into a pandas DataFrame for easier manipulation and analysis.
    return df  # Return the DataFrame containing the scraped restaurant data.

if __name__ == "__main__":
    n=100
    df=z_scrape(n)  # Call the z_scrape function to execute the scraping workflow and store the result in a DataFrame.
    print(f"Scraped {len(df)} restaurants.")  # Print the DataFrame to the console for verification and inspection of the scraped data.