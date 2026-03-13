#!/usr/bin/env python3
"""
X (Twitter) Poster - AI Employee
Posts updates to X using Playwright
"""
from playwright.sync_api import sync_playwright
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def post_to_x(draft_text, image_path=None):
    """Post to X (Twitter)"""
    logger.info("Starting X (Twitter) post...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        try:
            # Navigate to X/Twitter
            logger.info("Navigating to X.com...")
            page.goto('https://twitter.com', wait_until='networkidle', timeout=60000)
            
            print("\n📝 X (TWITTER) POSTER")
            print("=" * 50)
            print("1. Login to X if not already logged in")
            print("2. Script will auto-fill the tweet")
            print("\nTweet content:")
            print("-" * 50)
            print(draft_text[:200] + "..." if len(draft_text) > 200 else draft_text)
            print("-" * 50)
            print(f"Character count: {len(draft_text)}/280")
            
            # Wait for user to be ready
            input("\nPress Enter when you're logged in to X...")
            
            # Click compose tweet
            try:
                logger.info("Clicking compose tweet...")
                # Try different selectors for compose button
                selectors = [
                    '[data-testid="tweetButton-inline"]',
                    '[data-testid="SideNav_NewTweet"]',
                    'a[href="/compose/tweet"]',
                    '[aria-label="Tweet"]',
                ]
                
                clicked = False
                for selector in selectors:
                    try:
                        page.click(selector, timeout=5000)
                        logger.info(f"Clicked using selector: {selector}")
                        clicked = True
                        break
                    except:
                        continue
                
                if not clicked:
                    print("Manual: Click the 'Post' or 'Tweet' button")
                    time.sleep(3)
                    
                time.sleep(2)
                
            except Exception as e:
                logger.warning(f"Could not click compose: {e}")
                print("Manual: Click the compose button")
                time.sleep(3)
            
            # Fill tweet content
            logger.info("Filling tweet content...")
            try:
                page.fill('[data-testid="tweetTextarea_0"]', draft_text)
                logger.info("Tweet content filled successfully")
                time.sleep(1)
            except Exception as e:
                logger.warning(f"Auto-fill failed: {e}")
                print("⚠️ Auto-fill failed. Please paste manually:")
                print(draft_text)
                input("Press Enter after pasting...")
            
            # Upload image if provided
            if image_path:
                try:
                    logger.info(f"Uploading image: {image_path}")
                    page.locator('input[type="file"]').set_input_files(image_path)
                    time.sleep(2)
                    logger.info("Image uploaded successfully")
                except Exception as e:
                    logger.warning(f"Could not upload image: {e}")
            
            # Check character count
            try:
                char_count = page.locator('[data-testid="sqp-input-counter"]').inner_text()
                logger.info(f"Character count: {char_count}")
            except:
                pass
            
            print("\n✅ Tweet ready!")
            print("Click 'Post' button to publish")
            
            # Auto-post (uncomment to enable)
            # try:
            #     page.click('[data-testid="tweetButton"]')
            #     logger.info("Tweet posted!")
            # except Exception as e:
            #     logger.warning(f"Could not auto-post: {e}")
            
            input("\nPress Enter to close browser...")
            
        except Exception as e:
            logger.error(f"X post error: {e}")
            page.screenshot(path="x_error.png")
            print(f"Error screenshot saved: x_error.png")
        finally:
            browser.close()
            logger.info("Browser closed")


def post_thread_to_x(tweets_list):
    """Post a thread to X"""
    logger.info("Starting X thread post...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        try:
            page.goto('https://twitter.com', wait_until='networkidle', timeout=60000)
            
            print("\n📝 X THREAD POSTER")
            print("=" * 50)
            print(f"Thread with {len(tweets_list)} tweets")
            
            input("\nPress Enter when logged in...")
            
            # First tweet
            page.fill('[data-testid="tweetTextarea_0"]', tweets_list[0])
            time.sleep(1)
            
            # Add tweets in thread
            for i, tweet in enumerate(tweets_list[1:], 1):
                try:
                    # Click "Add another post"
                    page.click('[aria-label="Add another post"]', timeout=10000)
                    time.sleep(1)
                    
                    # Fill next tweet
                    textareas = page.query_selector_all('[data-testid="tweetTextarea_0"]')
                    if len(textareas) > i:
                        textareas[i].fill(tweet)
                        logger.info(f"Tweet {i+1} filled")
                        time.sleep(1)
                except Exception as e:
                    logger.warning(f"Could not add tweet {i+1}: {e}")
                    break
            
            print("\n✅ Thread ready!")
            print("Click 'Post all' to publish the thread")
            
            input("\nPress Enter to close browser...")
            
        except Exception as e:
            logger.error(f"X thread error: {e}")
            page.screenshot(path="x_thread_error.png")
        finally:
            browser.close()


if __name__ == "__main__":
    # Sample tweet for hackathon update
    tweet = """🚀 AI Employee - Gold Tier Progress!

Building a local-first AI agent that works as your 24/7 digital employee:

✅ Gmail + WhatsApp watchers
✅ LinkedIn/Facebook/X auto-posting  
✅ Odoo invoice generation
✅ Weekly CEO briefings

No cloud. Full privacy. Real automation.

#AI #Hackathon #Automation"""

    # Sample thread
    thread = [
        "🧵 1/5 Just completed Gold Tier in my AI Employee hackathon project! Here's what I built...",
        
        "2/5 📧 Gmail Integration: Auto-watches your inbox, extracts important emails, creates action plans automatically. No more manual sorting!",
        
        "3/5 💬 WhatsApp Integration: Detects urgent messages using keyword analysis. Creates action files in Obsidian for follow-up.",
        
        "4/5 📊 Business Integration: Odoo ERP connected for invoice generation, client management, and financial tracking. All automated!",
        
        "5/5 🔒 Privacy-First: Everything runs locally. No cloud dependencies. Your data stays yours. Built with ❤️ in Karachi! 🇵🇰"
    ]
    
    print("\n" + "=" * 50)
    print("📱 X (TWITTER) POSTER")
    print("=" * 50)
    print("1. Single Tweet")
    print("2. Thread")
    print("3. Custom Tweet")
    
    choice = input("\nSelect option (1/2/3): ").strip()
    
    if choice == '1':
        post_to_x(tweet)
    elif choice == '2':
        post_thread_to_x(thread)
    elif choice == '3':
        custom = input("Enter your tweet: ")
        post_to_x(custom)
    else:
        print("Invalid choice")
    
    print("\n✅ X posting completed!")
