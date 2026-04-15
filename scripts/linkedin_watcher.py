"""
LinkedIn Watcher Module

Monitors LinkedIn for notifications, messages, and engagement.
Can auto-post business content to generate sales leads.

Uses Playwright for browser automation.

⚠️ Note: Be aware of LinkedIn's terms of service for automation.

Usage:
    python linkedin_watcher.py Vault [--action monitor|post] [--content "text"]
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from base_watcher import BaseWatcher

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Warning: Playwright not installed.")
    print("Install with: pip install playwright && playwright install chromium")


class LinkedInNotification:
    """Represents a LinkedIn notification."""
    
    def __init__(self, notification_type: str, actor: str, content: str,
                 timestamp: str, keywords_matched: List[str] = None):
        self.notification_type = notification_type  # message, connection, engagement
        self.actor = actor
        self.content = content
        self.timestamp = timestamp
        self.keywords_matched = keywords_matched or []
        self.id = f"{actor}_{timestamp}"
    
    def __repr__(self) -> str:
        return f"LinkedInNotification(type={self.notification_type}, actor={self.actor})"


class LinkedInWatcher(BaseWatcher):
    """
    Watches LinkedIn for notifications and can auto-post content.
    
    Features:
    - Monitor notifications
    - Detect lead keywords in messages
    - Auto-post business content
    - Track engagement
    """
    
    DEFAULT_KEYWORDS = ['pricing', 'quote', 'service', 'interested', 'demo', 'pricing', 'cost']
    LINKEDIN_URL = 'https://www.linkedin.com'
    
    def __init__(self, vault_path: str, session_path: Optional[str] = None,
                 check_interval: int = 300, keywords: List[str] = None,
                 headless: bool = False, auto_post: bool = False):
        """
        Initialize the LinkedIn Watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            session_path: Path to store browser session (default: auto)
            check_interval: Seconds between checks (default: 300 = 5 min)
            keywords: List of keywords to filter (default: DEFAULT_KEYWORDS)
            headless: Run browser in headless mode (default: False)
            auto_post: Enable auto-posting (default: False)
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")
        
        super().__init__(vault_path, check_interval)
        
        # Set session path
        if session_path:
            self.session_path = Path(session_path)
        else:
            if sys.platform == 'win32':
                self.session_path = Path.home() / 'AppData' / 'Roaming' / 'linkedin_session'
            elif sys.platform == 'darwin':
                self.session_path = Path.home() / 'Library' / 'Application Support' / 'linkedin_session'
            else:
                self.session_path = Path.home() / '.config' / 'linkedin_session'
        
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        self.keywords = keywords or self.DEFAULT_KEYWORDS
        self.headless = headless
        self.auto_post = auto_post
        
        # Force non-headless on first run for login
        if self.headless:
            self.logger.warning("Headless mode enabled - ensure you're already logged in")
        
        self.logger.info(f"Session path: {self.session_path}")
        self.logger.info(f"Keywords: {', '.join(self.keywords)}")
        self.logger.info(f"Headless: {self.headless}")
    
    def check_for_updates(self) -> List[LinkedInNotification]:
        """
        Check LinkedIn for new notifications/messages.
        
        Returns:
            List of new LinkedInNotification objects
        """
        new_notifications = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=self.headless,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                self.logger.info("Loading LinkedIn...")
                page.goto(self.LINKEDIN_URL, timeout=60000)
                
                # Wait for page to load
                try:
                    page.wait_for_selector('[data-control-name="nav_digest"]', timeout=30000)
                    self.logger.info("LinkedIn loaded successfully")
                except PlaywrightTimeout:
                    self.logger.warning("LinkedIn timeout - may need login")
                    try:
                        page.wait_for_selector('[data-control-name="nav_digest"]', timeout=120000)
                    except PlaywrightTimeout:
                        self.logger.error("Login required - please log in manually")
                        browser.close()
                        return []
                
                # Small delay for content to load
                page.wait_for_timeout(3000)
                
                # Check for notifications
                notifications = self._get_notifications(page)
                
                for notif in notifications:
                    if not self.is_processed(notif.id):
                        # Check for lead keywords
                        matched_keywords = self._check_keywords(notif.content)
                        if matched_keywords:
                            notif.keywords_matched = matched_keywords
                        
                        new_notifications.append(notif)
                        self.mark_processed(notif.id)
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f"Error checking LinkedIn: {e}")
        
        if new_notifications:
            self.logger.info(f"Found {len(new_notifications)} new notification(s)")
        
        return new_notifications
    
    def _get_notifications(self, page) -> List[LinkedInNotification]:
        """Get recent notifications from LinkedIn."""
        notifications = []
        
        try:
            # Try to click notifications bell
            try:
                notif_bell = page.query_selector('[data-control-name="nav_digest"]')
                if notif_bell:
                    notif_bell.click()
                    page.wait_for_timeout(2000)
            except:
                pass
            
            # Get notification items
            notif_items = page.query_selector_all('.notifications-list__item')
            
            for item in notif_items[:5]:  # Limit to 5 recent
                try:
                    # Extract actor name
                    actor_elem = item.query_selector('.notification-card__actor-name')
                    actor = actor_elem.inner_text() if actor_elem else "Unknown"
                    
                    # Extract content
                    content_elem = item.query_selector('.notification-card__message')
                    content = content_elem.inner_text() if content_elem else ""
                    
                    # Determine type
                    notif_type = "general"
                    if "message" in content.lower():
                        notif_type = "message"
                    elif "connection" in content.lower():
                        notif_type = "connection"
                    elif "liked" in content.lower() or "commented" in content.lower():
                        notif_type = "engagement"
                    
                    notif = LinkedInNotification(
                        notification_type=notif_type,
                        actor=actor,
                        content=content,
                        timestamp=datetime.now().isoformat()
                    )
                    notifications.append(notif)
                    
                except Exception as e:
                    self.logger.debug(f"Error parsing notification: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error getting notifications: {e}")
        
        return notifications
    
    def _check_keywords(self, text: str) -> List[str]:
        """Check if text contains any keywords."""
        text_lower = text.lower()
        matched = []
        
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                matched.append(keyword)
        
        return matched
    
    def post_content(self, page, content: str, hashtags: List[str] = None) -> bool:
        """
        Post content to LinkedIn.
        
        Args:
            page: Playwright page object
            content: Post content
            hashtags: List of hashtags to append
            
        Returns:
            True if successful
        """
        try:
            # Navigate to post creation
            page.goto(f"{self.LINKEDIN_URL}/feed/update", timeout=60000)
            page.wait_for_timeout(3000)
            
            # Find and fill post box
            post_box = page.query_selector('[data-placeholder-text*="Start a post"]')
            if post_box:
                post_box.fill(content)
                
                # Add hashtags
                if hashtags:
                    content += "\n\n" + " ".join(hashtags)
                    post_box.fill(content)
                
                page.wait_for_timeout(1000)
                
                # Click post button
                post_button = page.query_selector('button:has-text("Post")')
                if post_button:
                    post_button.click()
                    page.wait_for_timeout(3000)
                    
                    self.logger.info("Post published successfully")
                    return True
                else:
                    self.logger.error("Post button not found")
                    return False
            else:
                self.logger.error("Post box not found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error posting: {e}")
            return False
    
    def create_action_file(self, notification: LinkedInNotification) -> Optional[Path]:
        """
        Create an action file for a LinkedIn notification.
        
        Args:
            notification: The LinkedInNotification to create an action file for
            
        Returns:
            Path to the created action file
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_actor = "".join(c for c in notification.actor if c.isalnum() or c in ' -_')[:30]
            
            if notification.notification_type == "message":
                filename = f"LINKEDIN_MSG_{timestamp}_{safe_actor}.md"
            elif notification.notification_type == "connection":
                filename = f"LINKEDIN_CONN_{timestamp}_{safe_actor}.md"
            else:
                filename = f"LINKEDIN_{notification.notification_type.upper()}_{timestamp}_{safe_actor}.md"
            
            filepath = self.needs_action / filename
            
            content = f"""---
type: linkedin_{notification.notification_type}
actor: {notification.actor}
received: {notification.timestamp}
keywords_matched: {', '.join(notification.keywords_matched) if notification.keywords_matched else 'none'}
priority: {'high' if notification.keywords_matched else 'normal'}
status: pending
---

# LinkedIn {notification.notification_type.title()}: {notification.actor}

## Notification Details
- **Type:** {notification.notification_type.title()}
- **From:** {notification.actor}
- **Received:** {datetime.fromisoformat(notification.timestamp).strftime("%Y-%m-%d %H:%M")}

## Content

{notification.content}

"""
            
            if notification.keywords_matched:
                content += f"""
## Keywords Detected

🎯 **Lead indicators found:** {', '.join(notification.keywords_matched)}

This appears to be a potential sales lead. Consider:
- Responding promptly
- Scheduling a call/demo
- Sending pricing information

"""
            
            content += f"""
## Suggested Actions

- [ ] Review notification
- [ ] Respond if needed
- [ ] Add to CRM if lead
- [ ] Mark as done

## AI Analysis

```
Add analysis here...
```

## Notes

```
Add notes here...
```

---
*Created by LinkedInWatcher v0.1 (Silver Tier)*
"""
            
            filepath.write_text(content, encoding='utf-8')
            
            # Create metadata file
            self.create_metadata_file(filepath, {
                'actor': notification.actor,
                'type': notification.notification_type,
                'keywords': notification.keywords_matched,
                'content_preview': notification.content[:100]
            })
            
            self.logger.info(f"Created action file: {filename}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None


def main():
    """Main entry point for the LinkedIn Watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='LinkedIn Watcher - Monitor LinkedIn and auto-post content'
    )
    parser.add_argument(
        'vault_path',
        help='Path to your Obsidian vault'
    )
    parser.add_argument(
        '--action',
        choices=['monitor', 'post'],
        default='monitor',
        help='Action to perform (default: monitor)'
    )
    parser.add_argument(
        '--content',
        help='Post content (for --action post)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=300,
        help='Seconds between checks (default: 300)'
    )
    parser.add_argument(
        '--keywords',
        default='pricing,quote,service,interested,demo,cost',
        help='Comma-separated keywords for lead detection'
    )
    parser.add_argument(
        '--session-path',
        help='Path to store browser session'
    )
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run browser in headless mode'
    )
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {args.vault_path}")
        sys.exit(1)
    
    # Parse keywords
    keywords = [k.strip() for k in args.keywords.split(',')]
    
    if args.action == 'post':
        if not args.content:
            print("Error: --content required for post action")
            sys.exit(1)
        
        # Post mode
        print(f"[LinkedIn] Posting content...")
        # In full implementation, this would post to LinkedIn
        print("Post functionality requires LinkedIn authentication")
        
    else:
        # Monitor mode
        try:
            watcher = LinkedInWatcher(
                str(vault_path),
                session_path=args.session_path,
                check_interval=args.interval,
                keywords=keywords,
                headless=args.headless
            )
            
            print(f"[LinkedIn Watcher] Starting...")
            print(f"   Vault: {vault_path}")
            print(f"   Session: {watcher.session_path}")
            print(f"   Keywords: {', '.join(keywords)}")
            print(f"   Interval: {args.interval}s")
            print(f"   Headless: {args.headless}")
            print(f"")
            print(f"   First run: Log in when browser opens")
            print(f"   Monitoring LinkedIn for notifications...")
            print(f"   Press Ctrl+C to stop.")
            print(f"")
            
            watcher.run()
            
        except KeyboardInterrupt:
            print(f"\n\n[LinkedIn Watcher] Stopped.")
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
