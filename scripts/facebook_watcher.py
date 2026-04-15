"""
Facebook Comment & Post Watcher - Gold Tier

Monitors Facebook Page for:
- New comments on posts
- New posts by others on your Page
- Messages

Creates action files in Needs_Action folder for AI to process.

Usage:
    python facebook_watcher.py Vault --interval 60
"""

import sys
import json
import logging
import requests
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('FacebookWatcher')


class FacebookWatcher:
    """Monitor Facebook Page for comments and interactions."""

    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize Facebook Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Facebook credentials
        self.page_access_token = os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN', '')
        self.page_id = os.getenv('FACEBOOK_PAGE_ID', '')
        self.app_secret = os.getenv('FACEBOOK_APP_SECRET', '')
        
        self.graph_api_version = 'v19.0'
        self.graph_api_base = f'https://graph.facebook.com/{self.graph_api_version}'
        
        # State tracking
        self.last_check = datetime.now()
        self.processed_comments = set()
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Facebook Watcher initialized for Page: {self.page_id}")

    def get_page_posts(self, limit: int = 10) -> List[Dict]:
        """Get recent posts from Page."""
        try:
            endpoint = f'{self.graph_api_base}/{self.page_id}/posts'
            params = {
                'access_token': self.page_access_token,
                'limit': limit,
                'fields': 'id,message,created_time,permalink_url,comments.limit(10)'
            }
            
            response = requests.get(endpoint, params=params, timeout=30)
            result = response.json()
            
            if 'data' in result:
                return result['data']
            return []
            
        except Exception as e:
            logger.error(f"Error getting posts: {e}")
            return []

    def get_post_comments(self, post_id: str) -> List[Dict]:
        """Get comments on a specific post."""
        try:
            endpoint = f'{self.graph_api_base}/{post_id}/comments'
            params = {
                'access_token': self.page_access_token,
                'fields': 'id,from,message,created_time,can_remove',
                'order': 'chronological'
            }
            
            response = requests.get(endpoint, params=params, timeout=30)
            result = response.json()
            
            if 'data' in result:
                return result['data']
            return []
            
        except Exception as e:
            logger.error(f"Error getting comments: {e}")
            return []

    def get_page_messages(self) -> List[Dict]:
        """Get messages from Page inbox."""
        try:
            endpoint = f'{self.graph_api_base}/{self.page_id}/conversations'
            params = {
                'access_token': self.page_access_token,
                'fields': 'messages,updated_time',
                'limit': 10
            }
            
            response = requests.get(endpoint, params=params, timeout=30)
            result = response.json()
            
            if 'data' in result:
                return result['data']
            return []
            
        except Exception as e:
            logger.error(f"Error getting messages: {e}")
            return []

    def check_for_new_comments(self) -> List[Dict]:
        """Check for new comments on all recent posts."""
        new_comments = []
        
        posts = self.get_page_posts(limit=5)
        
        for post in posts:
            post_id = post.get('id', '')
            post_message = post.get('message', '')[:100]
            
            comments = self.get_post_comments(post_id)
            
            for comment in comments:
                comment_id = comment.get('id', '')
                
                # Skip if already processed
                if comment_id in self.processed_comments:
                    continue
                
                # Check if comment is new (within last check interval)
                comment_time = comment.get('created_time', '')
                if comment_time:
                    try:
                        comment_datetime = datetime.fromisoformat(comment_time.replace('Z', '+00:00'))
                        if comment_datetime > self.last_check:
                            new_comments.append({
                                'comment_id': comment_id,
                                'post_id': post_id,
                                'post_message': post_message,
                                'from': comment.get('from', {}).get('name', 'Unknown'),
                                'message': comment.get('message', ''),
                                'created_time': comment_time,
                                'can_remove': comment.get('can_remove', False)
                            })
                            self.processed_comments.add(comment_id)
                    except:
                        pass
        
        self.last_check = datetime.now()
        return new_comments

    def create_action_file(self, comment: Dict) -> Path:
        """Create action file for new comment."""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"FACEBOOK_COMMENT_{timestamp}_{comment['comment_id'][:8]}.md"
        filepath = self.needs_action / filename
        
        content = f"""---
type: facebook_comment
comment_id: {comment['comment_id']}
post_id: {comment['post_id']}
from: {comment['from']}
received: {comment['created_time']}
priority: normal
status: pending
---

# Facebook Comment Received

## Comment Details
| Field | Value |
|-------|-------|
| **From** | {comment['from']} |
| **Post** | {comment['post_message'][:50]}... |
| **Time** | {comment['created_time']} |

## Comment Message
{comment['message']}

## Suggested Actions
- [ ] Reply to comment
- [ ] Hide comment (if spam)
- [ ] Delete comment (if violation)
- [ ] Mark as reviewed

## Quick Reply Templates

### Thank You Reply
"Thank you for your comment! We appreciate your engagement. 😊"

### Question Response
"Great question! Let us get back to you with an answer soon."

### Spam/Inappropriate
[Hide or delete if spam/inappropriate]

---
*Generated by AI Employee Facebook Watcher*
"""
        
        filepath.write_text(content, encoding='utf-8')
        logger.info(f"Created action file: {filename}")
        return filepath

    def check_for_new_posts(self) -> List[Dict]:
        """Check for new posts by others on the Page."""
        try:
            endpoint = f'{self.graph_api_base}/{self.page_id}/feed'
            params = {
                'access_token': self.page_access_token,
                'limit': 5,
                'fields': 'id,message,from,created_time,permalink_url'
            }
            
            response = requests.get(endpoint, params=params, timeout=30)
            result = response.json()
            
            new_posts = []
            if 'data' in result:
                for post in result['data']:
                    # Check if post is by someone else (not the page itself)
                    post_from = post.get('from', {}).get('id', '')
                    if post_from != self.page_id:
                        post_time = post.get('created_time', '')
                        if post_time:
                            try:
                                post_datetime = datetime.fromisoformat(post_time.replace('Z', '+00:00'))
                                if post_datetime > self.last_check:
                                    new_posts.append(post)
                            except:
                                pass
            
            return new_posts
            
        except Exception as e:
            logger.error(f"Error checking for new posts: {e}")
            return []

    def run(self):
        """Run the Facebook Watcher loop."""
        import time
        
        logger.info("Starting Facebook Watcher...")
        logger.info(f"Checking every {self.check_interval} seconds")
        
        try:
            while True:
                # Check for new comments
                comments = self.check_for_new_comments()
                
                for comment in comments:
                    self.create_action_file(comment)
                    logger.info(f"New comment from {comment['from']} on post {comment['post_id'][:20]}")
                
                # Check for new posts by others
                posts = self.check_for_new_posts()
                
                for post in posts:
                    logger.info(f"New post by {post.get('from', {}).get('name', 'Unknown')}")
                
                # Sleep until next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("Facebook Watcher stopped by user")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Facebook Comment & Post Watcher - Gold Tier")
        print()
        print("Usage: python facebook_watcher.py <vault_path> [options]")
        print()
        print("Options:")
        print("  --interval <seconds>  Check interval (default: 60)")
        print()
        print("Example:")
        print("  python facebook_watcher.py Vault --interval 60")
        sys.exit(1)

    vault_path = sys.argv[1]
    
    # Parse options
    interval = 60
    for i in range(2, len(sys.argv)):
        if sys.argv[i] == '--interval' and i + 1 < len(sys.argv):
            interval = int(sys.argv[i + 1])

    try:
        watcher = FacebookWatcher(vault_path, check_interval=interval)
        watcher.run()
    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
