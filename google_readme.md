# Web Scraping Google Maps Places using Python script.

For this task I wrote a python script to scrape all restaurants in this specific url: "https://www.google.com/maps/search/restaurants+in+kolkata" to find an n (user defined) number of restaurants.

## Table of contents 
- [Introduction](#introduction)
- [Process](#process)
- [scope of improvement](#scope-of-improvement)

## Introduction

To perform this scraping and acquire restaurant data I used the library Selenium with WebDriver to open Chrome browser in the background so Google Maps believes a real human is visiting the site and to bypass bot detection. This is a fully automated process. `Options` from `selenium.webdriver.chrome.options` is used to configure Chrome settings; in our case, we ran it headlessly in the background using `--headless=new`.

Instead of running into Google Search's aggressive bot blocker (`google.com/sorry/index`), our script targets the dedicated Google Maps Places search endpoint (`/maps/search/...`), which cleanly renders dynamic place listings. Custom HTTP headers including a standard desktop `User-Agent` are injected directly into Chrome's network layer via the Chrome DevTools Protocol (CDP).

I used the library BeautifulSoup to parse HTML and quickly locate place card containers inside the rendered DOM. The `re` (regular expressions) library was used to extract the unique Google Place ID from place URLs, extract review counts, and strip out custom Unicode glyphs/icons. Pandas is the library used to export the acquired data directly into a CSV file without requiring the `os` module. `time.sleep()` and Selenium's `Keys.PAGE_DOWN` were used to induce pauses and simulate natural user scrolling, allowing Google Maps' virtualized feed to stream new restaurant cards continuously without triggering anti-bot protections.

## Process

I configured Google Chrome to run silently in the background without opening a visible window using `--headless=new`.

I disguised our automated browser as a regular Chrome browser running on Windows by dispatching a custom `User-Agent` header using Chrome DevTools Protocol (`Network.setExtraHTTPHeaders`). This ensures the scraper navigates Google Maps with realistic browser fingerprints.

The function `parse_card(card_soup) -> dict` is used to extract raw restaurant information from individual card elements and return a clean, structured dictionary for our dataset:
- **`id`**: Extracts the unique Google Place ID (`!19sChIJ...` or hex Feature ID) directly from the card link's `href` attribute using regular expressions.
- **`restaurant_name`**: Extracted directly from the anchor tag's `aria-label`.
- **`rating`**: Extracted from `span.MW4etd`.
- **`rating_count`**: Extracted by matching parenthesized review counts from card text.
- **`category` & `address`**: Parsed and separated from secondary text rows (`div.W4Efsd`), filtering out Google's internal icon font codes (Unicode Private Use Area).
- **`price_tier`**: Extracted and simplified by removing the rupee symbol (`₹`) if present.

The main function `g_scrape(n: int = 50) -> pd.DataFrame` controls the execution:
1. It launches headless Chrome and navigates to `https://www.google.com/maps/search/restaurants+in+kolkata`.
2. It pauses for 5 seconds to let Google Maps mount the map interface and initialize the feed element (`//div[@role='feed']`).
3. Google Maps uses a virtualized DOM list where standard `scrollTop = scrollHeight` does not stream new entries. To solve this, the script executes a dual-action scrolling mechanism:
   - Locates the last visible card in the feed and scrolls it into view using JavaScript (`arguments[0].scrollIntoView(true);`).
   - Sends a `PAGE_DOWN` keystroke directly to the feed container element (`feed.send_keys(Keys.PAGE_DOWN)`).
4. In each scrolling loop, BeautifulSoup parses the refreshed DOM snapshot. Newly visible restaurant cards are parsed, and unique names are tracked in a `seen_names` set to prevent duplicates.
5. A stagnation counter tracks whether new restaurants are loading; if repeated scrolls yield no new items or if the `"You've reached the end of the list"` banner appears, the loop exits safely.
6. Once the user-specified target count `n` is reached, the browser driver is terminated.
7. Finally, the collected records are loaded into a Pandas DataFrame and saved directly to `"Google scraping workflow\google_restaurants_kolkata.csv"` with UTF-8 encoding.

## scope of improvement

In the future, I would like to make this more automated and versatile. Right now the script is configured for one specific search query and city (Kolkata). Improvements include:
1.  Allowing users to pass any search term (e.g., cafes, bakeries, pharmacies) and city/coordinates as a simple GUI.
2. Click through each place's Place ID URL to scrape in-depth metadata, such as phone numbers, operating hours, peak visit times, full customer reviews, website links, and menu URLs.
3. Expand into a multi-phase pipeline where Phase 1 gathers all neighborhoods/pin codes in a city, Phase 2 scrapes all listings across those zones, and Phase 3 extracts detailed reviews and attributes for each venue.
