from core.base_skill import BaseAgencySkill
from core.database import SessionLocal, Lead
from core.llm import llm
from playwright.sync_api import sync_playwright
import time
import random
from config import settings

class MapsScraperSkill(BaseAgencySkill):
    def __init__(self):
        super().__init__("MapsScraper")

    def execute(self, search_term: str, location: str = "", count: int = 20):
        self.log(f"Starting lead discovery for '{search_term}' in '{location}' (Target: {count})")
        
        full_query = f"{search_term} in {location}".strip()
        
        # CSV Setup
        import csv
        import os
        from datetime import datetime
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_term = "".join([c if c.isalnum() else "_" for c in full_query])
        csv_filename = f"{output_dir}/{safe_term}_{timestamp}.csv"
        
        # Initialize CSV with headers
        with open(csv_filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Name", "Address", "Phone", "Website", "Source"])
        
        self.log(f"Saving results to: {csv_filename}")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=settings.HEADLESS,
                args=settings.BROWSER_ARGS
            )
            context = browser.new_context()
            page = context.new_page()
            
            try:
                self.log("Navigating to Google Maps...")
                page.goto("https://www.google.com/maps")
                page.wait_for_timeout(random.randint(2000, 4000))
                
                # Input search term
                search_box_selector = "input#searchboxinput"
                page.wait_for_selector(search_box_selector)
                page.fill(search_box_selector, full_query)
                page.keyboard.press("Enter")
                
                self.log("Searching...")
                page.wait_for_selector('div[role="feed"]', timeout=15000)
                
                # Scroll and Extract Loop
                processed = set()
                leads_collected = 0
                
                while leads_collected < count:
                    # Scroll down the feed to load more items
                    page.hover('div[role="feed"]')
                    page.mouse.wheel(0, 1000)
                    page.wait_for_timeout(random.randint(1500, 2000))
                    
                    # Get all results in the feed
                    results = page.locator('div[role="article"]').all()
                    self.log(f"Found {len(results)} visible items...")
                    
                    for result in results:
                        if leads_collected >= count:
                            break
                            
                        # Get basic name from the list item first
                        aria_label = result.get_attribute("aria-label")
                        if not aria_label or aria_label in processed:
                            continue

                        try:
                            self.log(f"Inspecting: {aria_label}")
                            
                            # CLICK to open details
                            result.click()
                            page.wait_for_timeout(2000) # Wait for animation
                            
                            # Wait for details pane (usually role="main" or has identifying buttons)
                            try:
                                page.wait_for_selector('div[role="main"]', timeout=3000)
                            except:
                                self.log("Details pane did not load.", level="warning")
                                continue

                            # Extract Details
                            name = aria_label
                            
                            # Website
                            website = ""
                            try: 
                                website_loc = page.locator('a[data-item-id="authority"]')
                                if website_loc.count() > 0:
                                    website = website_loc.get_attribute("href")
                            except: pass

                            # Phone
                            phone = ""
                            try:
                                phone_loc = page.locator('button[data-item-id^="phone:tel:"]')
                                if phone_loc.count() > 0:
                                    phone = phone_loc.get_attribute("aria-label") 
                                    if phone:
                                         phone = phone.replace("Phone:", "").strip()
                            except: pass

                            # Address
                            address = ""
                            try:
                                address_loc = page.locator('button[data-item-id="address"]')
                                if address_loc.count() > 0:
                                    address = address_loc.get_attribute("aria-label")
                                    if address:
                                        address = address.replace("Address:", "").strip()
                            except: pass
                            
                            # Fallback Address
                            if not address:
                                try:
                                    address_text = page.locator('div[role="main"]').inner_text()
                                except: pass

                            self.log(f"Extracted: {name} | {phone} | {website}", level="success")

                            # Save to DB
                            self._save_lead(name, address, phone, website, "google_maps")
                            
                            # Save to CSV
                            try:
                                with open(csv_filename, mode='a', newline='', encoding='utf-8') as file:
                                    writer = csv.writer(file)
                                    writer.writerow([name, address, phone, website, "google_maps"])
                            except Exception as csv_err:
                                self.log(f"CSV Write Error: {csv_err}", level="error")
                            
                            # Go back to results
                            # User feedback: clicking close button clears search if targeting the wrong one.
                            # It's better to leave it open as the list is usually still accessible.
                            processed.add(name)
                            leads_collected += 1
                            
                        except Exception as e:
                            self.log(f"Error scraping item {aria_label}: {e}", level="warning")
                            continue

                    # Check end
                    if len(results) > 0 and "You have reached the end" in page.content():
                         self.log("End of list reached.", level="warning")
                         break

                         
            except Exception as e:
                self.log(f"Error during execution: {e}", level="error")
                page.screenshot(path="debug_error.png")
                
            finally:
                browser.close()
                self.log("Browser closed.")
    
    def _save_lead(self, name, address, phone, website, source):
        session = SessionLocal()
        try:
            # Check if exists
            exists = session.query(Lead).filter_by(name=name).first()
            if not exists:
                lead = Lead(
                    name=name, 
                    address=address, 
                    phone=phone,
                    website=website,
                    source=source
                )
                session.add(lead)
                session.commit()
            else:
                self.log(f"Skipping duplicate: {name}", level="info")
        except Exception as e:
            self.log(f"Failed to save lead: {e}", level="error")
        finally:
            session.close()
