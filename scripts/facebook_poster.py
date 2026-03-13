#!/usr/bin/env python3
"""
Facebook/Instagram Poster - AI Employee
Posts updates to Facebook and Instagram using Playwright
"""
from playwright.sync_api import sync_playwright
import time
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def post_to_facebook(draft_text, image_path=None):
    """Post to Facebook"""
    logger.info("Starting Facebook post...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        try:
            # Navigate to Facebook
            logger.info("Navigating to Facebook...")
            page.goto('https://www.facebook.com', wait_until='networkidle', timeout=60000)
            
            print("\n📝 FACEBOOK POSTER")
            print("=" * 50)
            print("1. Login to Facebook if not already logged in")
            print("2. Wait for home page to load")
            print("3. Script will auto-fill the post")
            print("\nPost content:")
            print("-" * 50)
            print(draft_text[:200] + "..." if len(draft_text) > 200 else draft_text)
            print("-" * 50)
            
            # Wait for user to be ready
            input("\nPress Enter when you're on Facebook home page...")
            
            # Click create post
            try:
                logger.info("Clicking create post...")
                page.click('[data-testid="create-post"]', timeout=10000)
                time.sleep(2)
            except Exception as e:
                logger.warning(f"Could not click create post: {e}")
                print("Manual: Click 'What's on your mind?' box")
                time.sleep(3)
            
            # Fill post content
            logger.info("Filling post content...")
            # Try different selectors for post editor
            selectors = [
                '[data-testid="post-creation-editor"]',
                '[placeholder="What\'s on your mind?"]',
                'div[contenteditable="true"][role="textbox"]',
                '[aria-label="What\'s on your mind?"]',
            ]
            
            filled = False
            for selector in selectors:
                try:
                    page.fill(selector, draft_text)
                    logger.info(f"Successfully filled using selector: {selector}")
                    filled = True
                    break
                except:
                    continue
            
            if not filled:
                print("⚠️ Auto-fill failed. Please paste manually:")
                print(draft_text)
                input("Press Enter after pasting...")
            
            # Upload image if provided
            if image_path:
                try:
                    logger.info(f"Uploading image: {image_path}")
                    page.locator('input[type="file"]').set_input_files(image_path)
                    time.sleep(2)
                except Exception as e:
                    logger.warning(f"Could not upload image: {e}")
            
            print("\n✅ Post content filled!")
            print("Click 'Post' button manually or wait for auto-post...")
            
            # Auto-post (uncomment to enable)
            # try:
            #     page.click('[data-testid="react-composer-post-button"]')
            #     logger.info("Post submitted!")
            # except Exception as e:
            #     logger.warning(f"Could not auto-post: {e}")
            
            input("\nPress Enter to close browser...")
            
        except Exception as e:
            logger.error(f"Facebook post error: {e}")
            page.screenshot(path="facebook_error.png")
            print(f"Error screenshot saved: facebook_error.png")
        finally:
            browser.close()
            logger.info("Browser closed")


def post_to_instagram(draft_text, image_path=None):
    """Post to Instagram"""
    logger.info("Starting Instagram post...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        try:
            # Navigate to Instagram
            logger.info("Navigating to Instagram...")
            page.goto('https://www.instagram.com', wait_until='networkidle', timeout=60000)
            
            print("\n📝 INSTAGRAM POSTER")
            print("=" * 50)
            print("1. Login to Instagram if not already logged in")
            print("2. Script will help create a new post")
            
            input("\nPress Enter when logged in...")
            
            # Click create post (+)
            try:
                logger.info("Opening create post...")
                # New Instagram UI
                page.click('div[role="button"]:has-text("New")', timeout=10000)
                time.sleep(2)
            except:
                try:
                    page.click('[aria-label="New post"]', timeout=10000)
                    time.sleep(2)
                except:
                    print("Manual: Click the + (New) button")
                    time.sleep(3)
            
            # Upload image (required for Instagram)
            if image_path:
                try:
                    logger.info(f"Uploading image: {image_path}")
                    page.locator('input[type="file"]').set_input_files(image_path)
                    time.sleep(3)
                    
                    # Click Next
                    page.click('div:has-text("Next")', timeout=10000)
                    time.sleep(2)
                    
                    # Add caption
                    page.fill('textarea[aria-label="Write a caption..."]', draft_text)
                    time.sleep(1)
                    
                    # Click Next again
                    page.click('div:has-text("Next")', timeout=10000)
                    time.sleep(2)
                    
                    print("\n✅ Post ready!")
                    print("Click 'Share' to publish")
                    
                except Exception as e:
                    logger.error(f"Image upload error: {e}")
                    print("⚠️ Instagram requires an image. Please add manually.")
            else:
                print("⚠️ Instagram requires an image. Please add manually.")
            
            input("\nPress Enter to close browser...")
            
        except Exception as e:
            logger.error(f"Instagram post error: {e}")
            page.screenshot(path="instagram_error.png")
            print(f"Error screenshot saved: instagram_error.png")
        finally:
            browser.close()
            logger.info("Browser closed")


if __name__ == "__main__":
    # Sample draft for hackathon update
    draft = """🚀 AI Employee - Hackathon Update!

Just completed Silver Tier in my AI Employee project! 🥈

Building a local-first, privacy-focused AI agent that works as your 24/7 digital employee:

✅ Gmail integration - Auto-processes emails
✅ WhatsApp integration - Urgent message detection
✅ LinkedIn auto-posting - Draft & publish updates
✅ Odoo ERP integration - Invoice generation
✅ CEO Briefings - Weekly automated reports

No cloud dependencies. Your data stays yours. 🔒

This isn't just another chatbot – it's an AI employee that learns your business!

Built with ❤️ in Karachi! 🇵🇰

#AI #Automation #Hackathon #AIEmployee #LocalFirst #Privacy"""

    image = None  # Add path if you have an image
    
    print("\n" + "=" * 50)
    print("📱 SOCIAL MEDIA POSTER")
    print("=" * 50)
    print("1. Facebook Post")
    print("2. Instagram Post")
    print("3. Both")
    
    choice = input("\nSelect option (1/2/3): ").strip()
    
    if choice in ['1', '3']:
        post_to_facebook(draft, image)
    
    if choice in ['2', '3']:
        post_to_instagram(draft, image)
    
    print("\n✅ All posts completed!")
