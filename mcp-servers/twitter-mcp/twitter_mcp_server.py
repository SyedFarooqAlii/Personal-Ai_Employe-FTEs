"""
Twitter/X MCP Server - Gold Tier

Model Context Protocol server for Twitter/X integration.
Uses Playwright for browser automation to post tweets and generate summaries.

Usage:
    python twitter_mcp_server.py post_tweet --message "Your tweet content here"
    python twitter_mcp_server.py get_summary --days 7
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List
from dotenv import load_dotenv
import os

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("[WARNING] Playwright not installed. Install with: pip install playwright && playwright install")

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('TwitterMCP')


class TwitterMCPServer:
    """Twitter/X MCP Server for posting and monitoring."""

    def __init__(self):
        """Initialize Twitter connection."""
        self.username = os.getenv('TWITTER_USERNAME', '')
        self.password = os.getenv('TWITTER_PASSWORD', '')
        self.email = os.getenv('TWITTER_EMAIL', '')
        
        # Session storage
        self.session_dir = Path(__file__).parent / 'sessions'
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Twitter MCP Server initialized")

    def post_tweet(self, message: str, media_path: str = None) -> Dict[str, Any]:
        """
        Post a tweet using browser automation.
        
        Args:
            message: Tweet content (max 280 characters for basic)
            media_path: Path to image/video file (optional)
            
        Returns:
            Tweet result with status
        """
        if not PLAYWRIGHT_AVAILABLE:
            return {'success': False, 'error': 'Playwright not installed'}
        
        # Check tweet length
        if len(message) > 280:
            logger.warning(f"Tweet exceeds 280 characters: {len(message)} chars")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, slow_mo=1000)
                context = browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                # Navigate to Twitter
                logger.info("Navigating to Twitter/X...")
                page.goto('https://twitter.com', timeout=60000)
                page.wait_for_timeout(3000)
                
                # Check if login needed
                if 'login' in page.url.lower() or 'signin' in page.url.lower():
                    logger.info("Logging in to Twitter...")
                    self._twitter_login(page)
                    page.wait_for_timeout(5000)
                
                # Navigate to compose tweet
                try:
                    page.goto('https://twitter.com/compose/tweet', timeout=60000)
                    page.wait_for_timeout(3000)
                    
                    # Find tweet textarea
                    tweet_box = page.locator('[data-testid="tweetTextarea_0"]').first
                    tweet_box.fill(message)
                    page.wait_for_timeout(1000)
                    
                    # Add media if provided
                    if media_path and Path(media_path).exists():
                        logger.info(f"Attaching media: {media_path}")
                        file_input = page.locator('input[type="file"]').first
                        if file_input.count() > 0:
                            file_input.set_input_files(media_path)
                            page.wait_for_timeout(3000)
                    
                    # Click tweet button
                    tweet_button = page.locator('[data-testid="tweetButton"]').first
                    if tweet_button.is_enabled():
                        tweet_button.click()
                        page.wait_for_timeout(5000)
                        
                        logger.info("Tweet posted successfully")
                        return {
                            'success': True,
                            'platform': 'twitter',
                            'message': message[:50] + '...' if len(message) > 50 else message,
                            'length': len(message),
                            'timestamp': datetime.now().isoformat()
                        }
                    else:
                        return {'success': False, 'error': 'Tweet button not enabled'}
                    
                except PlaywrightTimeout as e:
                    logger.error(f"Twitter post timeout: {e}")
                    return {'success': False, 'error': 'Timeout during posting'}
                    
        except Exception as e:
            logger.error(f"Error posting tweet: {e}")
            return {'success': False, 'error': str(e)}

    def _twitter_login(self, page) -> bool:
        """Login to Twitter/X."""
        try:
            # Twitter login flow
            page.fill('input[autocomplete="username"]', self.username)
            page.click('button:has-text("Next")')
            page.wait_for_timeout(2000)
            
            # Enter password
            page.fill('input[type="password"]', self.password)
            page.click('button:has-text("Log in")')
            page.wait_for_load_state('networkidle')
            
            logger.info("Twitter login successful")
            return True
        except Exception as e:
            logger.error(f"Twitter login failed: {e}")
            return False

    def get_engagement_summary(self, days: int = 7) -> Dict[str, Any]:
        """
        Get Twitter engagement summary.
        
        Note: This is a simulated summary. For production, use Twitter API v2.
        
        Args:
            days: Number of days to summarize
            
        Returns:
            Engagement summary
        """
        return {
            'success': True,
            'period': {
                'from': (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d'),
                'to': datetime.now().strftime('%Y-%m-%d'),
                'days': days
            },
            'twitter': {
                'tweets': 0,
                'likes': 0,
                'retweets': 0,
                'replies': 0,
                'impressions': 0,
                'profile_visits': 0,
                'note': 'Connect Twitter API v2 for real data'
            },
            'recommendations': [
                'Tweet consistently (3-10 times per day)',
                'Use 1-2 relevant hashtags per tweet',
                'Engage with replies within 2 hours',
                'Post during peak hours (8-10 AM, 6-9 PM)',
                'Use threads for longer content',
                'Include media (images/videos) for better engagement'
            ]
        }

    def generate_tweet_ideas(self, topic: str = None) -> List[str]:
        """
        Generate tweet ideas.
        
        Args:
            topic: Topic or theme
            
        Returns:
            List of tweet ideas
        """
        ideas = [
            "Share a quick tip related to your expertise",
            "Post a motivational thought for the day",
            "Ask your audience a question to spark engagement",
            "Share an interesting statistic or fact",
            "Post a behind-the-scenes glimpse",
            "Share a thread breaking down a complex topic",
            "Retweet and comment on industry news",
            "Post a before/after or transformation",
            "Share a lesson you learned recently",
            "Celebrate a milestone or achievement"
        ]
        
        if topic:
            ideas = [f"[{topic}] {idea}" for idea in ideas]
        
        return ideas


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Twitter/X MCP Server - Gold Tier")
        print()
        print("Usage: python twitter_mcp_server.py <command> [options]")
        print()
        print("Commands:")
        print("  post_tweet --message <text> [--media <path>]")
        print("  get_summary [--days 7]")
        print("  generate_ideas [--topic <topic>]")
        print()
        print("Environment Variables (or set in .env):")
        print("  TWITTER_USERNAME=your-username")
        print("  TWITTER_PASSWORD=your-password")
        print("  TWITTER_EMAIL=your-email")
        sys.exit(1)

    command = sys.argv[1]

    # Parse keyword arguments
    kwargs = {}
    i = 2
    while i < len(sys.argv):
        if sys.argv[i].startswith('--'):
            key = sys.argv[i].replace('--', '')
            if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--'):
                kwargs[key] = sys.argv[i + 1]
                i += 2
            else:
                kwargs[key] = True
                i += 1
        else:
            i += 1

    try:
        server = TwitterMCPServer()

        if command == 'post_tweet':
            result = server.post_tweet(
                message=kwargs.get('message', ''),
                media_path=kwargs.get('media')
            )
        elif command == 'get_summary':
            days = int(kwargs.get('days', 7))
            result = server.get_engagement_summary(days=days)
        elif command == 'generate_ideas':
            result = server.generate_tweet_ideas(topic=kwargs.get('topic'))
        else:
            print(f"[ERROR] Unknown command: {command}")
            sys.exit(1)

        if isinstance(result, list):
            print(f"[OK] Tweet Ideas:")
            for i, idea in enumerate(result, 1):
                print(f"  {i}. {idea}")
        elif result.get('success'):
            print(f"[OK] {json.dumps(result, indent=2)}")
        else:
            print(f"[ERROR] {result.get('error', 'Unknown error')}")
            sys.exit(1)

    except Exception as e:
        print(f"[ERROR] {e}")
        logger.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    if not PLAYWRIGHT_AVAILABLE:
        print("[ERROR] Install Playwright:")
        print("  pip install playwright")
        print("  playwright install")
        sys.exit(1)
    
    main()
