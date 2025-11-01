# Google Maps Software Company Scraper

A Selenium-based web scraper that collects software company data from Google Maps across multiple cities in Pakistan.

## Features

- **Parallel Processing**: Scrapes multiple cities simultaneously using ThreadPoolExecutor
- **Automatic ChromeDriver Management**: Uses webdriver-manager to automatically handle ChromeDriver installation
- **Comprehensive Data Extraction**: Collects business name, address, phone, website, rating, reviews count, and business type
- **Duplicate Detection**: Prevents duplicate entries during collection
- **CSV Export**: Saves data in both individual city files and a combined dataset

## Cities Covered

1. **Gujranwala** - 115 software companies
2. **Lahore** - 121 software companies
3. **Islamabad** - 119 software companies

**Total**: 355 software companies

## Installation

### Prerequisites

- Python 3.7+
- Chrome browser installed
- pip (Python package manager)

### Dependencies

Install required packages:

```bash
pip install selenium webdriver-manager pandas
```

## Usage

### Basic Usage

Run the scraper:

```bash
python ScraperSelenium.py
```

The script will:
1. Search for "software companies" in each city on Google Maps
2. Scroll through results to collect all business links
3. Visit each business page to extract detailed information
4. Save data to CSV files

### Customization

To scrape different cities, modify the `cities` list in the `main()` function:

```python
cities = ["Your City 1", "Your City 2", "Your City 3"]
```

To adjust parallel workers, modify the `max_workers` parameter:

```python
with ThreadPoolExecutor(max_workers=3) as executor:  # Adjust number as needed
```

## Output Files

### Generated CSV Files

1. **software_companies_multi_city.csv** (58KB)
   - Combined dataset with all cities
   - Contains all collected software companies

2. **software_companies_gujranwala.csv** (19KB)
   - Gujranwala-specific data (115 companies)

3. **software_companies_lahore.csv** (19KB)
   - Lahore-specific data (121 companies)

4. **software_companies_islamabad.csv** (21KB)
   - Islamabad-specific data (119 companies)

### CSV Schema

Each CSV file contains the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| name | Business name | "Tech Solutions Pvt Ltd" |
| address | Full address | "Main Market, Lahore" |
| phone | Phone number | "(042) 1234567" |
| website | Website URL | "https://example.com" |
| rating | Star rating | "4.5" |
| reviews_count | Number of reviews | "123 reviews" |
| business_type | Business category | "Software company" |
| email | Email address | "N/A" (if not available) |
| city | City name | "Lahore" |
| index | Row number | 1, 2, 3... |

## How It Works

### 1. Link Collection Phase
- Navigates to Google Maps
- Searches for "software companies in [city]"
- Scrolls through results (up to 15 scroll attempts)
- Extracts all unique business links
- Stores links in a set to avoid duplicates

### 2. Data Extraction Phase
- Visits each business page
- Extracts detailed information using XPath selectors
- Handles missing data gracefully (returns "N/A")
- Applies duplicate detection by business name
- Saves data to list

### 3. Export Phase
- Combines all city data
- Removes duplicates based on name and address
- Adds sequential index column
- Exports to individual and combined CSV files

## Error Handling

The scraper includes robust error handling:

- **Missing Elements**: Returns "N/A" for unavailable data
- **Network Issues**: Continues processing other businesses
- **ChromeDriver Issues**: Auto-downloads correct version
- **Duplicate Detection**: Skips duplicate business names
- **Timeout Protection**: Uses WebDriverWait for element presence

## Configuration Options

### Chrome Options

Modify `chrome_options` in `__init__()`:

```python
self.chrome_options.add_argument("--start-maximized")
self.chrome_options.add_argument("--disable-blink-features=AutomationControlled")
self.chrome_options.add_argument("--disable-web-security")
self.chrome_options.add_argument("--allow-running-insecure-content")
```

### Wait Times

Adjust delays in the code:

```python
time.sleep(3)  # Page load wait
time.sleep(1)  # Between business processing
```

### Scroll Settings

Modify scroll behavior:

```python
max_scrolls = 15  # Maximum scroll attempts
```

## Performance

- **Parallel Processing**: 3 cities processed simultaneously
- **Rate Limiting**: 1-second delay between business processing
- **Efficient Link Collection**: Uses sets to prevent duplicates
- **Optimized Scrolling**: Stops when no new results found

## Sample Output

```csv
name,address,phone,website,rating,reviews_count,business_type,email,city,index
Tech Solutions Pvt Ltd,"Main Market, Lahore",(042) 1234567,https://techsolutions.com,4.5,123,Software company,N/A,Lahore,1
Software House,"Gulberg, Islamabad",051 123456,https://softwarehouse.pk,4.2,89,Software company,N/A,Islamabad,2
```

## Troubleshooting

### ChromeDriver Issues
- Ensure Chrome browser is updated
- webdriver-manager will auto-download compatible version
- Check internet connection for download

### No Data Collected
- Verify internet connection
- Check if Google Maps is accessible
- Ensure search query returns results

### Partial Data
- Some businesses may have missing information (normal)
- "N/A" indicates data was not available on the listing

## License

This project is for educational and research purposes only.

## Disclaimer

This scraper is for authorized use only. Users are responsible for:
- Complying with Google's Terms of Service
- Respecting rate limits and server resources
- Using data in accordance with applicable laws
- Obtaining proper permissions for commercial use

## Author

🤖 Generated with [Muhammad athar])

---

**Note**: The data collected represents information publicly available on Google Maps at the time of scraping and may change over time.
