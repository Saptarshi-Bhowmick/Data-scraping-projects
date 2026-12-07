# Web Scraping swiggy using Python script.

For this task I wrote a python script to scrape all restaurants in this specific url:"https://www.swiggy.com/city/kolkata" to find an n(user defined) number of restaurants. 

## Table of contents 
- [Introduction](#introduction)
- [Process](#process)
- [scope of improvement](#scope-of-improvement)

## Introduction

To perform this scraping and acquire restaurant data I used the libraries selenium with webdriver to open chrome browser in the background so swiggy believes a real human is visiting the site and bypass bot detection. This is a fully automated process. Options from selenium.webdriver.chrome.options is used to configure chrome settings. For example in our case we ran it headlessly in the background.

I used the libarary BeautifulSoup to parse HTML quickly locate specific 'script' tags in the webpage source code. The libraries json was used to parse JSON strings from the HTML state and API payloads. Pandas is the library used to export the data acquired into a csv file. 'Time' was used to induce a pause/delay in our automation to avoid alerting swiggy and risking getting blocked. A delay makes it look like a human is still scrolling through the website naturally. 

## Process

I configured google chrome to run silently in background without opening a visible window and mimiced a full desktop screen resolution.
This way we ensure to bypass swiggy's detection systems.
As soon as chrome loads the page and captures the session cookies, chrome is killed to free up memory while retaining the cookies, which will prove to be useful later in the rest of the scraping process.

I created a session object that remembers cookies and headers across multiple requests.

I disguised our script as a regular chrome browser session running on windows by sending a user-agent string in our header. 

the function 'parse_card(card: dict) -> dict:' is used to extract the raw restaurant information and return a cleaner, uniform row for our dataset.

before any parsing of data with swiggy's json object, I used "def z_scrape(n: int) -> pd.DataFrame:" to accept target restaurant count n that I want to get. 

The function navigates to https://www.swiggy.com/city/kolkata. Swiggy serves an initial AWS WAF challenge script (challenge.js). I induced a 6-second sleep that gives Chrome enough time to execute the challenge, compute the aws-waf-token cookie, and automatically reload into the real page.
It further parses the browser's rendered DOM and then locates the Next.js preloaded state script tag where the initial Server-Side Rendered (SSR) data lives.
Finally the function parses the raw JSON text from inside the 'script' tag into a Python dictionary.

I used nextOffset and widgetOffset. These are dynamic pagination cursors (analogous to page numbers) telling Swiggy where the next batch should begin.

In 'fetch_script' I passed a multiline string of javascript code to chrome via execute_async_script().

This script is an in-browser API dispatcher.

Its sole job is to execute a client-side HTTP POST request to Swiggy’s internal pagination endpoint (/api/seo/getListing) from inside the running Chrome browser, fetch the next 15 restaurant cards, and hand the resulting JSON back to Python.

Because it runs inside Chrome rather than in Python:

Chrome automatically attaches the cryptographic aws-waf-token cookie.
It shares Chrome’s genuine TLS/HTTP2 connection.
To Swiggy’s firewall, this request looks 100% like a real user scrolling down the webpage. 

After the fetch succeeds, it extracts the new batch of restaurant information and parses them. 

After n target has been reached, the loop closes and the final list is exported to a csv via pandas.


## scope of improvement

In the future, I would like to make this more automated and GUI friendly. Right now I can only use one specific URL and API endpoint to scrape restaurants from Kolkata only. I would prefer to make it on a larger scope in three major phases. A phase to specifically scrape all regions specified in swiggy and the second phase where we take any one region from the first phase scraping to scrape all restaurant information. The third phase will take advantage of the previous two phases to scrape all food items and it's information in each restaurant that was scraped.


