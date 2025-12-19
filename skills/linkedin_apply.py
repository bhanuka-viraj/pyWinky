from core.base_skill import BaseAgencySkill
from core.database import SessionLocal, JobApplication
from core.llm import llm
from playwright.sync_api import sync_playwright
import time
import random
from config import settings

class LinkedInApplySkill(BaseAgencySkill):
    def __init__(self):
        super().__init__("LinkedInApply")

    def execute(self, job_title: str, location: str = "Remote", count: int = 5):
        self.log(f"Starting job hunt for '{job_title}' in '{location}' (Target: {count})")
        
        with sync_playwright() as p:
            # Must use persistent context for LinkedIn login state
            browser = p.chromium.launch_persistent_context(
                user_data_dir=settings.USER_DATA_DIR,
                headless=settings.HEADLESS,
                args=settings.BROWSER_ARGS
            )
            
            page = browser.new_page()
            
            try:
                self.log("Navigating to LinkedIn Jobs...")
                page.goto("https://www.linkedin.com/jobs/")
                page.wait_for_timeout(3000)
                
                # Search
                self.log("Entering search criteria...")
                page.fill('input.jobs-search-box__text-input', job_title)
                # Location box handling might be tricky if pre-filled, so we usually just clear and type
                # For simplicity in this demo, we assume the user might need to adjust manually if auth fails or UI changes
                # But we try to type location.
                
                page.keyboard.press("Enter")
                page.wait_for_timeout(random.randint(3000, 5000))
                
                # Filter for Easy Apply (Visual or Selector)
                try:
                    page.click("button[aria-label='Easy Apply filter.']")
                    page.wait_for_timeout(2000)
                except:
                    self.log("Could not find Easy Apply filter automatically.")

                # Job List Loop
                jobs_applied = 0
                job_cards = page.locator(".job-card-container").all()
                
                for card in job_cards:
                    if jobs_applied >= count:
                        break
                        
                    card.click()
                    page.wait_for_timeout(2000)
                    
                    # Check for Easy Apply button
                    if page.locator("button.jobs-apply-button").count() > 0:
                        page.click("button.jobs-apply-button")
                        self.log("Clicked Easy Apply.")
                        
                        # Form Filling Logic
                        # This is complex. We'll use Moondream to check for "Submit" vs "Next"
                        
                        max_steps = 5
                        for _ in range(max_steps):
                            page.wait_for_timeout(2000)
                            
                            # Screenshot for analysis
                            screenshot_path = "linkedin_step.png"
                            page.screenshot(path=screenshot_path)
                            
                            prompt = "Is there a 'Submit Application' button, a 'Next' button, or a 'Review' button? Reply with just the button name or 'None'."
                            action = llm.ask_moondream(screenshot_path, prompt)
                            self.log(f"Visual Action Guidance: {action}")
                            
                            if "Submit" in action or "submit" in action.lower():
                                # Try clicking via text locator based on vision
                                page.click("text=Submit application")
                                self.log("Submitted application!", level="success")
                                jobs_applied += 1
                                self._save_application("Unknown Company", job_title, "https://linkedin.com")
                                break
                            elif "Next" in action or "next" in action.lower():
                                page.click("text=Next")
                            elif "Review" in action or "review" in action.lower():
                                page.click("text=Review")
                            else:
                                # Look for DOM elements if vision is unsure
                                if page.locator("button[aria-label='Submit application']").count() > 0:
                                     page.click("button[aria-label='Submit application']")
                                     self.log("Submitted application via DOM!", level="success")
                                     jobs_applied += 1
                                     break
                                else:
                                    self.log("Unknown state. Closing modal.")
                                    page.keyboard.press("Escape") # Close modal
                                    break
                                    
                    else:
                        self.log("Not an Easy Apply job.")
                        
            except Exception as e:
                self.log(f"Error: {e}", level="error")
                
            finally:
                browser.close()
                
    def _save_application(self, company, role, url):
        session = SessionLocal()
        try:
            app = JobApplication(company=company, role=role, job_url=url)
            session.add(app)
            session.commit()
        except:
            pass
        finally:
            session.close()
