"""
WhatsApp Watcher Module

Monitors WhatsApp Web for new messages containing urgent keywords.
Uses Playwright for browser automation to access WhatsApp Web.

Note: This uses WhatsApp Web automation. Be aware of WhatsApp's terms of service.

Usage:
    python whatsapp_watcher.py /path/to/vault [--keywords "urgent,asap,invoice"]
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


class WhatsAppMessage:
    """Represents a WhatsApp message."""
    
    def __init__(self, chat_name: str, from_number: str, message_text: str,
                 timestamp: str, keywords_matched: List[str] = None):
        self.chat_name = chat_name
        self.from_number = from_number
        self.message_text = message_text
        self.timestamp = timestamp
        self.keywords_matched = keywords_matched or []
        self.id = f"{chat_name}_{timestamp}"
    
    def __repr__(self) -> str:
        return f"WhatsAppMessage(chat={self.chat_name}, text={self.message_text[:30]}...)"


class WhatsAppWatcher(BaseWatcher):
    """
    Watches WhatsApp Web for urgent messages.
    
    When urgent messages are detected:
    1. Extract message details
    2. Create action file in Needs_Action folder
    3. Track message to avoid reprocessing
    """
    
    DEFAULT_KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'emergency']
    WHATSAPP_URL = 'https://web.whatsapp.com'
    
    def __init__(self, vault_path: str, session_path: Optional[str] = None,
                 check_interval: int = 30, keywords: List[str] = None,
                 headless: bool = False):
        """
        Initialize the WhatsApp Watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            session_path: Path to store browser session (default: auto)
            check_interval: Seconds between checks (default: 30)
            keywords: List of keywords to filter (default: DEFAULT_KEYWORDS)
            headless: Run browser in headless mode (default: False)
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not installed")
        
        super().__init__(vault_path, check_interval)
        
        # Set session path
        if session_path:
            self.session_path = Path(session_path)
        else:
            # Default session path based on OS
            if sys.platform == 'win32':
                self.session_path = Path.home() / 'AppData' / 'Roaming' / 'whatsapp_session'
            elif sys.platform == 'darwin':
                self.session_path = Path.home() / 'Library' / 'Application Support' / 'whatsapp_session'
            else:
                self.session_path = Path.home() / '.config' / 'whatsapp_session'
        
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        self.keywords = keywords or self.DEFAULT_KEYWORDS
        self.headless = headless
        
        self.logger.info(f"Session path: {self.session_path}")
        self.logger.info(f"Keywords: {', '.join(self.keywords)}")
        self.logger.info(f"Headless: {self.headless}")
    
    def check_for_updates(self) -> List[WhatsAppMessage]:
        """
        Check WhatsApp Web for new urgent messages.
        
        Returns:
            List of new WhatsAppMessage objects
        """
        new_messages = []
        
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
                
                # Navigate to WhatsApp Web
                self.logger.info("Loading WhatsApp Web...")
                page.goto(self.WHATSAPP_URL, timeout=60000)
                
                # Wait for chat list to load
                try:
                    page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                    self.logger.info("WhatsApp Web loaded successfully")
                except PlaywrightTimeout:
                    self.logger.warning("WhatsApp Web timeout - may need QR scan")
                    # Wait longer for QR scan
                    try:
                        page.wait_for_selector('[data-testid="chat-list"]', timeout=120000)
                    except PlaywrightTimeout:
                        self.logger.error("QR code not scanned - aborting")
                        browser.close()
                        return []
                
                # Small delay for content to load
                page.wait_for_timeout(2000)
                
                # Find unread chats
                unread_chats = self._find_unread_chats(page)
                
                for chat in unread_chats:
                    try:
                        # Extract chat info
                        chat_info = self._extract_chat_info(page, chat)
                        
                        if chat_info:
                            # Check for keywords
                            matched_keywords = self._check_keywords(chat_info['text'])
                            
                            if matched_keywords:
                                msg = WhatsAppMessage(
                                    chat_name=chat_info['name'],
                                    from_number=chat_info.get('number', ''),
                                    message_text=chat_info['text'],
                                    timestamp=datetime.now().isoformat(),
                                    keywords_matched=matched_keywords
                                )
                                
                                if not self.is_processed(msg.id):
                                    new_messages.append(msg)
                                    self.mark_processed(msg.id)
                        
                    except Exception as e:
                        self.logger.debug(f"Error processing chat: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            self.logger.error(f"Error checking WhatsApp: {e}")
        
        if new_messages:
            self.logger.info(f"Found {len(new_messages)} urgent message(s)")
        
        return new_messages
    
    def _find_unread_chats(self, page) -> List:
        """Find unread chats in the chat list."""
        try:
            # Look for unread indicators
            unread_selectors = [
                '[aria-label*="unread"]',
                '[data-testid="unread-chat-title"]',
                'span[title*="unread"]'
            ]
            
            for selector in unread_selectors:
                try:
                    chats = page.query_selector_all(selector)
                    if chats:
                        return chats[:5]  # Limit to 5 unread chats
                except:
                    continue
            
            # Fallback: get all chats and check manually
            all_chats = page.query_selector_all('[data-testid="chat-list"] [role="row"]')
            return all_chats[:10] if all_chats else []
            
        except Exception as e:
            self.logger.debug(f"Error finding unread chats: {e}")
            return []
    
    def _extract_chat_info(self, page, chat_element) -> Optional[Dict]:
        """Extract information from a chat element."""
        try:
            # Get chat name
            name_elem = chat_element.query_selector('[data-testid="chat-name"]')
            name = name_elem.inner_text() if name_elem else "Unknown"
            
            # Get last message
            msg_elem = chat_element.query_selector('[data-testid="last-message"]')
            text = msg_elem.inner_text() if msg_elem else ""
            
            # Try alternative selectors
            if not text:
                msg_elem = chat_element.query_selector('span:last-child')
                text = msg_elem.inner_text() if msg_elem else ""
            
            return {
                'name': name,
                'text': text,
                'number': ''  # WhatsApp Web doesn't always show numbers
            }
            
        except Exception as e:
            self.logger.debug(f"Error extracting chat info: {e}")
            return None
    
    def _check_keywords(self, text: str) -> List[str]:
        """Check if text contains any keywords."""
        text_lower = text.lower()
        matched = []
        
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                matched.append(keyword)
        
        return matched
    
    def create_action_file(self, message: WhatsAppMessage) -> Optional[Path]:
        """
        Create an action file for a WhatsApp message.
        
        Args:
            message: The WhatsAppMessage to create an action file for
            
        Returns:
            Path to the created action file
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_name = "".join(c for c in message.chat_name if c.isalnum() or c in ' -_')[:30]
            filename = f"WHATSAPP_{timestamp}_{safe_name}.md"
            filepath = self.needs_action / filename
            
            content = f"""---
type: whatsapp
from: {message.from_number}
chat_name: {message.chat_name}
received: {message.timestamp}
keywords_matched: {', '.join(message.keywords_matched)}
priority: high
status: pending
---

# WhatsApp Message: {message.chat_name}

## Sender Information
- **Chat:** {message.chat_name}
- **From:** {message.from_number or 'Unknown'}
- **Received:** {datetime.fromisoformat(message.timestamp).strftime("%Y-%m-%d %H:%M")}

## Message Content

{message.message_text}

## Keywords Detected

{', '.join(message.keywords_matched)}

## Suggested Actions

- [ ] Reply to sender
- [ ] Take required action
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
*Created by WhatsAppWatcher v0.1 (Silver Tier)*
"""
            
            filepath.write_text(content, encoding='utf-8')
            
            # Create metadata file
            self.create_metadata_file(filepath, {
                'chat_name': message.chat_name,
                'from': message.from_number,
                'keywords': message.keywords_matched,
                'message_preview': message.message_text[:100]
            })
            
            self.logger.info(f"Created action file: {filename}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None


def main():
    """Main entry point for the WhatsApp Watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='WhatsApp Watcher - Monitor WhatsApp Web for urgent messages'
    )
    parser.add_argument(
        'vault_path',
        help='Path to your Obsidian vault'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Seconds between checks (default: 30)'
    )
    parser.add_argument(
        '--keywords',
        default='urgent,asap,invoice,payment,help,emergency',
        help='Comma-separated keywords to filter'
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
    
    # Create and run watcher
    try:
        watcher = WhatsAppWatcher(
            str(vault_path),
            session_path=args.session_path,
            check_interval=args.interval,
            keywords=keywords,
            headless=args.headless
        )
        
        print(f"[WhatsApp Watcher] Starting...")
        print(f"   Vault: {vault_path}")
        print(f"   Session: {watcher.session_path}")
        print(f"   Keywords: {', '.join(keywords)}")
        print(f"   Interval: {args.interval}s")
        print(f"   Headless: {args.headless}")
        print(f"")
        print(f"   First run: Scan QR code when browser opens")
        print(f"   Monitoring WhatsApp Web for urgent messages...")
        print(f"   Press Ctrl+C to stop.")
        print(f"")
        
        watcher.run()
        
    except KeyboardInterrupt:
        print(f"\n\n[WhatsApp Watcher] Stopped.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
