from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
from bs4 import BeautifulSoup
from .keyword_density import calculate_all_densities

class SERPScraper:
    def __init__(self):
        self.driver = None
    
    def init_driver(self):
        """Initialize SeleniumBase driver"""
        if not self.driver:
            self.driver = Driver(uc=True, headless=False)
        return self.driver
    
    def close_driver(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def scrape_google_search_results(self, url, keyword):
        """
        Scrape top 10 organic search results from Google SERP
        Avoid social media and focus on organic websites
        """
        driver = self.init_driver()
        results = []
        
        try:
            driver.get(url)
            time.sleep(3)  # Wait for page load
            
            # Social media domains to avoid
            social_domains = [
                'youtube.com', 'linkedin.com', 'twitter.com', 'facebook.com',
                'instagram.com', 'reddit.com', 'wikipedia.org', 'tiktok.com',
                'pinterest.com', 'snapchat.com'
            ]
            
            # Find organic search results
            search_results = driver.find_elements(By.CSS_SELECTOR, 'div.g')
            
            position = 1
            for result in search_results:
                if len(results) >= 10:
                    break
                
                try:
                    # Extract URL
                    link_element = result.find_element(By.CSS_SELECTOR, 'a')
                    result_url = link_element.get_attribute('href')
                    
                    # Skip if social media
                    if any(domain in result_url for domain in social_domains):
                        continue
                    
                    # Skip if not a valid URL
                    if not result_url or not result_url.startswith('http'):
                        continue
                    
                    results.append({
                        'position': position,
                        'url': result_url
                    })
                    position += 1
                    
                except Exception as e:
                    continue
            
            return results
            
        except Exception as e:
            print(f"Error scraping Google search: {str(e)}")
            return []
    
    def scrape_website_content(self, url, keyword):
        """
        Scrape website content and calculate keyword density
        """
        driver = self.init_driver()

        try:
            driver.get(url)
            time.sleep(2)

            # Get page source
            html_content = driver.page_source

            # Calculate densities
            data = calculate_all_densities(html_content, keyword)
            data['url'] = url

            return data

        except Exception as e:
            print(f"Error scraping website {url}: {str(e)}")
            return None

    def scrape_google_maps_results(self, url, keyword):
        """
        Scrape top 10 Google Maps listings with detailed information
        """
        driver = self.init_driver()
        results = []

        try:
            driver.get(url)
            time.sleep(5)  # Wait for Maps results to load

            # Scroll to load more results
            for _ in range(3):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

            # Find map listings - try multiple selectors
            listings = driver.find_elements(By.CSS_SELECTOR, 'div.Nv2PK, div[role="article"], div.lI9IFe')

            for idx, listing in enumerate(listings[:10]):
                if len(results) >= 10:
                    break

                try:
                    # Extract listing name - try multiple selectors
                    name = ""
                    try:
                        name_elem = listing.find_element(By.CSS_SELECTOR, 'div.qBF1Pd, h3, div.fontHeadlineSmall')
                        name = name_elem.text if name_elem else ""
                    except:
                        pass

                    if not name:
                        continue

                    # Extract rating and reviews
                    rating = 0.0
                    reviews = 0
                    try:
                        rating_elem = listing.find_element(By.CSS_SELECTOR, 'span.MW4etd, span[role="img"]')
                        rating_text = rating_elem.get_attribute('aria-label') or rating_elem.text
                        # Extract number from text like "4.5 stars" or "4.5"
                        import re
                        rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                        if rating_match:
                            rating = float(rating_match.group(1))
                    except:
                        pass

                    try:
                        reviews_elem = listing.find_element(By.CSS_SELECTOR, 'span.UY7F9, span.fontBodyMedium')
                        reviews_text = reviews_elem.text if reviews_elem else "0"
                        # Extract number from text like "(123)" or "123 reviews"
                        reviews_match = re.search(r'(\d+)', reviews_text.replace(',', ''))
                        if reviews_match:
                            reviews = int(reviews_match.group(1))
                    except:
                        pass

                    # Try to click on listing to get more details
                    website = ""
                    description = ""
                    posts = []

                    try:
                        # Click on the listing
                        listing.click()
                        time.sleep(2)

                        # Try to find website
                        try:
                            website_elem = driver.find_element(By.CSS_SELECTOR, 'a[data-item-id="authority"]')
                            website = website_elem.get_attribute('href') or ""
                        except:
                            pass

                        # Try to find description/about
                        try:
                            desc_elem = driver.find_element(By.CSS_SELECTOR, 'div.PYvSYb, div[class*="description"]')
                            description = desc_elem.text if desc_elem else ""
                        except:
                            pass

                        # Try to find recent posts
                        try:
                            post_elements = driver.find_elements(By.CSS_SELECTOR, 'div[class*="post"], div.update')[:10]
                            posts = [post.text for post in post_elements if post.text]
                        except:
                            pass

                    except Exception as e:
                        print(f"Could not get detailed info for listing: {str(e)}")

                    # Calculate keyword densities
                    from .keyword_density import calculate_keyword_density

                    results.append({
                        'position': idx + 1,
                        'name': name,
                        'rating': rating,
                        'reviews': reviews,
                        'website': website,
                        'description': description,
                        'posts': posts,
                        'densities': {
                            'name': calculate_keyword_density(name, keyword),
                            'description': calculate_keyword_density(description, keyword),
                            'posts': calculate_keyword_density(' '.join(posts), keyword)
                        }
                    })

                except Exception as e:
                    print(f"Error processing listing {idx}: {str(e)}")
                    continue

            return results

        except Exception as e:
            print(f"Error scraping Google Maps: {str(e)}")
            return []

    def scrape_custom_url(self, url, keyword):
        """
        Scrape a custom URL for comparison with search results
        """
        return self.scrape_website_content(url, keyword)

