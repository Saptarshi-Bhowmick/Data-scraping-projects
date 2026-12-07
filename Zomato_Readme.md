# Web Scraping Zomato using Python script.

For this task I wrote a python script to scrape all restaurants in this specific url:"https://www.zomato.com/kolkata/restaurants" to find an n(user defined) number of restaurants. 

## Table of contents 
- [Introduction](#introduction)
- [Process](#process)
- [scope of improvement](#scope-of-improvement)

## Introduction

To perform this scraping and acquire restaurant data I used the libraries selenium with webdriver to open chrome browser in the background so zomato believes a real human is visiting the site and bypass bot detection. This is a fully automated process. Options from selenium.webdriver.chrome.options is used to configure chrome settings. For example in our case we ran it headlessly in the background.

the libraries json was used to parse and work with json data from zomato to export the data from json to csv. Pandas is the library used to export the data into a csv file. 'Time' was used to induce a pause/delay in our automation to avoid alerting zomato and risking getting blocked. A delay makes it look like a human is still scrolling through the website naturally. 

## Process

I configured google chrome to run silently in background without opening a visible window and mimiced a full desktop screen resolution.
This way we ensure to bypass Zomato's detection systems.
As soon as chrome loads the page and captures the 24 session cookies, chrome is killed to free up memory while retaining the cookies, which will prove to be useful later in the rest of the scraping process.

I created a session object that remembers cookies and headers across multiple requests.

I disguised our script as a regular chrome browser session running on windows by sending a user-agent string in our header. 

the function parse_card() is used to extract the information wanted from the json object sent by Zomato. 

before any parsing of data with zomato's json object, we use "def z_scrape(n: int) -> pd.DataFrame:" to extract the json object and all the data in it and sent to "parse_card()" to start the parsing.

## scope of improvement

In the future, I would like to make this more automated and GUI friendly. Right now I can only use one specific URL and API endpoint to scrape restaurants from Kolkata only. I would prefer to make it on a larger scope in three major phases. A phase to specifically scrape all regions specified in Zomato and the second phase where we take any one region from the first phase scraping to scrape all restaurant information. The third phase will take advantage of the previous two phases to scrape all food items and it's information in each restaurant that was scraped.


