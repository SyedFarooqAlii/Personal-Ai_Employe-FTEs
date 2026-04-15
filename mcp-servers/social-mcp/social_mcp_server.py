"""
Social Media MCP Server - Gold Tier (API-Based)

Model Context Protocol server for Facebook and Instagram integration.
Uses official Meta Graph API for posting and analytics.

Features:
- Post to Facebook Pages via Graph API
- Post to Instagram Business via Graph API
- Get engagement metrics
- Generate content suggestions

Setup:
1. Create Meta Developer App at https://developers.facebook.com
2. Get Page Access Token and Instagram Business Account ID
3. Add credentials to .env file

Usage:
    python social_mcp_server.py post_facebook --message "Your post" --page-id "123456"
    python social_mcp_server.py post_instagram --message "Your post" --image-url "https://..."
    python social_mcp_server.py get_summary --days 7
"""

import sys
import json
import logging
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List
from dotenv import load_dotenv
import os

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('SocialMCP')


class SocialMCPServer:
    """Social Media MCP Server using Meta Graph API."""

    def __init__(self):
        """Initialize Meta Graph API connection."""
        self.page_access_token = os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN', '')
        self.instagram_business_account_id = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID', '')
        self.app_secret = os.getenv('FACEBOOK_APP_SECRET', '')
        
        self.graph_api_version = 'v19.0'
        self.graph_api_base = f'https://graph.facebook.com/{self.graph_api_version}'
        
        logger.info("Social MCP Server initialized (Meta Graph API)")

    def post_to_facebook(self, message: str, page_id: str = None,
                         link: str = None, photo_url: str = None) -> Dict[str, Any]:
        """
        Post to Facebook Page using Graph API.
        
        Args:
            message: Post content
            page_id: Facebook Page ID (required)
            link: URL to share (optional)
            photo_url: URL of photo to post (optional)
            
        Returns:
            Post result with post_id
        """
        page_id = page_id or os.getenv('FACEBOOK_PAGE_ID', '')
        
        if not page_id:
            return {'success': False, 'error': 'Page ID required'}
        
        if not self.page_access_token:
            return {'success': False, 'error': 'Page Access Token required'}
        
        try:
            # Prepare post data
            post_data = {
                'message': message,
            }
            
            # Add link if provided
            if link:
                post_data['link'] = link
            
            # Determine endpoint
            if photo_url:
                # Photo post
                post_data['url'] = photo_url
                endpoint = f'{self.graph_api_base}/{page_id}/photos'
            else:
                # Use /feed endpoint for Page posts
                endpoint = f'{self.graph_api_base}/{page_id}/feed'
            
            # Make API request with access token in URL
            response = requests.post(
                endpoint, 
                params={'access_token': self.page_access_token},
                data=post_data,
                timeout=30
            )
            result = response.json()
            
            if response.status_code == 200 and 'id' in result:
                logger.info(f"Facebook post created: {result['id']}")
                return {
                    'success': True,
                    'platform': 'facebook',
                    'post_id': result['id'],
                    'message': message[:50] + '...' if len(message) > 50 else message,
                    'timestamp': datetime.now().isoformat(),
                    'permalink': f'https://facebook.com/{result["id"]}'
                }
            else:
                error_msg = result.get('error', {}).get('message', 'Unknown error')
                logger.error(f"Facebook API error: {error_msg}")
                return {'success': False, 'error': error_msg}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Facebook API request failed: {e}")
            return {'success': False, 'error': str(e)}
        except Exception as e:
            logger.error(f"Error posting to Facebook: {e}")
            return {'success': False, 'error': str(e)}

    def post_to_instagram(self, message: str, image_url: str,
                          hashtags: List[str] = None) -> Dict[str, Any]:
        """
        Post to Instagram Business Account using Graph API.
        
        Instagram posting requires a 2-step process:
        1. Create a media container
        2. Publish the container
        
        Args:
            message: Caption text
            image_url: URL of image to post (must be publicly accessible)
            hashtags: List of hashtags (optional)
            
        Returns:
            Post result with media_id
        """
        if not self.instagram_business_account_id:
            return {'success': False, 'error': 'Instagram Business Account ID required'}
        
        if not self.page_access_token:
            return {'success': False, 'error': 'Page Access Token required'}
        
        if not image_url:
            return {'success': False, 'error': 'Image URL required'}
        
        try:
            # Add hashtags to caption if provided
            caption = message
            if hashtags:
                hashtag_string = ' '.join(f'#{tag}' for tag in hashtags)
                caption = f"{message}\n\n{hashtag_string}"
            
            # Step 1: Create media container
            container_endpoint = f'{self.graph_api_base}/{self.instagram_business_account_id}/media'
            container_data = {
                'image_url': image_url,
                'caption': caption,
                'access_token': self.page_access_token
            }
            
            logger.info("Creating Instagram media container...")
            container_response = requests.post(container_endpoint, data=container_data, timeout=30)
            container_result = container_response.json()
            
            if container_response.status_code != 200 or 'id' not in container_result:
                error_msg = container_result.get('error', {}).get('message', 'Failed to create container')
                return {'success': False, 'error': error_msg}
            
            container_id = container_result['id']
            logger.info(f"Media container created: {container_id}")
            
            # Wait a moment for container to process
            import time
            time.sleep(2)
            
            # Step 2: Publish the media
            publish_endpoint = f'{self.graph_api_base}/{self.instagram_business_account_id}/media_publish'
            publish_data = {
                'creation_id': container_id,
                'access_token': self.page_access_token
            }
            
            logger.info("Publishing Instagram media...")
            publish_response = requests.post(publish_endpoint, data=publish_data, timeout=30)
            publish_result = publish_response.json()
            
            if publish_response.status_code == 200 and 'id' in publish_result:
                media_id = publish_result['id']
                logger.info(f"Instagram post published: {media_id}")
                
                return {
                    'success': True,
                    'platform': 'instagram',
                    'media_id': media_id,
                    'caption': message[:50] + '...' if len(message) > 50 else message,
                    'hashtags': hashtags or [],
                    'timestamp': datetime.now().isoformat(),
                    'permalink': f'https://instagram.com/p/{media_id}'
                }
            else:
                error_msg = publish_result.get('error', {}).get('message', 'Failed to publish')
                logger.error(f"Instagram publish error: {error_msg}")
                return {'success': False, 'error': error_msg}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Instagram API request failed: {e}")
            return {'success': False, 'error': str(e)}
        except Exception as e:
            logger.error(f"Error posting to Instagram: {e}")
            return {'success': False, 'error': str(e)}

    def get_facebook_insights(self, page_id: str = None, 
                               days: int = 7) -> Dict[str, Any]:
        """
        Get Facebook Page insights using Graph API.
        
        Args:
            page_id: Facebook Page ID
            days: Number of days of insights
            
        Returns:
            Insights data with reach, engagement, etc.
        """
        page_id = page_id or os.getenv('FACEBOOK_PAGE_ID', '')
        
        if not page_id:
            return {'success': False, 'error': 'Page ID required'}
        
        if not self.page_access_token:
            return {'success': False, 'error': 'Page Access Token required'}
        
        try:
            # Define metrics
            metrics = [
                'page_impressions_unique',
                'page_engaged_users',
                'page_post_engagements',
                'page_likes',
                'page_posts_impressions_unique'
            ]
            
            # Calculate date range
            since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            until = datetime.now().strftime('%Y-%m-%d')
            
            # Build insights endpoint
            endpoint = f'{self.graph_api_base}/{page_id}/insights'
            params = {
                'metric': ','.join(metrics),
                'since': since,
                'until': until,
                'access_token': self.page_access_token
            }
            
            response = requests.get(endpoint, params=params, timeout=30)
            result = response.json()
            
            if response.status_code == 200:
                insights = self._parse_facebook_insights(result.get('data', []))
                return {
                    'success': True,
                    'platform': 'facebook',
                    'period': {'from': since, 'to': until, 'days': days},
                    'insights': insights
                }
            else:
                error_msg = result.get('error', {}).get('message', 'Failed to get insights')
                return {'success': False, 'error': error_msg}
                
        except Exception as e:
            logger.error(f"Error getting Facebook insights: {e}")
            return {'success': False, 'error': str(e)}

    def get_instagram_insights(self, days: int = 7) -> Dict[str, Any]:
        """
        Get Instagram Business Account insights.
        
        Args:
            days: Number of days of insights
            
        Returns:
            Insights data with impressions, reach, engagement
        """
        if not self.instagram_business_account_id:
            return {'success': False, 'error': 'Instagram Business Account ID required'}
        
        if not self.page_access_token:
            return {'success': False, 'error': 'Page Access Token required'}
        
        try:
            # Define metrics
            metrics = [
                'impressions',
                'reach',
                'profile_views',
                'follower_count',
                'website_clicks'
            ]
            
            # Calculate date range
            since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            until = datetime.now().strftime('%Y-%m-%d')
            
            # Build insights endpoint
            endpoint = f'{self.graph_api_base}/{self.instagram_business_account_id}/insights'
            params = {
                'metric': ','.join(metrics),
                'period': 'day',
                'since': since,
                'until': until,
                'access_token': self.page_access_token
            }
            
            response = requests.get(endpoint, params=params, timeout=30)
            result = response.json()
            
            if response.status_code == 200:
                insights = self._parse_instagram_insights(result.get('data', []))
                return {
                    'success': True,
                    'platform': 'instagram',
                    'period': {'from': since, 'to': until, 'days': days},
                    'insights': insights
                }
            else:
                error_msg = result.get('error', {}).get('message', 'Failed to get insights')
                return {'success': False, 'error': error_msg}
                
        except Exception as e:
            logger.error(f"Error getting Instagram insights: {e}")
            return {'success': False, 'error': str(e)}

    def get_engagement_summary(self, days: int = 7) -> Dict[str, Any]:
        """
        Get combined social media engagement summary.
        
        Args:
            days: Number of days to summarize
            
        Returns:
            Combined summary for Facebook and Instagram
        """
        fb_insights = self.get_facebook_insights(days=days)
        ig_insights = self.get_instagram_insights(days=days)
        
        return {
            'success': True,
            'period': {
                'from': (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d'),
                'to': datetime.now().strftime('%Y-%m-%d'),
                'days': days
            },
            'facebook': fb_insights.get('insights', {}) if fb_insights.get('success') else {'error': fb_insights.get('error')},
            'instagram': ig_insights.get('insights', {}) if ig_insights.get('success') else {'error': ig_insights.get('error')},
            'recommendations': self._generate_recommendations(fb_insights, ig_insights)
        }

    def generate_content_suggestions(self, topic: str = None) -> List[str]:
        """
        Generate content suggestions for social media.
        
        Args:
            topic: Topic or theme for content
            
        Returns:
            List of content ideas
        """
        suggestions = [
            "Share a behind-the-scenes look at your work",
            "Post a customer testimonial or success story",
            "Share industry tips or quick tutorials",
            "Post about your journey and lessons learned",
            "Share a motivational quote related to your field",
            "Post a before/after transformation",
            "Share a quick poll or ask a question",
            "Post about upcoming events or announcements",
            "Share a team introduction or spotlight",
            "Post a FAQ answer"
        ]
        
        if topic:
            suggestions = [f"[{topic}] {s}" for s in suggestions]
        
        return suggestions

    def _parse_facebook_insights(self, data: List) -> Dict[str, Any]:
        """Parse Facebook insights API response."""
        insights = {}
        
        for metric in data:
            name = metric.get('name', '')
            values = metric.get('values', [])
            
            if values:
                value = values[0].get('value', 0)
                insights[name] = value
        
        return {
            'impressions': insights.get('page_impressions_unique', 0),
            'engaged_users': insights.get('page_engaged_users', 0),
            'post_engagements': insights.get('page_post_engagements', 0),
            'likes': insights.get('page_likes', 0),
            'posts_impressions': insights.get('page_posts_impressions_unique', 0)
        }

    def _parse_instagram_insights(self, data: List) -> Dict[str, Any]:
        """Parse Instagram insights API response."""
        insights = {}
        
        for metric in data:
            name = metric.get('name', '')
            values = metric.get('values', [])
            
            if values:
                # Sum all daily values
                total = sum(v.get('value', 0) for v in values)
                insights[name] = total
        
        return {
            'impressions': insights.get('impressions', 0),
            'reach': insights.get('reach', 0),
            'profile_views': insights.get('profile_views', 0),
            'followers': insights.get('follower_count', 0),
            'website_clicks': insights.get('website_clicks', 0)
        }

    def _generate_recommendations(self, fb_insights: Dict, ig_insights: Dict) -> List[str]:
        """Generate recommendations based on insights."""
        recommendations = []
        
        # Check Facebook engagement
        fb_data = fb_insights.get('insights', {})
        if fb_data.get('engaged_users', 0) < 100:
            recommendations.append("Facebook engagement is low - try posting more interactive content")
        
        # Check Instagram reach
        ig_data = ig_insights.get('insights', {})
        if ig_data.get('reach', 0) < 500:
            recommendations.append("Instagram reach is limited - use more relevant hashtags")
        
        if not recommendations:
            recommendations.append("Social media performance looks good - keep up the consistent posting!")
        
        return recommendations


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Social Media MCP Server - Gold Tier (API-Based)")
        print()
        print("Usage: python social_mcp_server.py <command> [options]")
        print()
        print("Commands:")
        print("  post_facebook --message <text> --page-id <id> [--link <url>] [--photo-url <url>]")
        print("  post_instagram --message <text> --image-url <url> [--hashtags tag1,tag2]")
        print("  get_summary [--days 7]")
        print("  generate_suggestions [--topic <topic>]")
        print()
        print("Environment Variables (or set in .env):")
        print("  FACEBOOK_PAGE_ACCESS_TOKEN=your-page-access-token")
        print("  FACEBOOK_PAGE_ID=your-page-id")
        print("  INSTAGRAM_BUSINESS_ACCOUNT_ID=your-ig-business-account-id")
        print("  FACEBOOK_APP_SECRET=your-app-secret")
        print()
        print("Setup Guide:")
        print("  1. Go to https://developers.facebook.com")
        print("  2. Create a new app or select existing")
        print("  3. Add Facebook Login product")
        print("  4. Generate Page Access Token with pages_manage_posts, pages_read_engagement")
        print("  5. Connect Instagram Business Account")
        sys.exit(1)

    command = sys.argv[1]

    # Parse keyword arguments
    kwargs = {}
    i = 2
    while i < len(sys.argv):
        if sys.argv[i].startswith('--'):
            key = sys.argv[i].replace('--', '')
            if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--'):
                value = sys.argv[i + 1]
                kwargs[key] = value
                i += 2
            else:
                kwargs[key] = True
                i += 1
        else:
            i += 1

    # Parse hashtags as list
    if 'hashtags' in kwargs:
        kwargs['hashtags'] = kwargs['hashtags'].split(',')

    try:
        server = SocialMCPServer()

        if command == 'post_facebook':
            result = server.post_to_facebook(**kwargs)
        elif command == 'post_instagram':
            result = server.post_to_instagram(**kwargs)
        elif command == 'get_summary':
            days = int(kwargs.get('days', 7))
            result = server.get_engagement_summary(days=days)
        elif command == 'generate_suggestions':
            result = server.generate_content_suggestions(topic=kwargs.get('topic'))
        else:
            print(f"[ERROR] Unknown command: {command}")
            sys.exit(1)

        if isinstance(result, list):
            print(f"[OK] Content Suggestions:")
            for i, suggestion in enumerate(result, 1):
                print(f"  {i}. {suggestion}")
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
    main()
