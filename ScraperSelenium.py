from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue

class GoogleMapsScraper:
    def __init__(self):
        self.chrome_options = Options()
        self.chrome_options.add_argument("--start-maximized")
        self.chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        self.chrome_options.add_argument("--disable-web-security")
        self.chrome_options.add_argument("--allow-running-insecure-content")
        
    def create_driver(self):
        """Create a new Chrome driver instance"""
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), 
            options=self.chrome_options
        )
        return driver
    
    def scroll_and_collect_links(self, driver, wait):
        """Scroll to load all business cards and collect their links"""
        try:
            scrollable_div = wait.until(EC.presence_of_element_located(
                (By.XPATH, '//div[contains(@aria-label, "Results for")]')
            ))
            
            business_links = set()
            last_count = 0
            scroll_attempts = 0
            max_scrolls = 15
            
            print("Starting to scroll and collect business links...")
            
            while scroll_attempts < max_scrolls:
                # Scroll down
                driver.execute_script('arguments[0].scrollTop = arguments[0].scrollHeight', scrollable_div)
                time.sleep(3)
                
                # Find all clickable business elements and extract their data-cid or href
                business_elements = driver.find_elements(By.XPATH, '//a[contains(@href, "/maps/place/")]')
                
                for element in business_elements:
                    try:
                        href = element.get_attribute('href')
                        if href and '/maps/place/' in href:
                            business_links.add(href)
                    except:
                        continue
                
                current_count = len(business_links)
                
                if current_count == last_count:
                    scroll_attempts += 1
                    print(f"Scroll attempt {scroll_attempts}/{max_scrolls} - Unique businesses: {current_count}")
                else:
                    scroll_attempts = 0
                    last_count = current_count
                    print(f"📜 Found new businesses... Total unique: {current_count}")
            
            print(f"Finished collecting links. Total unique businesses: {len(business_links)}")
            return list(business_links)
            
        except Exception as e:
            print(f"Error during scrolling: {e}")
            return []
    
    def safe_get(self, driver, xpath):
        """Safely extract text from element"""
        try:
            return driver.find_element(By.XPATH, xpath).text.strip()
        except:
            return "N/A"
    
    def get_website(self, driver):
        """Extract website URL"""
        try:
            return driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']").get_attribute('href')
        except:
            return "N/A"
    
    def get_phone(self, driver):
        """Extract phone number"""
        try:
            phone_btn = driver.find_element(By.CSS_SELECTOR, "button[data-item-id^='phone:tel:']")
            phone_text = phone_btn.text.strip()
            return phone_text.replace("\ue0b0", "").strip()
        except:
            return "N/A"
    
    def scrape_business_details(self, driver, wait, url, city, business_num, total_businesses):
        """Scrape details for a specific business URL"""
        try:
            print(f"🔍 [{city}] Processing business {business_num}/{total_businesses}...")
            driver.get(url)
            time.sleep(3)
            try:
                wait.until(EC.presence_of_element_located((By.XPATH, '//h1[contains(@class, "DUwDvf")]')))
            except:
                print(f"[{city}] Could not load business details for {url}")
                return None
            name = self.safe_get(driver, '//h1[contains(@class, "DUwDvf")]')
            if name == "N/A" or name == "":
                print(f"[{city}] Could not extract name, skipping...")
                return None
            try:
                rating = driver.find_element(By.XPATH, '//div[contains(@class, "F7nice")]//span/span[@aria-hidden="true"]').text
            except: 
                rating = "N/A"
            
            reviews = self.safe_get(driver,'//span[contains(text(), "reviews")]')
            business_type = self.safe_get(driver, '//button[contains(@jsaction, "category")]')
            address = self.safe_get(driver, '//button[contains(@data-item-id, "address")]/div/div[2]/div[1]')
            if address == "N/A":
                address = self.safe_get(driver, '//div[@class="Io6YTe fontBodyMedium kR99db fdkmkc "]')
            website = self.get_website(driver)
            phone = self.get_phone(driver)
            record = {
                "name": name,
                "address": address,
                "phone": phone,
                "website": website,
                "rating": rating,
                "reviews_count": reviews,
                "business_type": business_type,
                "email": "N/A",
                "city": city,
                "url": url
            }
            print(f"[{city}] Extracted: {record['name']} ({business_num}/{total_businesses})")
            return record
        except Exception as e:
            print(f"[{city}] Error extracting business {business_num}: {e}")
            return None
    def scrape_city(self, city):
        """Scrape software companies for a specific city"""
        print(f"🚀 Starting scraper for {city}...")
        driver = self.create_driver()
        wait = WebDriverWait(driver, 15)
        data = []
        seen_names = set()
        try:
            query = f"software companies in {city}"
            driver.get("https://www.google.com/maps")
            search = wait.until(EC.presence_of_element_located((By.ID, "searchboxinput")))
            search.send_keys(query)
            search.send_keys(Keys.ENTER)
            time.sleep(5)
            business_links = self.scroll_and_collect_links(driver, wait)
            total_businesses = len(business_links)
            if total_businesses == 0:
                print(f"No businesses found for {city}")
                return data
            print(f"Found {total_businesses} unique businesses for {city}")
            print(f"Starting detailed extraction for {city}...")
            for i, url in enumerate(business_links, 1):
                if url in [record.get('url') for record in data]:
                    continue
                record = self.scrape_business_details(driver, wait, url, city, i, total_businesses)
                if record and record['name'] not in seen_names:
                    seen_names.add(record['name'])
                    data.append(record)
                elif record:
                    print(f"[{city}] Duplicate found: {record['name']}, skipping...")
                time.sleep(1)
        
        except Exception as e:
            print(f"Error scraping {city}: {e}")
        finally:
            driver.quit()
            print(f"Completed scraping for {city}. Found {len(data)} unique businesses out of {len(business_links) if 'business_links' in locals() else 0} total.")
        return data

def main():
    """Main function to orchestrate parallel scraping"""
    cities = ["Gujranwala", "Lahore", "Islamabad"]
    scraper = GoogleMapsScraper()
    all_data = []
    print("Starting parallel scraping for multiple cities...")
    print(f"Cities to scrape: {', '.join(cities)}\n")
    with ThreadPoolExecutor(max_workers=3) as executor:
        future_to_city = {executor.submit(scraper.scrape_city, city): city for city in cities}
        for future in as_completed(future_to_city):
            city = future_to_city[future]
            try:
                city_data = future.result()
                all_data.extend(city_data)
                print(f"Successfully collected {len(city_data)} businesses from {city}")
            except Exception as e:
                print(f"Failed to scrape {city}: {e}")
    if all_data:
        df = pd.DataFrame(all_data)
        df = df.drop('url', axis=1, errors='ignore')
        df.drop_duplicates(subset=["name", "address"], inplace=True)
        df.reset_index(drop=True, inplace=True)
        df["index"] = df.index + 1
        df.to_csv("software_companies_multi_city.csv", index=False)
        for city in cities:
            city_df = df[df['city'] == city].copy()
            if not city_df.empty:
                city_df.to_csv(f"software_companies_{city.lower()}.csv", index=False)
                print(f"Saved {len(city_df)} businesses for {city}")
        print(f"\nScraping completed successfully!")
        print(f"Total businesses found: {len(df)}")
        print(f"Files saved:")
        print(f"software_companies_multi_city.csv (combined)")
        for city in cities:
            city_count = len(df[df['city'] == city])
            if city_count > 0:
                print(f"software_companies_{city.lower()}.csv ({city_count} businesses)")
    else:
        print("No data was collected from any city.")
if __name__ == "__main__":
    main()